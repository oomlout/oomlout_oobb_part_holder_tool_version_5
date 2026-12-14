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
