# OOBB tool-holder publishing

The explorer's [box holder definitions](config/README.md) live in
`config/<full-holder-id>/working.yaml`. Keep the preview and populate stage
on the same sizing rules in `holder_config.py`. Preserve these definitions
and their local fit references when updating the built-in catalogue.

1. Edit active designs and assembly actions in `working_oomp_populate.py`.
   Follow the catalogue order in `parts_source/catalogue.txt`.
   Run `python working.py` to build the catalogue, or add `--filter` with
   a part ID fragment to build a single family.
2. Use the canonical `parts/<id>/3dpr.stl` for renders and printer files.
   Preserve repeated and handed pieces according to the construction record.
   Republish a byte-identical STL beside the navigation leaf README and OOMP ID.
3. Keep the PDF and standalone HTML in the part's `assembly/` folder.
   Use the shared page planner and sheet helpers in `presentation/`, with
   Parts on page 3, the instruction grid from page 4 and any write-in pages
   immediately before the back cover. The viewer opens on page 1, the
   front cover. Generate all primary viewer links with
   `holder_catalogue.viewer_url()`, including links on the part pages.
   Verify the actual GitHub Pages URLs after the `main` deployment.
4. Run `python working_3mf.py --slice` after changing printer files. Build the
   combined `output/main/` collection and each `parts/<id>/working.3mf` from the
   same printable BOM. Use up to nine plates per file and generate the adjacent
   `plates.yaml`. On the root README, generate a **3D Print** section before
   Assembly with the output location, numbered 3MF links and plate descriptions.
   Keep the project summary and MakerWorld draft in `output/main/plates.yaml`
   and render the readable plate table in `output/main/README.md`. In each
   part README's **Parts** section, render the downloads, plate numbers,
   print settings, counts and notes from that design's `plates.yaml`.
5. Run `python -m pytest -q tests`. Review the assembled CAD views, the
   rendered booklet pages and the browser viewer. Verify source and output
   hashes and successful slices before pushing. Publish manufacturing files
   individually.

[Build and publishing notes](presentation/README.md) ·
[Shared OOBB workflow](https://github.com/oomlout/oomlout_oobb_version_5/blob/main/AGENTS.md)

<!-- workshop:start -->
## OOBB documentation and scenes

Start at [README_AI.md](README_AI.md) and open the matching full ID under `parts/`. Read its inputs before editing. Edit the full-ID YAML in `config/part_details/` and preserve its taxonomy. Keep physical piece numbers stable. Use named lists, explicit append calls and editable kwargs defaults. Run populate, working_oomp and the affected working stages through the project build.

Check the pocket count and centre spacing against the tool definition. Verify insertion direction and grip clearance with the actual tool.

Use teal as the primary OOBB plate colour, black second and sunflower yellow third. Never use white for OOBB plates. Show OOBB mounting plates and adapters at real hole centres. Use wood screws with matching cosmetic adapters and caps on wall-mounted tool holders. Check bolt heads, nuts and the full path of moving parts for interference.

Keep real workshop photos first. Show the actual assembly in use in Blender and identify illustrative props. Use sourced OOMP hex bolts for M6, countersunk M3 screws in countersinks and M3 socket caps on flat seats. Keep general plates mechanical. Record model origins and check scale, seating and clearance.

Edit [working_ai.yaml](working_ai.yaml) for prose, links and optional full-ID overrides. Keep geometry in the design records. For shared layout changes edit the [OOBB base templates](https://github.com/oomlout/oomlout_oobb_version_5/tree/main/presentation/workshop/templates) and sync the local copies. Keep project-specific notes outside generated sections.

Install `showcase/requirements.txt`. Refresh with `python working_showcase.py` or add `--render` after a scene edit. Run `python working_showcase.py --check` and test the changed ID's Python example. Publish individual files.
<!-- workshop:end -->
