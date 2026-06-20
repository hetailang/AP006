# Archived Runs

Each subdirectory contains a self-contained snapshot of one UI run:

- `manifest.json`: run identity, settings, source paths, and copied artifacts.
- `metadata.json`: UI metadata emitted at run time.
- `generation.log`: full generation log.
- `input/`: input image, trajectory, and captions.
- `videos/`: generated videos and point clouds.

Use `experiments/lyra_memory/scripts/archive_ui_run.py` after every successful UI run.

