# Core Run Integrity Check - 2026-06-19

## Scope

Checked four CLI runs:

- `M1_s1_forward_full_memory`
- `M2_s1_forward_no_cache`
- `M3_s1_orbit_full_memory`
- `M4_s1_orbit_no_cache`

## Integrity Result

All four runs completed successfully:

- `metadata.json` exists.
- `manifest.json` exists.
- `generation.log` ends with `Done.`
- `first_frame.mp4` exists.
- `first_frame_step1_sparse_cache.ply` exists.
- Each video opens with OpenCV as 81 frames, 16 fps, 832x480, 5.0625 s.
- Each Step-1 sparse cache PLY reports 24960 vertices.

Generated visual check:

- `experiments/lyra_memory/figures/frame_boards/core_runs_contact_sheet.jpg`

## Important Finding

The no-cache ablation did not change the generated artifacts in these one-chunk runs.

Exact hash matches:

- `M1_s1_forward_full_memory` video equals `M2_s1_forward_no_cache` video.
- `M1_s1_forward_full_memory` PLY equals `M2_s1_forward_no_cache` PLY.
- `M3_s1_orbit_full_memory` video equals `M4_s1_orbit_no_cache` video.
- `M3_s1_orbit_full_memory` PLY equals `M4_s1_orbit_no_cache` PLY.

This means M1-M4 are valid as successful generation and trajectory demonstrations, but they should not be used as evidence for full-memory vs no-cache differences.

## Root-Cause Interpretation

The command flag was passed correctly:

- M2 and M4 metadata contain `disable_cache_update=true`.
- M2 and M4 logs include `--disable_cache_update`.

The likely reason the outputs are identical is that each run generated only one AR chunk: 81 frames means 1 conditioning frame plus 80 generated frames. In the code, `disable_cache_update` gates the cache update after a generated chunk is processed. With only one generated chunk, suppressing the update cannot influence the already-generated chunk.

Relevant local code points:

- `lyra/Lyra-2/lyra_2/_src/inference/lyra2_ar_inference.py`: cache update is guarded by `if not getattr(self.args, "disable_cache_update", False)`.
- `lyra/Lyra-2/lyra_2/_src/inference/lyra2_custom_traj_inference.py`: these runs call `run_lyra2_sample(...)` once for 81 frames.

## Recommendation

For report-quality memory ablation, rerun at least one forward pair and one orbit pair with multi-chunk generation, e.g. `--seconds 10` at 16 fps. That should request 161 frames, giving two AR chunks so the cache update from chunk 1 can influence chunk 2 in the full-memory condition but not in the no-cache condition.

Keep M1-M4 as:

- environment/reproducibility evidence,
- trajectory demonstration evidence,
- presentation visuals for forward vs orbit behavior.

Do not present M2/M4 as showing a no-cache degradation.
