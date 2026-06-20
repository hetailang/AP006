#!/usr/bin/env python3
"""Run a Lyra-2 final-project experiment without the web UI."""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[3]
EXP_ROOT = ROOT / "experiments" / "lyra_memory"
RUNS_ROOT = EXP_ROOT / "runs"
LEDGER = EXP_ROOT / "configs" / "run_matrix.csv"
LYRA_ROOT = ROOT / "lyra" / "Lyra-2"

sys.path.insert(0, str(LYRA_ROOT))
import lyra2_demo_ui as ui  # noqa: E402


def resolve_path(value: str | Path, *, base: Path = ROOT) -> Path:
    path = Path(value)
    if path.is_absolute():
        return path
    candidate = base / path
    if candidate.exists():
        return candidate
    return LYRA_ROOT / path


def read_json(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def rel(path: Path | str) -> str:
    path = Path(path)
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def read_prompt(args: argparse.Namespace, image_path: Path, previous_metadata: dict[str, Any]) -> str:
    if args.prompt:
        return args.prompt.strip()
    if args.prompt_file:
        return resolve_path(args.prompt_file).read_text(encoding="utf-8", errors="replace").strip()
    if previous_metadata.get("prompt"):
        return str(previous_metadata["prompt"]).strip()
    txt_path = image_path.with_suffix(".txt")
    if txt_path.is_file():
        return txt_path.read_text(encoding="utf-8", errors="replace").strip()
    return ui.DEFAULT_PROMPT


def find_run_dir(label_or_path: str) -> Path:
    candidate = Path(label_or_path)
    if candidate.is_dir():
        return candidate.resolve()
    candidate = RUNS_ROOT / label_or_path
    if candidate.is_dir():
        return candidate.resolve()
    raise FileNotFoundError(f"previous run not found: {label_or_path}")


def artifact_path(run_dir: Path, manifest: dict[str, Any], key: str) -> Path | None:
    value = str(manifest.get("artifacts", {}).get(key, "")).strip()
    if not value:
        return None
    path = Path(value)
    if not path.is_absolute():
        path = ROOT / path
    return path if path.is_file() else None


def previous_artifacts(run_dir: Path) -> tuple[dict[str, Any], Path, Path, Path | None, list[Path], list[Path]]:
    manifest = read_json(run_dir / "manifest.json")
    metadata = read_json(run_dir / "metadata.json")

    video = artifact_path(run_dir, manifest, "primary_video")
    trajectory = artifact_path(run_dir, manifest, "trajectory")
    point_cloud = artifact_path(run_dir, manifest, "point_cloud")

    if video is None:
        video = Path(str(metadata.get("scene_full_video", "")))
    if trajectory is None:
        trajectory = Path(str(metadata.get("trajectory", "")))
    if point_cloud is None and metadata.get("scene_segment_pd_clouds"):
        for item in metadata["scene_segment_pd_clouds"]:
            candidate = Path(str(item))
            if candidate.is_file():
                point_cloud = candidate
                break

    if not video.is_file():
        raise FileNotFoundError(f"previous video not found for {run_dir}")
    if not trajectory.is_file():
        raise FileNotFoundError(f"previous trajectory not found for {run_dir}")

    segment_videos = [Path(str(item)) for item in metadata.get("scene_segment_videos", []) if Path(str(item)).is_file()]
    if not segment_videos:
        segment_videos = [video]
    point_clouds = [Path(str(item)) for item in metadata.get("scene_segment_pd_clouds", []) if Path(str(item)).is_file()]
    if not point_clouds and point_cloud is not None:
        point_clouds = [point_cloud]
    return metadata, video, trajectory, point_cloud, segment_videos, point_clouds


def copy_input_image(src: Path, dst: Path) -> Path:
    dst.parent.mkdir(parents=True, exist_ok=True)
    suffix = src.suffix.lower() if src.suffix.lower() in {".png", ".jpg", ".jpeg"} else ".png"
    target = dst.with_suffix(suffix)
    shutil.copy2(src, target)
    return target


def image_size(path: Path) -> tuple[int, int]:
    if ui.Image is None:
        raise RuntimeError("Pillow is required to read image dimensions.")
    with ui.Image.open(path) as image:
        return image.size


def orbit_360_loop_pose_sequence(num_frames: int, strength: float) -> list[np.ndarray]:
    """Full loop around the same target used by Lyra's built-in orbit preset."""
    t = np.linspace(0.0, 1.0, num_frames, dtype=np.float64)
    strength = max(0.05, float(strength))
    target = np.array([0.0, 0.0, 1.35], dtype=np.float64)
    radius = 1.35
    matrices: list[np.ndarray] = []
    for value in t:
        theta = math.pi + (2.0 * math.pi * strength * float(value))
        center = np.array(
            [radius * math.sin(theta), 0.0, radius + radius * math.cos(theta)],
            dtype=np.float64,
        )
        matrices.append(ui._camera_w2c(center, target))
    return matrices


def rotate_360_in_place_pose_sequence(num_frames: int, strength: float) -> list[np.ndarray]:
    """Full 360-degree yaw rotation from a fixed camera center."""
    t = np.linspace(0.0, 1.0, num_frames, dtype=np.float64)
    strength = max(0.05, float(strength))
    center = np.zeros(3, dtype=np.float64)
    matrices: list[np.ndarray] = []
    for value in t:
        yaw = 2.0 * math.pi * strength * float(value)
        forward, _, _ = ui._direction_vectors(yaw, 0.0)
        matrices.append(ui._camera_w2c(center, center + forward))
    return matrices


def write_experiment_trajectory(
    output_path: Path,
    *,
    width: int,
    height: int,
    num_frames: int,
    mode: str,
    preset: str,
    operations: str,
    strength: float,
    start_w2c: np.ndarray | None = None,
) -> list[str]:
    custom_presets = {
        "orbit_360_loop": orbit_360_loop_pose_sequence,
        "rotate_360_in_place": rotate_360_in_place_pose_sequence,
    }
    if mode == "preset" and preset in custom_presets:
        matrices = custom_presets[preset](num_frames, strength)
        matrices = ui._compose_trajectory_start(matrices, start_w2c)
        np.savez(
            output_path,
            w2c=np.stack(matrices, axis=0).astype(np.float32),
            intrinsics=ui._intrinsics(width, height, num_frames),
            image_height=np.array(height, dtype=np.int32),
            image_width=np.array(width, dtype=np.int32),
        )
        return [preset]
    return ui._write_trajectory(
        output_path,
        width=width,
        height=height,
        num_frames=num_frames,
        mode=mode,
        preset=preset,
        operations=operations,
        strength=strength,
        start_w2c=start_w2c,
    )


def append_ledger(row: dict[str, str]) -> None:
    fieldnames = [
        "run_label",
        "ui_run_id",
        "scene",
        "path",
        "condition",
        "continuation",
        "strength",
        "seed",
        "seconds",
        "fps",
        "status",
        "archived_dir",
        "primary_video",
        "point_cloud",
        "notes",
    ]
    existing = []
    if LEDGER.is_file():
        with LEDGER.open("r", newline="", encoding="utf-8") as f:
            existing = list(csv.DictReader(f))
    existing = [item for item in existing if item.get("run_label") != row["run_label"]]
    existing.append({key: row.get(key, "") for key in fieldnames})
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with LEDGER.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(existing)


def write_manifest(run_dir: Path, args: argparse.Namespace, metadata: dict[str, Any], status: str) -> None:
    artifacts = {
        "metadata": rel(run_dir / "metadata.json"),
        "generation_log": rel(run_dir / "generation.log"),
        "input_image": rel(metadata["image"]),
        "trajectory": rel(metadata["trajectory"]),
        "captions": rel(metadata["captions"]),
        "primary_video": rel(metadata["scene_full_video"]),
        "point_cloud": rel(metadata["scene_segment_pd_clouds"][-1]) if metadata.get("scene_segment_pd_clouds") else "",
    }
    manifest = {
        "run_label": args.label,
        "runner": "cli",
        "archived_at": datetime.now(timezone.utc).isoformat(),
        "scene": args.scene,
        "path": args.path_name,
        "condition": args.condition,
        "continuation": str(bool(args.continue_from_run)).lower(),
        "notes": args.notes,
        "metadata": metadata,
        "artifacts": artifacts,
    }
    (run_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    append_ledger(
        {
            "run_label": args.label,
            "ui_run_id": "cli",
            "scene": args.scene,
            "path": args.path_name,
            "condition": args.condition,
            "continuation": str(bool(args.continue_from_run)).lower(),
            "strength": str(args.strength),
            "seed": str(args.seed),
            "seconds": str(args.seconds),
            "fps": str(args.fps),
            "status": status,
            "archived_dir": rel(run_dir),
            "primary_video": Path(metadata["scene_full_video"]).name,
            "point_cloud": Path(metadata["scene_segment_pd_clouds"][-1]).name if metadata.get("scene_segment_pd_clouds") else "",
            "notes": args.notes,
        }
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--label", required=True, help="Stable run label under experiments/lyra_memory/runs")
    parser.add_argument("--image", default="lyra/Lyra-2/assets/samples/02.png", help="Input image path")
    parser.add_argument("--prompt", default="")
    parser.add_argument("--prompt-file", default="")
    parser.add_argument("--scene", default="")
    parser.add_argument("--path-name", default="")
    parser.add_argument("--condition", default="")
    parser.add_argument("--notes", default="")
    parser.add_argument("--continue-from-run", default="", help="Previous archived run label or directory")
    parser.add_argument("--trajectory-mode", choices=["preset", "keyboard"], default="preset")
    parser.add_argument("--preset", default="forward")
    parser.add_argument("--operations", default="")
    parser.add_argument("--strength", type=float, default=1.0)
    parser.add_argument("--seconds", type=float, default=5.0)
    parser.add_argument("--fps", type=int, default=16)
    parser.add_argument("--pose-scale", type=float, default=1.1)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--sampling-steps", type=int, default=35)
    parser.add_argument("--resolution", default="480,832")
    parser.add_argument("--experiment", default="lyra2")
    parser.add_argument("--checkpoint-dir", default="checkpoints/model")
    parser.add_argument("--da3-model-path-custom", default="checkpoints/recon/model.pt")
    parser.add_argument("--sparse-cache-max-points", type=int, default=200000)
    parser.add_argument("--num-retrieval-views", type=int, default=0)
    parser.add_argument("--da3-max-history-frames", type=int, default=0)
    parser.add_argument("--da3-frame-interval", type=int, default=0)
    parser.add_argument("--no-use-dmd", action="store_true")
    parser.add_argument("--no-export-sparse-cache-ply", action="store_true")
    parser.add_argument("--no-use-moge-scale", action="store_true")
    parser.add_argument("--disable-cache-update", action="store_true")
    parser.add_argument("--offload", action="store_true")
    parser.add_argument("--offload-da3-diffusion", action="store_true")
    parser.add_argument("--dry-run", action="store_true", help="Prepare files and print command, but do not run inference")
    parser.add_argument("--overwrite", action="store_true", help="Allow replacing an existing run directory")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    run_dir = RUNS_ROOT / args.label
    if run_dir.exists() and not args.overwrite:
        raise SystemExit(f"run directory already exists; use --overwrite only if intentional: {run_dir}")
    if run_dir.exists():
        shutil.rmtree(run_dir)
    input_dir = run_dir / "input"
    video_dir = run_dir / "videos"
    input_dir.mkdir(parents=True, exist_ok=True)
    video_dir.mkdir(parents=True, exist_ok=True)

    previous_metadata: dict[str, Any] = {}
    previous_video: Path | None = None
    previous_trajectory: Path | None = None
    previous_segments: list[Path] = []
    previous_clouds: list[Path] = []
    start_w2c = None

    if args.continue_from_run:
        prev_dir = find_run_dir(args.continue_from_run)
        previous_metadata, previous_video, previous_trajectory, _cloud, previous_segments, previous_clouds = previous_artifacts(prev_dir)
        image_path = input_dir / "first_frame.png"
        ui._extract_last_video_frame(previous_video, image_path)
        previous_pose_scale = float(previous_metadata.get("pose_scale", args.pose_scale))
        start_w2c = ui._last_w2c_for_continuation(
            previous_trajectory,
            previous_pose_scale=previous_pose_scale,
            current_pose_scale=args.pose_scale,
        )
    else:
        image_path = copy_input_image(resolve_path(args.image), input_dir / "first_frame.png")

    prompt = read_prompt(args, image_path, previous_metadata)
    width, height = image_size(image_path)
    num_frames = ui._frames_for_seconds(args.seconds, args.fps)
    trajectory_path = input_dir / "trajectory.npz"
    captions_path = input_dir / "captions.json"
    used_ops = write_experiment_trajectory(
        trajectory_path,
        width=width,
        height=height,
        num_frames=num_frames,
        mode=args.trajectory_mode,
        preset=args.preset,
        operations=args.operations,
        strength=args.strength,
        start_w2c=start_w2c,
    )
    ui._write_captions(captions_path, prompt, num_frames)

    segment_video = video_dir / f"{image_path.stem}.mp4"
    point_cloud = video_dir / f"{image_path.stem}_step1_sparse_cache.ply"
    ar_sequence = video_dir / ui.AR_SEQUENCE_VIDEO_NAME
    scene_segment_videos = [str(path) for path in previous_segments] + [str(segment_video)]
    scene_segment_clouds = [str(path) for path in previous_clouds]
    if not args.no_export_sparse_cache_ply:
        scene_segment_clouds.append(str(point_cloud))

    command = [
        sys.executable,
        "-m",
        "lyra_2._src.inference.lyra2_custom_traj_inference",
        "--input_image_path",
        str(image_path),
        "--trajectory_path",
        str(trajectory_path),
        "--captions_path",
        str(captions_path),
        "--prompt",
        prompt,
        "--experiment",
        args.experiment,
        "--checkpoint_dir",
        args.checkpoint_dir,
        "--output_path",
        str(video_dir),
        "--num_frames",
        str(num_frames),
        "--fps",
        str(args.fps),
        "--resolution",
        args.resolution,
        "--pose_scale",
        str(args.pose_scale),
        "--seed",
        str(args.seed),
        "--num_sampling_step",
        str(args.sampling_steps),
        "--num_samples",
        "1",
        "--da3_model_path_custom",
        args.da3_model_path_custom,
    ]
    if not args.no_use_dmd:
        command.append("--use_dmd")
    if not args.no_export_sparse_cache_ply:
        command += ["--export_sparse_cache_ply", "--sparse_cache_max_points", str(args.sparse_cache_max_points)]
    if args.no_use_moge_scale:
        command.append("--no-use_moge_scale")
    if args.disable_cache_update:
        command.append("--disable_cache_update")
    if args.num_retrieval_views > 0:
        command += ["--num_retrieval_views", str(args.num_retrieval_views)]
    if args.da3_max_history_frames > 0:
        command += ["--da3_max_history_frames", str(args.da3_max_history_frames)]
    if args.da3_frame_interval > 0:
        command += ["--da3_frame_interval", str(args.da3_frame_interval)]
    if args.offload:
        command.append("--offload")
    if args.offload_da3_diffusion:
        command.append("--offload_da3_diffusion")

    metadata = {
        "run_label": args.label,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "image": str(image_path),
        "prompt": prompt,
        "fps": args.fps,
        "seconds_requested": args.seconds,
        "num_frames": num_frames,
        "trajectory_mode": args.trajectory_mode,
        "preset": args.preset,
        "operations": used_ops,
        "strength": args.strength,
        "trajectory": str(trajectory_path),
        "captions": str(captions_path),
        "pose_scale": args.pose_scale,
        "seed": args.seed,
        "sampling_steps": args.sampling_steps,
        "resolution": args.resolution,
        "continuation": bool(args.continue_from_run),
        "continue_from_run": args.continue_from_run,
        "continuation_base_video": str(previous_video) if previous_video else "",
        "continuation_base_trajectory": str(previous_trajectory) if previous_trajectory else "",
        "autoregressive_video": str(ar_sequence) if args.continue_from_run else "",
        "scene_id": str(previous_metadata.get("scene_id") or args.label),
        "scene_segment_index": len(scene_segment_videos),
        "scene_segment_videos": scene_segment_videos,
        "scene_segment_pd_clouds": scene_segment_clouds,
        "scene_full_video": str(ar_sequence if args.continue_from_run else segment_video),
        "command": command,
        "disable_cache_update": args.disable_cache_update,
        "num_retrieval_views": args.num_retrieval_views,
        "da3_max_history_frames": args.da3_max_history_frames,
    }
    (run_dir / "metadata.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")

    log_path = run_dir / "generation.log"
    with log_path.open("w", encoding="utf-8", errors="replace") as log:
        log.write("[cli] command:\n")
        log.write(" ".join(command) + "\n")
        log.flush()
        print(" ".join(command))
        if args.dry_run:
            metadata["returncode"] = None
            metadata["status"] = "dry_run"
            (run_dir / "metadata.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
            write_manifest(run_dir, args, metadata, "dry_run")
            return 0

        env = os.environ.copy()
        env["PYTHONPATH"] = str(LYRA_ROOT) + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
        proc = subprocess.Popen(command, cwd=str(LYRA_ROOT), env=env, stdout=log, stderr=subprocess.STDOUT, text=True)
        returncode = proc.wait()

    metadata["returncode"] = returncode
    metadata["ended_at"] = datetime.now(timezone.utc).isoformat()
    if returncode == 0 and args.continue_from_run:
        ui._concat_videos_cv2([Path(path) for path in scene_segment_videos], ar_sequence, fps=args.fps)
    status = "completed" if returncode == 0 else "failed"
    metadata["status"] = status
    (run_dir / "metadata.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    write_manifest(run_dir, args, metadata, status)
    return returncode


if __name__ == "__main__":
    raise SystemExit(main())
