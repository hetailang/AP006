# AP0006 Lyra Memory Final Project

This repository contains the shareable artifacts for the AP0006 multimodal final
project on Lyra-2 memory behavior in interactive world-model generation.

The main experimental question is:

> Does Lyra-2's sparse 3D retrieval cache act as a useful memory component for
> multi-chunk video generation?

Our current answer is based on a controlled full-memory vs no-cache ablation on
the same input image, prompt, seed, and camera trajectory.

## Quick Entry Points

Start from these files:

- `experiments/lyra_memory/final_report_materials.md`: report-ready claims,
  figures, tables, and cautions.
- `experiments/lyra_memory/report_draft.md`: current Markdown report draft.
- `presentation/lyra-memory-slidev/lyra-memory-presentation.pdf`: exported
  10-minute presentation PDF.
- `presentation/lyra-memory-slidev/slides.md`: Slidev source for the
  presentation.
- `experiments/lyra_memory/README.md`: experiment workspace details and CLI
  commands.

## Repository Layout

```text
.
|-- experiments/lyra_memory/
|   |-- configs/        # prompt and run ledger
|   |-- figures/        # report-ready contact sheets and comparison figures
|   |-- metrics/        # CSV summaries and frame-difference measurements
|   |-- notes/          # experiment checks and interpretation notes
|   |-- runs/           # selected main-run logs, inputs, videos, and point clouds
|   |-- scripts/        # CLI experiment/archive scripts
|   |-- final_report_materials.md
|   `-- report_draft.md
|-- presentation/lyra-memory-slidev/
|   |-- slides.md
|   |-- lyra-memory-presentation.pdf
|   `-- public/images/
`-- README.md
```

The repository intentionally does not include the Lyra-2 source checkout,
model checkpoints, Python virtual environment, assignment PDFs, or discarded
exploratory runs.

## Main Experiments

The synced main runs are:

| Run | Purpose |
| --- | --- |
| `M1_s1_forward_full_memory` | one-chunk forward baseline with default memory/cache |
| `M2_s1_forward_no_cache` | one-chunk forward ablation with cache update disabled |
| `M3_s1_orbit_full_memory` | one-chunk orbit baseline |
| `M4_s1_orbit_no_cache` | one-chunk orbit ablation |
| `M7_s1_orbit_full_memory_10s` | two-chunk orbit baseline; main full-memory evidence |
| `M8_s1_orbit_no_cache_10s` | two-chunk orbit no-cache ablation; main comparison run |

The core report evidence is M7 vs M8. M1-M4 are sanity checks showing that a
single generation chunk is not enough to reveal the cache-update effect.

## Current Result Summary

Key numbers from `experiments/lyra_memory/final_report_materials.md`:

- M7 full memory: 161 frames, 10.0625 s, 200000 sparse-cache points.
- M8 no cache: 161 frames, 10.0625 s, 24960 sparse-cache points.
- M7 log shows sparse-cache retrieval from the previous chunk:
  `Sparse3DCache.retrieve(max_coverage): pre-covering pixels from temporally closest frame_id=80`.
- M7/M8 generated videos have different hashes.
- Mean decoded-video absolute difference:
  - frames 0-80: 1.3320
  - frames 81-160: 13.2051
  - all frames: 7.2317

Use these results carefully: they support a focused claim that sparse-cache
updates matter in this two-chunk revisit trajectory. They do not prove that
full memory is universally better across scenes, seeds, or trajectories.

## Viewing Results

Useful report figures:

- `experiments/lyra_memory/figures/frame_boards/core_runs_contact_sheet.jpg`
- `experiments/lyra_memory/figures/frame_boards/multichunk_orbit_m7_m8_diff_sheet.jpg`
- `experiments/lyra_memory/figures/frame_boards/gs_render_m7_m8_diff_sheet.jpg`

Useful videos:

- `experiments/lyra_memory/runs/M7_s1_orbit_full_memory_10s/videos/first_frame.mp4`
- `experiments/lyra_memory/runs/M8_s1_orbit_no_cache_10s/videos/first_frame.mp4`
- `experiments/lyra_memory/runs/M7_s1_orbit_full_memory_10s/videos/first_frame_gs_ours/gs_trajectory.mp4`
- `experiments/lyra_memory/runs/M8_s1_orbit_no_cache_10s/videos/first_frame_gs_ours/gs_trajectory.mp4`

Useful tables:

- `experiments/lyra_memory/metrics/final_results_summary.csv`
- `experiments/lyra_memory/metrics/multichunk_orbit_integrity.csv`
- `experiments/lyra_memory/metrics/multichunk_orbit_frame_diffs.csv`
- `experiments/lyra_memory/metrics/gs_reconstruction_m7_m8.csv`

## Reproducing Runs

For reading results, no environment setup is needed.

For rerunning experiments, this repository alone is not sufficient. The local
workspace must also have:

- `lyra/Lyra-2/`: Lyra-2 source checkout.
- `lyra/Lyra-2/checkpoints/`: model and reconstruction checkpoints.
- `.venv/`: Python environment with the Lyra dependencies installed.

In the original workspace, run:

```bash
cd /mnt/afs/L202500188/AP0006
source .venv/bin/activate
experiments/lyra_memory/scripts/run_core_experiments.sh m7_orbit_full_10s
experiments/lyra_memory/scripts/run_core_experiments.sh m8_orbit_no_cache_10s
```

Available commands are documented in `experiments/lyra_memory/README.md` and
implemented in `experiments/lyra_memory/scripts/run_core_experiments.sh`.

## Presentation

The final exported presentation is:

```text
presentation/lyra-memory-slidev/lyra-memory-presentation.pdf
```

To edit or preview the Slidev deck:

```bash
cd presentation/lyra-memory-slidev
npm install
npm run dev
```

To export again:

```bash
npm run export
```

`node_modules/`, Slidev build cache, and temporary exports are ignored by Git.

## Git Sync Policy

This repository is prepared for GitHub sharing. It keeps the files needed by
teammates for report and presentation work, but excludes local or heavyweight
assets.

Tracked:

- main experiment records and videos for M1-M4 and M7-M8;
- report-ready figures, metrics, and notes;
- experiment scripts and configs;
- Slidev source and final PDF.

Ignored:

- `.venv/`
- `lyra/`
- `reference/`
- discarded S0/M9/M10 run directories;
- `reconstructed_scene.ply` files under GS outputs, because each is larger
  than 700 MB and cannot be pushed to a normal GitHub repository.

If a teammate needs the excluded GS reconstruction PLY files, share them through
Git LFS, a GitHub Release asset, or a separate file-transfer channel.
