# oobb_part_holder_tool_driver_bit_driver_bit_60mm_4_place_5x3x10

<!-- workshop:start -->
## Recreate this design

[Design](README.md) · [Edit inputs](../../config/part_details/oobb_part_holder_tool_driver_bit_driver_bit_60mm_4_place_5x3x10/working.yaml) · [Resolved record](working.yaml) · [Populated record](../../parts_source/oobb_part_holder_tool_driver_bit_driver_bit_60mm_4_place_5x3x10/working.yaml) · [Project workflow](../../README_AI.md)

Full ID `oobb_part_holder_tool_driver_bit_driver_bit_60mm_4_place_5x3x10`

Input | Value
---|---
`option.tool_type` | `driver_bit`
`option.model` | `driver_bit_60mm`
`option.layout` | `4_place`
`option.width` | `5`
`option.height` | `3`
`option.depth` | `10`
`option.profile` | `tool_screwdriver_driver_bit`
`option.body_style` | `vertical_v4`
`option.count` | `4`
`option.spacing_mm` | `15`
`option.show_underside` | `False`
`option.source_id` | `tool_screwdriver_driver_bit_x4`
`assembly_key` | `oobb_part_holder_tool_driver_bit_driver_bit_60mm_4_place_5x3x10`
`assembly.tool_id` | `tool_screwdriver_bit_60_mm_profile`

Run from the repository root with Python 3.12 and OpenSCAD on PATH. The output goes to `build/recreate/` under this ID. This exports the committed geometry. Use the source workflow below after changing parameters.

```python
from pathlib import Path
import subprocess
import shutil

part = Path("parts") / "oobb_part_holder_tool_driver_bit_driver_bit_60mm_4_place_5x3x10"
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
main(filter='oobb_part_holder_tool_driver_bit_driver_bit_60mm_4_place_5x3x10')
~~~

**Check the result** — Check the pocket count and centre spacing against the tool definition. Verify insertion direction and grip clearance with the actual tool. The featured 5 × 3 holder closes two 5 mm halves around the tool profile. Trial-fit one bit before printing a row.

[Layout SCAD](3dpr.scad) · [Layout STL](3dpr.stl) · [Printer project](working.3mf) · [Plate assignments](plates.yaml) · [Assembly PDF](assembly/assembly_instructions.pdf) · [First of 2 indexed pieces](part_1/)
<!-- workshop:end -->

[Build and downloads](README.md) · [Materialised record](working.yaml) · [Print inventory](plates.yaml)

[Editable design](../../config/part_details/oobb_part_holder_tool_driver_bit_driver_bit_60mm_4_place_5x3x10/working.yaml)

[Tool envelope](../../config/profiles/tool_screwdriver_driver_bit.yaml)

Construction uses repeat_half. Print two copies of the holder STL. Treat the illustrated fit as a CAD check only.
