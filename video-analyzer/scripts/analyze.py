#!/usr/bin/env python3
"""Analyze a local video file using Gemini's video understanding."""

import sys
import os
import time
import json
import mimetypes

from google import genai

# Supported video MIME types
SUPPORTED_MIMES = {
    "video/mp4", "video/mpeg", "video/mov", "video/avi",
    "video/x-flv", "video/mpg", "video/webm", "video/wmv",
    "video/3gpp", "video/quicktime", "video/x-msvideo",
    "video/x-matroska",
}

# Extension to MIME fallback
EXT_TO_MIME = {
    ".mp4": "video/mp4",
    ".mov": "video/quicktime",
    ".avi": "video/x-msvideo",
    ".webm": "video/webm",
    ".mkv": "video/x-matroska",
    ".flv": "video/x-flv",
    ".wmv": "video/wmv",
    ".mpg": "video/mpeg",
    ".mpeg": "video/mpeg",
    ".3gp": "video/3gpp",
}

DEFAULT_PROMPT = (
    "Analyze this video in detail. Describe what you see including: "
    "visual content, any text or graphics shown, actions and movements, "
    "scene changes, audio/speech if any, mood/tone, and key moments. "
    "Provide a comprehensive summary."
)

MODEL = "gemini-3.1-pro-preview"


def get_mime_type(filepath):
    ext = os.path.splitext(filepath)[1].lower()
    if ext in EXT_TO_MIME:
        return EXT_TO_MIME[ext]
    mime, _ = mimetypes.guess_type(filepath)
    if mime and mime.startswith("video/"):
        return mime
    return "video/mp4"  # fallback


def main():
    # Parse arguments
    if len(sys.argv) < 2:
        print("Usage: python analyze.py <video_path> [prompt]", file=sys.stderr)
        sys.exit(1)

    video_path = sys.argv[1]
    prompt = " ".join(sys.argv[2:]) if len(sys.argv) > 2 else DEFAULT_PROMPT

    # Validate file exists
    if not os.path.isfile(video_path):
        print(f"Error: File not found: {video_path}", file=sys.stderr)
        sys.exit(1)

    # Get API keys
    api_keys = [k for k in [os.environ.get("GEMINI_API_KEY"), os.environ.get("GEMINI_API_KEY_2")] if k]
    if not api_keys:
        print("Error: GEMINI_API_KEY environment variable not set.", file=sys.stderr)
        sys.exit(1)
    current_key_idx = 0

    mime_type = get_mime_type(video_path)
    file_size_mb = os.path.getsize(video_path) / (1024 * 1024)

    print(f"Video: {os.path.basename(video_path)} ({file_size_mb:.1f} MB)")
    print(f"MIME type: {mime_type}")
    print(f"Model: {MODEL}")
    print(f"Prompt: {prompt[:100]}{'...' if len(prompt) > 100 else ''}")
    print()

    # Initialize client
    client = genai.Client(api_key=api_keys[current_key_idx])

    # Upload video
    print("Uploading video to Gemini Files API...")
    uploaded_file = client.files.upload(
        file=video_path,
        config={"mime_type": mime_type},
    )
    print(f"Uploaded: {uploaded_file.name}")

    # Wait for processing
    print("Waiting for video processing...")
    max_wait = 300  # 5 minutes
    waited = 0
    while waited < max_wait:
        file_info = client.files.get(name=uploaded_file.name)
        state = file_info.state.name if hasattr(file_info.state, 'name') else str(file_info.state)
        if state == "ACTIVE":
            print("Video processing complete.")
            break
        elif state == "FAILED":
            print(f"Error: Video processing failed.", file=sys.stderr)
            sys.exit(1)
        else:
            time.sleep(3)
            waited += 3
            if waited % 15 == 0:
                print(f"  Still processing... ({waited}s)")
    else:
        print("Error: Video processing timed out after 5 minutes.", file=sys.stderr)
        sys.exit(1)

    # Generate analysis
    print()
    print("Analyzing video with Gemini...")
    print("-" * 60)

    try:
        response = client.models.generate_content(
            model=MODEL,
            contents=[uploaded_file, prompt],
        )
    except Exception as e:
        error_str = str(e)
        if ("429" in error_str or "rate" in error_str.lower()) and len(api_keys) > 1:
            current_key_idx = (current_key_idx + 1) % len(api_keys)
            print(f"Rate limited. Rotating to API key {current_key_idx + 1}/{len(api_keys)}...")
            client = genai.Client(api_key=api_keys[current_key_idx])
            response = client.models.generate_content(
                model=MODEL,
                contents=[uploaded_file, prompt],
            )
        else:
            raise

    print(response.text)
    print("-" * 60)

    # Cleanup
    print()
    print("Cleaning up uploaded file...")
    try:
        client.files.delete(name=uploaded_file.name)
        print("Done. File deleted from Gemini.")
    except Exception as e:
        print(f"Warning: Could not delete file: {e}")


if __name__ == "__main__":
    main()
