# Box tool holders

Open **New holder** in the [local explorer](http://127.0.0.1:5704/holders/new). Enter the upright tool dimensions in millimetres. Width runs along the wall, height runs upward and depth projects from the wall. Set the percentage of the height that sits below the top rim. The default is 50%.

The form uses up to 15 comma-separated OOMP levels. Start with a root and family, for example `tool, gauge, small`. Leave empty levels between commas to retain positions. Manufacturer and part number belong at levels 14 and 15 when supplied. The explorer normalizes the values and shows both the tool ID and the full printable holder ID before saving.

**Save and build** writes `config/<holder-id>/working.yaml` and runs `python action_make_all.py --filter <holder-id>`. An identical submission rebuilds the same part. Use another taxonomy variant to keep two different configurations that would share the same holder ID. A failed build leaves its YAML in place and records the output in `build/holder_jobs/<holder-id>.log`.

## Example

For a 30 × 100 × 12 mm gauge, the file is `config/oobb_part_holder_tool_gauge_small_1_place_4x5x18/working.yaml`.

```yaml
oomp_id: oobb_part_holder_tool_gauge_small_1_place_4x5x18
tool_oomp_id: tool_gauge_small
taxonomy: tool, gauge, small
shape: cube
width: 30
height: 100
depth: 12
coverage: 50
```

The opening adds 1 mm clearance per side. Each half has a 2 mm back. The grid grows in 15 mm increments to leave at least 1.5 mm of material between the cutout and the M6 mounting holes. The floor moves to maintain the specified engagement. Each half must fit on the configured printer by itself. If the halves cannot share a plate, the 3MF includes two plates. Print each plate once.

## Rebuilding

The populate stage reads every `config/*/working.yaml` alongside the built-in declarations. Keep the directory and IDs consistent with the preview if editing the YAML. The box in `parts/<holder-id>/tool_box/` supplies the local fit reference. It does not create a public tool record. Physical fit still needs checking with the tool and a print.

The filtered build updates the part folder, drawings, assembly booklet, browser viewer, standalone 3MF, part README and catalogue. Use `python action_make_all.py` for the entire catalogue including the combined projects. Run `python working_3mf.py --slice` to validate the print collection with Bambu Studio.
