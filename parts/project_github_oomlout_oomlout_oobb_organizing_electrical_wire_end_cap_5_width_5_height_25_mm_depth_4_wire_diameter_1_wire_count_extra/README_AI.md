# project_github_oomlout_oomlout_oobb_organizing_electrical_wire_end_cap_5_width_5_height_25_mm_depth_4_wire_diameter_1_wire_count_extra · reproduction

<!-- workshop:start -->
## Recreate this design

[Design](README.md) · [Edit inputs](../../config/part_details/project_github_oomlout_oomlout_oobb_organizing_electrical_wire_end_cap_5_width_5_height_25_mm_depth_4_wire_diameter_1_wire_count_extra/working.yaml) · [Resolved record](working.yaml) · [Populated record](../../parts_source/project_github_oomlout_oomlout_oobb_organizing_electrical_wire_end_cap_5_width_5_height_25_mm_depth_4_wire_diameter_1_wire_count_extra/working.yaml) · [Project workflow](../../README_AI.md)

Full ID `project_github_oomlout_oomlout_oobb_organizing_electrical_wire_end_cap_5_width_5_height_25_mm_depth_4_wire_diameter_1_wire_count_extra`

Input | Value
---|---
`kind` | `end_cap`
`width` | `5`
`height` | `5`
`depth` | `25`
`diameter` | `4`
`count` | `1`

Run from the repository root with Python 3.12 and OpenSCAD on PATH. The output goes to `build/recreate/` under this ID. This exports the committed geometry. Use the source workflow below after changing parameters.

```python
from pathlib import Path
import subprocess
import shutil

part = Path("parts") / "project_github_oomlout_oomlout_oobb_organizing_electrical_wire_end_cap_5_width_5_height_25_mm_depth_4_wire_diameter_1_wire_count_extra"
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

To rebuild from the editable definition, run `python action_make_all.py --filter project_github_oomlout_oomlout_oobb_organizing_electrical_wire_end_cap_5_width_5_height_25_mm_depth_4_wire_diameter_1_wire_count_extra` from the repository root. This updates published files and can also refresh shared indexes.

**Check the result** — Match the port positions on both halves, confirm screw reach and inspect clearance where the route changes direction. Check the real cable bend radius and plug size before routing it. The illustrated path uses the 4 mm cable option.

[Layout SCAD](3dpr.scad) · [Layout STL](3dpr.stl) · [Printer project](working.3mf) · [Plate assignments](plates.yaml) · [Assembly PDF](assembly/assembly_instructions.pdf) · [First of 2 indexed pieces](part_1/)
<!-- workshop:end -->
