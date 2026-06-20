#!/usr/bin/env python3
"""Archive a Lyra-2 UI run into the final-project experiment workspace."""

from __future__ import annotations

import argparse
import csv
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
LYRA_RUNS = ROOT / "lyra" / "Lyra-2" / "outputs" / "ui_runs"
EXP_ROOT = ROOT / "experiments" / "lyra_memory"
LEDGER = EXP_ROOT / "configs" / "run_matrix.csv"


def copy_file(src: Path, dst: Path) -> str:
    if not src.is_file():
        return ""
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    return str(dst.relative_to(ROOT))


def find_first(paths: list[Path]) -> Path | None:
    for path in paths:
        if path.is_file():
            return path
    return None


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


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True, help="UI run id under lyra/Lyra-2/outputs/ui_runs")
    parser.add_argument("--label", required=True, help="Stable archive label, e.g. M1_s1_forward_full_memory")
    parser.add_argument("--scene", required=True)
    parser.add_argument("--path", required=True)
    parser.add_argument("--condition", required=True)
    parser.add_argument("--continuation", default="")
    parser.add_argument("--notes", default="")
    args = parser.parse_args()

    src_run = LYRA_RUNS / args.run_id
    if not src_run.is_dir():
        raise SystemExit(f"UI run not found: {src_run}")

    metadata_path = src_run / "metadata.json"
    metadata = json.loads(metadata_path.read_text(encoding="utf-8")) if metadata_path.is_file() else {}

    dst_run = EXP_ROOT / "runs" / args.label
    dst_run.mkdir(parents=True, exist_ok=True)

    copied = {
        "metadata": copy_file(metadata_path, dst_run / "metadata.json"),
        "generation_log": copy_file(src_run / "generation.log", dst_run / "generation.log"),
        "input_image": copy_file(Path(metadata.get("image", "")), dst_run / "input" / "first_frame.png"),
        "trajectory": copy_file(Path(metadata.get("trajectory", "")), dst_run / "input" / "trajectory.npz"),
        "captions": copy_file(Path(metadata.get("captions", "")), dst_run / "input" / "captions.json"),
    }

    videos_dir = src_run / "videos"
    primary_video = find_first([Path(metadata.get("scene_full_video", "")), videos_dir / "first_frame.mp4"])
    point_cloud = find_first([Path(p) for p in metadata.get("scene_segment_pd_clouds", [])] + list(videos_dir.glob("*sparse_cache*.ply")))

    copied["primary_video"] = copy_file(primary_video, dst_run / "videos" / primary_video.name) if primary_video else ""
    copied["point_cloud"] = copy_file(point_cloud, dst_run / "videos" / point_cloud.name) if point_cloud else ""

    manifest = {
        "run_label": args.label,
        "ui_run_id": args.run_id,
        "archived_at": datetime.now(timezone.utc).isoformat(),
        "scene": args.scene,
        "path": args.path,
        "condition": args.condition,
        "continuation": args.continuation,
        "notes": args.notes,
        "source_run_dir": str(src_run),
        "metadata": metadata,
        "artifacts": copied,
    }
    (dst_run / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    append_ledger(
        {
            "run_label": args.label,
            "ui_run_id": args.run_id,
            "scene": args.scene,
            "path": args.path,
            "condition": args.condition,
            "continuation": args.continuation,
            "strength": str(metadata.get("strength", "")),
            "seed": "1",
            "seconds": str(metadata.get("seconds_requested", "")),
            "fps": str(metadata.get("fps", "")),
            "status": "completed",
            "archived_dir": str(dst_run.relative_to(ROOT)),
            "primary_video": Path(copied["primary_video"]).name if copied["primary_video"] else "",
            "point_cloud": Path(copied["point_cloud"]).name if copied["point_cloud"] else "",
            "notes": args.notes,
        }
    )
    print(f"Archived {args.run_id} -> {dst_run}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

