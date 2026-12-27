# Rebuild the wire shorteners

[Picker](readme.md) | [Dimensions](sizes.csv) | [Definitions](config/part_details/) | [Combined plates](output/main/)

Use Python 3.12 with [OOMP](https://github.com/oomlout/oomlout_oomp_version_5) and oomp_populate_helper importable. Install OpenSCAD Nightly with Manifold and Bambu Studio. Set OPENSCAD_EXE and BAMBU_STUDIO_EXE if the programs are outside PATH and the usual Windows install folders. Run from a short checkout path with long paths enabled.

~~~powershell
python -m pip install -r requirements-catalogue.txt
python -m playwright install chromium
python -B -m unittest discover -s tests
python action_make_all.py --filter end_cap_7_width_3_height_12_mm_depth_8_wire_diameter_4_wire_count_extra --slice
python action_make_all.py --slice
python -B working_verify.py --scad --require-slice
python -B action_check_interfaces.py
python -B action_check_viewers.py
~~~

The filtered command rebuilds the matching records, individual print projects and instructions. The full command also updates combined projects, the picker and CSV. Omit --slice during iteration. Use --workers 1 to limit concurrent builds. Both working.py and action_generate_all_no_click.py run this pipeline.

## Data and geometry

[Populate](working_populate.py) reads one definition per complete ID. Name the directory using identity(). Keep the physical piece indices stable when editing a definition. The OOMP stages write parts_source, parts and labels. The print layout and bed-aligned individual parts use [one OpenSCAD model](source_file/case.scad). Dimensions are millimetres except for the footprint grid, which has 15 mm pitch. Layout part 0 uses the original centred coordinates. Use part 1 or 2 for one print.

[Production hashes](config/production.json) retain the original bytes of 138 validated layout STLs when both source and geometry match. Missing and changed layouts are compiled. Use --rebuild-stl to also compile retained designs and compare the results. The verifier checks topology, volume, area and bounds for each component. Keep the existing print files when geometry matches despite a different triangulation.

The original zero-entry loop emitted a stray cylinder in the floor. Six blank bases now have an uninterrupted 1.5 mm floor. This affects the 12 mm depth at both diameters and 25 mm depth at 8 mm in both footprints. Other original frame and case geometry is preserved, including duplicate selections. The old insert folder had literal ID and OD placeholders and only one bore. The catalogue expands all three requested sizes using the original 0.25 mm diametral clearance.

## Instructions and checks

The renderer projects production meshes using the shared OOBB palette and camera directions. Its temporary views live under build/views. Each pair gets a landscape A4 booklet, separate pages and cards, parts list, manifest, validation record, contact sheet and offline viewer. The frame is one standalone print and has a two-view guide and screw position diagram with a link to a separate cap set. The viewer embeds the PDF and inventory. Links on indexed items go to the GitHub records. Short codes require a separate OOMP redirect refresh.

The fit stage checks simplified screws, nuts and representative cable paths for interference. The interface test checks the two screw diagonals with the suggested 12 mm cap pair and the three insert sizes in single-entry 8 mm ports. A clear digital model does not establish physical tolerances, suitable fixing lengths, screw availability, cable bend radius or mounting strength. Slice reports check plate contents and warnings. Inspect bridges, supports, clearances and the jacket fit before use.
