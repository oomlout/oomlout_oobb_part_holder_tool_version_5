"""The web preview and the CAD build must agree on IDs, clearances and coverage."""
from pathlib import Path

import pytest
import trimesh
import yaml

from holder_config import configured_holders, declare, definition, materialize_box, plan
from holder_geometry import get_holder_tool
from webserver.app import create_app
from webserver.routes.holders import save_definition
import working_oomp_populate
import working_project_summary


def design(**kwargs):
    defaults = {
        "taxonomy": "tool, Pliers, locking, , 180 mm length, , straight jaw",
        "width": 75,
        "height": 180,
        "depth": 22,
    }
    return plan(**{**defaults, **kwargs})


def test_plan_has_room_for_holes_and_two_backs():
    result = design()
    assert result["tool_oomp_id"] == "tool_pliers_locking_180_mm_length_straight_jaw"
    assert result["oomp_id"] == "oobb_part_holder_tool_pliers_locking_180_mm_length_straight_jaw_1_place_7x7x28"
    assert result["coverage"] == 50
    assert result["opening_mm"] == [77, 24]
    assert result["outside_mm"] == [104, 104, 28]
    assert result["engaged_mm"] == 90
    assert result["bottom_m6_clearance_mm"] >= 1.5


def test_packaging_taxonomy_survives_preview_save_and_populate(tmp_path, monkeypatch):
    taxonomy = (
        "packaging,bag_grip_seal,100_micron_thickness,clear_front_silver_back,"
        "115_mm_width,170_mm_height"
    )
    client = create_app({"TESTING": True, "REPO_ROOT": tmp_path}).test_client()
    response = client.post("/holders/preview", json={
        "taxonomy": taxonomy, "width": 115, "height": 170, "depth": 22,
    })
    assert response.status_code == 200
    result = response.get_json()
    bag_id = taxonomy.replace(",", "_")
    identifier = f"oobb_part_holder_tool_{bag_id}_1_place_10x7x28"
    assert result["tool_oomp_id"] == bag_id
    assert result["oomp_id"] == identifier
    save_definition(tmp_path, result)
    monkeypatch.setattr(working_oomp_populate, "ROOT", tmp_path)
    working_oomp_populate.main(config_dir=tmp_path / "config", options=[])
    part = yaml.safe_load((tmp_path / "parts_source" / identifier / "working.yaml").read_bytes())
    assert part["assembly_details"]["tool_id"] == bag_id
    assert part["assembly_details"]["label"] == "Bag grip seal"
    assert part["box_config"] == definition(result)


@pytest.mark.parametrize("percent", [5, 45.5, 65, 100])
def test_pocket_floor_follows_coverage_on_grid(percent):
    result = design(coverage=percent, depth=19.5)
    option, profile, recipe = declare(result)
    thing = {"components": []}
    get_holder_tool(thing, **{**option, "profile": profile})
    cutter = thing["components"][-1]
    rim = (option["height"] * 15 - 1) / 2
    assert rim - cutter["pos"][1] == pytest.approx(180 * percent / 100)
    assert recipe["translation_mm"][1] == cutter["pos"][1]
    assert cutter["h"] == 21.5
    assert option["depth"] == 25.5
    assert cutter["pos"][2] == 1
    assert result["bottom_m6_clearance_mm"] >= 1.5


@pytest.mark.parametrize("updates", [
    {"taxonomy": "../bad, name"}, {"taxonomy": "tool, con"}, {"taxonomy": "tool"},
    {"taxonomy": "tool, " * 16}, {"height": "NaN"}, {"width": "inf"}, {"depth": 0},
    {"coverage": -1}, {"coverage": 101},
])
def test_invalid_inputs_rejected(updates):
    with pytest.raises(ValueError):
        design(**updates)


def test_separate_plates_match_preview_and_keep_both_halves(tmp_path, monkeypatch):
    client = create_app({"TESTING": True, "REPO_ROOT": tmp_path}).test_client()
    payload = definition(design(width=150, height=300))
    result = client.post("/holders/preview", json=payload).json
    assert result["plate_count"] == 2
    width, height, depth = result["outside_mm"]
    trimesh.creation.box(extents=(width, height, depth / 2)).export(tmp_path / "3dpr.stl")
    part = {"construction": {
        "mode": "repeat_half",
        "mirror_second_print_x": False,
        "pocket_on_underside": False,
    }}
    monkeypatch.setattr(working_project_summary, "records", lambda **kw: [(result["oomp_id"], tmp_path, part)])
    plates = working_project_summary.build_plates()
    assert len(plates) == 2
    for number, plate in enumerate(plates, 1):
        assert plate.part_id == result["oomp_id"]
        assert len(plate.pieces) == 1
        assert f"Half {number} of 2" in plate.notes
    oversized = {**payload, "width": 300}
    response = client.post("/holders/preview", json=oversized)
    assert response.status_code == 400
    assert "on its own" in response.json["error"]
    assert response.json["design"]["oomp_id"] == plan(**oversized)["oomp_id"]
    assert client.post("/holders", json=oversized).status_code == 400
    assert not (tmp_path / "config").exists()


def test_explore_starts_at_item_root_and_removes_descendants(tmp_path):
    from html import unescape
    import re
    from urllib.parse import parse_qs, urlsplit

    for name, family in (("legacy", "gauge"), ("custom", "packaging_bag_grip_seal")):
        folder = tmp_path / "parts" / name
        folder.mkdir(parents=True)
        data = {
            "taxonomy_1": "oobb",
            "taxonomy_2": "part",
            "taxonomy_3": "holder_tool",
            "taxonomy_4": family,
            "taxonomy_5": "clear",
        }
        if name == "custom":
            data["box_config"] = {"taxonomy": "packaging, bag_grip_seal, , clear"}
        (folder / "working.yaml").write_text(yaml.safe_dump(data))
    client = create_app({"TESTING": True, "REPO_ROOT": tmp_path}).test_client()
    root = client.get("/explore").text
    assert "taxonomy_1=tool" in root and "taxonomy_1=packaging" in root
    assert "taxonomy_1=oobb" not in root
    old = client.get("/explore?taxonomy_1=oobb&taxonomy_2=part&taxonomy_3=holder_tool&taxonomy_4=gauge")
    assert old.text.count('class="taxonomy-remove"') == 2
    page = client.get("/explore?taxonomy_1=packaging&taxonomy_2=bag_grip_seal&q=custom&sort=name&search_fields=id")
    assert "taxonomy_3=clear" in page.text
    links = re.findall(r'class="taxonomy-remove" href="([^"]+)"', page.text)
    assert len(links) == 2
    params = [parse_qs(urlsplit(unescape(link)).query) for link in links]
    assert params[0] == {"q": ["custom"], "sort": ["name"], "search_fields": ["id"]}
    assert params[1] == {**params[0], "taxonomy_1": ["packaging"]}


def test_save_reload_and_populate_two_boxes(tmp_path, monkeypatch):
    first = design()
    other = design(taxonomy="tool, gauge, small", coverage=65, depth=12.5)
    for entry in (first, other):
        save_definition(tmp_path, entry)
    save_definition(tmp_path, first)
    with pytest.raises(ValueError, match="different configuration"):
        save_definition(tmp_path, design(width=74))
    loaded = list(configured_holders(config_dir=tmp_path / "config"))
    assert {d["oomp_id"] for d in loaded} == {first["oomp_id"], other["oomp_id"]}
    monkeypatch.setattr(working_oomp_populate, "ROOT", tmp_path)
    working_oomp_populate.main(config_dir=tmp_path / "config", options=[])
    for entry in loaded:
        folder = tmp_path / "parts_source" / entry["oomp_id"]
        record = yaml.safe_load((folder / "working.yaml").read_bytes())
        assert record["box_config"] == definition(entry)
        assert record["assembly_details"]["tool_id"] == entry["tool_oomp_id"]
        assert record["construction"]["mode"] == "repeat_half"
        materialize_box(folder, record["box_config"])
        mesh = trimesh.load_mesh(folder / "tool_box/working.stl")
        assert mesh.is_volume
        assert mesh.extents == pytest.approx([entry[k] for k in ("width", "height", "depth")])


def test_part_page_and_explore_are_available_before_build_starts(tmp_path, monkeypatch):
    app = create_app({"TESTING": True, "REPO_ROOT": tmp_path})
    client = app.test_client()
    queued = []
    monkeypatch.setattr("webserver.routes.holders.Thread.start", lambda thread: queued.append(thread))
    result = design(taxonomy="packaging, bag, , clear", coverage=75)
    response = client.post("/holders", json=definition(result))
    assert response.status_code == 202
    part_url = "/parts/" + result["oomp_id"]
    assert response.headers["Location"] == response.json["part"] == part_url
    assert not (tmp_path / "parts").exists()
    status = client.get(response.json["status"]).json
    assert status["state"] == "building"
    assert status["design"]["oomp_id"] == result["oomp_id"]
    assert "coverage=75" in status["retry"]
    page = client.get(part_url)
    assert page.status_code == 200
    assert part_url + "#files" in page.text
    assert "Building holder files" in page.text
    assert response.json["status"] in page.text
    assert "Download 3MF" not in page.text
    assert "taxonomy_1=packaging" in client.get("/explore").text
    assert part_url in client.get("/explore?taxonomy_1=packaging&taxonomy_2=bag&q=clear").text
    assert part_url not in client.get("/explore?taxonomy_1=tool").text
    monkeypatch.setattr("webserver.routes.holders.subprocess.run", lambda *args, **kw: None)
    queued[0].run()
    assert client.get(response.json["status"]).json["state"] == "failed"
    assert client.get(part_url).status_code == 200
    assert "retry-holder" in client.get(part_url).text


def test_web_preview_is_read_only_and_build_uses_the_generated_id(tmp_path, monkeypatch):
    app = create_app({"TESTING": True, "REPO_ROOT": tmp_path})
    client = app.test_client()
    assert client.get("/holders/new").status_code == 200
    payload = {"taxonomy": "tool, gauge, example", "width": "30", "height": "100", "depth": "12"}
    assert client.post("/holders", json={**payload, "taxonomy": "../../bad"}).status_code == 400
    response = client.post("/holders/preview", json=payload)
    assert response.status_code == 200
    assert response.json["grid"] == [4, 5]
    assert response.json["plate_count"] == 1
    assert not (tmp_path / "config").exists()
    identifier = response.json["oomp_id"]
    calls = []

    def run(command, **kwargs):
        assert Path(kwargs["cwd"]) == tmp_path
        calls.append(command)
        raise OSError("test build interruption")

    monkeypatch.setattr("webserver.routes.holders.subprocess.run", run)
    monkeypatch.setattr("webserver.routes.holders.Thread.start", lambda self: self.run())
    response = client.post("/holders", json=payload)
    assert response.status_code == 202
    assert calls[0][-3:] == ["action_make_all.py", "--filter", identifier]
    assert client.get(response.json["status"]).json["state"] == "failed"
    saved = tmp_path / "config" / identifier / "working.yaml"
    assert yaml.safe_load(saved.read_bytes()) == definition(plan(**payload))
    assert client.post("/holders", json=payload).status_code == 202
    assert client.post("/holders", json={**payload, "width": 31}).status_code == 409

