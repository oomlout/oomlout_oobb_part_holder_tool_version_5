# oobb_part_holder_tool_packaging_bag_grip_seal_100_micron_thickness_clear_front_silver_back_115_mm_width_170_mm_height_1_place_10x10x36

<!-- workshop:start -->
## Recreate this design

[Design](README.md) · [Edit inputs](../../working_oomp_populate.py) · [Resolved record](working.yaml) · [Populated record](../../parts_source/oobb_part_holder_tool_packaging_bag_grip_seal_100_micron_thickness_clear_front_silver_back_115_mm_width_170_mm_height_1_place_10x10x36/working.yaml) · [Project workflow](../../README_AI.md)

Full ID `oobb_part_holder_tool_packaging_bag_grip_seal_100_micron_thickness_clear_front_silver_back_115_mm_width_170_mm_height_1_place_10x10x36`

Input | Value
---|---
`assembly_details.alignment` | `Hold the tool upright with its width parallel to the wall.`
`assembly_details.check` | `Rest it on the pocket floor. The holder covers 75% of the tool height.`
`assembly_details.label` | `Bag grip seal`
`assembly_details.model_kind` | `box`
`assembly_details.rotation_deg` | `[0, 0, 0]`
`assembly_details.style.border` | `000000`
`assembly_details.style.border_radius_mm` | `3`
`assembly_details.style.border_width_pt` | `3`
`assembly_details.style.columns` | `2`
`assembly_details.style.component_border_width_pt` | `1.1`
`assembly_details.style.font_body_pt` | `7`
`assembly_details.style.font_code_pt` | `6.4`
`assembly_details.style.font_url_prefix_pt` | `4.8`
`assembly_details.style.gutter_mm` | `4`

Run from the repository root with Python 3.12 and OpenSCAD on PATH. The output goes to `build/recreate/` under this ID. This exports the committed geometry. Use the source workflow below after changing parameters.

```python
from pathlib import Path
import subprocess
import shutil

part = Path("parts") / "oobb_part_holder_tool_packaging_bag_grip_seal_100_micron_thickness_clear_front_silver_back_115_mm_width_170_mm_height_1_place_10x10x36"
output = Path("build") / "recreate" / part.name
output.mkdir(parents=True, exist_ok=True)
cad = shutil.which("openscad")
if not cad:
    raise FileNotFoundError("OpenSCAD")
files = ['3dpr.scad', 'part_1/3dpr.scad', 'part_2/3dpr.scad']
for name in files:
    dst = output / Path(name).with_suffix(".stl")
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([cad, "-o", str(dst), str(part / name)], check=True)
    assert dst.stat().st_size > 84, dst
```

After editing the definition, run this in the project Python environment. A selected build can also refresh shared outputs.

~~~python
from action_make_all import main
main(filter='oobb_part_holder_tool_packaging_bag_grip_seal_100_micron_thickness_clear_front_silver_back_115_mm_width_170_mm_height_1_place_10x10x36')
~~~

**Check the result** — Check the pocket count and centre spacing against the tool definition. Verify insertion direction and grip clearance with the actual tool.

[Layout SCAD](3dpr.scad) · [Layout STL](3dpr.stl) · [Printer project](working.3mf) · [Plate assignments](plates.yaml) · [Assembly PDF](assembly/assembly_instructions.pdf) · [First of 2 indexed pieces](part_1/)
<!-- workshop:end -->

[Build and downloads](README.md) · [Materialised record](working.yaml) · [Print inventory](plates.yaml)

[Editable design](../../config/oobb_part_holder_tool_packaging_bag_grip_seal_100_micron_thickness_clear_front_silver_back_115_mm_width_170_mm_height_1_place_10x10x36/working.yaml)

Construction uses repeat_half. Print two copies of the holder STL. Treat the illustrated fit as a CAD check only.
