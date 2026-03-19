#!/usr/bin/env python3
"""
Content Creator - Image Generator & CSV Assembler
Reads a content-draft.json, generates images via Gemini Nano Banana 2 API,
and produces a posts.csv + media/ folder for blotato-scheduler.

Supports an optional --config flag to load visual style settings from
content-config.json and prepend them to all image prompts as a safety net.
"""

import csv
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

# =============================================================================
# CONFIGURATION
# =============================================================================

GEMINI_MODEL = "gemini-3.1-flash-image-preview"
RATE_LIMIT_DELAY = 7.0        # seconds between image requests (~8.5/min, under 10/min limit)
MAX_RETRIES = 3                # retry count per image on failure
RETRY_BACKOFF = 60             # seconds to wait on rate limit (429)
IMAGE_SIZE = "2K"              # "1K", "2K", or "4K"

# =============================================================================
# VISUAL STYLE CONFIG
# =============================================================================

def load_visual_style_prefix(config_path):
    """
    Load visual style settings from content-config.json and build a style
    prefix string to prepend to image prompts. Returns empty string if
    config is not found or has no visual settings.
    """
    if not config_path or not config_path.exists():
        return ""

    try:
        with open(config_path, "r", encoding="utf-8") as f:
            config = json.load(f)
    except (json.JSONDecodeError, OSError):
        return ""

    visuals = config.get("visuals", {})
    parts = []

    style = visuals.get("style", "")
    if style:
        parts.append(f"{style.replace('-', ' ')} style")

    palette = visuals.get("color_palette", "")
    if palette:
        parts.append(f"{palette.replace('-', ' ')} color scheme")

    mood = visuals.get("mood", "")
    if mood:
        parts.append(f"{mood} mood")

    custom = visuals.get("custom_notes", "")
    if custom:
        parts.append(custom)

    return ", ".join(parts) + ". " if parts else ""


# =============================================================================
# GEMINI IMAGE GENERATION
# =============================================================================

def get_api_keys():
    """Build list of available Gemini API keys for rotation."""
    keys = [k for k in [os.environ.get("GEMINI_API_KEY"), os.environ.get("GEMINI_API_KEY_2")] if k]
    if not keys:
        print("ERROR: GEMINI_API_KEY environment variable not set.")
        print("Set it in ~/.claude/settings.json under env.GEMINI_API_KEY")
        sys.exit(1)
    return keys


# Global key rotation state
_api_keys = None
_current_key_idx = 0


def init_gemini_client():
    """Initialize the Google GenAI client using GEMINI_API_KEY env var."""
    global _api_keys, _current_key_idx
    try:
        from google import genai
    except ImportError:
        print("ERROR: google-genai package not installed.")
        print("Install it with: pip install google-genai")
        sys.exit(1)

    _api_keys = get_api_keys()
    _current_key_idx = 0
    return genai.Client(api_key=_api_keys[_current_key_idx])


def rotate_client():
    """Rotate to the next API key and return a new client. Returns None if no more keys."""
    global _current_key_idx
    from google import genai
    if _api_keys and len(_api_keys) > 1:
        _current_key_idx = (_current_key_idx + 1) % len(_api_keys)
        print(f"    Rotating to API key {_current_key_idx + 1}/{len(_api_keys)}...")
        return genai.Client(api_key=_api_keys[_current_key_idx])
    return None


def generate_image(client, prompt, aspect_ratio, output_path):
    """
    Generate a single image using Gemini Nano Banana 2 API.

    Returns: (success: bool, error_message: str or None)
    """
    from google.genai import types

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_modalities=["IMAGE"],
                    image_config=types.ImageConfig(
                        aspect_ratio=aspect_ratio,
                        image_size=IMAGE_SIZE,
                    ),
                    tools=[
                        types.Tool(google_search=types.GoogleSearch()),
                    ],
                ),
            )

            # Extract image from response parts
            for part in response.parts:
                if part.inline_data is not None:
                    image = part.as_image()
                    image.save(str(output_path))
                    return True, None

            return False, "No image data in Gemini response"

        except Exception as e:
            error_str = str(e)

            # Handle rate limiting - try rotating API key first
            if "429" in error_str or "rate" in error_str.lower():
                new_client = rotate_client()
                if new_client is not None:
                    client = new_client
                    continue
                if attempt < MAX_RETRIES:
                    print(f"\n    Rate limited. Waiting {RETRY_BACKOFF}s... "
                          f"(attempt {attempt}/{MAX_RETRIES})")
                    time.sleep(RETRY_BACKOFF)
                    continue

            # Handle other retryable errors
            if attempt < MAX_RETRIES:
                wait = attempt * 10
                print(f"\n    Error: {error_str}. Retrying in {wait}s... "
                      f"(attempt {attempt}/{MAX_RETRIES})")
                time.sleep(wait)
                continue

            return False, f"Failed after {MAX_RETRIES} attempts: {error_str}"

    return False, "Exhausted all retries"


# =============================================================================
# DRAFT VALIDATION
# =============================================================================

VALID_PLATFORMS = {
    "twitter", "instagram", "linkedin", "facebook",
    "bluesky", "youtube", "threads", "tiktok"
}

VALID_ASPECT_RATIOS = {
    "1:1", "2:3", "3:2", "3:4", "4:3",
    "4:5", "5:4", "9:16", "16:9", "21:9"
}


def validate_draft(draft_data):
    """Validate the draft JSON structure. Returns list of error strings."""
    errors = []

    if "meta" not in draft_data:
        errors.append("Missing 'meta' section")
    if "posts" not in draft_data:
        errors.append("Missing 'posts' section")
        return errors

    seen_ids = set()
    seen_filenames = set()

    for i, post in enumerate(draft_data["posts"]):
        prefix = f"Post {i+1}"

        # Required fields
        for field in ["id", "date", "time", "platforms", "text"]:
            if field not in post:
                errors.append(f"{prefix}: Missing required field '{field}'")

        # Unique ID
        post_id = post.get("id", "")
        if post_id in seen_ids:
            errors.append(f"{prefix}: Duplicate id '{post_id}'")
        seen_ids.add(post_id)

        # Date format
        try:
            datetime.strptime(post.get("date", ""), "%Y-%m-%d")
        except ValueError:
            errors.append(f"{prefix}: Invalid date '{post.get('date')}'")

        # Time format
        try:
            datetime.strptime(post.get("time", ""), "%H:%M")
        except ValueError:
            errors.append(f"{prefix}: Invalid time '{post.get('time')}'")

        # Platforms
        for p in post.get("platforms", []):
            if p not in VALID_PLATFORMS:
                errors.append(f"{prefix}: Unknown platform '{p}'")

        # Images validation (array of image objects)
        images = post.get("images", [])
        if not isinstance(images, list):
            errors.append(f"{prefix}: 'images' must be an array")
        else:
            for j, img in enumerate(images):
                img_prefix = f"{prefix}, Image {j+1}"
                for field in ["prompt", "aspect_ratio", "filename"]:
                    if field not in img:
                        errors.append(f"{img_prefix}: Missing '{field}'")

                filename = img.get("filename", "")
                if filename in seen_filenames:
                    errors.append(f"{img_prefix}: Duplicate filename '{filename}'")
                seen_filenames.add(filename)

                if img.get("aspect_ratio") not in VALID_ASPECT_RATIOS:
                    errors.append(
                        f"{img_prefix}: Invalid aspect_ratio '{img.get('aspect_ratio')}'"
                    )

    return errors


# =============================================================================
# CSV ASSEMBLY
# =============================================================================

def assemble_csv(draft_data, output_dir, image_results):
    """
    Build the final posts.csv from draft data.

    image_results: dict mapping image filename -> bool (success/failure)
    """
    csv_path = output_dir / "posts.csv"

    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["date", "time", "text", "media", "platforms"])

        for post in draft_data["posts"]:
            date = post["date"]
            time_val = post["time"]
            text = post["text"]
            platforms = ";".join(post["platforms"])

            # Determine media (semicolon-separated for multi-image/carousel)
            media_files = []
            for img in post.get("images", []):
                if img.get("generate"):
                    filename = img["filename"]
                    if image_results.get(filename, False):
                        media_files.append(filename)
            media = ";".join(media_files)

            writer.writerow([date, time_val, text, media, platforms])

    return csv_path


# =============================================================================
# MAIN
# =============================================================================

def main():
    if len(sys.argv) < 3:
        print("Usage: python generate_images.py <draft.json> <output-dir> [--config <config.json>] [--dry-run]")
        sys.exit(1)

    draft_path = Path(sys.argv[1])
    output_dir = Path(sys.argv[2])
    dry_run = "--dry-run" in sys.argv

    # Parse optional --config flag for visual style prefix
    config_path = None
    if "--config" in sys.argv:
        config_idx = sys.argv.index("--config")
        if config_idx + 1 < len(sys.argv):
            config_path = Path(sys.argv[config_idx + 1])

    style_prefix = load_visual_style_prefix(config_path)
    if style_prefix:
        print(f"Visual style prefix loaded from config: {style_prefix.strip()}")

    if dry_run:
        print("=== DRY RUN MODE - No images will be generated ===\n")

    # Load draft
    if not draft_path.exists():
        print(f"ERROR: Draft file not found: {draft_path}")
        sys.exit(1)

    with open(draft_path, "r", encoding="utf-8") as f:
        draft_data = json.load(f)

    # Validate
    errors = validate_draft(draft_data)
    if errors:
        print("Draft validation errors:")
        for err in errors:
            print(f"  - {err}")
        sys.exit(1)

    print("Draft validated successfully.")

    # Collect images to generate
    images_to_generate = []
    for post in draft_data["posts"]:
        for img in post.get("images", []):
            if img.get("generate", False):
                images_to_generate.append(img)

    total_images = len(images_to_generate)
    total_posts = len(draft_data["posts"])
    print(f"Posts: {total_posts} | Images to generate: {total_images}")

    # Create output and media directories
    output_dir.mkdir(parents=True, exist_ok=True)
    media_dir = output_dir / "media"
    if not dry_run:
        media_dir.mkdir(parents=True, exist_ok=True)

    # Generate images
    image_results = {}

    if total_images > 0:
        if not dry_run:
            client = init_gemini_client()

        estimated_time = total_images * RATE_LIMIT_DELAY
        print(f"\nGenerating {total_images} images "
              f"(estimated ~{int(estimated_time/60)} min {int(estimated_time%60)}s)...\n")

        for i, img in enumerate(images_to_generate, 1):
            filename = img["filename"]
            output_path = media_dir / filename

            # Prepend visual style prefix if loaded from config and not
            # already present in the prompt (safety net for drafts that
            # may not have the style baked into every prompt)
            prompt = img["prompt"]
            if style_prefix and not prompt.startswith(style_prefix[:20]):
                prompt = style_prefix + prompt

            if dry_run:
                print(f"  [{i}/{total_images}] [DRY RUN] Would generate: {filename}")
                print(f"           Prompt: {prompt[:80]}...")
                print(f"           Ratio: {img['aspect_ratio']}")
                image_results[filename] = True
            else:
                print(f"  [{i}/{total_images}] Generating: {filename}...",
                      end=" ", flush=True)

                success, error = generate_image(
                    client, prompt, img["aspect_ratio"], output_path
                )

                if success:
                    print("OK")
                    image_results[filename] = True
                else:
                    print(f"FAILED - {error}")
                    image_results[filename] = False

                # Rate limit delay (skip after last image)
                if i < total_images:
                    time.sleep(RATE_LIMIT_DELAY)
    else:
        print("\nNo images to generate (all posts are text-only).")

    # Report image results
    succeeded = sum(1 for v in image_results.values() if v)
    failed = sum(1 for v in image_results.values() if not v)

    if total_images > 0:
        print(f"\nImages: {succeeded}/{total_images} succeeded", end="")
        if failed > 0:
            print(f", {failed} failed (those posts will be text-only)")
            for fname, success in image_results.items():
                if not success:
                    print(f"  - {fname}")
        else:
            print()

    # Assemble CSV
    print(f"\nAssembling posts.csv...")
    csv_path = assemble_csv(draft_data, output_dir, image_results)
    print(f"Created: {csv_path}")

    # Summary
    print(f"\n{'='*50}")
    print("COMPLETE")
    print(f"{'='*50}")
    print(f"Output folder: {output_dir}")
    print(f"Posts: {total_posts}")
    if total_images > 0:
        print(f"Images: {succeeded}/{total_images}")
    print(f"\nReady for: /blotato-scheduler \"{output_dir}\"")


if __name__ == "__main__":
    main()
