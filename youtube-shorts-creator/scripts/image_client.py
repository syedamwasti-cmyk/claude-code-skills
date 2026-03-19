"""
Gemini Image Generation Client (Nano Banana 2)

Generates images using Google's Gemini image generation model.
Used for scene images (9:16 portrait) and thumbnails (16:9 landscape).
"""

import os
import time
import json
import base64
import urllib.request
import urllib.error
from pathlib import Path


class GeminiImageClient:
    BASE_URL = "https://generativelanguage.googleapis.com/v1beta"
    MODEL = "gemini-3.1-flash-image-preview"  # Nano Banana 2
    RATE_LIMIT_DELAY = 7  # seconds between requests
    MAX_RETRIES = 3

    def __init__(self, api_key: str = None, model: str = None):
        # Build list of API keys for rotation on quota exhaustion
        self._api_keys = []
        primary = api_key or os.environ.get("GEMINI_API_KEY", "")
        if primary:
            self._api_keys.append(primary)
        secondary = os.environ.get("GEMINI_API_KEY_2", "")
        if secondary and secondary not in self._api_keys:
            self._api_keys.append(secondary)
        if not self._api_keys:
            raise ValueError("GEMINI_API_KEY is required")
        self.api_key = self._api_keys[0]
        self._current_key_index = 0
        if model:
            self.MODEL = model

    def _rotate_api_key(self) -> bool:
        """Try switching to the next available API key. Returns True if rotated."""
        if len(self._api_keys) <= 1:
            return False
        self._current_key_index = (self._current_key_index + 1) % len(self._api_keys)
        self.api_key = self._api_keys[self._current_key_index]
        print(f"  [IMG] Rotated to API key #{self._current_key_index + 1}")
        return True

    def generate_image(
        self,
        prompt: str,
        output_path: Path,
        aspect_ratio: str = "9:16",
    ) -> Path:
        """Generate a single image from a text prompt. Returns output path."""
        url = f"{self.BASE_URL}/models/{self.MODEL}:generateContent"

        # Add aspect ratio instruction to the prompt
        full_prompt = f"{prompt}\n\nGenerate this as a {aspect_ratio} aspect ratio image."

        body = {
            "contents": [
                {
                    "parts": [{"text": full_prompt}]
                }
            ],
            "generationConfig": {
                "responseModalities": ["TEXT", "IMAGE"],
            },
            "tools": [
                {"googleSearch": {}}
            ],
        }

        data = json.dumps(body).encode("utf-8")

        for attempt in range(self.MAX_RETRIES):
            try:
                req = urllib.request.Request(
                    url,
                    data=data,
                    headers={
                        "x-goog-api-key": self.api_key,
                        "Content-Type": "application/json",
                    },
                    method="POST",
                )

                with urllib.request.urlopen(req, timeout=120) as response:
                    result = json.loads(response.read().decode("utf-8"))

                # Extract image from response
                image_data = self._extract_image(result)
                if image_data:
                    output_path.parent.mkdir(parents=True, exist_ok=True)
                    with open(output_path, "wb") as f:
                        f.write(base64.b64decode(image_data))
                    return output_path

                # If no image found, try Imagen fallback
                print(f"  No image in Gemini response, trying Imagen fallback...")
                return self._generate_imagen(prompt, output_path, aspect_ratio)

            except urllib.error.HTTPError as e:
                if e.code == 429:
                    if self._rotate_api_key():
                        print(f"  Quota exceeded, switched API key. Retrying...")
                        continue
                    if attempt < self.MAX_RETRIES - 1:
                        wait = 60 * (attempt + 1)
                        print(f"  Rate limited. Waiting {wait}s before retry...")
                        time.sleep(wait)
                    else:
                        error_body = e.read().decode("utf-8") if e.fp else ""
                        raise RuntimeError(
                            f"Image generation error {e.code}: {error_body}"
                        ) from e
                elif attempt < self.MAX_RETRIES - 1:
                    print(f"  Error {e.code}, retrying in 10s...")
                    time.sleep(10)
                else:
                    error_body = e.read().decode("utf-8") if e.fp else ""
                    raise RuntimeError(
                        f"Image generation error {e.code}: {error_body}"
                    ) from e

    def _extract_image(self, response: dict) -> str | None:
        """Extract base64 image data from Gemini generateContent response."""
        try:
            candidates = response.get("candidates", [])
            for candidate in candidates:
                parts = candidate.get("content", {}).get("parts", [])
                for part in parts:
                    inline_data = part.get("inlineData", {})
                    if inline_data.get("mimeType", "").startswith("image/"):
                        return inline_data.get("data")
        except (KeyError, IndexError, TypeError):
            pass
        return None

    def _generate_imagen(
        self,
        prompt: str,
        output_path: Path,
        aspect_ratio: str = "9:16",
    ) -> Path:
        """Fallback: Generate image using Imagen 4 model."""
        url = f"{self.BASE_URL}/models/imagen-4.0-generate-001:predict"

        body = {
            "instances": [{"prompt": prompt}],
            "parameters": {
                "sampleCount": 1,
                "aspectRatio": aspect_ratio,
            },
        }

        data = json.dumps(body).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=data,
            headers={
                "x-goog-api-key": self.api_key,
                "Content-Type": "application/json",
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(req, timeout=120) as response:
                result = json.loads(response.read().decode("utf-8"))

            predictions = result.get("predictions", [])
            if predictions:
                image_bytes = predictions[0].get("bytesBase64Encoded", "")
                if image_bytes:
                    output_path.parent.mkdir(parents=True, exist_ok=True)
                    with open(output_path, "wb") as f:
                        f.write(base64.b64decode(image_bytes))
                    return output_path

        except urllib.error.HTTPError as e:
            error_body = e.read().decode("utf-8") if e.fp else ""
            raise RuntimeError(
                f"Imagen API error {e.code}: {error_body}"
            ) from e

        raise RuntimeError("No image data in Imagen response")

    def generate_batch(
        self,
        prompts: list[dict],
        output_dir: Path,
    ) -> list[Path]:
        """
        Generate multiple images with rate limiting.

        prompts: list of dicts with keys: filename, prompt, aspect_ratio
        Returns list of output paths.
        """
        results = []
        for i, item in enumerate(prompts):
            filename = item["filename"]
            prompt = item["prompt"]
            aspect_ratio = item.get("aspect_ratio", "9:16")
            output_path = output_dir / filename

            print(f"  [{i + 1}/{len(prompts)}] Generating {filename}...")

            try:
                path = self.generate_image(
                    prompt=prompt,
                    output_path=output_path,
                    aspect_ratio=aspect_ratio,
                )
                results.append(path)
                print(f"  [{i + 1}/{len(prompts)}] {filename}... OK")
            except Exception as e:
                print(f"  [{i + 1}/{len(prompts)}] {filename}... FAILED: {e}")
                results.append(None)

            # Rate limit between requests (skip after last)
            if i < len(prompts) - 1:
                time.sleep(self.RATE_LIMIT_DELAY)

        return results
