# Editing this project

<!-- workshop:start -->
## Recreate the featured design

[Design](parts/project_github_oomlout_oomlout_oobb_organizing_electrical_wire_end_cap_5_width_5_height_25_mm_depth_4_wire_diameter_1_wire_count_extra/README.md) · [Part notes](parts/project_github_oomlout_oomlout_oobb_organizing_electrical_wire_end_cap_5_width_5_height_25_mm_depth_4_wire_diameter_1_wire_count_extra/README_AI.md) · [Edit inputs](config/part_details/project_github_oomlout_oomlout_oobb_organizing_electrical_wire_end_cap_5_width_5_height_25_mm_depth_4_wire_diameter_1_wire_count_extra/working.yaml) · [Resolved record](parts/project_github_oomlout_oomlout_oobb_organizing_electrical_wire_end_cap_5_width_5_height_25_mm_depth_4_wire_diameter_1_wire_count_extra/working.yaml) · [Populated record](parts_source/project_github_oomlout_oomlout_oobb_organizing_electrical_wire_end_cap_5_width_5_height_25_mm_depth_4_wire_diameter_1_wire_count_extra/working.yaml)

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

[Layout SCAD](parts/project_github_oomlout_oomlout_oobb_organizing_electrical_wire_end_cap_5_width_5_height_25_mm_depth_4_wire_diameter_1_wire_count_extra/3dpr.scad) · [Layout STL](parts/project_github_oomlout_oomlout_oobb_organizing_electrical_wire_end_cap_5_width_5_height_25_mm_depth_4_wire_diameter_1_wire_count_extra/3dpr.stl) · [Printer project](parts/project_github_oomlout_oomlout_oobb_organizing_electrical_wire_end_cap_5_width_5_height_25_mm_depth_4_wire_diameter_1_wire_count_extra/working.3mf) · [Plate assignments](parts/project_github_oomlout_oomlout_oobb_organizing_electrical_wire_end_cap_5_width_5_height_25_mm_depth_4_wire_diameter_1_wire_count_extra/plates.yaml) · [Assembly PDF](parts/project_github_oomlout_oomlout_oobb_organizing_electrical_wire_end_cap_5_width_5_height_25_mm_depth_4_wire_diameter_1_wire_count_extra/assembly/assembly_instructions.pdf) · [First of 2 indexed pieces](parts/project_github_oomlout_oomlout_oobb_organizing_electrical_wire_end_cap_5_width_5_height_25_mm_depth_4_wire_diameter_1_wire_count_extra/part_1/)

## Rebuild the documentation

Edit the full-ID YAML in `config/part_details/` and preserve its taxonomy.

Edit [working_ai.yaml](working_ai.yaml) for descriptions, links and individual design notes. The [templates](showcase/templates/) control the layout. Install the documentation dependencies with `python -m pip install -r showcase/requirements.txt`.

Each design has its own `parts/<full-id>/README_AI.md`. Run `python working_showcase.py` to refresh the workshop sections and `python working_showcase.py --check` to detect drift. Run `python working_showcase.py --render` to rebuild the [Blender scene](showcase/workshop.blend).
<!-- workshop:end -->

Use the [rebuild instructions](CATALOGUE_BUILD.md). Edit the definitions, stage code and shared source model. Regenerate the individual files with action_make_all.py before publishing. Preserve complete IDs and stable piece indices. Never infer the number of usable routes from the taxonomy count alone.

Keep the three insert bores distinct and the historical placeholder folder available. The cap pair is a complete case. A frame requires separate caps. The inline winding design belongs to another repository.
