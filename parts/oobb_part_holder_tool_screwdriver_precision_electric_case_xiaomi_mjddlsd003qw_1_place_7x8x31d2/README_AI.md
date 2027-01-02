# oobb_part_holder_tool_screwdriver_precision_electric_case_xiaomi_mjddlsd003qw_1_place_7x8x31d2

<!-- workshop:start -->
## Recreate this design

[Design](README.md) · [Edit inputs](../../config/part_details/oobb_part_holder_tool_screwdriver_precision_electric_case_xiaomi_mjddlsd003qw_1_place_7x8x31d2/working.yaml) · [Resolved record](working.yaml) · [Populated record](../../parts_source/oobb_part_holder_tool_screwdriver_precision_electric_case_xiaomi_mjddlsd003qw_1_place_7x8x31d2/working.yaml) · [Project workflow](../../README_AI.md)

Full ID `oobb_part_holder_tool_screwdriver_precision_electric_case_xiaomi_mjddlsd003qw_1_place_7x8x31d2`

Input | Value
---|---
`option.tool_type` | `screwdriver`
`option.model` | `precision_electric_case_xiaomi_mjddlsd003qw`
`option.fit_note` | `Allow 1 mm per side around the closed 74.2 × 25.2 mm case. The rectangular 76.2 × 27.2 mm opening covers 100.9 mm of its 201.8 mm length.`
`option.layout` | `1_place`
`option.width` | `7`
`option.height` | `8`
`option.depth` | `31.2`
`option.profile` | `tool_screw_driver_precision_electric_case_xiaomi_mjddlsd003qw`
`option.body_style` | `vertical_v4`
`option.bottom_m6_clearance_mm` | `7.85`
`option.source_id` | `tool_screw_driver_precision_electric_case_xiaomi_mjddlsd003qw`
`assembly_key` | `precision_electric_case_xiaomi_mjddlsd003qw`
`assembly.tool_id` | `tool_screw_driver_precision_electric_case_xiaomi_mjddlsd003qw`
`assembly.model_kind` | `axial_exterior`

Run from the repository root with Python 3.12 and OpenSCAD on PATH. The output goes to `build/recreate/` under this ID. This exports the committed geometry. Use the source workflow below after changing parameters.

```python
from pathlib import Path
import subprocess
import shutil

part = Path("parts") / "oobb_part_holder_tool_screwdriver_precision_electric_case_xiaomi_mjddlsd003qw_1_place_7x8x31d2"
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
main(filter='oobb_part_holder_tool_screwdriver_precision_electric_case_xiaomi_mjddlsd003qw_1_place_7x8x31d2')
~~~

**Check the result** — Check the pocket count and centre spacing against the tool definition. Verify insertion direction and grip clearance with the actual tool.

[Layout SCAD](3dpr.scad) · [Layout STL](3dpr.stl) · [Printer project](working.3mf) · [Plate assignments](plates.yaml) · [Assembly PDF](assembly/assembly_instructions.pdf) · [First of 2 indexed pieces](part_1/)
<!-- workshop:end -->

[Build and downloads](README.md) · [Materialised record](working.yaml) · [Print inventory](plates.yaml)

[Editable design](../../config/part_details/oobb_part_holder_tool_screwdriver_precision_electric_case_xiaomi_mjddlsd003qw_1_place_7x8x31d2/working.yaml)

[Tool envelope](../../config/profiles/tool_screw_driver_precision_electric_case_xiaomi_mjddlsd003qw.yaml)

Construction uses repeat_half. Print two copies of the holder STL. Treat the illustrated fit as a CAD check only.
