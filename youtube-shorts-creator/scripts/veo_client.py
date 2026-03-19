"""
Veo 3.1 Video Generation Client

Generates video clips using Google's Veo 3.1 model via the Gemini API.
Handles long-running operations with polling and video download.
"""

import os
import time
import json
import urllib.request
import urllib.error
from pathlib import Path


class VeoClient:
    BASE_URL = "https://generativelanguage.googleapis.com/v1beta"
    MODEL = "veo-3.1-fast-generate-preview"
    POLL_INTERVAL = 10  # seconds
    MAX_POLL_TIME = 360  # 6 minutes
    MAX_RETRIES = 3

    def __init__(self, api_key: str = None):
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

    def _rotate_api_key(self) -> bool:
        """Try switching to the next available API key. Returns True if rotated."""
        if len(self._api_keys) <= 1:
            return False
        self._current_key_index = (self._current_key_index + 1) % len(self._api_keys)
        self.api_key = self._api_keys[self._current_key_index]
        print(f"  [VEO] Rotated to API key #{self._current_key_index + 1}")
        return True

    def generate_video(
        self,
        prompt: str,
        aspect_ratio: str = "9:16",
        resolution: str = "720p",
        negative_prompt: str = None,
    ) -> str:
        """Start video generation. Returns operation name for polling."""
        url = f"{self.BASE_URL}/models/{self.MODEL}:predictLongRunning"

        body = {
            "instances": [{"prompt": prompt}],
            "parameters": {
                "aspectRatio": aspect_ratio,
                "resolution": resolution,
                "sampleCount": 1,
            },
        }
        if negative_prompt:
            body["parameters"]["negativePrompt"] = negative_prompt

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

        for attempt in range(self.MAX_RETRIES):
            try:
                with urllib.request.urlopen(req) as response:
                    result = json.loads(response.read().decode("utf-8"))
                    operation_name = result.get("name")
                    if not operation_name:
                        raise ValueError(f"No operation name in response: {result}")
                    return operation_name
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
                            f"Veo API error {e.code}: {error_body}"
                        ) from e
                else:
                    error_body = e.read().decode("utf-8") if e.fp else ""
                    raise RuntimeError(
                        f"Veo API error {e.code}: {error_body}"
                    ) from e

    def poll_operation(self, operation_name: str) -> dict:
        """Poll operation until done or timeout. Returns completed response."""
        url = f"{self.BASE_URL}/{operation_name}"
        start_time = time.time()

        while True:
            elapsed = time.time() - start_time
            if elapsed > self.MAX_POLL_TIME:
                raise TimeoutError(
                    f"Veo operation timed out after {self.MAX_POLL_TIME}s: {operation_name}"
                )

            req = urllib.request.Request(
                url,
                headers={"x-goog-api-key": self.api_key},
                method="GET",
            )

            try:
                with urllib.request.urlopen(req) as response:
                    result = json.loads(response.read().decode("utf-8"))

                if result.get("done"):
                    return result

                print(f"  Polling... ({int(elapsed)}s elapsed)")
                time.sleep(self.POLL_INTERVAL)

            except urllib.error.HTTPError as e:
                error_body = e.read().decode("utf-8") if e.fp else ""
                raise RuntimeError(
                    f"Veo polling error {e.code}: {error_body}"
                ) from e

    def download_video(self, operation_result: dict, output_path: Path) -> Path:
        """Download video from completed operation response."""
        try:
            video_uri = (
                operation_result["response"]["generateVideoResponse"]
                ["generatedSamples"][0]["video"]["uri"]
            )
        except (KeyError, IndexError) as e:
            raise ValueError(
                f"Could not extract video URI from response: {operation_result}"
            ) from e

        for attempt in range(self.MAX_RETRIES):
            try:
                req = urllib.request.Request(
                    video_uri,
                    headers={"x-goog-api-key": self.api_key},
                    method="GET",
                )
                with urllib.request.urlopen(req) as response:
                    output_path.parent.mkdir(parents=True, exist_ok=True)
                    with open(output_path, "wb") as f:
                        while True:
                            chunk = response.read(8192)
                            if not chunk:
                                break
                            f.write(chunk)
                return output_path

            except (urllib.error.HTTPError, urllib.error.URLError) as e:
                if attempt < self.MAX_RETRIES - 1:
                    print(f"  Download failed, retrying in 10s... ({e})")
                    time.sleep(10)
                else:
                    raise RuntimeError(f"Video download failed: {e}") from e

    def generate_and_download(
        self,
        prompt: str,
        output_path: Path,
        aspect_ratio: str = "9:16",
        resolution: str = "720p",
        negative_prompt: str = None,
    ) -> Path:
        """Full pipeline: generate, poll, download. Returns output path."""
        print(f"  Starting Veo generation...")
        operation_name = self.generate_video(
            prompt=prompt,
            aspect_ratio=aspect_ratio,
            resolution=resolution,
            negative_prompt=negative_prompt,
        )
        print(f"  Operation started: {operation_name}")

        result = self.poll_operation(operation_name)
        print(f"  Generation complete. Downloading...")

        self.download_video(result, output_path)
        print(f"  Saved to: {output_path}")

        return output_path
