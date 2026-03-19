#!/usr/bin/env python3
"""
Extract frames from a video file or YouTube URL for style analysis.

Usage:
  python extract_frames.py <video_path_or_url> <output_dir> [--skip-start SECONDS] [--num-frames NUM]

Outputs JPEG frames at evenly-spaced intervals into <output_dir>/frames/.
Also outputs a metadata JSON file with frame timestamps and video info.
"""

import sys
import os
import json
import subprocess
import re
import shutil
import tempfile
from pathlib import Path


def is_url(s):
    return s.startswith("http://") or s.startswith("https://")


def find_executable(name):
    """Find an executable on PATH."""
    result = shutil.which(name)
    if result:
        return result
    # Try common Windows locations
    common_paths = [
        os.path.expanduser(f"~/AppData/Local/Programs/{name}/{name}.exe"),
        os.path.expanduser(f"~/AppData/Local/Microsoft/WinGet/Links/{name}.exe"),
    ]
    for p in common_paths:
        if os.path.isfile(p):
            return p
    return None


def download_video(url, output_dir):
    """Download video from YouTube URL using yt-dlp."""
    yt_dlp = find_executable("yt-dlp")
    if not yt_dlp:
        print("ERROR: yt-dlp not found. Install with: pip install yt-dlp", file=sys.stderr)
        sys.exit(1)

    output_path = os.path.join(output_dir, "downloaded_video.mp4")

    print(f"Downloading video from URL...")
    cmd = [
        yt_dlp,
        "-f", "bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[height<=720][ext=mp4]/best",
        "--merge-output-format", "mp4",
        "-o", output_path,
        "--no-playlist",
        "--quiet",
        "--progress",
        url
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        # Try simpler format selection
        cmd = [
            yt_dlp,
            "-f", "best[height<=720]",
            "-o", output_path,
            "--no-playlist",
            "--quiet",
            "--progress",
            url
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"ERROR: Failed to download video: {result.stderr}", file=sys.stderr)
            sys.exit(1)

    # yt-dlp might add extension, find the actual file
    if os.path.isfile(output_path):
        return output_path

    # Check for files with similar names
    for f in os.listdir(output_dir):
        if f.startswith("downloaded_video"):
            return os.path.join(output_dir, f)

    print("ERROR: Download completed but file not found", file=sys.stderr)
    sys.exit(1)


def get_video_info(video_path):
    """Get video duration and resolution using ffprobe."""
    ffprobe = find_executable("ffprobe")
    if not ffprobe:
        ffprobe = "ffprobe"

    cmd = [
        ffprobe, "-v", "quiet",
        "-print_format", "json",
        "-show_format", "-show_streams",
        video_path
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"WARNING: ffprobe failed, using defaults", file=sys.stderr)
        return {"duration": 300, "width": 1280, "height": 720}

    info = json.loads(result.stdout)

    duration = float(info.get("format", {}).get("duration", 300))
    width = 1280
    height = 720

    for stream in info.get("streams", []):
        if stream.get("codec_type") == "video":
            width = int(stream.get("width", 1280))
            height = int(stream.get("height", 720))
            if "duration" in stream:
                duration = float(stream["duration"])
            break

    return {"duration": duration, "width": width, "height": height}


def extract_frames(video_path, output_dir, skip_start=10, num_frames=12):
    """Extract evenly-spaced frames from the video."""
    ffmpeg = find_executable("ffmpeg")
    if not ffmpeg:
        ffmpeg = "ffmpeg"

    frames_dir = os.path.join(output_dir, "frames")
    os.makedirs(frames_dir, exist_ok=True)

    info = get_video_info(video_path)
    duration = info["duration"]

    # Calculate timestamps, skipping the start
    usable_duration = duration - skip_start
    if usable_duration <= 0:
        skip_start = 0
        usable_duration = duration

    interval = usable_duration / (num_frames + 1)
    timestamps = [skip_start + interval * (i + 1) for i in range(num_frames)]

    # Ensure we don't exceed duration
    timestamps = [t for t in timestamps if t < duration - 1]

    print(f"Video duration: {duration:.1f}s")
    print(f"Skipping first {skip_start}s")
    print(f"Extracting {len(timestamps)} frames...")

    extracted = []
    for i, ts in enumerate(timestamps):
        frame_path = os.path.join(frames_dir, f"frame_{i+1:02d}_{int(ts)}s.jpg")
        cmd = [
            ffmpeg, "-y",
            "-ss", str(ts),
            "-i", video_path,
            "-vframes", "1",
            "-q:v", "2",
            frame_path
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0 and os.path.isfile(frame_path):
            extracted.append({
                "path": frame_path,
                "timestamp": round(ts, 1),
                "index": i + 1
            })
            print(f"  Frame {i+1}/{len(timestamps)} at {ts:.1f}s")
        else:
            print(f"  WARNING: Failed to extract frame at {ts:.1f}s")

    # Save metadata
    metadata = {
        "video_path": video_path,
        "video_info": info,
        "skip_start": skip_start,
        "num_frames_requested": num_frames,
        "frames": extracted
    }

    metadata_path = os.path.join(output_dir, "extraction_metadata.json")
    with open(metadata_path, "w") as f:
        json.dump(metadata, f, indent=2)

    print(f"\nExtracted {len(extracted)} frames to {frames_dir}")
    print(f"Metadata saved to {metadata_path}")

    return metadata


def main():
    if len(sys.argv) < 3:
        print("Usage: python extract_frames.py <video_path_or_url> <output_dir> [--skip-start SECONDS] [--num-frames NUM]")
        sys.exit(1)

    source = sys.argv[1]
    output_dir = sys.argv[2]

    # Parse optional args
    skip_start = 10
    num_frames = 12

    i = 3
    while i < len(sys.argv):
        if sys.argv[i] == "--skip-start" and i + 1 < len(sys.argv):
            skip_start = int(sys.argv[i + 1])
            i += 2
        elif sys.argv[i] == "--num-frames" and i + 1 < len(sys.argv):
            num_frames = int(sys.argv[i + 1])
            i += 2
        else:
            i += 1

    os.makedirs(output_dir, exist_ok=True)

    # Download if URL
    if is_url(source):
        video_path = download_video(source, output_dir)
    else:
        video_path = source
        if not os.path.isfile(video_path):
            print(f"ERROR: File not found: {video_path}", file=sys.stderr)
            sys.exit(1)

    # Extract frames
    metadata = extract_frames(video_path, output_dir, skip_start, num_frames)

    # Output final JSON
    print(json.dumps(metadata, indent=2))


if __name__ == "__main__":
    main()
