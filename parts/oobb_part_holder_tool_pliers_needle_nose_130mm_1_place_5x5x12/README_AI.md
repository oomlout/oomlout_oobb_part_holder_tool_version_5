# oobb_part_holder_tool_pliers_needle_nose_130mm_1_place_5x5x12

<!-- workshop:start -->
## Recreate this design

[Design](README.md) · [Edit inputs](../../config/part_details/oobb_part_holder_tool_pliers_needle_nose_130mm_1_place_5x5x12/working.yaml) · [Resolved record](working.yaml) · [Populated record](../../parts_source/oobb_part_holder_tool_pliers_needle_nose_130mm_1_place_5x5x12/working.yaml) · [Project workflow](../../README_AI.md)

Full ID `oobb_part_holder_tool_pliers_needle_nose_130mm_1_place_5x5x12`

Input | Value
---|---
`option.tool_type` | `pliers`
`option.model` | `needle_nose_130mm`
`option.layout` | `1_place`
`option.width` | `5`
`option.height` | `5`
`option.depth` | `12`
`option.profile` | `tool_pliers_needlenose_generic_130_mm_blue`
`option.body_style` | `vertical_v4`
`option.show_underside` | `False`
`option.source_id` | `tool_pliers_needlenose_generic_130_mm_blue`
`assembly_key` | `needle_nose_130mm`
`assembly.tool_id` | `tool_pliers_needle_nose_130_mm_length_blue`
`assembly.label` | `Blue needle-nose pliers`
`assembly.translation_mm` | `[-9.55, -24.21, 0.25]`

Run from the repository root with Python 3.12 and OpenSCAD on PATH. The output goes to `build/recreate/` under this ID. This exports the committed geometry. Use the source workflow below after changing parameters.

```python
from pathlib import Path
import subprocess
import shutil

part = Path("parts") / "oobb_part_holder_tool_pliers_needle_nose_130mm_1_place_5x5x12"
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
main(filter='oobb_part_holder_tool_pliers_needle_nose_130mm_1_place_5x5x12')
~~~

**Check the result** — Check the pocket count and centre spacing against the tool definition. Verify insertion direction and grip clearance with the actual tool.

[Layout SCAD](3dpr.scad) · [Layout STL](3dpr.stl) · [Printer project](working.3mf) · [Plate assignments](plates.yaml) · [Assembly PDF](assembly/assembly_instructions.pdf) · [First of 2 indexed pieces](part_1/)
<!-- workshop:end -->

[Build and downloads](README.md) · [Materialised record](working.yaml) · [Print inventory](plates.yaml)

[Editable design](../../config/part_details/oobb_part_holder_tool_pliers_needle_nose_130mm_1_place_5x5x12/working.yaml)

[Tool envelope](../../config/profiles/tool_pliers_needlenose_generic_130_mm_blue.yaml)

Construction uses repeat_half. Print two copies of the holder STL. Treat the illustrated fit as a CAD check only.
