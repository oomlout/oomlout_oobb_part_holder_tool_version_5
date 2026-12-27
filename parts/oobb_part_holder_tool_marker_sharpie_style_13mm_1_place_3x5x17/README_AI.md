# oobb_part_holder_tool_marker_sharpie_style_13mm_1_place_3x5x17

<!-- workshop:start -->
## Recreate this design

[Design](README.md) · [Edit inputs](../../config/part_details/oobb_part_holder_tool_marker_sharpie_style_13mm_1_place_3x5x17/working.yaml) · [Resolved record](working.yaml) · [Populated record](../../parts_source/oobb_part_holder_tool_marker_sharpie_style_13mm_1_place_3x5x17/working.yaml) · [Project workflow](../../README_AI.md)

Full ID `oobb_part_holder_tool_marker_sharpie_style_13mm_1_place_3x5x17`

Input | Value
---|---
`option.tool_type` | `marker`
`option.model` | `sharpie_style_13mm`
`option.layout` | `1_place`
`option.width` | `3`
`option.height` | `5`
`option.depth` | `17`
`option.profile` | `sharpie_style_13mm`
`option.count` | `1`
`option.spacing_mm` | `20`
`option.offset_mm` | `[0, 45.5, 0]`
`option.layered` | `False`
`option.body_style` | `vertical_project`
`option.show_underside` | `True`
`option.source_id` | `oobb_part_tool_holder_vertical_3_width_5_height_17_mm_depth_stationery_felt_tip_pen_13_mm_diameter_137_mm_length_sharpie_style_tool_extra`

Run from the repository root with Python 3.12 and OpenSCAD on PATH. The output goes to `build/recreate/` under this ID. This exports the committed geometry. Use the source workflow below after changing parameters.

```python
from pathlib import Path
import subprocess
import shutil

part = Path("parts") / "oobb_part_holder_tool_marker_sharpie_style_13mm_1_place_3x5x17"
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
main(filter='oobb_part_holder_tool_marker_sharpie_style_13mm_1_place_3x5x17')
~~~

**Check the result** — Check the pocket count and centre spacing against the tool definition. Verify insertion direction and grip clearance with the actual tool.

[Layout SCAD](3dpr.scad) · [Layout STL](3dpr.stl) · [Printer project](working.3mf) · [Plate assignments](plates.yaml) · [Assembly PDF](assembly/assembly_instructions.pdf) · [First of 2 indexed pieces](part_1/)
<!-- workshop:end -->

[Build and downloads](README.md) · [Materialised record](working.yaml) · [Print inventory](plates.yaml)

[Editable design](../../config/part_details/oobb_part_holder_tool_marker_sharpie_style_13mm_1_place_3x5x17/working.yaml)

[Tool envelope](../../config/profiles/sharpie_style_13mm.yaml)

Construction uses repeat_half. Print two copies of the holder STL. Treat the illustrated fit as a CAD check only.
