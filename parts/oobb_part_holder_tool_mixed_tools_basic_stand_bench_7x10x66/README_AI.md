# oobb_part_holder_tool_mixed_tools_basic_stand_bench_7x10x66

<!-- workshop:start -->
## Recreate this design

[Design](README.md) · [Edit inputs](../../config/part_details/oobb_part_holder_tool_mixed_tools_basic_stand_bench_7x10x66/working.yaml) · [Resolved record](working.yaml) · [Populated record](../../parts_source/oobb_part_holder_tool_mixed_tools_basic_stand_bench_7x10x66/working.yaml) · [Project workflow](../../README_AI.md)

Full ID `oobb_part_holder_tool_mixed_tools_basic_stand_bench_7x10x66`

Input | Value
---|---
`option.tool_type` | `mixed_tools`
`option.model` | `basic_stand`
`option.layout` | `bench`
`option.width` | `7`
`option.height` | `10`
`option.depth` | `66`
`option.profile` | `basic_bench_stand`
`option.body_style` | `stand`
`option.show_underside` | `False`
`option.source_id` | `tool_holder_basic`
`assembly_key` | `oobb_part_holder_tool_mixed_tools_basic_stand_bench_7x10x66`
`assembly.tool_id` | `tool_side_cutters_110_mm_length_red`
`assembly.model_kind` | `photo_reference`
`assembly.layout` | `bench`

Run from the repository root with Python 3.12 and OpenSCAD on PATH. The output goes to `build/recreate/` under this ID. This exports the committed geometry. Use the source workflow below after changing parameters.

```python
from pathlib import Path
import subprocess
import shutil

part = Path("parts") / "oobb_part_holder_tool_mixed_tools_basic_stand_bench_7x10x66"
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
main(filter='oobb_part_holder_tool_mixed_tools_basic_stand_bench_7x10x66')
~~~

**Check the result** — Check the pocket count and centre spacing against the tool definition. Verify insertion direction and grip clearance with the actual tool.

[Layout SCAD](3dpr.scad) · [Layout STL](3dpr.stl) · [Printer project](working.3mf) · [Plate assignments](plates.yaml) · [Assembly PDF](assembly/assembly_instructions.pdf)
<!-- workshop:end -->

[Build and downloads](README.md) · [Materialised record](working.yaml) · [Print inventory](plates.yaml)

[Editable design](../../config/part_details/oobb_part_holder_tool_mixed_tools_basic_stand_bench_7x10x66/working.yaml)

[Tool envelope](../../config/profiles/basic_bench_stand.yaml)

Construction uses stand. Print the holder once. Treat the illustrated fit as a CAD check only.
