# Tool holders

Edit built-in holders in config/part_details and their shared tool envelopes in config/profiles. The box explorer owns config/<full-id>/working.yaml. Keep its dimensions and fit references together. Run `python working.py` for populate, materialisation, drawings, per-piece exports, books, printer files and navigation. Use `python action_generate_readmes.py` for unchanged production geometry and view poses. Check `python action_check_documentation.py` and `python -m pytest -q tests`. See [build notes](presentation/README.md).
