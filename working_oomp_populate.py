"""Tool holders on the 15 mm OOBB grid. Profile dimensions and offsets are mm."""
from contextlib import chdir
from copy import deepcopy

from holder_catalogue import ROOT, write_file
from holder_config import configured_holders, declare
from oomp_populate_helper import write_extras


from pathlib import Path
import yaml

CONFIG = Path(__file__).resolve().parent / "config"


def identity(option):
    size = f'{option["width"]}x{option["height"]}x{option["depth"]:g}'.replace(".", "d")
    return "_".join(["oobb_part_holder_tool",option["tool_type"],option["model"],option["layout"],size])


def declarations(**kwargs):
    kwargs.setdefault("details", CONFIG / "part_details")
    for path in sorted(Path(kwargs["details"]).glob("*/working.yaml")):
        entry = yaml.safe_load(path.read_bytes())
        if path.parent.name != entry["id"] or identity(entry["option"]) != entry["id"]:
            raise ValueError(f"Check holder taxonomy in {path}")
        yield entry


def get_profiles(**kwargs):
    kwargs.setdefault("profiles_dir", CONFIG / "profiles")
    return {p.stem: yaml.safe_load(p.read_bytes()) for p in sorted(Path(kwargs["profiles_dir"]).glob("*.yaml"))}


def get_options(**kwargs):
    options = []
    for entry in declarations(**kwargs):
        options.append(entry["option"])
    return options


def get_tool_assemblies(**kwargs):
    result = {}
    for entry in declarations(**kwargs):
        if "assembly" not in entry:
            continue
        key = entry["assembly_key"]
        if key not in (entry["id"], entry["option"]["model"]) or key in result:
            raise ValueError(f"Check loading recipe for {entry['id']}")
        result[key] = entry["assembly"]
    return result


def get_dry_fit_steps(**kwargs):
    steps=[]
    steps.append(dict(key="step_01",number=1,title="Rear",action="Set the rear half down with its pocket facing you and the open end up.",add=["holder"]))
    steps.append(dict(key="step_02",number=2,title="Front",action="Turn the second copy over about its long axis. Face the pockets inward, keeping both open ends at the top.",add=["holder"]))
    steps.append(dict(key="step_03",number=3,title="Alignment",action="Bring the flat faces together. Check the outer edges and mounting holes align without forcing them.",add=[]))
    steps.append(dict(key="loaded_top",number=4,title="Check",action="Look through the opening and check for obstructions. Try the real tool before choosing mounting hardware.",add=[]))
    for step in steps:
        step["title"]="Dry fit / "+step["title"]
    return steps


def get_loading_steps(**kwargs):
    tool = kwargs["tool"]
    withdraw_mm = tool.get("withdraw_mm", 70)
    quantity = len(tool.get("instance_offsets_mm", tool.get("instance_x_mm", [0])))
    if "custom_steps" in tool:
        return deepcopy(tool["custom_steps"])
    if tool.get("single_piece", False):
        return [
            {
                "key": "step_01",
                "action": "Place the printed block upright with all pocket openings facing up.",
                "add": ["holder"],
                "upper_lift_mm": 0,
                "withdraw_mm": 0,
            },
            {
                "key": "step_02",
                "action": tool["alignment"],
                "add": ["tool"] * quantity,
                "upper_lift_mm": 0,
                "withdraw_mm": 70,
            },
            {
                "key": "step_03",
                "action": "Lower the bits into the pockets. " + tool["check"],
                "add": [],
                "upper_lift_mm": 0,
                "withdraw_mm": 0,
            },
        ]
    return [
        {
            "key": "step_01",
            "action": "Orient the rear half as it sits on the wall, with the pocket facing you and the opening at the top.",
            "add": ["holder"],
            "upper_lift_mm": 0,
            "withdraw_mm": 0,
        },
        {
            "key": "step_02",
            "action": "Face the front half toward the rear pocket. Align the mounting holes and both top openings.",
            "add": ["holder"],
            "upper_lift_mm": 36,
            "withdraw_mm": 0,
        },
        {
            "key": "step_03",
            "action": "Bring the halves together until their rims meet. " + tool["alignment"],
            "add": ["tool"] * quantity + [extra["key"] for extra in tool.get("additional_tools", [])],
            "upper_lift_mm": 0,
            "withdraw_mm": withdraw_mm,
        },
        {
            "key": "step_04",
            "action": "Lower the tools through the top openings. " + tool["check"] if quantity > 1 or tool.get("additional_tools") else "Lower the tool through the top opening. " + tool["check"],
            "add": [],
            "upper_lift_mm": 0,
            "withdraw_mm": 0,
        },
    ]


def get_book_style(**kwargs):
    return {
        "page_mm": [297, 210],
        "columns": 2,
        "rows": 2,
        "margin_mm": 6,
        "gutter_mm": 4,
        "border": "000000",
        "border_radius_mm": 3,
        "border_width_pt": 3,
        "component_border_width_pt": 1.1,
        "thumbnail_height_mm": 8.5,
        "quantity_shift_mm": 1,
        "font_body_pt": 7,
        "font_code_pt": 6.4,
        "font_url_prefix_pt": 4.8,
        "quantity_pt": 5.8,
    }


def get_construction(**kwargs):
    option = kwargs["option"]
    style = option["body_style"]
    mode_by_style = {
        "stand": "stand",
        "paired_v4": "paired_layout",
        "handed_pair": "handed_pair",
        "paired_face_up": "handed_pair",
        "bit_block": "block",
        "vertical_v4": "repeat_half",
        "vertical_project": "repeat_half",
    }
    return {
        "mode": mode_by_style[style],
        "pocket_on_underside": option.get("show_underside", False) or option.get("layered", False),
        "mirror_second_print_x": False,
    }


def main(**kwargs):
    selected = kwargs.get("filter", "")
    profiles = dict(kwargs["profiles"] if "profiles" in kwargs else get_profiles(**kwargs))
    options = list(kwargs["options"] if "options" in kwargs else get_options(**kwargs))
    assemblies = dict(kwargs["assemblies"] if "assemblies" in kwargs else get_tool_assemblies(**kwargs))
    for design in configured_holders(**kwargs):
        option, profile, assembly = declare(design)
        options.append(option)
        profiles[option["profile"]] = profile
        assemblies[design["oomp_id"]] = assembly
    geometry_defaults = {
        "oobb_type": "holder_tool",
        "run_scad": True,
        "run_solidcraft": False,
        "count": 1,
        "spacing_mm": 15,
        "offset_mm": [0, 0, 0],
        "layered": False,
        "pitch_mm": 15,
        "corner_radius_mm": 5,
        "edge_reduction_mm": 1,
    }
    drawing_defaults = {
        "svg_name": "holder_sections",
        "show_underside": False,
        "near_face_fraction": 0.08,
        "cross_section_y_fraction": 0.82,
    }
    records = []
    identifiers = set()
    for option in options:
        width = option["width"]
        height = option["height"]
        depth = option["depth"]
        size = f"{width}x{height}x{depth:g}".replace(".", "d")
        taxonomy = [
            "oobb", "part", "holder_tool",
            option["tool_type"], option["model"], option["layout"], size,
        ]
        part_id = "_".join(taxonomy)
        if part_id in identifiers:
            raise ValueError(f"Duplicate tool holder {part_id}")
        identifiers.add(part_id)
        if selected and selected not in part_id:
            continue
        geometry = deepcopy(geometry_defaults)
        for field in geometry_defaults:
            if field in option:
                geometry[field] = deepcopy(option[field])
        geometry.update({
            "width": width,
            "height": height,
            "depth": depth,
            "body_style": option["body_style"],
            "profile": deepcopy(profiles[option["profile"]]),
        })
        for field in ("bottom_m6_clearance_mm", "row_count", "row_pitch_mm"):
            if field in option:
                geometry[field] = option[field]
        drawing = deepcopy(drawing_defaults)
        for field in drawing_defaults:
            if field in option:
                drawing[field] = option[field]
        record = {
            **option,
            "oobb_type": geometry["oobb_type"],
            "oobb_details": geometry,
            "svg_details": drawing,
            "construction": get_construction(option=option),
        }
        recipe = assemblies.get(part_id, assemblies.get(option["model"], {}))
        if recipe and option["layout"] == recipe.get("layout", "1_place"):
            tool = deepcopy(recipe)
            record["assembly_details"] = {
                **tool,
                "steps": get_loading_steps(tool=tool),
                "style": get_book_style(),
            }
        for level, segment in enumerate(taxonomy, start=1):
            record[f"taxonomy_{level}"] = segment
        records.append(record)
    if not records:
        raise ValueError(f"No holder matches {selected!r}")
    with chdir(ROOT):
        write_extras(records)
    write_file(ROOT / "parts_source/catalogue.txt", "\n".join(sorted(identifiers)) + "\n")


if __name__ == "__main__":
    from holder_catalogue import cli_options
    main(**cli_options())

