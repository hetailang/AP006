# Analyzing Sparse 3D Memory in an Interactive World Model

**AP0006 Final Project Report Draft**  
**Team:** TODO  
**Authors:** TODO

## Abstract

Interactive world models must maintain a coherent scene while the camera moves beyond the initial image and revisits previously observed regions. This project studies the memory behavior of Lyra-2, a single-image-to-video world model that combines autoregressive video generation with a sparse 3D retrieval cache. We analyze where memory is written, retrieved, and exported; build a reproducible command-line workflow for controlled trajectories; and evaluate whether cache updates affect long-horizon orbit generation. A one-chunk sanity experiment shows that disabling cache updates has no effect when the generated sequence contains only one autoregressive chunk. We therefore run a 10-second two-chunk orbit experiment. In this setting, the full-memory run builds a 200,000-point sparse cache and retrieves from frame 80 during the second chunk, while the no-cache run remains at 24,960 points. The decoded videos diverge primarily in the second chunk, with mean absolute frame difference increasing from 1.3320 in frames 0-80 to 13.2051 in frames 81-160. We further reconstruct both videos into Gaussian Splatting scenes, completing the generated video -> PC -> GS -> GS_Render workflow required by the lab. These results provide direct evidence that Lyra-2's sparse 3D cache influences multi-chunk interactive generation.

## 1. Introduction

Interactive world models aim to turn a static image into an explorable scene. Unlike ordinary short video generation, this task requires the model to remember geometry and appearance over camera motion. If the camera moves around a structure and later reaches a nearby view, the generated scene should preserve object layout, scale, and texture rather than hallucinating a new inconsistent world.

This project focuses on Lyra-2 as a concrete world-model system. Lyra-2 supports custom camera trajectories, autoregressive video generation, and a sparse 3D cache that can be exported as a point cloud. These properties make it suitable for a memory-module study: we can generate controlled trajectories, inspect generated videos, and compare sparse-cache behavior under different memory settings.

Our main question is:

> Does Lyra-2's sparse 3D cache measurably affect multi-chunk camera-controlled generation?

To answer this, we first reproduce single-chunk forward and orbit generations, then construct a two-chunk orbit ablation where cache updates are enabled or disabled. The two-chunk setup is essential because the cache update occurs after a generated chunk; a one-chunk run cannot expose the effect of disabling cache updates on later generation.

## 2. Lyra-2 Memory Mechanism

Lyra-2 takes an input image, prompt, and camera trajectory, then generates a video autoregressively. In our experiments, each chunk contains 80 generated frames plus one conditioning frame. The relevant memory components are:

| Component | Data form | Write/update time | Read/retrieval time | Visualization |
| --- | --- | --- | --- | --- |
| Input/conditioning frame | RGB image and latent condition | Before generation | First chunk conditioning | input image / frame board |
| Camera trajectory | `trajectory.npz` with `w2c` and intrinsics | Before generation | Every chunk | trajectory metadata |
| Sparse 3D cache | depth-projected sparse colored points | After generated frames are processed | Later chunk conditioning/retrieval | exported PLY |
| Autoregressive history | generated video frames / latent context | During generation | Later chunk generation | generated video |

The key ablation flag is `--disable_cache_update`. In the Lyra-2 inference code, this flag prevents adding newly generated depth/pose observations into the sparse retrieval cache. Therefore, its effect should only become visible after at least one chunk has already been generated and the model begins a later chunk.

Relevant local code points:

- `lyra/Lyra-2/lyra_2/_src/inference/lyra2_custom_traj_inference.py`
- `lyra/Lyra-2/lyra_2/_src/inference/lyra2_ar_inference.py`
- `lyra/Lyra-2/lyra_2/_src/models/lyra2_model.py`

## 3. Experimental Setup

### 3.1 Environment and Reproducibility

All experiments were run in the AP0006 workspace with the prepared Python environment and downloaded Lyra model checkpoints. The UI workflow was converted into command-line launchers so that every run writes a stable result directory containing:

- `metadata.json`
- `manifest.json`
- `generation.log`
- input image
- `trajectory.npz`
- generated video
- exported sparse-cache PLY

The main launcher is:

```bash
experiments/lyra_memory/scripts/run_core_experiments.sh
```

The general runner is:

```bash
experiments/lyra_memory/scripts/run_cli_experiment.py
```

### 3.2 Scene and Prompt

We use Lyra-2's built-in pagoda sample:

```text
lyra/Lyra-2/assets/samples/02.png
```

The prompt describes a static oriental temple city and explicitly requests no object or environmental motion. This makes camera-induced changes easier to inspect because any non-camera motion or structural drift is undesirable.

Prompt file:

```text
experiments/lyra_memory/configs/pagoda_prompt.txt
```

### 3.3 Generation Parameters

Unless otherwise noted, runs use:

| Parameter | Value |
| --- | --- |
| Resolution | 832 x 480 |
| FPS | 16 |
| Seed | 1 |
| DMD fast inference | enabled |
| DA3 checkpoint | `checkpoints/recon/model.pt` |
| Sparse cache PLY export | enabled |
| Sparse cache max points | 200,000 |

### 3.4 Runs

We first run one-chunk sanity experiments:

| Run | Trajectory | Condition | Frames | Purpose |
| --- | --- | --- | --- | --- |
| M1 | forward | full memory | 81 | sanity baseline |
| M2 | forward | cache update disabled | 81 | one-chunk ablation check |
| M3 | orbit-left | full memory | 81 | orbit sanity baseline |
| M4 | orbit-left | cache update disabled | 81 | one-chunk orbit ablation check |

Then we run the report-quality multi-chunk experiment:

| Run | Trajectory | Condition | Frames | Purpose |
| --- | --- | --- | --- | --- |
| M7 | orbit-left | full memory | 161 | two-chunk memory baseline |
| M8 | orbit-left | cache update disabled | 161 | two-chunk no-cache ablation |

## 4. Results

### 4.1 One-Chunk Sanity Runs

All four one-chunk runs completed successfully. Each generated an 81-frame, 16 fps, 832 x 480 video and a Step-1 sparse-cache point cloud with 24,960 vertices.

However, the no-cache ablations did not change the generated artifacts:

| Pair | Video hash relation | PLY hash relation | Interpretation |
| --- | --- | --- | --- |
| M1 vs. M2 | identical | identical | no cache effect visible in one chunk |
| M3 vs. M4 | identical | identical | no cache effect visible in one chunk |

This is not a failure of the command-line pipeline. The flag was passed correctly, but a one-chunk run does not allow a cache update to affect later generation. We therefore treat M1-M4 as reproducibility and trajectory sanity checks rather than memory-ablation evidence.

Figure 1 shows the one-chunk forward and orbit trajectories.

![One-chunk forward and orbit sanity runs](figures/frame_boards/core_runs_contact_sheet.jpg)

### 4.2 Multi-Chunk Orbit Ablation

The two 10-second orbit runs both completed successfully:

| Run | Condition | Frames | Duration | Sparse-cache points |
| --- | --- | --- | --- | --- |
| M7 | full memory | 161 | 10.0625 s | 200,000 |
| M8 | cache update disabled | 161 | 10.0625 s | 24,960 |

The sparse-cache difference is large. M7 reaches the export cap of 200,000 points, while M8 remains at the initial 24,960 points. The M7 log also contains a direct cache-retrieval event during the second chunk:

```text
Sparse3DCache.retrieve(max_coverage): pre-covering pixels from temporally closest frame_id=80
```

This line is absent from M8. This supports the expected interpretation: the full-memory run writes new geometry after chunk 1 and retrieves it when generating chunk 2, while the no-cache run cannot accumulate the same spatial memory.

### 4.3 Video Difference Analysis

We compare the decoded M7 and M8 videos frame by frame using mean absolute pixel difference. The videos diverge mainly in the second chunk.

| Metric | Value |
| --- | --- |
| Frames compared | 161 |
| Nonzero-difference frames | 114 |
| First nonzero frame | 47 |
| Mean abs. diff, all frames | 7.2317 |
| Mean abs. diff, frames 0-80 | 1.3320 |
| Mean abs. diff, frames 81-160 | 13.2051 |
| Max per-frame mean abs. diff | 17.3561 at frame 160 |

Selected frame differences:

| Frame | Mean abs. difference |
| --- | --- |
| 0 | 0.0000 |
| 40 | 0.0000 |
| 80 | 4.6682 |
| 81 | 5.3759 |
| 100 | 10.9576 |
| 120 | 14.1275 |
| 140 | 16.0067 |
| 160 | 17.3561 |

Figure 2 visualizes the M7/M8 comparison. The first row is the full-memory run, the second row is the no-cache run, and the third row shows an amplified absolute-difference heatmap.

![Multi-chunk orbit full-memory vs no-cache comparison](figures/frame_boards/multichunk_orbit_m7_m8_diff_sheet.jpg)

The difference heatmap is nearly black at early frames and becomes much stronger after the first chunk boundary. This is consistent with the cache-ablation mechanism: the memory difference is expected to matter most after the model has had an opportunity to update and retrieve memory.

### 4.4 PC vs. GS Reconstruction

To complete the lab workflow, we reconstruct both M7 and M8 videos into Gaussian Splatting scenes. This produces `reconstructed_scene.ply` and `gs_trajectory.mp4` for each run.

| Run | Condition | Sparse PC points | GS points | GS / PC point ratio |
| --- | --- | ---: | ---: | ---: |
| M7 | full memory | 200,000 | 11,153,408 | 55.7670 |
| M8 | cache update disabled | 24,960 | 11,153,408 | 446.8513 |

The sparse PC and GS are different representations. The sparse PC is the retrieval-cache visualization exported during Lyra generation, whereas the GS is a dense scene reconstruction from the generated video using VIPE pose estimation, DA3 reconstruction, and Gaussian rendering. Both GS reconstructions have the same number of points because the reconstruction process samples the video with the same frame budget, but their PLY hashes differ.

Both GS render videos contain 161 frames at 16 fps and 832 x 480 resolution. Their hashes differ, and a decoded-frame comparison gives:

| Metric | Value |
| --- | --- |
| Mean abs. diff, all GS_Render frames | 11.8058 |
| Mean abs. diff, GS_Render frames 0-80 | 9.0822 |
| Mean abs. diff, GS_Render frames 81-160 | 14.5635 |
| Max per-frame mean abs. diff | 25.7719 |

Figure 3 shows the GS_Render comparison.

![GS_Render full-memory vs no-cache comparison](figures/frame_boards/gs_render_m7_m8_diff_sheet.jpg)

## 5. Discussion

The experiments show two important points.

First, memory ablations in autoregressive world models must be designed around chunk structure. A short one-chunk run can be misleading: even if the cache update is disabled, the current chunk may remain unchanged because the disabled update would only have affected future chunks. This explains why M1/M2 and M3/M4 are byte-identical despite different cache settings.

Second, the two-chunk orbit experiment provides concrete evidence that Lyra-2's sparse 3D cache participates in later generation. In M7, the model accumulates a much larger sparse cache and explicitly retrieves from frame 80 during the second chunk. In M8, disabling cache updates keeps the sparse cache small. The generated videos then diverge substantially in the second chunk.

Third, the GS reconstruction stage completes the full demo workflow. The sparse PC is a memory/cache visualization, while the GS is a downstream dense reconstruction. The M7/M8 GS_Render videos also differ, showing that generated-video differences propagate into reconstructed scene rendering. However, the primary memory evidence remains the sparse-cache point count difference and the cache-retrieval log, not the GS point count alone.

For the course requirement on memory-module analysis, this gives a compact story:

1. The sparse 3D cache is a concrete memory state.
2. It is updated after generated frames are processed.
3. It is retrieved during later chunk generation.
4. Disabling its update changes both the memory artifact and the generated video in multi-chunk settings.
5. The generated-video difference can also be visualized after GS reconstruction.

## 6. Limitations

This project is intentionally narrow. The current evidence is based on one scene, one prompt, one seed, and one orbit trajectory. The pixel-difference metric shows that outputs diverge, but it does not by itself prove that the full-memory result is always perceptually better. A stronger evaluation would include human preference, geometry-aware metrics, or multiple scenes with repeated trials.

The no-cache condition disables sparse-cache updates, but other forms of context may still remain in the model's autoregressive pipeline. Therefore, the ablation should be interpreted specifically as a sparse-cache update ablation, not as removal of all memory.

Finally, we did not include a new learned memory strategy. Instead, the main contribution is an analysis and controlled ablation of the existing memory mechanism. If time allows, a natural extension is to add a memory budget and compare recency-only cache retention with pose-aware retention.

## 7. Conclusion

We analyzed Lyra-2 as an interactive world model with explicit sparse 3D memory. Through command-line reproduction and controlled orbit trajectories, we found that one-chunk runs are insufficient for memory-ablation evaluation. A two-chunk orbit experiment reveals the intended memory effect: the full-memory run accumulates a dense sparse cache, retrieves from a previous chunk, and produces a video that diverges from the no-cache ablation primarily in the second chunk. We also reconstruct the generated videos into GS scenes, completing the PC-vs-GS workflow and showing that the downstream GS_Render outputs differ. This supports the conclusion that Lyra-2's sparse 3D cache is an active memory component for long-horizon interactive scene generation.

## References / Pointers

TODO: Replace this section with formal citations in the CVPR LaTeX version.

- Lyra repository and Lyra-2 codebase.
- AP0006 final project handout.
- Interactive World Model Lab Demo handout.
- Depth Anything / DA3 model used by the Lyra-2 reconstruction pipeline.

## Appendix: Reproducible Commands

One-chunk sanity runs:

```bash
cd /mnt/afs/L202500188/AP0006
experiments/lyra_memory/scripts/run_core_experiments.sh m1_forward_full
experiments/lyra_memory/scripts/run_core_experiments.sh m2_forward_no_cache
experiments/lyra_memory/scripts/run_core_experiments.sh m3_orbit_full
experiments/lyra_memory/scripts/run_core_experiments.sh m4_orbit_no_cache
```

Two-chunk orbit ablation:

```bash
cd /mnt/afs/L202500188/AP0006
experiments/lyra_memory/scripts/run_core_experiments.sh m7_orbit_full_10s
experiments/lyra_memory/scripts/run_core_experiments.sh m8_orbit_no_cache_10s
```

Main analysis artifacts:

```text
experiments/lyra_memory/notes/core_runs_check_2026-06-19.md
experiments/lyra_memory/notes/multichunk_orbit_check_2026-06-19.md
experiments/lyra_memory/notes/gs_reconstruction_check_2026-06-19.md
experiments/lyra_memory/final_report_materials.md
experiments/lyra_memory/metrics/core_run_integrity.csv
experiments/lyra_memory/metrics/multichunk_orbit_integrity.csv
experiments/lyra_memory/metrics/multichunk_orbit_frame_diffs.csv
experiments/lyra_memory/metrics/gs_reconstruction_m7_m8.csv
experiments/lyra_memory/metrics/gs_render_m7_m8_frame_diffs.csv
experiments/lyra_memory/metrics/final_results_summary.csv
experiments/lyra_memory/figures/frame_boards/core_runs_contact_sheet.jpg
experiments/lyra_memory/figures/frame_boards/multichunk_orbit_m7_m8_diff_sheet.jpg
experiments/lyra_memory/figures/frame_boards/gs_render_m7_m8_diff_sheet.jpg
```
