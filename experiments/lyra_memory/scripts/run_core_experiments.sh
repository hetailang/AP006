#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/../../.."

PY=".venv/bin/python"
RUNNER="experiments/lyra_memory/scripts/run_cli_experiment.py"
IMAGE="lyra/Lyra-2/assets/samples/02.png"
PROMPT_FILE="experiments/lyra_memory/configs/pagoda_prompt.txt"

COMMON_ARGS=(
  --image "$IMAGE"
  --prompt-file "$PROMPT_FILE"
  --scene S1_pagoda_sample
  --seconds 5
  --fps 16
  --seed 1
  --strength 1.0
)

case "${1:-}" in
  m1_forward_full)
    "$PY" "$RUNNER" \
      --label M1_s1_forward_full_memory \
      --path-name R1_forward \
      --condition C0_full_memory \
      --preset forward \
      --notes "Formal forward baseline with default Lyra memory/cache." \
      "${COMMON_ARGS[@]}"
    ;;
  m2_forward_no_cache)
    "$PY" "$RUNNER" \
      --label M2_s1_forward_no_cache \
      --path-name R1_forward \
      --condition C1_disable_cache_update \
      --preset forward \
      --disable-cache-update \
      --notes "Forward ablation with retrieval cache updates disabled." \
      "${COMMON_ARGS[@]}"
    ;;
  m3_orbit_full)
    "$PY" "$RUNNER" \
      --label M3_s1_orbit_full_memory \
      --path-name R3_orbit \
      --condition C0_full_memory \
      --preset orbit_left \
      --notes "Orbit/revisit baseline with default Lyra memory/cache." \
      "${COMMON_ARGS[@]}"
    ;;
  m4_orbit_no_cache)
    "$PY" "$RUNNER" \
      --label M4_s1_orbit_no_cache \
      --path-name R3_orbit \
      --condition C1_disable_cache_update \
      --preset orbit_left \
      --disable-cache-update \
      --notes "Orbit/revisit ablation with retrieval cache updates disabled." \
      "${COMMON_ARGS[@]}"
    ;;
  m7_orbit_full_10s)
    "$PY" "$RUNNER" \
      --label M7_s1_orbit_full_memory_10s \
      --path-name R3_orbit_10s \
      --condition C0_full_memory \
      --preset orbit_left \
      --notes "Two-chunk orbit/revisit baseline with default Lyra memory/cache." \
      "${COMMON_ARGS[@]}" \
      --seconds 10
    ;;
  m8_orbit_no_cache_10s)
    "$PY" "$RUNNER" \
      --label M8_s1_orbit_no_cache_10s \
      --path-name R3_orbit_10s \
      --condition C1_disable_cache_update \
      --preset orbit_left \
      --disable-cache-update \
      --notes "Two-chunk orbit/revisit ablation with retrieval cache updates disabled." \
      "${COMMON_ARGS[@]}" \
      --seconds 10
    ;;
  m9_loop_full_20s)
    "$PY" "$RUNNER" \
      --label M9_s1_rotate360_full_memory_20s \
      --path-name R4_rotate360_in_place_20s \
      --condition C0_full_memory \
      --preset rotate_360_in_place \
      --notes "Four-chunk in-place 360-degree rotation baseline with default Lyra memory/cache." \
      "${COMMON_ARGS[@]}" \
      --seconds 20
    ;;
  m10_loop_no_cache_20s)
    "$PY" "$RUNNER" \
      --label M10_s1_rotate360_no_cache_20s \
      --path-name R4_rotate360_in_place_20s \
      --condition C1_disable_cache_update \
      --preset rotate_360_in_place \
      --disable-cache-update \
      --notes "Four-chunk in-place 360-degree rotation ablation with retrieval cache updates disabled." \
      "${COMMON_ARGS[@]}" \
      --seconds 20
    ;;
  m1_forward_full_seg2)
    "$PY" "$RUNNER" \
      --label M1_s1_forward_full_memory_seg2 \
      --continue-from-run M1_s1_forward_full_memory \
      --path-name R1_forward_continued \
      --condition C0_full_memory \
      --preset forward \
      --notes "Second AR segment continuing from M1 baseline." \
      "${COMMON_ARGS[@]}"
    ;;
  *)
    cat <<'USAGE'
Usage:
  experiments/lyra_memory/scripts/run_core_experiments.sh m1_forward_full
  experiments/lyra_memory/scripts/run_core_experiments.sh m2_forward_no_cache
  experiments/lyra_memory/scripts/run_core_experiments.sh m3_orbit_full
  experiments/lyra_memory/scripts/run_core_experiments.sh m4_orbit_no_cache
  experiments/lyra_memory/scripts/run_core_experiments.sh m7_orbit_full_10s
  experiments/lyra_memory/scripts/run_core_experiments.sh m8_orbit_no_cache_10s
  experiments/lyra_memory/scripts/run_core_experiments.sh m9_loop_full_20s
  experiments/lyra_memory/scripts/run_core_experiments.sh m10_loop_no_cache_20s
  experiments/lyra_memory/scripts/run_core_experiments.sh m1_forward_full_seg2

Run one experiment at a time. Each run writes to:
  experiments/lyra_memory/runs/<label>

The runner also updates:
  experiments/lyra_memory/configs/run_matrix.csv
USAGE
    exit 2
    ;;
esac
