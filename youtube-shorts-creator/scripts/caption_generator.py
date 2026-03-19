"""
Caption Generator

Generates word-level captions from voiceover audio.
Primary: WhisperX per-segment (whisper.cpp via @remotion/install-whisper-cpp)
Fallback: Proportional word-level timestamp estimation (no external deps)

Supports both full-script and per-segment caption generation.
"""

import json
import re
import subprocess
import shutil
from pathlib import Path


def generate_captions_proportional(
    script: str,
    audio_duration_seconds: float,
    output_path: Path,
) -> Path:
    """
    Generate approximate word-level captions by distributing words
    proportionally across the audio duration.

    Uses character-weighted durations with sentence-end pauses for
    more natural timing.

    Output format matches @remotion/captions Caption[] type.
    """
    words = script.split()
    if not words:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text("[]")
        return output_path

    total_duration_ms = audio_duration_seconds * 1000

    # Budget pauses for sentence endings
    sentence_end_chars = {".", "!", "?"}
    pause_ms = 200
    sentence_ends = sum(1 for w in words if w and w[-1] in sentence_end_chars)
    pause_budget_ms = sentence_ends * pause_ms
    speaking_ms = max(total_duration_ms - pause_budget_ms, total_duration_ms * 0.7)

    total_chars = sum(len(w) for w in words)
    if total_chars == 0:
        total_chars = len(words)

    captions = []
    current_ms = 0.0

    for word in words:
        word_fraction = len(word) / total_chars
        word_duration_ms = speaking_ms * word_fraction

        caption = {
            "text": f" {word}",
            "startMs": round(current_ms),
            "endMs": round(current_ms + word_duration_ms),
            "timestampMs": round(current_ms),
            "confidence": 0.9,
            "fromMs": round(current_ms),
            "toMs": round(current_ms + word_duration_ms),
        }

        captions.append(caption)
        current_ms += word_duration_ms

        # Add pause after sentence-ending words
        if word and word[-1] in sentence_end_chars:
            current_ms += pause_ms

    # Snap last caption to exact audio end
    if captions:
        captions[-1]["endMs"] = round(total_duration_ms)
        captions[-1]["toMs"] = round(total_duration_ms)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(captions, indent=2))
    return output_path


def _ensure_whisper_installed(remotion_project_dir: Path) -> bool:
    """
    Check if whisper.cpp is installed; if not, run one-time setup.
    Returns True if whisper is available, False otherwise.
    """
    whisper_dir = remotion_project_dir / "whisper.cpp"
    model_path = whisper_dir / "models" / "ggml-medium.en.bin"

    if model_path.exists():
        return True

    # Run one-time install via Node.js
    setup_script = remotion_project_dir / "_whisper_setup.mjs"
    setup_content = """
import path from "path";
import {
  downloadWhisperModel,
  installWhisperCpp,
} from "@remotion/install-whisper-cpp";

const whisperDir = path.join(process.cwd(), "whisper.cpp");

console.log("Installing Whisper.cpp...");
await installWhisperCpp({ to: whisperDir, version: "1.5.5" });

console.log("Downloading medium.en model...");
await downloadWhisperModel({ model: "medium.en", folder: whisperDir });

console.log("Whisper setup complete.");
"""
    setup_script.write_text(setup_content)

    try:
        result = subprocess.run(
            ["node", str(setup_script)],
            cwd=str(remotion_project_dir),
            capture_output=True,
            text=True,
            check=True,
            timeout=600,
        )
        print(f"  [WHISPER] Setup output: {result.stdout.strip()}")
        return True
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, FileNotFoundError) as e:
        print(f"  [WHISPER] Setup failed: {e}")
        return False
    finally:
        setup_script.unlink(missing_ok=True)


def generate_captions_whisper_segment(
    audio_path: Path,
    output_path: Path,
    remotion_project_dir: Path,
) -> list | None:
    """
    Generate accurate word-level captions for a SINGLE segment audio file
    using Whisper.cpp via @remotion/install-whisper-cpp.

    Returns a list of caption dicts, or None on failure.
    """
    if not audio_path.exists():
        return None

    # Convert segment audio to 16kHz WAV
    wav_path = audio_path.parent / f"{audio_path.stem}_16k.wav"
    try:
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-i", str(audio_path),
                "-ar", "16000",
                "-ac", "1",
                str(wav_path),
            ],
            capture_output=True,
            check=True,
            timeout=30,
        )
    except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
        return None

    # Create transcription script for this segment
    temp_output = audio_path.parent / f"{audio_path.stem}_captions.json"
    whisper_script = remotion_project_dir / f"_transcribe_{audio_path.stem}.mjs"
    script_content = f"""
import path from "path";
import {{ transcribe, toCaptions }} from "@remotion/install-whisper-cpp";
import fs from "fs";

const whisperDir = path.join(process.cwd(), "whisper.cpp");

const whisperOutput = await transcribe({{
  model: "medium.en",
  whisperPath: whisperDir,
  whisperCppVersion: "1.5.5",
  inputPath: {json.dumps(str(wav_path))},
  tokenLevelTimestamps: true,
}});

const {{ captions }} = toCaptions({{ whisperCppOutput: whisperOutput }});

fs.writeFileSync(
  {json.dumps(str(temp_output))},
  JSON.stringify(captions, null, 2)
);
"""
    whisper_script.write_text(script_content)

    try:
        subprocess.run(
            ["node", str(whisper_script)],
            cwd=str(remotion_project_dir),
            capture_output=True,
            text=True,
            check=True,
            timeout=120,
        )

        if temp_output.exists():
            captions = json.loads(temp_output.read_text())
            return captions
        return None

    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, FileNotFoundError):
        return None
    finally:
        wav_path.unlink(missing_ok=True)
        whisper_script.unlink(missing_ok=True)
        temp_output.unlink(missing_ok=True)


def generate_captions_whisper(
    audio_path: Path,
    output_path: Path,
    remotion_project_dir: Path,
) -> Path:
    """
    Generate accurate word-level captions using Whisper.cpp
    via @remotion/install-whisper-cpp.

    Requires Node.js and the Remotion project to be set up.
    """
    # Convert audio to 16kHz WAV
    wav_path = audio_path.parent / "voiceover_16k.wav"
    try:
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-i", str(audio_path),
                "-ar", "16000",
                "-ac", "1",
                str(wav_path),
            ],
            capture_output=True,
            check=True,
        )
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        print(f"  FFmpeg conversion failed: {e}")
        return None

    # Create temporary transcription script
    whisper_script = remotion_project_dir / "transcribe.mjs"
    script_content = f"""
import path from "path";
import {{
  downloadWhisperModel,
  installWhisperCpp,
  transcribe,
  toCaptions,
}} from "@remotion/install-whisper-cpp";
import fs from "fs";

const whisperDir = path.join(process.cwd(), "whisper.cpp");

console.log("Installing Whisper.cpp...");
await installWhisperCpp({{ to: whisperDir, version: "1.5.5" }});

console.log("Downloading model...");
await downloadWhisperModel({{ model: "medium.en", folder: whisperDir }});

console.log("Transcribing...");
const whisperOutput = await transcribe({{
  model: "medium.en",
  whisperPath: whisperDir,
  whisperCppVersion: "1.5.5",
  inputPath: {json.dumps(str(wav_path))},
  tokenLevelTimestamps: true,
}});

const {{ captions }} = toCaptions({{ whisperCppOutput: whisperOutput }});

fs.writeFileSync(
  {json.dumps(str(output_path))},
  JSON.stringify(captions, null, 2)
);
console.log("Captions generated successfully.");
"""

    whisper_script.write_text(script_content)

    try:
        subprocess.run(
            ["node", str(whisper_script)],
            cwd=str(remotion_project_dir),
            capture_output=True,
            text=True,
            check=True,
            timeout=300,
        )
        wav_path.unlink(missing_ok=True)
        whisper_script.unlink(missing_ok=True)
        return output_path

    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, FileNotFoundError) as e:
        print(f"  Whisper transcription failed: {e}")
        wav_path.unlink(missing_ok=True)
        whisper_script.unlink(missing_ok=True)
        return None


def generate_captions(
    audio_path: Path,
    output_path: Path,
    script: str = "",
    audio_duration_seconds: float = 0,
    remotion_project_dir: Path = None,
    use_whisper: bool = False,
) -> Path:
    """
    Generate captions using the best available method.

    1. If use_whisper=True and Remotion project exists, try Whisper.cpp
    2. Fall back to proportional estimation from script text
    """
    if use_whisper and remotion_project_dir and remotion_project_dir.exists():
        result = generate_captions_whisper(
            audio_path, output_path, remotion_project_dir
        )
        if result:
            return result
        print("  Whisper failed, using proportional captions...")

    if not script:
        print("  Warning: No script text provided for proportional captions.")
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text("[]")
        return output_path

    return generate_captions_proportional(
        script=script,
        audio_duration_seconds=audio_duration_seconds,
        output_path=output_path,
    )
