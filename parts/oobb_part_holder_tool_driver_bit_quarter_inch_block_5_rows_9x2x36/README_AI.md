# oobb_part_holder_tool_driver_bit_quarter_inch_block_5_rows_9x2x36

<!-- workshop:start -->
## Recreate this design

[Design](README.md) · [Edit inputs](../../config/part_details/oobb_part_holder_tool_driver_bit_quarter_inch_block_5_rows_9x2x36/working.yaml) · [Resolved record](working.yaml) · [Populated record](../../parts_source/oobb_part_holder_tool_driver_bit_quarter_inch_block_5_rows_9x2x36/working.yaml) · [Project workflow](../../README_AI.md)

Full ID `oobb_part_holder_tool_driver_bit_quarter_inch_block_5_rows_9x2x36`

Input | Value
---|---
`option.tool_type` | `driver_bit`
`option.model` | `quarter_inch`
`option.layout` | `block_5_rows`
`option.width` | `9`
`option.height` | `2`
`option.depth` | `36`
`option.profile` | `quarter_inch`
`option.count` | `8`
`option.spacing_mm` | `15`
`option.row_count` | `5`
`option.row_pitch_mm` | `6`
`option.bottom_m6_clearance_mm` | `1.5`
`option.body_style` | `bit_block`
`option.cross_section_y_fraction` | `0.5`

Run from the repository root with Python 3.12 and OpenSCAD on PATH. The output goes to `build/recreate/` under this ID. This exports the committed geometry. Use the source workflow below after changing parameters.

```python
from pathlib import Path
import subprocess
import shutil

part = Path("parts") / "oobb_part_holder_tool_driver_bit_quarter_inch_block_5_rows_9x2x36"
output = Path("build") / "recreate" / part.name
output.mkdir(parents=True, exist_ok=True)
cad = shutil.which("openscad")
if not cad:
    raise FileNotFoundError("OpenSCAD")
files = ['3dpr.scad']
for name in files:
    dst = output / Path(name).with_suffix(".stl")
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([cad, "-o", str(dst), str(part / name)], check=True)
    assert dst.stat().st_size > 84, dst
```

After editing the definition, run this in the project Python environment. A selected build can also refresh shared outputs.

~~~python
from action_make_all import main
main(filter='oobb_part_holder_tool_driver_bit_quarter_inch_block_5_rows_9x2x36')
~~~

**Check the result** — Check the pocket count and centre spacing against the tool definition. Verify insertion direction and grip clearance with the actual tool.

[Layout SCAD](3dpr.scad) · [Layout STL](3dpr.stl) · [Printer project](working.3mf) · [Plate assignments](plates.yaml) · [Assembly PDF](assembly/assembly_instructions.pdf)
<!-- workshop:end -->

[Build and downloads](README.md) · [Materialised record](working.yaml) · [Print inventory](plates.yaml)

[Editable design](../../config/part_details/oobb_part_holder_tool_driver_bit_quarter_inch_block_5_rows_9x2x36/working.yaml)

[Tool envelope](../../config/profiles/quarter_inch.yaml)

Construction uses block. Print the holder once. Treat the illustrated fit as a CAD check only.
