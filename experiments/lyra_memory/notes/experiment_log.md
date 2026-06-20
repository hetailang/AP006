# Experiment Log

## 2026-06-18

### S0 Smoke: Forward Full Memory

- UI run: `20260618-104727-149c7f`
- Purpose: verify that the Lyra-2 UI, local model checkpoints, DA3, MoGe, DMD LoRA, video generation, and Step-1 sparse cache export work end to end.
- Result: completed successfully.
- Outputs:
  - `first_frame.mp4`
  - `first_frame_step1_sparse_cache.ply`
- Notes:
  - Initial apparent stall was not caused by TransformerEngine FP8 `_extra_state` warnings.
  - The slow section was DA3 loading from `depth-anything/DA3NESTED-GIANT-LARGE-1.1`.
  - UI backend has been patched to pass `--da3_model_path_custom checkpoints/recon/model.pt` for future non-worker generation jobs.
  - Treat this run as environment validation, not as final experimental evidence.

