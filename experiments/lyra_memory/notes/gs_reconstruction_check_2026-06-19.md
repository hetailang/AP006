# GS Reconstruction Check - 2026-06-19

## Scope

Checked GS reconstruction outputs for:

- `M7_s1_orbit_full_memory_10s`
- `M8_s1_orbit_no_cache_10s`

## Output Completeness

Both runs contain a completed GS reconstruction directory:

- `videos/first_frame_gs_ours/.done`
- `videos/first_frame_gs_ours/reconstructed_scene.ply`
- `videos/first_frame_gs_ours/gs_trajectory.mp4`
- `videos/first_frame_gs_ours/cameras.npz`
- `videos/first_frame_gs_ours/vipe_predictions.npz`

Saved statistics and visualization:

- `experiments/lyra_memory/metrics/gs_reconstruction_m7_m8.csv`
- `experiments/lyra_memory/metrics/gs_render_m7_m8_frame_diffs.csv`
- `experiments/lyra_memory/figures/frame_boards/gs_render_m7_m8_diff_sheet.jpg`

## PC vs GS Statistics

| Run | Condition | Sparse PC points | GS points | GS / PC point ratio |
| --- | --- | ---: | ---: | ---: |
| M7 | full memory | 200000 | 11153408 | 55.7670 |
| M8 | no cache | 24960 | 11153408 | 446.8513 |

The sparse PC is the Step-1 retrieval-cache visualization, while the GS is the dense reconstructed scene produced by VIPE + DA3 + Gaussian reconstruction. The equal GS point count does not mean the scenes are identical: both `reconstructed_scene.ply` files have different SHA256 hashes.

## GS Render Statistics

Both GS render videos open successfully:

- frames: 161
- fps: 16
- resolution: 832x480
- duration: 10.0625 s

GS render hashes are different:

- M7 `gs_trajectory.mp4`: `07f06915cd051c33b7d3a3729a52d37f0bc883810267735475d8526b5b9b39b7`
- M8 `gs_trajectory.mp4`: `c73f4fadbab708f71d612221a87f686f7971dc7c37d9fca8cba8d4f1efb5735f`

Framewise M7-vs-M8 GS_Render comparison:

- frames compared: 161
- nonzero-difference frames: 161
- first nonzero frame: 0
- mean absolute difference over all frames: 11.8058
- mean absolute difference over frames 0-80: 9.0822
- mean absolute difference over frames 81-160: 14.5635
- maximum per-frame mean absolute difference: 25.7719

Selected frame differences:

- frame 0: 9.1675
- frame 40: 8.9802
- frame 80: 10.2731
- frame 81: 10.3861
- frame 100: 15.9348
- frame 120: 12.7217
- frame 140: 14.1025
- frame 160: 11.4075

## Interpretation

The GS reconstruction stage completes the workflow required by the demo: generated video -> PC -> GS -> GS_Render.

The sparse PC and GS represent different stages:

- PC is the sparse retrieval-cache point cloud exported during Lyra generation.
- GS is a dense scene reconstruction from the generated video using VIPE pose estimation, DA3 reconstruction, and Gaussian rendering.

For the final report, use:

- `multichunk_orbit_m7_m8_diff_sheet.jpg` to show generated-video memory effects.
- `gs_render_m7_m8_diff_sheet.jpg` to show that the downstream reconstructed GS renders also differ.

The most direct memory evidence remains the M7/M8 sparse-cache difference and the M7 cache-retrieval log. The GS results are best used as the required PC-vs-GS workflow completion and as supporting visualization.
