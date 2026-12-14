"""Box holders. The explorer and populate both use this one sizing rule."""
from pathlib import Path
import json
import math
import re

import yaml

from holder_catalogue import ROOT, write_file
from oomp_populate_helper import build_oomp_id


def taxonomy_fields(value):
    if not isinstance(value, str) or len(",".join(s.strip() for s in value.split(","))) > 200:
        raise ValueError("Enter a comma-separated tool taxonomy.")
    fields = {}
    levels = value.split(",")
    if len(levels) > 15:
        raise ValueError("Use at most 15 taxonomy levels.")
    for index, raw in enumerate(levels, 1):
        token = raw.strip().lower()
        if token and not re.fullmatch(r"[a-z0-9 _.-]+", token):
            raise ValueError("Use letters, numbers, spaces, hyphens, dots and underscores in each level.")
        slug = re.sub(r"[^a-z0-9]+", "_", token).strip("_")
        if token and (not slug or re.fullmatch(r"con|prn|aux|nul|com[1-9]|lpt[1-9]", slug)):
            raise ValueError("Choose a valid name for each taxonomy level.")
        fields[f"taxonomy_{index}"] = slug
    if not fields.get("taxonomy_1") or not fields.get("taxonomy_2"):
        raise ValueError("Enter a root and family, for example tool, pliers, locking.")
    return fields


def number(value, label):
    try:
        result = float(value)
    except (TypeError, ValueError, OverflowError):
        raise ValueError(f"Enter a number for {label}.") from None
    if isinstance(value, bool) or not math.isfinite(result) or result <= 0 or result > 10000:
        raise ValueError(f"Enter a positive, finite {label} up to 10,000.")
    return result


def plan(**kwargs):
    coverage = number(kwargs.get("coverage", 50), "coverage")
    width = number(kwargs.get("width"), "tool width")
    height = number(kwargs.get("height"), "tool height")
    depth = number(kwargs.get("depth"), "tool depth")
    fields = taxonomy_fields(kwargs.get("taxonomy", ""))
    tool_id = build_oomp_id(fields)
    if coverage > 100:
        raise ValueError("Coverage cannot exceed 100%.")
    if min(width, height, depth) < 1:
        raise ValueError("Dimensions must be at least 1 mm.")
    if any(round(v, 3) != v for v in (width, height, depth, coverage)):
        raise ValueError("Use up to three decimal places.")
    family = fields["taxonomy_2"]
    tail = [fields[f"taxonomy_{n}"] for n in range(3, 16) if fields[f"taxonomy_{n}"]]
    model = "_".join(tail) or "standard"
    if fields["taxonomy_1"] != "tool":
        family = fields["taxonomy_1"] + "_" + family
    pitch, hole_radius, web = 15, 3.25, 1.5
    opening = round(width + 2, 3)
    slot = round(depth + 2, 3)
    engaged = round(height * coverage / 100, 6)
    if engaged < 1:
        raise ValueError("Choose coverage that supports at least 1 mm of the tool.")
    # M6 centres run along both sides and the bottom. Raise the floor above
    # the bottom row when rounding up to a whole grid unit.
    cols = 1 + math.ceil((opening + 2 * (hole_radius + web)) / pitch)
    rows = max(2, math.ceil((engaged + pitch / 2 + 0.5 + hole_radius + web) / pitch))
    outer = [cols * pitch - 1, rows * pitch - 1, round(slot + 4, 3)]
    floor = round(outer[1] / 2 - engaged, 6)
    clearance = round(floor + (rows - 1) * pitch / 2 - hole_radius, 6)
    size = f"{cols}x{rows}x{outer[2]:.3f}".rstrip("0").rstrip(".").replace(".", "d")
    holder_id = f"oobb_part_holder_tool_{family}_{model}_1_place_{size}"
    return {
        "oomp_id": holder_id,
        "tool_oomp_id": tool_id,
        "taxonomy": ", ".join(fields[f"taxonomy_{n}"] for n in range(1, len(kwargs["taxonomy"].split(",")) + 1)),
        "shape": "cube",
        "width": width, "height": height, "depth": depth, "coverage": coverage,
        "family": family, "model": model,
        "grid": [cols, rows], "outside_mm": outer, "opening_mm": [opening, slot],
        "engaged_mm": engaged, "floor_mm": floor, "bottom_m6_clearance_mm": clearance,
    }


def definition(design):
    keys = ("oomp_id", "tool_oomp_id", "taxonomy", "shape", "width", "height", "depth", "coverage")
    return {k: design[k] for k in keys}


def configured_holders(**kwargs):
    directory = Path(kwargs.get("config_dir", ROOT / "config"))
    for path in sorted(directory.glob("*/working.yaml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or data.get("shape") != "cube":
            raise ValueError(f"Expected a cube holder in {path}")
        design = plan(**data)
        if (path.parent.name != design["oomp_id"] or data.get("oomp_id") != design["oomp_id"]
                or data.get("tool_oomp_id") != design["tool_oomp_id"]):
            raise ValueError(f"Check the IDs in {path}. Expected {design['oomp_id']}")
        yield design


def declare(design):
    identifier = design["oomp_id"]
    w, d = design["opening_mm"]
    x, y, z = design["outside_mm"]
    floor = design["floor_mm"]
    cols, rows = design["grid"]
    label = design["taxonomy"].split(",")[1].strip().replace("_", " ").capitalize()
    profile = []
    profile.append({
        "shape": "polygon",
        "pos": [0, floor, 1],
        "rot": [0, 0, 0],
        "points": [[-w / 2, 0], [-w / 2, y + 1], [w / 2, y + 1], [w / 2, 0]],
        "h": d,
    })
    option = {
        "tool_type": design["family"],
        "model": design["model"],
        "title": design["tool_oomp_id"].removeprefix("tool_").replace("_", " ").capitalize(),
        "layout": "1_place",
        "width": cols,
        "height": rows,
        "depth": z,
        "profile": identifier,
        "body_style": "vertical_v4",
        "bottom_m6_clearance_mm": design["bottom_m6_clearance_mm"],
        "source_id": design["tool_oomp_id"],
        "box_config": definition(design),
        "fit_note": (f"The {w:g} × {d:g} mm opening leaves 1 mm clearance on each side. "
                     f"The pocket supports {design['engaged_mm']:g} mm ({design['coverage']:g}%) "
                     f"of the upright tool. The assembled holder measures {x} × {y} × {z:g} mm."),
    }
    assembly = {
        "tool_id": design["tool_oomp_id"],
        "model_kind": "box",
        "label": label if len(label) <= 19 else "Single tool",
        "translation_mm": [-design["width"] / 2, floor, 2],
        "rotation_deg": [0, 0, 0],
        "withdraw_mm": design["engaged_mm"] + 12,
        "alignment": "Hold the tool upright with its width parallel to the wall.",
        "check": f"Rest it on the pocket floor. The holder covers {design['coverage']:g}% of the tool height.",
    }
    return option, profile, assembly


def materialize_box(folder, config):
    """Keep the local fit reference separate from independently sourced OOMP models."""
    import trimesh
    dimensions = [config[k] for k in ("width", "height", "depth")]
    mesh = trimesh.creation.box(dimensions)
    mesh.apply_translation([v / 2 for v in dimensions])
    directory = folder / "tool_box"
    write_file(directory / "working.stl", mesh.export(file_type="stl"))
    mesh.visual.face_colors = [54, 62, 64, 255]
    mesh.apply_transform([[.001, 0, 0, 0], [0, 0, .001, 0], [0, -.001, 0, 0], [0, 0, 0, 1]])
    write_file(directory / "working.glb", mesh.export(file_type="glb"))
    size = " × ".join(f"{v:g}" for v in dimensions)
    source = {
        "id": config["tool_oomp_id"],
        "model_note": f"The {size} mm box represents the supplied tool dimensions. It is a fit reference only.",
    }
    write_file(directory / "source.json", json.dumps(source, indent=2, ensure_ascii=False) + "\n")

