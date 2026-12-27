# oobb_part_holder_tool_spanner_m13_m10_m8_m7_4_place_9x5x10

<!-- workshop:start -->
## Recreate this design

[Design](README.md) · [Edit inputs](../../config/part_details/oobb_part_holder_tool_spanner_m13_m10_m8_m7_4_place_9x5x10/working.yaml) · [Resolved record](working.yaml) · [Populated record](../../parts_source/oobb_part_holder_tool_spanner_m13_m10_m8_m7_4_place_9x5x10/working.yaml) · [Project workflow](../../README_AI.md)

Full ID `oobb_part_holder_tool_spanner_m13_m10_m8_m7_4_place_9x5x10`

Input | Value
---|---
`option.tool_type` | `spanner`
`option.model` | `m13_m10_m8_m7`
`option.layout` | `4_place`
`option.width` | `9`
`option.height` | `5`
`option.depth` | `10`
`option.profile` | `four_spanners`
`option.body_style` | `paired_face_up`
`assembly_key` | `oobb_part_holder_tool_spanner_m13_m10_m8_m7_4_place_9x5x10`
`assembly.tool_id` | `tool_wrench_m13`
`assembly.model_kind` | `combination_spanner`
`assembly.layout` | `4_place`
`assembly.label` | `Four metric spanners`
`assembly.primary_label` | `13 mm spanner`

Run from the repository root with Python 3.12 and OpenSCAD on PATH. The output goes to `build/recreate/` under this ID. This exports the committed geometry. Use the source workflow below after changing parameters.

```python
from pathlib import Path
import subprocess
import shutil

part = Path("parts") / "oobb_part_holder_tool_spanner_m13_m10_m8_m7_4_place_9x5x10"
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
main(filter='oobb_part_holder_tool_spanner_m13_m10_m8_m7_4_place_9x5x10')
~~~

**Check the result** — Check the pocket count and centre spacing against the tool definition. Verify insertion direction and grip clearance with the actual tool.

[Layout SCAD](3dpr.scad) · [Layout STL](3dpr.stl) · [Printer project](working.3mf) · [Plate assignments](plates.yaml) · [Assembly PDF](assembly/assembly_instructions.pdf) · [First of 2 indexed pieces](part_1/)
<!-- workshop:end -->

[Build and downloads](README.md) · [Materialised record](working.yaml) · [Print inventory](plates.yaml)

[Editable design](../../config/part_details/oobb_part_holder_tool_spanner_m13_m10_m8_m7_4_place_9x5x10/working.yaml)

[Tool envelope](../../config/profiles/four_spanners.yaml)

Construction uses handed_pair. Print the supplied two-half layout once. Treat the illustrated fit as a CAD check only.
