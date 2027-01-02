"""Publish the tool-first directory tree, canonical part pages and inventory."""
from collections import defaultdict
import json
import os
from pathlib import Path
import sys

import yaml

from holder_catalogue import ROOT, natural_key, viewer_url, write_file
from holder_assembly import print_instruction

sys.path.insert(0, str(ROOT / "components/print_profiles"))
from print_project_readmes import render_part_print_summary, plate_tables

NAV = ROOT / "navigation_oobb"
DISCOVERY = NAV / "oobb" / "part" / "holder_tool"
BEGIN = "<!-- oobb-presentation:start -->"
END = "<!-- oobb-presentation:end -->"
NOTICE = "AI-generated CAD images and instructions. Errors possible."
PROJECT_ORIGIN = (
    "This is an entirely AI-generated coding project. The source code is largely unreadable by "
    "humans, but usable generated files are included. It is published so others can use their "
    "own AI tools to understand, modify and regenerate the design."
)
VERTICAL = "https://github.com/oomlout/oomlout_oobb_part_tool_holder_vertical"
VERSION_4 = "https://github.com/oomlout/oomlout_oobb_version_4"
EXAMPLE_PART = "oobb_part_holder_tool_pliers_needle_nose_130mm_1_place_5x5x12"


def relative(folder, target):
    return Path(os.path.relpath(target, folder)).as_posix() + ("/" if target.is_dir() else "")


def print_project_links(folder, project):
    index = project / "plates.yaml"
    if not index.is_file():
        return ""
    files = yaml.safe_load(index.read_bytes())["files"]
    links = [f"[{item['file']}]({relative(folder, project / item['file'])})" for item in files]
    links.append(f"[Plate descriptions]({relative(folder, index)})")
    return " · ".join(links)


def write_block(path, content):
    original = path.read_text(encoding="utf-8") if path.exists() else ""
    if BEGIN in original or END in original:
        if original.count(BEGIN) != 1 or original.count(END) != 1 or original.index(BEGIN) > original.index(END):
            raise ValueError(f"Check generated block markers in {path}")
        before, _, rest = original.partition(BEGIN)
        _, _, after = rest.partition(END)
    else:
        before, after = "", "\n" + original if original else "\n"
    write_file(path, before + BEGIN + "\n" + content.strip() + "\n" + END + after)


def assembly_instructions(**kwargs):
    part = kwargs["part"]
    folder = kwargs["folder"]
    recipe = part["assembly_details"]
    assembly = ROOT / "parts" / part["id"] / "assembly"
    source_file = ROOT / "source_file" / "tool_models" / recipe["tool_id"] / "source.json"
    tool_link = f"[OOMP tool record](https://github.com/oomlout/oomp_tool_version_5/tree/main/parts/{recipe['tool_id']})"
    if "box_config" in part:
        source_file = assembly.parent / "tool_box" / "source.json"
        tool_link = f"Tool OOMP ID `{recipe['tool_id']}`."
    source = json.loads(source_file.read_text(encoding="utf-8"))
    single_piece = part["construction"]["mode"] in ("block", "stand")
    placement = " Place the holder upright with its openings facing up." if single_piece else " The dark teal half sits against the wall and the light teal half faces the room."
    lines = [
        print_instruction(part=part) + placement,
        "",
    ]
    for number, step in enumerate(recipe["steps"], start=1):
        picture = assembly / "render" / "raw" / (step["key"] + ".png")
        action = f"{number}. {step['action']}"
        if picture.is_file():
            action += f" [View step {number}]({relative(folder, picture)})"
        lines.append(action)
    manifest = assembly / "assembly_manifest.json"
    if manifest.is_file():
        pages = json.loads(manifest.read_text(encoding="utf-8"))["book_pages"]
        lines.extend(["", "<details><summary>Illustrated assembly steps</summary>", ""])
        for number, page in enumerate(pages, start=1):
            if page["kind"] == "instructions":
                picture = assembly / "pages" / f"page_{number:02d}.png"
                lines.append(f"![Assembly steps for the {recipe['label'].lower()} holder]({relative(folder, picture)})")
        lines.extend(["", "</details>"])
    lines.extend([
        "",
        f"{source['model_note']} The digital model was checked against the printed holder. Physical fit remains unverified. "
        + tool_link,
    ])
    for extra in recipe.get("additional_tools", []):
        extra_file = ROOT / "source_file" / "tool_models" / extra["tool_id"] / "source.json"
        extra_source = json.loads(extra_file.read_text(encoding="utf-8"))
        lines.extend([
            "",
            f"{extra_source['model_note']} [OOMP tool record](https://github.com/oomlout/oomp_tool_version_5/tree/main/parts/{extra['tool_id']})",
        ])
    if part.get("layered"):
        lines.extend([
            "",
            "The seven staggered front positions are open-face grooves. Retention of the bits in those grooves has not been physically tested.",
        ])
    return "\n".join(lines)


def part_page(**kwargs):
    part = kwargs["part"]
    folder = kwargs["folder"]
    canonical = kwargs["canonical"]
    leaf = kwargs["leaf"]
    guide_holders = kwargs.get("guide_holders", [])
    title = part["title"]
    layout = part["layout"].replace("_", " ")
    fit_note = " " + part["fit_note"] if part.get("fit_note") else ""
    depth = part["depth"]
    stand = part["body_style"] == "stand"
    block = part["body_style"] == "bit_block"
    thickness = depth if stand or block else depth / 2
    metadata = yaml.safe_dump(part, sort_keys=False, allow_unicode=True).strip()
    source = VERSION_4 + "/blob/41f5386997faef4473c959dfb8c929864d7bf697/oobb_make_sets.py#L626"
    if part["body_style"] == "vertical_project":
        source = VERTICAL + "/tree/93a962a09e0c275c3cfa62187182ac3203bde1b2/parts/" + part["source_id"]
    instruction = "The stand prints as one piece. Tools enter the pockets from the top." if stand else "Print two copies of the holder half. Turn one over, face the pockets inward and line up the mounting holes and open ends."
    if part["construction"]["mode"] == "handed_pair":
        instruction = "Print the supplied layout once with both pockets facing up. Flip the right-hand piece over the left, face the pockets inward and align the holes."
    if block:
        rows = part["row_count"]
        capacity = part["count"] * rows - rows // 2
        instruction = f"Print the block once with its pockets opening upward. Its {rows} staggered rows hold {capacity} quarter-inch bits."
    if part["body_style"] == "paired_v4":
        instruction = "Print the supplied two-body layout once. Move the right-hand half onto the left-hand half, keeping the pocket faces together and the openings aligned."
    if "bottom_m6_clearance_mm" in part:
        instruction += f" The pocket floors stop {part['bottom_m6_clearance_mm']:g} mm above the rim of the bottom M6 mounting holes."
    if block or part["profile"] == "four_spanners" or part.get("assembly_details", {}).get("model_kind") == "box":
        source = relative(folder, ROOT / "working_oomp_populate.py")
    if part.get("assembly_details", {}).get("model_kind") == "axial_exterior":
        source = relative(folder, ROOT / "config" / "profiles" / (part["profile"] + ".yaml"))
    if "box_config" in part:
        source = relative(folder, ROOT / "config" / part["id"] / "working.yaml")
    guide_index = relative(folder, ROOT / "README.md") + "#assembly"
    if part.get("assembly_details"):
        assembly = canonical / "assembly"
        instruction = assembly_instructions(part=part, folder=folder)
        instruction += (
            f"\n\n[Open assembly viewer]({viewer_url(part['id'])}) · "
            f"[Print booklet (PDF)]({relative(folder, assembly/'assembly_instructions.pdf')})"
        )
    elif guide_holders:
        references = [f"[{label}]({relative(folder, path)})"
                      for label, path in guide_holders]
        instruction += "\n\nThese tools also have illustrated single-place holder guides. " + " · ".join(references)
    else:
        instruction += f" [Illustrated tool-loading guides]({guide_index})"
    definition=ROOT/"config"/part["id"]/"working.yaml" if "box_config" in part else ROOT/"config/part_details"/part["id"]/"working.yaml"
    definition_link=f" · [Editable YAML]({relative(folder,definition)})" if definition.is_file() else ""
    assembly=canonical/"assembly"
    downloads=""
    pieces=""
    if (assembly/"assembly_instructions.html").is_file():
        downloads=(f'[Open guide]({viewer_url(part["id"])}) · [Offline HTML]({relative(folder,assembly/"assembly_instructions.html")}) · '
                   f'[PDF]({relative(folder,assembly/"assembly_instructions.pdf")}) · [Parts CSV]({relative(folder,assembly/"parts.csv")})')
        if not part.get("assembly_details"):
            data=json.loads((assembly/"assembly_manifest.json").read_bytes())
            instruction="This guide illustrates the holder only. Tool fit and retention have not been tested.\n\n"
            instruction+="\n".join(f'{s["number"]}. {s["action"]}' for s in data["steps"])
    if (canonical/"pieces.json").is_file():
        entries=[]
        for row in json.loads((canonical/"pieces.json").read_bytes()):
            path=canonical/row["folder"]
            entries.append(f'{row["index"]}. [{row["name"]}]({relative(folder,path)}) · [STL]({relative(folder,path/"3dpr.stl")}) · Plate {row["plate"]}')
        note="Two identical prints. The numbers show where they go." if part["construction"]["mode"]=="repeat_half" else "Print one of each half. The numbers follow their positions on the plate."
        pieces=note+"\n\n"+"\n".join(entries)
    print_summary = render_part_print_summary(canonical, folder, ROOT)
    return f"""# {title}

{NOTICE}

## Summary

OOBB {part['tool_type'].replace('_', ' ')} holder · {layout}.{fit_note}

{downloads}

{PROJECT_ORIGIN}

[![CAD views of {title}]({relative(folder, canonical / '3dpr_presentation.png')})]({relative(folder, canonical)})

## Details

| Grid (width × height) | Assembled thickness | Thickness per printed piece |
| --- | --- | --- |
| {part['width']} × {part['height']} | {depth:g} mm | {thickness:g} mm |

The grid pitch is 15 mm. The dashed line on the plan locates the cross section. [Section drawing]({relative(folder, canonical / 'working.svg')})

OOMP ID `{part['id']}`

[Part folder]({relative(folder, canonical)}) · [OOBB navigation]({relative(folder, leaf.parent)}) · [Source design]({source}){definition_link}

<details><summary>Complete part metadata</summary>

```yaml
{metadata}
```

</details>

## Parts

Tool and mounting hardware are supplied separately.

{pieces}

{print_summary}

## Assembly

{instruction}
"""


def publish_catalogue(**kwargs):
    root = ROOT
    manifest = root / "parts_source/catalogue.txt"
    nodes = defaultdict(dict)
    groups = defaultdict(list)
    parts = {}
    leaves = set()
    related = defaultdict(list)
    for source in sorted((root/"source_file/tool_models").glob("*/source.json")):
        tool = json.loads(source.read_text(encoding="utf-8"))
        single = next((h["id"] for h in tool["holders"] if h["layout"].endswith("1_place")
                       and (root/"parts"/h["id"]/"assembly/assembly_manifest.json").is_file()), None)
        if single is None:
            continue
        path = root/"parts"/single
        if (path/"assembly/assembly_manifest.json").is_file():
            single_part = yaml.safe_load((path / "working.yaml").read_text(encoding="utf-8"))
            if not single_part.get("assembly_details"):
                continue
            label = single_part["assembly_details"]["label"]
            for holder in tool["holders"]:
                related[holder["id"]].append((label, path))
    for part_id in manifest.read_text().splitlines():
        canonical = root / "parts" / part_id
        if not (canonical / "3dpr_presentation.png").is_file() or not (canonical / "working.svg").is_file():
            continue
        part = yaml.safe_load((canonical / "working.yaml").read_text(encoding="utf-8"))
        parts[part_id] = part
        groups[part["tool_type"]].append(part)
        branch = NAV
        for level in range(1, 8):
            segment = part[f"taxonomy_{level}"]
            child = branch / segment
            nodes[branch][segment] = canonical if level == 7 else child
            branch = child
        leaf = branch
        leaves.add(leaf)
        leaf.mkdir(parents=True, exist_ok=True)
        for folder in (canonical, leaf):
            details = {
                "part": part,
                "folder": folder,
                "canonical": canonical,
                "leaf": leaf,
                "guide_holders": related[part_id],
            }
            write_block(folder / "README.md", part_page(**details))
        write_file(leaf / "oomp_id.txt", part_id + "\n")
        source_stl = canonical / "3dpr.stl"
        leaf_stl = leaf / source_stl.name
        production_mesh = source_stl.read_bytes()
        write_file(leaf_stl, production_mesh)
        if leaf_stl.read_bytes() != production_mesh:
            raise ValueError(f"Navigation STL differs from {source_stl}")
    if not parts:
        raise ValueError("Build the holder drawings and renders before publishing navigation")
    for branch, children in nodes.items():
        branch.mkdir(parents=True, exist_ok=True)
        lines = [f"# {branch.name.replace('_', ' ').capitalize()}", ""]
        for label in sorted(children, key=natural_key):
            choice = label.replace("_", " ")
            if children[label].parent == root / "parts":
                part = parts[children[label].name]
                choice = f"{part['width']} × {part['height']} grid · {part['depth']:g} mm design depth"
            lines.append(f"- [{choice}]({relative(branch, children[label])})")
        if branch != NAV:
            lines.extend(["", "[Parent category](../)"])
        write_block(branch / "README.md", "\n".join(lines))
    # Retire only generated navigation files when a definition moves or is removed.
    active = set(nodes) | leaves
    for page in NAV.rglob("README.md"):
        if page.parent not in active:
            content = page.read_text(encoding="utf-8").strip()
            if content.startswith(BEGIN) and content.endswith(END):
                page.unlink()
                (page.parent / "oomp_id.txt").unlink(missing_ok=True)
    for directory in sorted(NAV.rglob("*"), key=lambda path: len(path.parts), reverse=True):
        if directory.is_dir() and not any(directory.iterdir()):
            directory.rmdir()
    inventory = [
        "# Tool inventory", "",
        f"{len(parts)} printable layouts in {len(groups)} tool categories. Sizes are width × height in 15 mm grid units, followed by the source design depth in millimetres.", "",
        "## Hierarchy", "",
        "```mermaid", "flowchart LR",
        '    root["OOBB tool holders"] --> family["Tool type"] --> model["Model or size"] --> layout["Layout"] --> size["Grid and design depth"] --> part["Part folder"]',
        "```", "", "```text", "oobb / part / holder_tool",
    ]
    categories = sorted(groups, key=natural_key)
    for index, category in enumerate(categories):
        branch = "└──" if index == len(categories) - 1 else "├──"
        models = sorted({p["model"] for p in groups[category]}, key=natural_key)
        inventory.append(f"{branch} {category:<14}  {' · '.join(models)}")
    inventory.extend(["```", "", "Each model opens into layout, then size, then the canonical part folder.", "",
                      "## Tools and layouts", "", "| Tool type | Tools | Print layouts |", "| --- | --- | ---: |"])
    for category in categories:
        titles = sorted({p["title"] for p in groups[category]}, key=natural_key)
        link = relative(root, DISCOVERY / category)
        inventory.append(f"| [{category.replace('_', ' ').capitalize()}]({link}) | {'<br>'.join(titles)} | {len(groups[category])} |")
    inventory.extend(["", "[Illustrated loading guides and print booklets](README.md#assembly)"])
    write_block(root / "TOOLS.md", "\n".join(inventory))
    guides = [p for p in parts.values() if (root/"parts"/p["id"]/"assembly/assembly_instructions.html").is_file()]
    guide_table = [
        "| Holder folder | Assembly viewer | Print booklet |",
        "| --- | --- | --- |",
    ]
    for guide in guides:
        part_path = f"parts/{guide['id']}"
        path = f"{part_path}/assembly"
        label = guide["assembly_details"]["label"] if guide.get("assembly_details") else guide["title"]+" · holder only"
        guide_table.append(f"| [{label} · {guide['width']} × {guide['height']} grid]({part_path}/) | [Open viewer]({viewer_url(guide['id'])}) | [PDF]({path}/assembly_instructions.pdf) |")
    guide_links = "\n".join(guide_table) if guides else ""
    example_folder = f"parts/{EXAMPLE_PART}/"
    profiles = print_project_links(root, root / "output" / "main")
    print_section = ""
    if profiles:
        project=root/"output/main"
        listing=plate_tables(yaml.safe_load((project/"plates.yaml").read_bytes()),project=project,folder=root,root=root,catalogue=True)
        print_section = f"""## 3D Print

The combined editable Bambu Studio projects and [print summary](output/main/README.md)
are in [`output/main/`](output/main/). Use the table to find your holder's
numbered 3MF and local plate. If a holder spans two plates, print both once.
Each file holds up to nine plates.

{profiles}

<details><summary>Plate numbers, holder designs and piece counts</summary>

{listing}

</details>

Each design has its own `working.3mf` and `plates.yaml` alongside its
production STL and README in `parts/<id>/`. Open the Parts section of the
part README for its downloads, settings and print notes.

"""
    landing = f"""# OOBB tool holders

[Assembly guides](#assembly) · [Browse layouts](TOOLS.md) · [Printer projects](output/main/)

[![Yellow and turquoise tool holders mounted on a black captive nut plate, with round covers on the mounting bolts](source_file/image_main/working_1024.jpg)](source_file/image_main/working.jpg)

Print files for the [bolt covers](https://github.com/oomlout/oomlout_oobb_part_cosmetic_nut_screw_adapter_version_5) and the [black captive nut plate behind the holders](https://github.com/oomlout/oomlout_oobb_part_plate_captive_nut_version_5) are available in their respective repositories.

{NOTICE}

## Summary

Printable holders for workshop hand tools on the 15 mm OOBB grid. These designs come from Oomlout’s [vertical tool holders]({VERTICAL}) and [OOBB version 4]({VERSION_4}).

{PROJECT_ORIGIN}

## Details

**[Browse by tool type]({relative(root, DISCOVERY)})** or see the [hierarchy and tool list](TOOLS.md). The catalogue contains {len(parts)} layouts across {len(groups)} categories. Choose a tool type, model, layout and size.

The tool models used in the holder guides are available in the [OOMP tool repository](https://github.com/oomlout/oomp_tool_version_5).

[![CAD render of the blue needle-nose pliers and their holder]({example_folder}3dpr_presentation.png)]({example_folder})

Run `python working.py` to rebuild. The [build notes](presentation/README.md) cover dependencies and filtered builds. The [tool modelling queue](presentation/tool-model-handoff/README.md) maps each OOMP tool to its holder layouts and staged references.

## Parts

Width and height use 15 mm grid units. A 3 × 5 holder has a nominal footprint of 44 × 74 mm. The last size value is the assembled depth in millimetres. Two-piece wall holders use half-depth pieces. Stack them with the pockets facing inward and the holes aligned. Each part page gives its printed thickness, a section drawing and a CAD preview.

{print_section}## Assembly

Choose a holder to view or print its assembly guide. Entries marked **holder only** show the mating halves without an independently verified tool model.

{guide_links}
"""
    write_block(root / "README.md", landing)
    write_file(root/"README_AI.md",
        "# Tool holders\n\nEdit built-in holders in config/part_details and their shared tool envelopes in config/profiles. "
        "The box explorer owns config/<full-id>/working.yaml. Keep its dimensions and fit references together. "
        "Run `python working.py` for populate, materialisation, drawings, per-piece exports, books, printer files and navigation. "
        "Use `python action_generate_readmes.py` for unchanged production geometry and view poses. "
        "Check `python action_check_documentation.py` and `python -m pytest -q tests`. See [build notes](presentation/README.md).\n")
    for key,part in parts.items():
        source="config/"+key if "box_config" in part else "config/part_details/"+key
        note=f'# {key}\n\n[Build and downloads](README.md) · [Materialised record](working.yaml) · [Print inventory](plates.yaml)\n\n'
        if (root/source/"working.yaml").exists():
            note+=f'[Editable design](../../{source}/working.yaml)\n\n'
        if "box_config" not in part:
            note+=f'[Tool envelope](../../config/profiles/{part["profile"]}.yaml)\n\n'
        note+=f'Construction uses {part["construction"]["mode"]}. {print_instruction(part=part)} '
        note+="Treat the illustrated fit as a CAD check only." if part.get("assembly_details") else "This guide covers assembly only. Check fit against the actual tool."
        write_file(root/"parts"/key/"README_AI.md",note+"\n")

