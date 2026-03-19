"""
YouTube Shorts Asset Generator v3.0 - Audio-First Pipeline

Architecture:
  Phase 1:  Generate per-segment TTS audio (sequential) -> get actual durations
  Phase 1B: Generate background music via FFmpeg synthetic audio
  Phase 2:  Update storyboard with actual audio-driven segment durations
  Phase 2B: Download Giphy GIFs and stickers (if storyboard uses Giphy features)
  Phase 3:  Generate visuals in parallel (Veo video clips + Gemini images + thumbnail)
  Phase 3B: Generate transition sound effects
  Phase 4:  Generate per-segment captions with accurate timing (WhisperX or proportional)
  Phase 5:  Concatenate per-segment audio into full voiceover (for reference)
  Phase 6:  Update storyboard JSON with all asset filenames and durations

This ensures each visual segment is exactly as long as its narration +
a small padding gap, so no scene ever changes while audio is still playing.

Usage:
  python generate_assets.py <storyboard.json> <remotion-project-dir> [--dry-run]
"""

import json
import sys
import os
import time
import shutil
import subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed


def _load_claude_env():
    """Load environment variables from ~/.claude/.env if not already set."""
    env_path = Path.home() / ".claude" / ".env"
    if not env_path.exists():
        return
    try:
        for line in env_path.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            key, value = key.strip(), value.strip()
            if key not in os.environ:
                os.environ[key] = value
    except Exception:
        pass


_load_claude_env()

# Add scripts directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from veo_client import VeoClient
from image_client import GeminiImageClient
from tts_client import TTSClient
from caption_generator import (
    generate_captions,
    generate_captions_proportional,
    generate_captions_whisper_segment,
    _ensure_whisper_installed,
)
from sfx_client import SFXClient
from giphy_client import GiphyClient


# --- Ken Burns preset rotation for fallback variety ---
FALLBACK_KB_PRESETS = [
    "zoom-in-slow", "pan-left", "zoom-out-slow", "pan-right",
    "zoom-in-top-left", "zoom-out-center", "pan-up", "drift-diagonal",
    "pan-down", "zoom-in-bottom-right",
]


def _normalize_audio_lufs(audio_path: Path, target_lufs: float = -14.0) -> Path:
    """
    Normalize an audio file to a target LUFS level using FFmpeg two-pass loudnorm.
    Target: -14 LUFS (YouTube standard).
    Gracefully skips if FFmpeg is unavailable.
    Returns the path to the normalized file (overwrites in-place).
    """
    if not shutil.which("ffmpeg"):
        return audio_path

    try:
        # Pass 1: Measure current loudness
        result = subprocess.run(
            [
                "ffmpeg", "-i", str(audio_path),
                "-af", f"loudnorm=I={target_lufs}:TP=-1.5:LRA=11:print_format=json",
                "-f", "null", "-",
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )

        # Parse loudnorm stats from stderr
        stderr = result.stderr
        json_start = stderr.rfind("{")
        json_end = stderr.rfind("}") + 1
        if json_start < 0 or json_end <= json_start:
            return audio_path

        stats = json.loads(stderr[json_start:json_end])

        # Pass 2: Apply normalization with measured values
        normalized_path = audio_path.with_name(
            audio_path.stem + "_norm" + audio_path.suffix
        )
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-i", str(audio_path),
                "-af", (
                    f"loudnorm=I={target_lufs}:TP=-1.5:LRA=11"
                    f":measured_I={stats['input_i']}"
                    f":measured_LRA={stats['input_lra']}"
                    f":measured_TP={stats['input_tp']}"
                    f":measured_thresh={stats['input_thresh']}"
                    f":offset={stats['target_offset']}"
                    f":linear=true:print_format=summary"
                ),
                "-codec:a", "libmp3lame",
                "-b:a", "192k",
                str(normalized_path),
            ],
            capture_output=True,
            check=True,
            timeout=30,
        )

        # Replace original with normalized version
        normalized_path.replace(audio_path)
        return audio_path

    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, json.JSONDecodeError, KeyError) as e:
        # Gracefully skip normalization on any failure
        normalized_path = audio_path.with_name(
            audio_path.stem + "_norm" + audio_path.suffix
        )
        normalized_path.unlink(missing_ok=True)
        return audio_path


def phase1_generate_audio(tts, storyboard, public_dir, dry_run=False):
    """
    Phase 1: Generate per-segment TTS audio files.
    Returns list of results: [{segment_id, filename, duration}, ...]
    """
    meta = storyboard["meta"]
    segments = storyboard["segments"]
    results = []

    print("\n" + "=" * 50)
    print("  PHASE 1: Per-Segment Audio Generation")
    print("=" * 50)

    if dry_run:
        for seg in segments:
            results.append({
                "segment_id": seg["id"],
                "filename": f"{seg['id']}_audio.mp3",
                "duration": max(3.0, len(seg["narration_text"].split()) / 2.5),
            })
            print(f"  [TTS] DRY RUN - {seg['id']}: ~{results[-1]['duration']:.1f}s")
        return results

    voice_id = meta.get("voice_id", "21m00Tcm4TlvDq8ikWAM")
    model_id = meta.get("tts_model", "eleven_turbo_v2_5")
    voice_name = meta.get("voice_name", "Josh")

    for i, seg in enumerate(segments):
        seg_id = seg["id"]
        narration = seg.get("narration_text", "").strip()

        if not narration:
            print(f"  [TTS] {seg_id}: No narration text, skipping")
            results.append({
                "segment_id": seg_id,
                "filename": None,
                "duration": seg.get("duration_seconds", 5.0),
            })
            continue

        output_path = public_dir / f"{seg_id}_audio.mp3"
        print(f"  [TTS] {seg_id}: Generating ({len(narration.split())} words)...")

        try:
            info = tts.generate_segment_audio(
                text=narration,
                output_path=output_path,
                voice_id=voice_id,
                model_id=model_id,
                voice_name=voice_name,
            )

            # Normalize to -14 LUFS (YouTube standard)
            _normalize_audio_lufs(output_path)

            results.append({
                "segment_id": seg_id,
                "filename": info["filename"],
                "duration": info["duration"],
            })
            print(f"  [TTS] {seg_id}: OK - {info['duration']:.2f}s ({info['filename']})")

            # Small delay between API calls to avoid rate limiting
            if i < len(segments) - 1:
                time.sleep(1)

        except Exception as e:
            print(f"  [TTS] {seg_id}: FAILED - {e}")
            # Fall back to estimated duration based on word count
            est_duration = max(3.0, len(narration.split()) / 2.5)
            results.append({
                "segment_id": seg_id,
                "filename": None,
                "duration": est_duration,
                "error": str(e),
            })

    total_audio = sum(r["duration"] for r in results)
    successful = sum(1 for r in results if r.get("filename"))
    print(f"\n  [TTS] Summary: {successful}/{len(segments)} segments, total audio: {total_audio:.1f}s")

    return results


def phase1b_generate_music(sfx, storyboard, audio_results, public_dir, dry_run=False):
    """
    Phase 1B: Generate background music via FFmpeg synthetic audio.
    Runs after Phase 1 (TTS) so we know the target duration.
    """
    music_config = storyboard.get("meta", {}).get("music")
    if not music_config:
        return

    print("\n" + "=" * 50)
    print("  PHASE 1B: Background Music Generation")
    print("=" * 50)

    if dry_run:
        music_config["filename"] = "background_music.mp3"
        print("  [MUSIC] DRY RUN - Skipping")
        return

    # Calculate target duration from audio results
    total_audio = sum(r["duration"] for r in audio_results)
    total_padding = sum(
        s.get("padding_seconds", 0.3) for s in storyboard["segments"]
    )
    target_duration = total_audio + total_padding + 2.0  # Add 2s buffer

    prompt = music_config.get("prompt", "gentle ambient background music")
    output_path = public_dir / "background_music.mp3"

    print(f"  [MUSIC] Generating: \"{prompt}\" (~{target_duration:.0f}s)")

    try:
        sfx.generate_sound(
            text=prompt,
            output_path=output_path,
            duration_seconds=target_duration,
            loop=True,
        )

        # Normalize music to -14 LUFS
        _normalize_audio_lufs(output_path)

        music_config["filename"] = "background_music.mp3"
        print(f"  [MUSIC] OK -> background_music.mp3")

    except Exception as e:
        print(f"  [MUSIC] FAILED - {e}")
        music_config["filename"] = None


def phase2_update_durations(storyboard, audio_results):
    """
    Phase 2: Update storyboard segment durations to match actual audio.
    Each segment duration = audio duration + padding (0.3s default gap).
    """
    print("\n" + "=" * 50)
    print("  PHASE 2: Updating Segment Durations (Audio-Driven)")
    print("=" * 50)

    for seg in storyboard["segments"]:
        audio = next(
            (r for r in audio_results if r["segment_id"] == seg["id"]),
            None,
        )
        if audio and audio.get("filename"):
            seg["audio_filename"] = audio["filename"]
            seg["audio_duration_seconds"] = audio["duration"]
            padding = seg.get("padding_seconds", 0.3)
            new_duration = audio["duration"] + padding
            old_duration = seg["duration_seconds"]
            seg["actual_duration_seconds"] = new_duration
            print(
                f"  {seg['id']}: {old_duration:.1f}s -> {new_duration:.1f}s "
                f"(audio={audio['duration']:.2f}s + pad={padding:.1f}s)"
            )
        elif audio:
            # No audio file but we have an estimated duration
            seg["audio_duration_seconds"] = None
            seg["actual_duration_seconds"] = audio["duration"]
            print(f"  {seg['id']}: {seg['duration_seconds']:.1f}s (no audio, using estimate)")
        else:
            print(f"  {seg['id']}: {seg['duration_seconds']:.1f}s (unchanged)")

    total = sum(
        s.get("actual_duration_seconds", s["duration_seconds"])
        for s in storyboard["segments"]
    )
    print(f"\n  Total video duration: ~{total:.1f}s")

    return storyboard


def phase2b_download_giphy_assets(giphy, storyboard, public_dir, dry_run=False):
    """
    Phase 2B: Download Giphy GIFs and stickers.
    Handles both full-frame GIF segments and sticker overlays.
    """
    gif_segments = [
        s for s in storyboard["segments"]
        if s.get("type") == "gif" and s.get("giphy_search")
    ]
    sticker_segments = [
        s for s in storyboard["segments"]
        if s.get("giphy_overlay") and s.get("giphy_overlay", {}).get("search")
    ]

    if not gif_segments and not sticker_segments:
        return

    print("\n" + "=" * 50)
    print("  PHASE 2B: Giphy Asset Download")
    print("=" * 50)
    print(f"  GIF segments: {len(gif_segments)}, Sticker overlays: {len(sticker_segments)}")

    if dry_run:
        for seg in gif_segments:
            seg["asset_filename"] = f"{seg['id']}.gif"
        for seg in sticker_segments:
            seg["giphy_overlay"]["filename"] = f"{seg['id']}_sticker.gif"
        print("  [GIPHY] DRY RUN - Skipping downloads")
        return

    # Download full-frame GIFs
    for seg in gif_segments:
        seg_id = seg["id"]
        query = seg["giphy_search"]
        output_path = public_dir / f"{seg_id}.gif"

        print(f"  [GIPHY] {seg_id}: Searching GIF \"{query}\"...")

        try:
            giphy.search_and_download_gif(query, output_path)
            seg["asset_filename"] = f"{seg_id}.gif"
            print(f"  [GIPHY] {seg_id}: OK -> {seg_id}.gif")
        except Exception as e:
            print(f"  [GIPHY] {seg_id}: FAILED - {e}")
            # Gradient fallback will be used in render
            seg["asset_filename"] = None

        time.sleep(1)

    # Download sticker overlays
    for seg in sticker_segments:
        seg_id = seg["id"]
        overlay = seg["giphy_overlay"]
        query = overlay["search"]
        output_path = public_dir / f"{seg_id}_sticker.gif"

        print(f"  [GIPHY] {seg_id}: Searching sticker \"{query}\"...")

        try:
            giphy.search_and_download_sticker(query, output_path)
            overlay["filename"] = f"{seg_id}_sticker.gif"
            print(f"  [GIPHY] {seg_id}: OK -> {seg_id}_sticker.gif")
        except Exception as e:
            print(f"  [GIPHY] {seg_id}: FAILED - {e} (skipping sticker)")
            overlay["filename"] = None

        time.sleep(1)


def phase3_generate_visuals(gemini, veo, storyboard, public_dir, dry_run=False):
    """
    Phase 3: Generate all visuals in parallel (videos + images + thumbnail).
    """
    print("\n" + "=" * 50)
    print("  PHASE 3: Visual Asset Generation (Parallel)")
    print("=" * 50)

    video_results = {}
    image_results = {}
    visual_mode = storyboard.get("meta", {}).get("visual_mode", "mixed")

    video_segments = [s for s in storyboard["segments"] if s["type"] == "video" and not s.get("asset_filename")]
    image_segments = [s for s in storyboard["segments"] if s["type"] == "image" and not s.get("asset_filename")]
    gif_segments = [s for s in storyboard["segments"] if s["type"] == "gif"]

    # Count pre-populated assets (from Video Asset Researcher or manual assignment)
    pre_populated = [s for s in storyboard["segments"] if s.get("asset_filename") and s["type"] in ("video", "image")]
    if pre_populated:
        print(f"  Pre-populated assets: {len(pre_populated)} (skipping generation)")

    print(f"  Segments to generate: {len(video_segments)} video + {len(image_segments)} image + {len(gif_segments)} gif")

    if dry_run:
        for seg in video_segments:
            video_results[seg["id"]] = {
                "asset_filename": f"{seg['id']}.mp4",
                "actual_duration_seconds": 8.0,
            }
        for seg in image_segments:
            image_results[seg["id"]] = {"asset_filename": f"{seg['id']}.png"}
        image_results["thumbnail"] = {"filename": "thumbnail.png"}
        return video_results, image_results

    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = {}

        # Submit video generation
        if veo and video_segments:
            futures["video"] = executor.submit(
                _generate_video_clips, veo, video_segments, public_dir
            )

        # Submit image generation
        futures["images"] = executor.submit(
            _generate_images, gemini, image_segments, storyboard["thumbnail"], public_dir
        )

        # Collect results
        for key, future in futures.items():
            try:
                result = future.result()
                if key == "video":
                    video_results = result
                elif key == "images":
                    image_results = result
            except Exception as e:
                print(f"  [ERROR] {key} generation failed: {e}")

    # Generate fallback images for any failed video segments
    fallback_results = _generate_fallback_images(
        gemini, storyboard, video_results, public_dir
    )

    # Merge fallback results into video_results
    for seg_id, fb in fallback_results.items():
        if fb.get("asset_filename"):
            video_results[seg_id] = fb

    return video_results, image_results


def phase3b_generate_sfx(sfx, storyboard, public_dir, dry_run=False):
    """
    Phase 3B: Generate transition sound effects.
    Creates short SFX clips (1.5s) for segments that have transition_sfx configured.
    """
    segments_with_sfx = [
        s for s in storyboard["segments"]
        if s.get("transition_sfx") and s.get("transition_sfx", {}).get("prompt")
    ]

    if not segments_with_sfx:
        return

    print("\n" + "=" * 50)
    print("  PHASE 3B: Transition Sound Effects Generation")
    print("=" * 50)

    if dry_run:
        for seg in segments_with_sfx:
            seg["transition_sfx"]["filename"] = f"{seg['id']}_sfx.mp3"
        print(f"  [SFX] DRY RUN - {len(segments_with_sfx)} effects skipped")
        return

    for seg in segments_with_sfx:
        seg_id = seg["id"]
        sfx_config = seg["transition_sfx"]
        prompt = sfx_config["prompt"]
        output_path = public_dir / f"{seg_id}_sfx.mp3"

        print(f"  [SFX] {seg_id}: Generating \"{prompt}\"...")

        try:
            sfx.generate_sound(
                text=prompt,
                output_path=output_path,
                duration_seconds=1.5,
                loop=False,
            )
            sfx_config["filename"] = f"{seg_id}_sfx.mp3"
            print(f"  [SFX] {seg_id}: OK -> {seg_id}_sfx.mp3")
            time.sleep(2)  # Rate limit between SFX calls

        except Exception as e:
            print(f"  [SFX] {seg_id}: FAILED - {e}")
            sfx_config["filename"] = None


def _generate_video_clips(veo, video_segments, public_dir):
    """Generate Veo 3.1 video clips with parallel start + polling."""
    print(f"\n  [VEO] Starting {len(video_segments)} video clips...")
    results = {}

    # Start all operations
    operations = {}
    for seg in video_segments:
        try:
            op_name = veo.generate_video(
                prompt=seg["visual_prompt"],
                aspect_ratio="9:16",
                resolution="720p",
                negative_prompt=seg.get("negative_prompt"),
            )
            operations[seg["id"]] = op_name
            print(f"  [VEO] {seg['id']}: Operation started")
        except Exception as e:
            print(f"  [VEO] {seg['id']}: Failed to start - {e}")
            results[seg["id"]] = {
                "asset_filename": None,
                "error": str(e),
                "fallback_to_image": True,
            }

    # Poll each operation
    for seg_id, op_name in operations.items():
        output_path = public_dir / f"{seg_id}.mp4"
        try:
            result = veo.poll_operation(op_name)
            veo.download_video(result, output_path)
            duration = _get_video_duration(output_path)
            results[seg_id] = {
                "asset_filename": f"{seg_id}.mp4",
                "actual_duration_seconds": duration,
            }
            print(f"  [VEO] {seg_id}: DONE ({duration:.1f}s)")
        except (TimeoutError, RuntimeError) as e:
            print(f"  [VEO] {seg_id}: FAILED - {e}")
            results[seg_id] = {
                "asset_filename": None,
                "error": str(e),
                "fallback_to_image": True,
            }

    return results


def _generate_images(gemini, image_segments, thumbnail, public_dir):
    """Generate Gemini images + thumbnail."""
    total = len(image_segments) + 1
    print(f"\n  [IMG] Generating {len(image_segments)} images + 1 thumbnail...")
    results = {}

    # Build batch list
    prompts = []
    for seg in image_segments:
        prompts.append({
            "filename": f"{seg['id']}.png",
            "prompt": seg["visual_prompt"],
            "aspect_ratio": "9:16",
            "segment_id": seg["id"],
        })

    # Add thumbnail
    prompts.append({
        "filename": thumbnail.get("filename", "thumbnail.png"),
        "prompt": thumbnail["prompt"],
        "aspect_ratio": thumbnail.get("aspect_ratio", "16:9"),
        "segment_id": "thumbnail",
    })

    # Generate with rate limiting
    paths = gemini.generate_batch(
        prompts=[
            {"filename": p["filename"], "prompt": p["prompt"], "aspect_ratio": p["aspect_ratio"]}
            for p in prompts
        ],
        output_dir=public_dir,
    )

    for prompt_info, path in zip(prompts, paths):
        seg_id = prompt_info["segment_id"]
        if path:
            if seg_id == "thumbnail":
                results["thumbnail"] = {"filename": prompt_info["filename"]}
                print(f"  [IMG] thumbnail: OK")
            else:
                results[seg_id] = {"asset_filename": prompt_info["filename"]}
                print(f"  [IMG] {seg_id}: OK")
        else:
            if seg_id == "thumbnail":
                results["thumbnail"] = {"filename": None, "error": "Generation failed"}
                print(f"  [IMG] thumbnail: FAILED")
            else:
                results[seg_id] = {"asset_filename": None, "error": "Generation failed"}
                print(f"  [IMG] {seg_id}: FAILED")

    return results


def _generate_fallback_images(gemini, storyboard, video_results, public_dir):
    """Generate fallback images for failed video segments with varied Ken Burns."""
    failed = [
        sid for sid, r in video_results.items()
        if r.get("fallback_to_image")
    ]

    if not failed:
        return {}

    print(f"\n  [FALLBACK] Generating {len(failed)} fallback images...")
    results = {}

    for i, seg_id in enumerate(failed):
        seg = next(s for s in storyboard["segments"] if s["id"] == seg_id)
        output_path = public_dir / f"{seg_id}.png"

        # Rotate through Ken Burns presets for variety
        kb_preset = FALLBACK_KB_PRESETS[i % len(FALLBACK_KB_PRESETS)]

        try:
            gemini.generate_image(
                prompt=seg["visual_prompt"],
                output_path=output_path,
                aspect_ratio="9:16",
            )
            results[seg_id] = {
                "asset_filename": f"{seg_id}.png",
                "type_override": "image",
                "ken_burns_preset": kb_preset,
            }
            print(f"  [FALLBACK] {seg_id}: OK (Ken Burns: {kb_preset})")
            time.sleep(7)
        except Exception as e:
            print(f"  [FALLBACK] {seg_id}: FAILED - {e}")
            results[seg_id] = {"asset_filename": None, "error": str(e)}

    return results


def _get_video_duration(video_path: Path) -> float:
    """Get duration of a video file using ffprobe."""
    try:
        result = subprocess.run(
            [
                "ffprobe", "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1",
                str(video_path),
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        return float(result.stdout.strip())
    except (subprocess.CalledProcessError, FileNotFoundError, ValueError):
        return 8.0


def phase4_generate_captions(storyboard, audio_results, public_dir, remotion_dir=None, dry_run=False):
    """
    Phase 4: Generate per-segment captions and a combined captions file.
    Tries WhisperX first for each segment, falls back to proportional estimation.
    """
    print("\n" + "=" * 50)
    print("  PHASE 4: Caption Generation")
    print("=" * 50)

    if dry_run:
        print("  [CAPTIONS] DRY RUN - Skipping")
        return "captions.json"

    use_whisper = storyboard.get("meta", {}).get("use_whisper_captions", True)
    whisper_available = False

    # Try to set up Whisper if requested
    if use_whisper and remotion_dir and remotion_dir.exists():
        print("  [CAPTIONS] Checking Whisper.cpp availability...")
        whisper_available = _ensure_whisper_installed(remotion_dir)
        if whisper_available:
            print("  [CAPTIONS] Whisper.cpp ready — using speech recognition")
        else:
            print("  [CAPTIONS] Whisper.cpp unavailable — using proportional timing")

    all_captions = []
    running_offset_ms = 0.0
    whisper_successes = 0
    proportional_count = 0

    for seg in storyboard["segments"]:
        seg_id = seg["id"]
        narration = seg.get("narration_text", "").strip()
        audio_info = next(
            (r for r in audio_results if r["segment_id"] == seg_id),
            None,
        )

        if not narration or not audio_info or not audio_info.get("duration"):
            # No narration for this segment, just advance the offset
            duration = seg.get("actual_duration_seconds", seg.get("duration_seconds", 5.0))
            running_offset_ms += duration * 1000
            continue

        duration = audio_info["duration"]
        segment_captions = None

        # Try WhisperX first for this segment
        if whisper_available and audio_info.get("filename"):
            audio_path = public_dir / audio_info["filename"]
            if audio_path.exists():
                segment_captions = generate_captions_whisper_segment(
                    audio_path=audio_path,
                    output_path=public_dir / f"{seg_id}_captions.json",
                    remotion_project_dir=remotion_dir,
                )
                if segment_captions:
                    whisper_successes += 1
                    print(f"  [CAPTIONS] {seg_id}: WhisperX OK ({len(segment_captions)} tokens)")

        # Fall back to proportional if Whisper failed or unavailable
        if segment_captions is None:
            segment_captions = _generate_segment_captions(narration, duration)
            proportional_count += 1
            print(f"  [CAPTIONS] {seg_id}: Proportional ({len(segment_captions)} tokens)")

        # Offset all timestamps by the running offset
        for cap in segment_captions:
            cap["startMs"] = round(cap["startMs"] + running_offset_ms)
            cap["endMs"] = round(cap["endMs"] + running_offset_ms)
            cap["timestampMs"] = cap["startMs"]
            cap["fromMs"] = cap["startMs"]
            cap["toMs"] = cap["endMs"]

        all_captions.extend(segment_captions)

        # Advance offset by segment visual duration (audio + padding)
        padding = seg.get("padding_seconds", 0.3)
        running_offset_ms += (duration + padding) * 1000

    # Write combined captions file
    captions_path = public_dir / "captions.json"
    captions_path.write_text(json.dumps(all_captions, indent=2))

    total = len(all_captions)
    method = f"{whisper_successes} WhisperX + {proportional_count} proportional" if whisper_successes else "proportional"
    print(f"  [CAPTIONS] Generated {total} entries ({method}) -> captions.json")

    return "captions.json"


def _generate_segment_captions(narration: str, duration_seconds: float) -> list:
    """Generate word-level captions for a single segment's narration."""
    words = narration.split()
    if not words:
        return []

    total_ms = duration_seconds * 1000

    # Character-weighted duration with sentence pause handling
    sentence_end_chars = {".", "!", "?"}
    pause_ms = 200  # Pause after sentences

    # Count sentence endings for pause budget
    sentence_ends = sum(1 for w in words if w and w[-1] in sentence_end_chars)
    pause_budget_ms = sentence_ends * pause_ms
    speaking_ms = max(total_ms - pause_budget_ms, total_ms * 0.7)  # At least 70% for speech

    total_chars = sum(len(w) for w in words)
    if total_chars == 0:
        total_chars = len(words)

    captions = []
    current_ms = 0.0

    for word in words:
        word_fraction = len(word) / total_chars
        word_duration = speaking_ms * word_fraction

        caption = {
            "text": f" {word}",
            "startMs": round(current_ms),
            "endMs": round(current_ms + word_duration),
            "timestampMs": round(current_ms),
            "confidence": 0.92,
            "fromMs": round(current_ms),
            "toMs": round(current_ms + word_duration),
        }
        captions.append(caption)
        current_ms += word_duration

        # Add pause after sentence-ending words
        if word and word[-1] in sentence_end_chars:
            current_ms += pause_ms

    # Snap last caption to exact segment end
    if captions:
        captions[-1]["endMs"] = round(total_ms)
        captions[-1]["toMs"] = round(total_ms)

    return captions


def phase5_concatenate_audio(storyboard, public_dir, dry_run=False):
    """
    Phase 5: Concatenate per-segment audio into a single voiceover file.
    This is used as a reference track and for the narration metadata.
    """
    print("\n" + "=" * 50)
    print("  PHASE 5: Audio Concatenation")
    print("=" * 50)

    if dry_run:
        print("  [AUDIO] DRY RUN - Skipping")
        return {"audio_filename": "voiceover.mp3", "actual_duration_seconds": 45.0}

    audio_files = []
    for seg in storyboard["segments"]:
        if seg.get("audio_filename"):
            audio_path = public_dir / seg["audio_filename"]
            if audio_path.exists():
                audio_files.append(audio_path)

    if not audio_files:
        print("  [AUDIO] No audio files to concatenate")
        return {"audio_filename": None, "actual_duration_seconds": 0}

    output_path = public_dir / "voiceover.mp3"

    try:
        TTSClient.concatenate_audio_files(
            audio_files=audio_files,
            output_path=output_path,
        )
        duration = TTSClient.get_audio_duration(output_path)
        print(f"  [AUDIO] Concatenated {len(audio_files)} files -> voiceover.mp3 ({duration:.1f}s)")
        return {"audio_filename": "voiceover.mp3", "actual_duration_seconds": duration}
    except Exception as e:
        print(f"  [AUDIO] Concatenation failed: {e}")
        # Fall back: calculate total from individual files
        total = sum(
            TTSClient.get_audio_duration(f) for f in audio_files
        )
        return {"audio_filename": None, "actual_duration_seconds": total}


def phase6_update_storyboard(storyboard, video_results, image_results, audio_meta, captions_filename):
    """
    Phase 6: Merge all results back into the storyboard JSON.
    """
    print("\n" + "=" * 50)
    print("  PHASE 6: Final Storyboard Update")
    print("=" * 50)

    # Update narration metadata
    if audio_meta.get("audio_filename"):
        storyboard["narration"]["audio_filename"] = audio_meta["audio_filename"]
    storyboard["narration"]["actual_duration_seconds"] = audio_meta.get(
        "actual_duration_seconds", 0
    )
    if captions_filename:
        storyboard["narration"]["captions_filename"] = captions_filename

    # Update segments with visual asset info
    for seg in storyboard["segments"]:
        seg_id = seg["id"]

        # Check video results (includes fallbacks)
        if seg_id in video_results:
            vr = video_results[seg_id]
            if vr.get("asset_filename"):
                seg["asset_filename"] = vr["asset_filename"]
                if vr.get("type_override"):
                    seg["type"] = vr["type_override"]
                if vr.get("ken_burns_preset"):
                    seg["ken_burns_preset"] = vr["ken_burns_preset"]
                print(f"  {seg_id}: {seg['type']} -> {vr['asset_filename']}")
            else:
                print(f"  {seg_id}: No visual asset (will use fallback in render)")

        # Check image results
        elif seg_id in image_results:
            ir = image_results[seg_id]
            if ir.get("asset_filename"):
                seg["asset_filename"] = ir["asset_filename"]
                print(f"  {seg_id}: image -> {ir['asset_filename']}")
            else:
                print(f"  {seg_id}: Image generation failed (will use fallback in render)")

    # Update thumbnail
    if "thumbnail" in image_results and image_results["thumbnail"].get("filename"):
        storyboard["thumbnail"]["filename"] = image_results["thumbnail"]["filename"]
        print(f"  thumbnail: {image_results['thumbnail']['filename']}")

    return storyboard


def main():
    if len(sys.argv) < 3:
        print("Usage: python generate_assets.py <storyboard.json> <remotion-project-dir> [--dry-run]")
        sys.exit(1)

    storyboard_path = Path(sys.argv[1])
    remotion_dir = Path(sys.argv[2])
    dry_run = "--dry-run" in sys.argv

    if not storyboard_path.exists():
        print(f"Error: Storyboard not found: {storyboard_path}")
        sys.exit(1)

    storyboard = json.loads(storyboard_path.read_text(encoding="utf-8"))
    public_dir = remotion_dir / "public"
    public_dir.mkdir(parents=True, exist_ok=True)

    print("\n" + "=" * 60)
    print("  YouTube Shorts Asset Generator v3.0 (Audio-First Pipeline)")
    print("=" * 60)
    print(f"  Storyboard: {storyboard_path.name}")
    print(f"  Output: {public_dir}")
    print(f"  Dry run: {dry_run}")

    visual_mode = storyboard.get("meta", {}).get("visual_mode", "mixed")
    video_count = sum(1 for s in storyboard["segments"] if s["type"] == "video")
    image_count = sum(1 for s in storyboard["segments"] if s["type"] == "image")
    gif_count = sum(1 for s in storyboard["segments"] if s["type"] == "gif")
    sticker_count = sum(1 for s in storyboard["segments"] if s.get("giphy_overlay") and s.get("giphy_overlay", {}).get("search"))
    has_music = bool(storyboard.get("meta", {}).get("music"))
    has_sfx = any(s.get("transition_sfx") for s in storyboard["segments"])
    has_giphy = gif_count > 0 or sticker_count > 0
    print(f"  Visual mode: {visual_mode}")
    print(f"  Segments: {len(storyboard['segments'])} ({video_count} video + {image_count} image + {gif_count} gif)")
    print(f"  Giphy stickers: {sticker_count}")
    print(f"  Music: {'Yes' if has_music else 'No'}")
    print(f"  Transition SFX: {'Yes' if has_sfx else 'No'}")
    print("=" * 60)

    start_time = time.time()

    # Initialize clients
    tts = TTSClient()
    gemini = GeminiImageClient()
    veo = VeoClient() if visual_mode != "images-only" and video_count > 0 else None
    sfx = SFXClient()
    giphy = None
    if has_giphy:
        try:
            giphy = GiphyClient()
        except Exception as e:
            print(f"  [WARNING] Giphy client init failed: {e}")
            print(f"  [WARNING] GIF segments will use gradient fallback, stickers will be skipped")

    # --- Phase 1: Generate per-segment TTS (FIRST -- this drives all timing) ---
    audio_results = phase1_generate_audio(tts, storyboard, public_dir, dry_run)

    # --- Phase 1B: Generate background music (needs target duration from Phase 1) ---
    phase1b_generate_music(sfx, storyboard, audio_results, public_dir, dry_run)

    # --- Phase 2: Update durations to match actual audio ---
    storyboard = phase2_update_durations(storyboard, audio_results)

    # --- Phase 2B: Download Giphy assets (GIFs + stickers) ---
    if giphy:
        phase2b_download_giphy_assets(giphy, storyboard, public_dir, dry_run)

    # --- Phase 3: Generate visuals (now we know exact durations) ---
    video_results, image_results = phase3_generate_visuals(
        gemini, veo, storyboard, public_dir, dry_run
    )

    # --- Phase 3B: Generate transition sound effects ---
    phase3b_generate_sfx(sfx, storyboard, public_dir, dry_run)

    # --- Phase 4: Generate captions with accurate timing (WhisperX + proportional) ---
    captions_filename = phase4_generate_captions(
        storyboard, audio_results, public_dir, remotion_dir, dry_run
    )

    # --- Phase 5: Concatenate audio for reference ---
    audio_meta = phase5_concatenate_audio(storyboard, public_dir, dry_run)

    # --- Phase 6: Final storyboard update ---
    storyboard = phase6_update_storyboard(
        storyboard, video_results, image_results, audio_meta, captions_filename
    )

    # Save updated storyboard (keep a backup of the original)
    backup_path = storyboard_path.with_name(
        storyboard_path.stem + "_original" + storyboard_path.suffix
    )
    if not backup_path.exists():
        shutil.copy2(str(storyboard_path), str(backup_path))

    storyboard_path.write_text(
        json.dumps(storyboard, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    # --- Summary ---
    elapsed = time.time() - start_time
    successful_audio = sum(1 for r in audio_results if r.get("filename"))
    successful_videos = sum(
        1 for r in video_results.values()
        if r.get("asset_filename") and not r.get("fallback_to_image")
    )
    successful_images = sum(
        1 for r in image_results.values()
        if r.get("asset_filename") or r.get("filename")
    )

    print("\n" + "=" * 60)
    print("  Asset Generation Complete!")
    print("=" * 60)
    successful_gifs = sum(
        1 for s in storyboard["segments"]
        if s.get("type") == "gif" and s.get("asset_filename")
    )
    successful_stickers = sum(
        1 for s in storyboard["segments"]
        if s.get("giphy_overlay") and s.get("giphy_overlay", {}).get("filename")
    )

    print(f"  Audio:     {successful_audio}/{len(storyboard['segments'])} segments")
    print(f"  Videos:    {successful_videos}/{video_count}")
    print(f"  Images:    {successful_images}/{image_count + 1} (includes thumbnail)")
    print(f"  GIFs:      {successful_gifs}/{gif_count}" if gif_count > 0 else "  GIFs:      N/A")
    print(f"  Stickers:  {successful_stickers}/{sticker_count}" if sticker_count > 0 else "  Stickers:  N/A")
    print(f"  Captions:  {'OK' if captions_filename else 'SKIPPED'}")
    print(f"  Voiceover: {'OK' if audio_meta.get('audio_filename') else 'SKIPPED'}")
    print(f"  Music:     {'OK' if has_music and storyboard.get('meta', {}).get('music', {}).get('filename') else 'N/A'}")
    print(f"  SFX:       {'OK' if has_sfx else 'N/A'}")
    print(f"  Time:      {elapsed:.1f}s")
    print(f"  Backup:    {backup_path.name}")
    print("=" * 60)


if __name__ == "__main__":
    main()
