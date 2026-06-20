# Lyra Memory Experiment Workspace

This folder stores the final-project experiment evidence for the Lyra-2 memory-module study.

## Immediate Goal

Prepare a compact but defensible 10-minute presentation by June 22 and a 4-page CVPR-style report by June 26.

The core story should be:

1. Lyra-2 keeps long-horizon consistency through AR continuation, a sparse geometry retrieval cache, and downstream GS reconstruction.
2. Continuation and cache-based memory are visible in generated videos and Step-1 sparse cache point clouds.
3. Revisit trajectories expose whether the model preserves appearance and geometry when the camera returns to a previously seen region.

## Folder Layout

- `configs/run_matrix.csv`: planned and completed run ledger.
- `runs/<run_label>/`: archived outputs for one UI run.
- `figures/`: report-ready images, frame boards, and PC/GS comparisons.
- `metrics/`: CSV metrics for runtime, memory, point counts, and revisit similarity.
- `notes/`: experiment notes, code reading notes, and report outline material.
- `scripts/archive_ui_run.py`: copies a UI run into this folder and appends it to the ledger.

## Required Per-Run Evidence

For every run, archive:

- `metadata.json`
- `generation.log`
- input image
- generated video
- Step-1 sparse cache PLY, if enabled
- notes on condition, trajectory, and qualitative observations

For final report figures, extract:

- first/revisit frame pairs
- PC screenshots
- GS or GS_Render screenshots/videos when reconstruction succeeds

## Next Priority

Run the following in order:

1. `S0_smoke_forward_full_memory`: already completed, environment validation only.
2. `M1_s1_forward_full_memory`: formal baseline with default memory/cache.
3. `M2_s1_forward_no_cache`: same scene and trajectory, with retrieval cache updates disabled.
4. `M3_s1_orbit_full_memory`: orbit/revisit baseline for clearer object consistency.
5. `M4_s1_orbit_no_cache`: orbit/revisit ablation with retrieval cache updates disabled.

Only after M1-M4 are archived should we spend time on GS reconstruction, metrics, or code modifications.

## CLI Experiments

The UI is not required for formal runs. Use:

```bash
cd /mnt/afs/L202500188/AP0006
experiments/lyra_memory/scripts/run_core_experiments.sh m1_forward_full
```

Available one-command runs:

- `m1_forward_full`: forward baseline with default Lyra memory/cache.
- `m2_forward_no_cache`: forward ablation with cache update disabled.
- `m3_orbit_full`: orbit/revisit baseline.
- `m4_orbit_no_cache`: orbit/revisit ablation with cache update disabled.
- `m7_orbit_full_10s`: two-chunk orbit/revisit baseline, 161 frames.
- `m8_orbit_no_cache_10s`: two-chunk orbit/revisit no-cache ablation, 161 frames.
- `m9_loop_full_20s`: four-chunk in-place 360-degree rotation baseline, 321 frames.
- `m10_loop_no_cache_20s`: four-chunk in-place 360-degree rotation no-cache ablation, 321 frames.
- `m1_forward_full_seg2`: optional second segment continuing from `M1_s1_forward_full_memory`.

For custom runs, call `experiments/lyra_memory/scripts/run_cli_experiment.py` directly. It writes input files, metadata, logs, video outputs, sparse-cache PLY paths, and updates `configs/run_matrix.csv`.
