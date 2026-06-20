# Final Report Materials

This file indexes the report-ready experiment evidence for the AP0006 final project.

## Main Claim

Lyra-2's sparse 3D retrieval cache is an active memory component in multi-chunk interactive generation. In a 10-second orbit trajectory, the full-memory run accumulates a dense sparse cache, retrieves from a previous chunk, and produces a video that diverges from the no-cache ablation primarily after the first chunk.

## Report-Ready Figures

| Figure | Path | Use |
| --- | --- | --- |
| One-chunk sanity contact sheet | `figures/frame_boards/core_runs_contact_sheet.jpg` | Show forward/orbit generation and explain why one-chunk ablation is insufficient |
| Multi-chunk generated-video diff | `figures/frame_boards/multichunk_orbit_m7_m8_diff_sheet.jpg` | Main M7/M8 full-memory vs no-cache evidence |
| GS_Render diff | `figures/frame_boards/gs_render_m7_m8_diff_sheet.jpg` | PC -> GS -> GS_Render workflow and supporting reconstruction visualization |

## Report-Ready Tables

| Table | Path | Use |
| --- | --- | --- |
| Final compact summary | `metrics/final_results_summary.csv` | Pull core numbers into the final report |
| M1-M4 integrity | `metrics/core_run_integrity.csv` | One-chunk sanity checks |
| M7/M8 video and cache integrity | `metrics/multichunk_orbit_integrity.csv` | Main ablation table |
| M7/M8 frame differences | `metrics/multichunk_orbit_frame_diffs.csv` | Detailed generated-video framewise metric |
| M7/M8 GS reconstruction | `metrics/gs_reconstruction_m7_m8.csv` | PC vs GS statistics |
| M7/M8 GS_Render differences | `metrics/gs_render_m7_m8_frame_diffs.csv` | Detailed GS_Render framewise metric |

## Report-Ready Notes

| Note | Path | Use |
| --- | --- | --- |
| Core one-chunk check | `notes/core_runs_check_2026-06-19.md` | Explain failed one-chunk ablation |
| Multi-chunk orbit check | `notes/multichunk_orbit_check_2026-06-19.md` | Main memory/cache ablation result |
| GS reconstruction check | `notes/gs_reconstruction_check_2026-06-19.md` | PC vs GS and GS_Render result |

## Key Results To Report

### One-Chunk Sanity

- M1/M2 and M3/M4 all completed successfully.
- Each one-chunk run produced an 81-frame video and a 24960-point Step-1 sparse cache.
- M1 vs M2 and M3 vs M4 are byte-identical within each pair.
- Interpretation: a one-chunk run cannot expose the effect of disabling cache update, because the disabled update would only affect later chunks.

### Multi-Chunk Memory Ablation

- M7 full memory: 161 frames, 10.0625 s, 200000 sparse-cache points.
- M8 no cache: 161 frames, 10.0625 s, 24960 sparse-cache points.
- M7 log contains:

```text
Sparse3DCache.retrieve(max_coverage): pre-covering pixels from temporally closest frame_id=80
```

- M7/M8 generated videos have different hashes.
- Mean decoded-video absolute difference:
  - frames 0-80: 1.3320
  - frames 81-160: 13.2051
  - all frames: 7.2317

### PC vs GS

- M7 sparse PC: 200000 points.
- M8 sparse PC: 24960 points.
- M7 GS: 11153408 points.
- M8 GS: 11153408 points.
- M7/M8 GS PLY hashes differ.
- M7/M8 GS_Render hashes differ.
- Mean GS_Render absolute difference:
  - frames 0-80: 9.0822
  - frames 81-160: 14.5635
  - all frames: 11.8058

## Claims To Avoid

- Do not claim full memory is universally better from one scene and one seed.
- Do not claim `--disable_cache_update` removes all possible memory. It only disables sparse-cache updates.
- Do not use M3/M4 as memory-ablation evidence. Use M7/M8.
- Do not interpret GS point count equality as identical GS scenes; the hashes differ and the GS render videos differ.

## Recommended Final Report Structure

1. Introduction: why interactive world models need memory.
2. Memory analysis: Lyra-2 AR chunks and sparse 3D cache.
3. Experimental setup: command-line reproduction, sample scene, trajectories.
4. Results:
   - one-chunk sanity and why it is insufficient;
   - two-chunk orbit memory ablation;
   - PC vs GS/GS_Render workflow.
5. Limitations and conclusion.

## Current Draft

The current Markdown report draft is:

```text
experiments/lyra_memory/report_draft.md
```
