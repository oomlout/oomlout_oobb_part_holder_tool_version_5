"""Build one complete printable holder per plate from the active production catalogue."""
import sys
from pathlib import Path

import numpy as np
import trimesh
from holder_catalogue import records

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "components/print_profiles"))
from project_summary import SummaryPlate, publish_summary

TEMPLATE = ROOT / "source_file/print_profiles/default.3mf"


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
        plates.append(SummaryPlate(part_id=identifier, name=name, pieces=pieces,
                                   source_stls=[f"parts/{identifier}/3dpr.stl"], notes=notes[mode]))
    return plates


def write_makerworld_summary(plates):
    publish_summary(
        plates=plates, template=TEMPLATE, folder=ROOT / "output/project_summary",
        title="OOBB tool holders", repo_root=ROOT,
    )


def main():
    write_makerworld_summary(build_plates())


if __name__ == "__main__":
    main()
