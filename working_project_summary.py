"""Keep each holder together when possible, otherwise give each half a plate."""
from functools import lru_cache
import json
import sys
from pathlib import Path
from types import SimpleNamespace
from zipfile import ZipFile

import numpy as np
import trimesh
from holder_catalogue import records

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "components/print_profiles"))
from project_summary import SummaryPlate, arrange, xy

TEMPLATE = ROOT / "source_file/print_profiles/default.3mf"


@lru_cache(maxsize=1)
def printer_limits():
    with ZipFile(TEMPLATE) as source:
        settings = json.loads(source.read("Metadata/project_settings.config"))
    bed = xy(settings["printable_area"]).max(axis=0)
    exclusions = xy(settings.get("bed_exclude_area", [])).reshape(-1, 4, 2)
    return bed, [(a.min(axis=0), a.max(axis=0)) for a in exclusions], float(settings["printable_height"])


def plate_groups(pieces):
    limits = printer_limits()
    try:
        arrange(pieces, *limits)
        return [pieces]
    except ValueError:
        if len(pieces) != 2:
            raise
    for piece in pieces:
        try:
            arrange([piece], *limits)
        except ValueError:
            width, height, depth = piece[1].extents
            raise ValueError(
                f"One half measures {width:g} × {height:g} × {depth:g} mm and cannot fit "
                "the configured printer on its own. Reduce the dimensions or coverage."
            ) from None
    return [[piece] for piece in pieces]


def preview_plate_count(outer):
    half = SimpleNamespace(extents=[outer[0], outer[1], outer[2] / 2])
    return len(plate_groups([("rear", half), ("front", half)]))


def build_plates(**kwargs):
    kwargs.setdefault("filter", "")
    plates = []
    for identifier, folder, part in records(filter=kwargs["filter"]):
        construction = part["construction"]
        mesh = trimesh.load_mesh(folder / "3dpr.stl")
        bodies = sorted(mesh.split(only_watertight=False), key=lambda body: body.bounds[0, 0])
        mode = construction["mode"]
        if mode not in {"repeat_half", "paired_layout", "handed_pair", "block", "stand"}:
            raise ValueError(f"Unknown construction for {identifier}")
        if len(bodies) != (2 if mode in {"paired_layout", "handed_pair"} else 1):
            raise ValueError(f"Unexpected body count for {identifier}")
        if mode == "repeat_half":
            bodies.append(bodies[0].copy())
            if construction["mirror_second_print_x"]:
                bodies[1].apply_transform(np.diag([-1, 1, 1, 1]))
        name = identifier.removeprefix("oobb_part_holder_tool_").replace("_", " ")
        pieces = []
        for i, body in enumerate(bodies):
            if construction["pocket_on_underside"] or (mode == "paired_layout" and i == 1):
                body.apply_transform(np.diag([1, -1, -1, 1]))
            label = f"{name} - half {i + 1}" if len(bodies) == 2 else name
            pieces.append((label, body))
        notes = {
            "repeat_half": "Two prints of the holder half.",
            "paired_layout": "Both bodies from the paired STL, with each pocket facing up.",
            "handed_pair": "One left half and one right half from the supplied STL.",
            "block": "One solid bit block.",
            "stand": "One upright bench stand.",
        }
        groups = plate_groups(pieces)
        for number, group in enumerate(groups, 1):
            split = len(groups) > 1
            plates.append(SummaryPlate(
                part_id=identifier,
                name=f"{name} - half {number} of 2" if split else name,
                pieces=group,
                source_stls=[f"parts/{identifier}/3dpr.stl"],
                notes=f"Half {number} of 2. Print both plates once." if split else notes[mode],
            ))
    # Keep the built-in plate numbers stable as explorer boxes are added.
    boxes={key for key,_,part in records(filter=kwargs["filter"]) if "box_config" in part}
    plates.sort(key=lambda plate:plate.part_id in boxes)
    return plates


def main():
    from working_3mf import main as publish_print_files

    publish_print_files()


if __name__ == "__main__":
    main()
