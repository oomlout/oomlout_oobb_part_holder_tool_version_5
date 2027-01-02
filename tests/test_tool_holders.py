"""Regression checks for the source-profile mix-up and the two multi-row layouts."""
from copy import deepcopy

import numpy as np
import pytest
import trimesh
from shapely.ops import unary_union

from holder_catalogue import records
from holder_geometry import get_holder_tool
from holder_layers import assembled_layers
from working_oomp_populate import get_options, get_profiles


def tool_cutters(**kwargs):
    thing = {
        "components": [],
    }
    get_holder_tool(thing, **kwargs)
    return [component for component in thing["components"] if "rot" in component]


def test_new_tools_have_independent_cutouts():
    profiles = get_profiles()
    expected = {
        "quarter_inch": [4, 100],
        "picquic_teeny_turner": [4.75, 28],
        "sharpie_style_13mm": [7, 137],
    }
    for name, dimensions in expected.items():
        cylinder = profiles[name][0]
        assert [cylinder["r"], cylinder["h"]] == dimensions


def test_layered_driver_bits_have_two_staggered_rows():
    example = next(p for p in get_options() if p.get("layered") and p["height"] == 3)
    options = {
        **example,
        "profile": get_profiles()[example["profile"]],
    }
    original = deepcopy(options)
    cutters = tool_cutters(**options)
    assert options == original
    assert [c["pos"][0] for c in cutters[:8]] == [-52.5, -37.5, -22.5, -7.5, 7.5, 22.5, 37.5, 52.5]
    assert [c["pos"][0] for c in cutters[8:]] == [-45, -30, -15, 0, 15, 30, 45]
    assert [c["pos"][2] for c in cutters] == [0] * 8 + [6] * 7


def test_glue_and_knife_faces_use_complementary_depths():
    example = next(p for p in get_options() if p["model"] == "prit_medium" and p["layout"] == "with_knife")
    options = {
        **example,
        "profile": get_profiles()[example["profile"]],
    }
    cutters = tool_cutters(**options)
    assert len(cutters) == 4
    for first, second in zip(cutters[:2], cutters[2:]):
        assert second["pos"][0] - first["pos"][0] == 80
        assert second["pos"][2] - first["pos"][2] == -15


def test_all_vertical_holder_layers_meet_with_matching_pockets():
    for identifier, folder, part in records():
        source = trimesh.load_mesh(folder / "3dpr.stl")
        layers = assembled_layers(mesh=source, construction=part["construction"])
        if part["body_style"] in ("stand", "bit_block"):
            assert len(layers) == 1
            continue
        lower, upper = layers
        seam = lower.bounds[1, 2]
        assert np.isclose(upper.bounds[0, 2], seam), identifier
        assert np.isclose(upper.bounds[1, 2] - lower.bounds[0, 2], part["depth"]), identifier
        # Use the same world XY frame for both cross sections. Matching outlines
        # alone would miss offset pockets or mounting holes in the wrong half.
        sections = []
        for layer, offset in ((lower, -0.002), (upper, 0.002)):
            section = layer.section(plane_normal=[0, 0, 1], plane_origin=[0, 0, seam + offset])
            flat, _ = section.to_2D(to_2D=np.eye(4), check=False)
            sections.append(unary_union(flat.polygons_full))
        assert sections[0].symmetric_difference(sections[1]).area < 2, identifier


@pytest.mark.parametrize("model,width,depth,length,engagement_mm", [
    ("stapler_draper_8692", 100, 24, 155, 77.25),
    ("precision_electric_case_xiaomi", 74.2, 25.2, 201.8, 100.9),
    ("pliers_locking_stanley_fmht0_75467", 75, 22, 180, 92.25),
])
def test_box_pocket_in_printed_halves(model, width, depth, length, engagement_mm):
    _, folder, part = next(records(filter=model))
    mesh = trimesh.load_mesh(folder / "3dpr.stl")
    halves = assembled_layers(mesh=mesh, construction=part["construction"])
    assert mesh.is_volume and len(halves) == 2
    seam = halves[0].bounds[1, 2]
    for half, sign in zip(halves, (-1, 1)):
        # Probe inside each half, avoiding the shared face at the seam.
        origin = [0, 0, seam + sign]
        directions = [[-1, 0, 0], [1, 0, 0], [0, 0, sign], [0, -1, 0], [0, 1, 0]]
        hits, rays, _ = half.ray.intersects_location(
            [origin] * len(directions), directions, multiple_hits=False
        )
        assert sorted(rays) == [0, 1, 2, 3]  # Open at the top.
        left, right, back, floor = hits[np.argsort(rays)]
        assert np.allclose([left[0], right[0]], [-width / 2 - 1, width / 2 + 1])
        assert np.isclose(abs(back[2] - seam), depth / 2 + 1)
        engagement = half.bounds[1, 1] - floor[1]
        assert np.isclose(engagement, engagement_mm, atol=0.02)
        assert np.isclose(engagement / length, 0.5, atol=0.015)
        assert np.isclose(floor[1], part["assembly_details"]["translation_mm"][1])


def test_quarter_inch_pocket_floors_in_exported_meshes():
    for identifier, folder, part in records(filter="driver_bit_quarter_inch"):
        mesh = trimesh.load_mesh(folder / "3dpr.stl")
        block = part["body_style"] == "bit_block"
        rows = part.get("row_count", 2 if part.get("layered") else 1)
        bottom_row = -(part["height"] - 1) * 15 / 2
        floor = bottom_row + 3.25 + 1.5
        for row in range(rows):
            places = part["count"] - row % 2
            for index in range(places):
                x = (index - (places - 1) / 2) * 15
                if block:
                    y = (rows - 1 - 2 * row) * part["row_pitch_mm"] / 2
                    origin = [x, y, mesh.bounds[1, 2] + 1]
                    direction = [0, 0, -1]
                    axis = 2
                    expected = floor + (part["height"] * 15 - 1) / 2
                else:
                    origin = [x, mesh.bounds[1, 1] + 1, 0.5 if row == 0 else 5.5]
                    direction = [0, -1, 0]
                    axis = 1
                    expected = floor
                hits, _, _ = mesh.ray.intersects_location([origin], [direction])
                assert np.isclose(hits[:, axis].max(), expected), identifier
        assert mesh.is_volume and len(mesh.split()) == 1, identifier


def test_handed_print_layouts_include_both_pieces():
    expected = {"small_metric_set", "quikpik_200mm", "utility_17mm", "m13_m10_m8_m7"}
    found = set()
    for identifier, folder, part in records():
        if part["model"] in expected:
            mesh = trimesh.load_mesh(folder / "3dpr.stl")
            pieces = mesh.split()
            assert len(pieces) == 2 and all(p.is_volume for p in pieces), identifier
            assert np.isclose(pieces[0].bounds[0, 2], pieces[1].bounds[0, 2])
            for piece in pieces:
                face_z = piece.triangles_center[:, 2]
                bed, mouth = piece.bounds[:, 2]
                bed_area = piece.area_faces[np.isclose(face_z, bed)].sum()
                mouth_area = piece.area_faces[np.isclose(face_z, mouth)].sum()
                assert mouth_area < bed_area, identifier
            found.add(part["model"])
    assert found == expected



def test_xiaomi_bare_driver_pocket():
    _, folder, part = next(records(filter="precision_electric_xiaomi"))
    mesh = trimesh.load_mesh(folder / "3dpr.stl")
    halves = assembled_layers(mesh=mesh, construction=part["construction"])
    assert mesh.is_volume and len(halves) == 2
    seam = halves[0].bounds[1, 2]
    assert np.isclose(seam, part["assembly_details"]["translation_mm"][2])
    for half, sign in zip(halves, (-1, 1)):
        directions = [[-1, 0, 0], [1, 0, 0], [0, 0, sign], [0, -1, 0], [0, 1, 0]]
        hits, rays, _ = half.ray.intersects_location(
            [[0, 0, seam + sign]] * len(directions), directions, multiple_hits=False
        )
        assert sorted(rays) == [0, 1, 2, 3]
        left, right, back, floor = hits[np.argsort(rays)]
        # A chord 1 mm from the centre must fit a 16.4 mm barrel plus radial play.
        half_chord = np.sqrt(9.2 ** 2 - 1)
        assert np.allclose([left[0], right[0]], [-half_chord, half_chord], atol=0.05)
        assert np.isclose(abs(back[2] - seam), 9.2, atol=0.05)
        assert np.isclose(half.bounds[1, 1] - floor[1], 79.5, atol=0.02)
        assert np.isclose(floor[1], part["assembly_details"]["translation_mm"][1])
