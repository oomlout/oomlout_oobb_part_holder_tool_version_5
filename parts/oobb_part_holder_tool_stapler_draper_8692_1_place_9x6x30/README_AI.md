# oobb_part_holder_tool_stapler_draper_8692_1_place_9x6x30

<!-- workshop:start -->
## Recreate this design

[Design](README.md) · [Edit inputs](../../config/part_details/oobb_part_holder_tool_stapler_draper_8692_1_place_9x6x30/working.yaml) · [Resolved record](working.yaml) · [Populated record](../../parts_source/oobb_part_holder_tool_stapler_draper_8692_1_place_9x6x30/working.yaml) · [Project workflow](../../README_AI.md)

Full ID `oobb_part_holder_tool_stapler_draper_8692_1_place_9x6x30`

Input | Value
---|---
`option.tool_type` | `stapler`
`option.model` | `draper_8692`
`option.layout` | `1_place`
`option.width` | `9`
`option.height` | `6`
`option.depth` | `30`
`option.profile` | `tool_stapler_draper_8692`
`option.body_style` | `vertical_v4`
`option.bottom_m6_clearance_mm` | `1.5`
`option.source_id` | `tool_stapler_draper_8692`
`assembly_key` | `draper_8692`
`assembly.tool_id` | `tool_stapler_draper_8692`
`assembly.model_kind` | `box`
`assembly.layout` | `1_place`

Run from the repository root with Python 3.12 and OpenSCAD on PATH. The output goes to `build/recreate/` under this ID. This exports the committed geometry. Use the source workflow below after changing parameters.

```python
from pathlib import Path
import subprocess
import shutil

part = Path("parts") / "oobb_part_holder_tool_stapler_draper_8692_1_place_9x6x30"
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
main(filter='oobb_part_holder_tool_stapler_draper_8692_1_place_9x6x30')
~~~

**Check the result** — Check the pocket count and centre spacing against the tool definition. Verify insertion direction and grip clearance with the actual tool.

[Layout SCAD](3dpr.scad) · [Layout STL](3dpr.stl) · [Printer project](working.3mf) · [Plate assignments](plates.yaml) · [Assembly PDF](assembly/assembly_instructions.pdf) · [First of 2 indexed pieces](part_1/)
<!-- workshop:end -->

[Build and downloads](README.md) · [Materialised record](working.yaml) · [Print inventory](plates.yaml)

[Editable design](../../config/part_details/oobb_part_holder_tool_stapler_draper_8692_1_place_9x6x30/working.yaml)

[Tool envelope](../../config/profiles/tool_stapler_draper_8692.yaml)

Construction uses repeat_half. Print two copies of the holder STL. Treat the illustrated fit as a CAD check only.
