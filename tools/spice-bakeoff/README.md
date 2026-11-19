# Spice bake-off tools

Local tools from the 2026-11-17 🌶 Spice model bake-off: self-hosted Qwen Image Edit 2511 on beast against the Siray spicy models.

- `side_by_side_server.py` — comparison page at http://localhost:8770 (`PORT` env to change). It holds the Siray key form (saved to `~/.config/siray/key`, mode 600, never echoed), "Spice on beast", and the "Your Siray jobs, redone on beast" grid (Input | Siray default | Beast | each Siray model).
- `siray_side_by_side.py` — runs the 4 SFW test edits through Siray for the beast-vs-Siray rows.
- `siray_models.py` — reruns every past Spice job through each Siray spicy model, two at a time (Siray holds more than list price per job, so 8 at once drains the balance). Logs to `~/Downloads/beast/spice/redo/models_log.json`.
- `redo_on_beast.py` — reruns past Spice jobs on beast through ComfyUI.
- `beast/spice.py` — the beast-side runner, copied to `~/work/qwen-edit/spice.py` on the VM.

Data lives outside git in `~/Downloads/beast/spice/` (`redo/<jobid>/`, `sources/`) and `~/Downloads/beast/qwen-selfhost-test/`. Results and the per-model scores are in CHANGELOG.md, 2026-11-17.
