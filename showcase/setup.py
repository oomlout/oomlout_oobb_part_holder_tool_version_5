"""Arrange this project in millimetres. The studio supplies the Blender primitives."""
PART = ROOT / "parts" / "oobb_part_holder_tool_driver_bit_driver_bit_60mm_4_place_5x3x10"


ASSETS = ROOT / "showcase/models"


def arrange(**kwargs):
    bench(242,-37)
    mesh(ASSETS/"wall.stl","dark",(0,6,0),(90,0,0))
    box("Wall","oak",(0,24,60),(550,36,194),.4)
    for off in (-45,45):
        mesh(PART/"part_1/3dpr.stl","black",(off,0,0),(90,0,0))
        mesh(PART/"part_2/3dpr.stl","teal",(off,-10,0),(-90,0,0))
        for x in (off-30,off+30):
            mesh(ASSETS/"adapter5.stl","black",(x,-10,0),(90,0,0))
            hardware("wood40",(x,25.9,0),(90,0,0),shade="brass")
            mesh(ASSETS/"cap5.stl","yellow",(x,-15.1,0),(-90,0,0))
        for j,x in enumerate((-22.5,-7.5,7.5,22.5)):
            if off>0 and j in (0,3):continue
            mesh("source_file/tool_models/tool_screwdriver_bit_60_mm_profile/working.stl","steel",(off+x,-5,-10),(90,0,0))
    camera(249,(0,-5,5),(.41,-1.85,.67))
