"""Build tool-loaded CAD sheets and OOBB loading booklets."""
from collections import Counter
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFont
import trimesh

import holder_layers
from holder_catalogue import ROOT, records, viewer_url, write_file
import working_guide

STUDIO = ROOT / "presentation"
REFERENCES = ROOT / "source_file" / "tool_models"


def print_instruction(**kwargs):
    part = kwargs["part"]
    if part["construction"]["mode"] in ("block", "stand"):
        return "Print the holder once."
    if part["construction"]["mode"] in ("paired_layout", "handed_pair"):
        return "Print the supplied two-half layout once."
    return "Print two copies of the holder STL."


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_pose(**kwargs):
    layers = kwargs["layers"]
    lower = layers[0]
    tool = trimesh.load_mesh(kwargs["tool"])
    recipe = kwargs["recipe"]
    rotation = trimesh.transformations.euler_matrix(*np.radians(recipe["rotation_deg"]))
    tool.apply_transform(rotation)
    tool.apply_translation(recipe["translation_mm"])
    if not all(mesh.is_volume for mesh in [*layers, tool]):
        raise ValueError("The pose check requires closed production solids")
    offsets = recipe.get("instance_offsets_mm")
    if offsets is None:
        offsets = [[x, 0, 0] for x in recipe.get("instance_x_mm", [0])]
    instances = []
    for offset in offsets:
        instance = tool.copy()
        instance.apply_translation(offset)
        instances.append(instance)
    for extra in recipe.get("additional_tools", []):
        instance = trimesh.load_mesh(REFERENCES / extra["tool_id"] / "working.stl")
        rotation = trimesh.transformations.euler_matrix(*np.radians(extra["rotation_deg"]))
        instance.apply_transform(rotation)
        instance.apply_translation(extra["translation_mm"])
        if not instance.is_volume:
            raise ValueError(f"{extra['label']} requires a closed production solid")
        instances.append(instance)
    for index, first in enumerate(instances):
        for second in instances[index + 1:]:
            if np.any(first.bounds[1] <= second.bounds[0]) or np.any(second.bounds[1] <= first.bounds[0]):
                continue
            overlap = trimesh.boolean.intersection([first, second], engine="manifold")
            if len(overlap.faces) and abs(float(overlap.volume)) > 0.0001:
                raise ValueError(f"{recipe['label']} has overlapping tools")
    travel = max(step["withdraw_mm"] for step in recipe["steps"])
    greatest_overlap = 0.0
    for distance in np.linspace(0, travel, 15):
        for instance in instances:
            moving = instance.copy()
            moving.apply_translation(np.asarray(recipe.get("insertion_axis", [0, 1, 0])) * distance)
            for obstacle in [*layers, *(other for other in instances if other is not instance)]:
                if np.any(moving.bounds[1] <= obstacle.bounds[0]) or np.any(obstacle.bounds[1] <= moving.bounds[0]):
                    continue
                overlap = trimesh.boolean.intersection([obstacle, moving], engine="manifold")
                if len(overlap.faces) and np.all(overlap.extents > 0.00001):
                    greatest_overlap = max(greatest_overlap, abs(float(overlap.volume)))
    if greatest_overlap > 0.0001:
        raise ValueError(f"{recipe['label']} intersects a holder half by {greatest_overlap:g} mm3")
    low = np.min([layer.bounds[0] for layer in layers], axis=0)
    high = np.max([layer.bounds[1] for layer in layers], axis=0)
    probe = trimesh.creation.box(high - low)
    probe.apply_translation((low + high) / 2)
    occupancies = []
    for instance in instances:
        seated = trimesh.boolean.intersection([probe, instance], engine="manifold")
        occupied = float(seated.volume) if len(seated.faces) else 0.0
        if occupied < 1:
            raise ValueError(f"{recipe['label']} misses the pocket")
        occupancies.append(occupied)
    return {
        "holder_intersection_mm3": greatest_overlap,
        "insertion_positions_checked": 15,
        "printed_halves_checked": len(layers),
        "tool_volume_inside_pocket_mm3": round(sum(occupancies), 3),
        "tool_count": len(instances),
        "physical_fit": "Unverified. See the OOMP tool record for dimensional evidence.",
    }


def make_sheet(**kwargs):
    raw = kwargs["raw"]
    title = kwargs["title"]
    single_piece = kwargs.get("single_piece", False)
    sheet = Image.new("RGB", (1280, 724), "#f6f4ef")
    for index, name in enumerate(("book_cover", "exploded")):
        with Image.open(raw / (name + ".png")) as source:
            image = source.convert("RGBA")
            box = image.getchannel("A").getbbox()
            image = image.crop(box)
            image.thumbnail((590, 518), Image.Resampling.LANCZOS)
            sheet.paste(image, (320 + 640*index - image.width//2, 332-image.height//2), image)
    draw = ImageDraw.Draw(sheet)
    draw.text((25, 16), title, font=ImageFont.load_default(size=29), fill="#243a3b")
    first_label = "Holder and tools" if single_piece else "Wall-mounted holder and tool"
    second_label = "Tool positions viewed from above" if single_piece else "Exploded view - two printed halves"
    draw.text((26, 615), first_label, font=ImageFont.load_default(size=21), fill="#243a3b")
    draw.text((665, 615), second_label, font=ImageFont.load_default(size=21), fill="#243a3b")
    draw.text((26, 682), "OOMP tool model · Physical fit unverified · AI-generated CAD illustration.",
              font=ImageFont.load_default(size=17), fill="#536361")
    buffer = io.BytesIO()
    sheet.save(buffer, format="PNG")
    return buffer.getvalue()


def publish_book(**kwargs):
    folder = kwargs["folder"]
    part = kwargs["part"]
    output = kwargs["output"]
    recipe = part["assembly_details"]
    local_box = "box_config" in part
    reference = folder / "tool_box" if local_box else REFERENCES / recipe["tool_id"]
    source = json.loads((reference / "source.json").read_text(encoding="utf-8"))
    source_url = "https://github.com/oomlout/oomp_tool_version_5/tree/main/parts/" + source["id"]
    if local_box:
        source_url = "https://github.com/oomlout/" + ROOT.name + "/tree/main/config/" + part["id"]
    fit = kwargs["fit"]
    quantity = len(recipe.get("instance_offsets_mm", recipe.get("instance_x_mm", [0])))
    single_piece = part["construction"]["mode"] in ("block", "stand")
    holder_quantity = 1 if single_piece else 2
    parts = {
        "holder": {
            "key": "holder",
            "id": part["id"],
            "name": "Holder" if single_piece else "Holder half",
            "quantity": holder_quantity,
        },
        "tool": {
            "key": "tool",
            "id": source["id"],
            "name": recipe.get("primary_label", recipe["label"]),
            "quantity": quantity,
            "identity_source": source_url,
        },
    }
    if not local_box:
        parts["tool"].update({
            "md5": source["md5"],
            "md5_6_alpha": source["md5_6_alpha"],
            "short_label": "oom.lt/a/" + source["md5_6_alpha"],
            "short_url": "https://oom.lt/a/" + source["md5_6_alpha"],
        })
    else:
        fit["physical_fit"] = "Unverified. The digital check uses a dimensioned box."
    for extra in recipe.get("additional_tools", []):
        extra_source = json.loads((REFERENCES / extra["tool_id"] / "source.json").read_text(encoding="utf-8"))
        extra_url = "https://github.com/oomlout/oomp_tool_version_5/tree/main/parts/" + extra_source["id"]
        parts[extra["key"]] = {
            "key": extra["key"],
            "id": extra_source["id"],
            "name": extra["label"],
            "quantity": 1,
            "md5": extra_source["md5"],
            "md5_6_alpha": extra_source["md5_6_alpha"],
            "short_label": "oom.lt/a/" + extra_source["md5_6_alpha"],
            "short_url": "https://oom.lt/a/" + extra_source["md5_6_alpha"],
            "identity_source": extra_url,
        }
    steps = []
    added = []
    for number, step in enumerate(recipe["steps"], start=1):
        added.extend(step["add"])
        steps.append({
            **step,
            "title": f"Loading operation {number}",
            "number": number,
            "loose_parts": dict(Counter(step["add"])),
        })
    if Counter(added) != {key: item["quantity"] for key, item in parts.items()}:
        raise ValueError("Each physical item must enter the assembly once")
    title = recipe["label"] + " holder"
    dimensions = f"{part['width']} × {part['height']} OOBB grid. The holder prints as one piece." if single_piece else f"{part['width']} × {part['height']} OOBB grid. Each half is {part['depth']/2:g} mm thick. The assembled holder is {part['depth']:g} mm thick."
    placement = "Place the holder upright and lower the tools into their pockets." if single_piece else "Face the pockets inward and align the mounting holes. With the opening at the top, lower the tool into the assembled holder."
    details = [
        dimensions,
        print_instruction(part=part) + " " + placement,
        recipe["alignment"], recipe["check"], source["model_note"],
        "Digital check: the seated tool occupies the pocket with no measurable solid overlap.",
        "AI-generated CAD images and instructions. Physical fit has yet to be tested.",
    ]
    if len(recipe.get("additional_tools", [])) > 2:
        details.append("See the holder README for the dimensions and OOMP references of every tool.")
    else:
        for extra in recipe.get("additional_tools", []):
            extra_source = json.loads((REFERENCES / extra["tool_id"] / "source.json").read_text(encoding="utf-8"))
            details.append(extra_source["model_note"])
    if part.get("layered"):
        details.append("The seven staggered front positions are open-face grooves. Bit retention has not been physically tested.")
    data = {
        "configuration_title": title,
        "style": recipe["style"],
        "book": {
            "cover_title": title,
            "cover_subtitle": "Loading the tool holder" if single_piece else "Assembling the two halves and loading the tool",
            "project_name": ROOT.name + (" / Holder configuration" if local_box else " / OOMP tool reference"),
            "project_url": source_url,
            "details_title": "Tool and holder",
            "details": details,
            "summary_title": "Printed holder" if single_piece else "Printed halves",
            "hardware_title": "Workshop tool",
            "summary_view": "loaded_top",
            "signature_pages": 4,
            "summary_step": True,
            "viewer_start": "step-01",
            "logo_svg": "source_file/tool_models/oomlout-LOGO-unshaded-vector.svg",
            "logo_symbol_subpaths": 3,
        },
        "parts": parts,
        "steps": steps,
        "physical_item_count": holder_quantity + quantity + len(recipe.get("additional_tools", [])),
        "printed_keys": ["holder"],
        "pose": {
            "rotation_deg": recipe["rotation_deg"],
            "translation_mm": recipe["translation_mm"],
        },
        "fit_check": fit,
        "source_sha256": {
            "holder_stl": digest(folder / "3dpr.stl"),
            "tool_glb": digest(reference / "working.glb"),
            "tool_stl": digest(reference / "working.stl"),
            "logo": digest(REFERENCES / "oomlout-LOGO-unshaded-vector.svg"),
            **{
                extra["key"] + "_" + ext: digest(REFERENCES / extra["tool_id"] / ("working." + ext))
                for extra in recipe.get("additional_tools", [])
                for ext in ("glb", "stl")
            },
        },
    }
    if kwargs.get("previous"):
        before=kwargs["previous"]
        if (before["source_sha256"]!=data["source_sha256"] or before["pose"]!=data["pose"]
                or len(before["steps"])!=len(steps) or any(
                    {k:v for k,v in a.items() if k not in ("add","loose_parts","action")}!=
                    {k:v for k,v in b.items() if k not in ("add","loose_parts","action")}
                    for a,b in zip(before["steps"],steps))):
            raise ValueError(f"Refresh the changed assembly scene for {folder.name}")
    working_guide.finish(output=output,folder=folder,data=data)
    sequence = "\n".join(f"{s['number']}. {s['action']}" for s in steps)
    extra_notes = "\n\n".join(
        json.loads((REFERENCES / extra["tool_id"] / "source.json").read_text(encoding="utf-8"))["model_note"]
        + " [OOMP tool record](https://github.com/oomlout/oomp_tool_version_5/tree/main/"
        + extra["tool_id"] + ")"
        for extra in recipe.get("additional_tools", [])
    )
    notes = f"""# {title}

AI-generated CAD images and instructions. Errors possible.

[Open assembly viewer]({viewer_url(folder.name)}) · [Print booklet](assembly_instructions.pdf) · [Holder files](../)

![Tool seated in the printed holder](../3dpr_presentation.png)

## Assembly and loading

{print_instruction(part=part)} {("Place the holder upright with the openings facing up." if single_piece else "The dark teal half sits against the wall. The light teal half faces the room. The opening and tool handles point up.")}

{sequence}

## Model and fit

{source['model_note']} The illustrated pose was checked against the production STL at the original model scale. Physical fit remains unverified. [{"Holder configuration" if local_box else "OOMP tool record"}]({source_url})

{extra_notes}

{("The seven staggered front positions are open-face grooves. Bit retention has not been physically tested." if part.get("layered") else "")}

The PDF uses landscape A4 pages in reader order. Choose booklet printing for folded copies.
"""
    write_file(output / "ASSEMBLY.md", notes)
    if kwargs.get("previous"):
        return
    return make_sheet(raw=output/"render/raw", title=title, single_piece=single_piece)


def build_assemblies(**kwargs):
    selected = kwargs.get("filter", "")
    force = kwargs.get("force", False)
    blender = kwargs.get("blender") or os.environ.get("BLENDER_EXE") or shutil.which("blender")
    scripts = [Path(__file__), Path(holder_layers.__file__), STUDIO/"assembly_booklet.py", STUDIO/"assembly_viewer.py",
               STUDIO/"assembly_book_pages.py", STUDIO/"assembly_book_sheets.py",
               STUDIO/"assembly_viewer.html", STUDIO/"render_loaded.py", STUDIO/"render_holder.py"]
    scripts.extend([ROOT/"working_guide.py",ROOT/"working_pieces.py",ROOT/"working_piece_views.py",
                    STUDIO/"scripts/lib/assembly_offline.py",STUDIO/"templates/assembly_page_viewer.html"])
    inputs = [digest(p) for p in scripts]
    for _, folder, part in records(filter=selected):
        recipe = part.get("assembly_details")
        if not recipe:
            working_guide.dry_fit(folder=folder,part=part)
            continue
        reference = folder / "tool_box" if "box_config" in part else REFERENCES / recipe["tool_id"]
        assets = [folder/"3dpr.stl", reference/"working.glb", reference/"working.stl", reference/"source.json",
                  REFERENCES/"oomlout-LOGO-unshaded-vector.svg"]
        for extra in recipe.get("additional_tools", []):
            directory = REFERENCES / extra["tool_id"]
            assets.extend([directory/"working.glb", directory/"working.stl", directory/"source.json"])
        key = hashlib.sha256(json.dumps([inputs, [digest(p) for p in assets], part], sort_keys=True).encode()).hexdigest()
        cache = ROOT / "build" / "assembly" / folder.name
        cache.mkdir(parents=True, exist_ok=True)
        stamp = cache / "outputs.json"
        previous = json.loads(stamp.read_text()) if stamp.is_file() else {}
        if not force and previous.get("key") == key and all(
            (folder/name).is_file() and digest(folder/name) == value for name, value in previous["files"].items()
        ):
            continue
        if not blender:
            installed = sorted(Path("C:/Program Files/Blender Foundation").glob("Blender */blender.exe"))
            if not installed:
                raise FileNotFoundError("Set BLENDER_EXE to render the tool in its holder")
            blender = str(installed[-1])
        with tempfile.TemporaryDirectory() as scratch:
            work = Path(scratch)
            output = work / "assembly"
            layers = holder_layers.assembled_layers(mesh=trimesh.load_mesh(folder/"3dpr.stl"), construction=part["construction"])
            fit = verify_pose(layers=layers, tool=reference/"working.stl", recipe=recipe)
            sources = []
            for number, layer in enumerate(layers, start=1):
                path = work / f"layer_{number}.stl"
                write_file(path, layer.export(file_type="stl"))
                sources.append(str(path))
            # Blender's file picker can reject long Windows paths. Stage the
            # generated box beside the two STL layers, keeping its full ID on disk.
            tool_glb = reference / "working.glb"
            if "box_config" in part:
                tool_glb = Path(shutil.copyfile(tool_glb, work / "tool.glb"))
            job = {
                "sources": sources,
                "tool": str(tool_glb),
                "output": str(output/"render/raw"),
                "recipe": recipe,
                "additional_tools": {
                    extra["key"]: str(REFERENCES / extra["tool_id"] / "working.glb")
                    for extra in recipe.get("additional_tools", [])
                },
            }
            batch = work/"job.json"
            batch.write_text(json.dumps([job]))
            print(f"Building illustrated guide for {recipe['label']}", flush=True)
            with (cache/"blender.log").open("w") as log:
                subprocess.run([blender,"--background","--python-exit-code","1","--python",str(STUDIO/"render_loaded.py"),
                                "--",str(batch)],stdout=log,stderr=subprocess.STDOUT,check=True)
            sheet = publish_book(folder=folder, part=part, output=output, fit=fit)
            write_file(work/"3dpr_presentation.png", sheet)
            published = {}
            for src in [work/"3dpr_presentation.png", *sorted(output.rglob("*"))]:
                if src.is_file():
                    name = src.relative_to(work).as_posix()
                    write_file(folder/name, src.read_bytes())
                    published[name] = digest(src)
            result = {
                "key": key,
                "files": published,
            }
            write_file(stamp, json.dumps(result, indent=2))

