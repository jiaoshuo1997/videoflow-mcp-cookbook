#!/usr/bin/env python3
"""Deterministic FFmpeg scene-cut detection and shot interval exporter.

Outputs a JSON list of shot intervals ({shot_id, start_sec, end_sec, duration_sec})
that can be fed into a video-to-prompt pipeline.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path


def probe_duration(video_path: Path) -> float:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(video_path),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return float(result.stdout.strip())


def detect_cuts(video_path: Path, threshold: float) -> list[float]:
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-i",
        str(video_path),
        "-vf",
        f"select='gt(scene,{threshold})',showinfo",
        "-vsync",
        "vfr",
        "-f",
        "null",
        "-",
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise RuntimeError(f"ffmpeg failed ({result.returncode}): {result.stderr[-400:]}")
    return [float(m) for m in re.findall(r"pts_time:([0-9]+(?:\.[0-9]+)?)", result.stderr)]


def build_shots(cuts: list[float], duration: float, min_gap: float) -> list[dict[str, float | int]]:
    boundaries = [0.0]
    for t in sorted(cuts):
        if t - boundaries[-1] >= min_gap and duration - t >= min_gap:
            boundaries.append(round(t, 2))
    boundaries.append(round(duration, 2))

    shots: list[dict[str, float | int]] = []
    for idx in range(len(boundaries) - 1):
        start_sec = boundaries[idx]
        end_sec = boundaries[idx + 1]
        shots.append(
            {
                "shot_id": idx + 1,
                "start_sec": start_sec,
                "end_sec": end_sec,
                "duration_sec": round(end_sec - start_sec, 2),
            }
        )
    return shots


def main() -> None:
    parser = argparse.ArgumentParser(description="Split a video into shot intervals using FFmpeg.")
    parser.add_argument("video", type=Path, help="Path to local video file (MP4/MOV/WebM).")
    parser.add_argument("--threshold", type=float, default=0.32, help="FFmpeg scene threshold (default: 0.32).")
    parser.add_argument("--min-gap", type=float, default=0.6, help="Minimum shot duration in seconds (default: 0.6).")
    parser.add_argument("--out", type=Path, default=None, help="Optional path to write JSON output.")
    args = parser.parse_args()

    duration = probe_duration(args.video)
    cuts = detect_cuts(args.video, args.threshold)
    payload = {
        "source": args.video.name,
        "duration_sec": round(duration, 2),
        "threshold": args.threshold,
        "min_gap": args.min_gap,
        "shots": build_shots(cuts, duration, args.min_gap),
    }
    text = json.dumps(payload, ensure_ascii=False, indent=2)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
        print(f"Wrote {len(payload['shots'])} shots to {args.out}")
    else:
        print(text)


if __name__ == "__main__":
    main()
