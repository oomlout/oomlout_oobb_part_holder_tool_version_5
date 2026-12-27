"""Arrange this project in millimetres. The studio supplies the Blender primitives."""
PART = ROOT / "parts" / "oobb_part_holder_tool_driver_bit_driver_bit_60mm_4_place_5x3x10"


def arrange(**kwargs):
    bench(225,-48)
    box("Tool wall","oak",(0,9,55),(390,18,230))
    for off in (-41,41):
        mesh(PART/"part_1/3dpr.stl","dark",(off,0,0),(90,0,0))
        mesh(PART/"part_2/3dpr.stl","teal",(off,-10,0),(-90,0,0))
        for j,x in enumerate((-22.5,-7.5,7.5,22.5)):
            if off>0 and j in (0,3):continue
            mesh("source_file/tool_models/tool_screwdriver_bit_60_mm_profile/working.stl","steel",(off+x,-5,-10),(90,0,0))
    camera(227,(0,-5,5),(.56,-1.85,.65))
