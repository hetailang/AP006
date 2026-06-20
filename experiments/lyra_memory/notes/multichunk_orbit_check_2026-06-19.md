# Multi-Chunk Orbit Check - 2026-06-19

## Scope

Checked the two 10-second orbit runs:

- `M7_s1_orbit_full_memory_10s`
- `M8_s1_orbit_no_cache_10s`

## Integrity Result

Both runs completed successfully:

- `status=completed`
- `returncode=0`
- `preset=orbit_left`
- `num_frames=161`
- video: 161 frames, 16 fps, 832x480, 10.0625 s
- `generation.log` ends with `Done.`

Saved analysis artifacts:

- `experiments/lyra_memory/metrics/multichunk_orbit_integrity.csv`
- `experiments/lyra_memory/metrics/multichunk_orbit_frame_diffs.csv`
- `experiments/lyra_memory/figures/frame_boards/multichunk_orbit_m7_m8_diff_sheet.jpg`

## Cache Evidence

The multi-chunk setup exposed a real difference between full-memory and no-cache:

- M7 full-memory sparse cache PLY: 200000 points
- M8 no-cache sparse cache PLY: 24960 points

The video hashes are different, and the PLY hashes are different.

M7 log contains cache retrieval during the second chunk:

```text
Sparse3DCache.retrieve(max_coverage): pre-covering pixels from temporally closest frame_id=80
```

M8 was run with `--disable_cache_update`; its log does not contain the same retrieval line and its final sparse cache stays at the initial 24960-point size.

## Video Difference

Framewise M7-vs-M8 decoded-video comparison:

- compared frames: 161
- nonzero-difference frames: 114
- first nonzero frame: 47
- mean absolute difference over all frames: 7.2317
- mean absolute difference over frames 0-80: 1.3320
- mean absolute difference over frames 81-160: 13.2051
- max per-frame mean absolute difference: 17.3561 at frame 160

Selected frame mean absolute differences:

- frame 0: 0.0000
- frame 40: 0.0000
- frame 80: 4.6682
- frame 81: 5.3759
- frame 100: 10.9576
- frame 120: 14.1275
- frame 140: 16.0067
- frame 160: 17.3561

## Interpretation

Unlike the 5-second one-chunk M1-M4 runs, this 10-second orbit pair is valid evidence for memory/cache effects. The full-memory run accumulates and retrieves a much denser sparse 3D cache before the second chunk, while the no-cache run does not. The decoded videos diverge increasingly in the second chunk, matching the expected behavior of a multi-chunk memory ablation.

For the final presentation/report, use M7/M8 instead of M3/M4 when discussing full-memory vs no-cache behavior.
