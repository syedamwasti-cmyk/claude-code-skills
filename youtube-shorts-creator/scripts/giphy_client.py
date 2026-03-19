"""
Giphy API Client

Wraps the Giphy API for searching and downloading GIFs and stickers.
Used for "gif" segment types (full-frame GIFs) and giphy_overlay stickers.

Uses the same retry/backoff patterns as sfx_client.py.
"""

import os
import json
import time
import urllib.request
import urllib.error
import urllib.parse
from pathlib import Path


class GiphyClient:
    BASE_URL = "https://api.giphy.com/v1"
    MAX_RETRIES = 3
    RATE_LIMIT_DELAY = 1.0  # seconds between API calls

    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.environ.get(
            "GIPHY_API_KEY", "YOUR_GIPHY_API_KEY_HERE"
        )
        self._last_call_time = 0.0

    def _rate_limit(self):
        """Enforce minimum delay between API calls."""
        elapsed = time.time() - self._last_call_time
        if elapsed < self.RATE_LIMIT_DELAY:
            time.sleep(self.RATE_LIMIT_DELAY - elapsed)
        self._last_call_time = time.time()

    def search_gif(self, query: str, limit: int = 5, rating: str = "pg-13") -> list:
        """
        Search for GIFs on Giphy.

        Args:
            query: Search query string
            limit: Max number of results (1-50)
            rating: Content rating filter (g, pg, pg-13, r)

        Returns:
            List of GIF data objects from the Giphy API
        """
        return self._search("gifs", query, limit, rating)

    def search_sticker(self, query: str, limit: int = 5, rating: str = "pg-13") -> list:
        """
        Search for stickers on Giphy (transparent animated overlays).

        Args:
            query: Search query string
            limit: Max number of results (1-50)
            rating: Content rating filter (g, pg, pg-13, r)

        Returns:
            List of sticker data objects from the Giphy API
        """
        return self._search("stickers", query, limit, rating)

    def _search(self, endpoint: str, query: str, limit: int, rating: str) -> list:
        """Execute a Giphy search API call with retry logic."""
        if not self.api_key:
            raise RuntimeError(
                "GIPHY_API_KEY is required for Giphy search. "
                "Get one at https://developers.giphy.com/"
            )

        params = urllib.parse.urlencode({
            "api_key": self.api_key,
            "q": query,
            "limit": limit,
            "rating": rating,
            "lang": "en",
        })
        url = f"{self.BASE_URL}/{endpoint}/search?{params}"

        for attempt in range(self.MAX_RETRIES):
            try:
                self._rate_limit()
                req = urllib.request.Request(url, method="GET")
                with urllib.request.urlopen(req, timeout=30) as response:
                    data = json.loads(response.read().decode("utf-8"))
                    return data.get("data", [])

            except urllib.error.HTTPError as e:
                if e.code == 429 and attempt < self.MAX_RETRIES - 1:
                    wait = 10 * (attempt + 1)
                    print(f"  [GIPHY] Rate limited. Waiting {wait}s before retry...")
                    time.sleep(wait)
                elif attempt < self.MAX_RETRIES - 1:
                    print(f"  [GIPHY] Error {e.code}, retrying in 5s...")
                    time.sleep(5)
                else:
                    error_body = e.read().decode("utf-8") if e.fp else ""
                    raise RuntimeError(
                        f"Giphy API error {e.code}: {error_body}"
                    ) from e

            except (urllib.error.URLError, TimeoutError) as e:
                if attempt < self.MAX_RETRIES - 1:
                    wait = 5 * (attempt + 1)
                    print(f"  [GIPHY] Network error, retrying in {wait}s...")
                    time.sleep(wait)
                else:
                    raise RuntimeError(f"Giphy API network error: {e}") from e

        return []

    def download_gif(self, gif_data: dict, output_path: Path, rendition: str = "original") -> Path:
        """
        Download a GIF from Giphy API response data.

        Args:
            gif_data: A single GIF object from the Giphy API response
            output_path: Where to save the downloaded GIF
            rendition: Which image rendition to use (original, fixed_width, etc.)

        Returns:
            Path to the downloaded GIF file
        """
        images = gif_data.get("images", {})
        rendition_data = images.get(rendition, {})
        url = rendition_data.get("url")

        if not url:
            # Fall back to original if requested rendition not available
            url = images.get("original", {}).get("url")

        if not url:
            raise RuntimeError(
                f"No download URL found for GIF '{gif_data.get('title', 'unknown')}' "
                f"(rendition: {rendition})"
            )

        for attempt in range(self.MAX_RETRIES):
            try:
                self._rate_limit()
                req = urllib.request.Request(url, method="GET")
                with urllib.request.urlopen(req, timeout=60) as response:
                    output_path.parent.mkdir(parents=True, exist_ok=True)
                    with open(output_path, "wb") as f:
                        while True:
                            chunk = response.read(8192)
                            if not chunk:
                                break
                            f.write(chunk)
                return output_path

            except (urllib.error.URLError, TimeoutError) as e:
                if attempt < self.MAX_RETRIES - 1:
                    wait = 5 * (attempt + 1)
                    print(f"  [GIPHY] Download error, retrying in {wait}s...")
                    time.sleep(wait)
                else:
                    raise RuntimeError(f"Giphy download failed: {e}") from e

        return output_path

    def search_and_download_gif(self, query: str, output_path: Path) -> Path:
        """
        Search for a GIF and download the top result (full-frame, original rendition).

        Args:
            query: Search query for the GIF
            output_path: Where to save the downloaded GIF

        Returns:
            Path to the downloaded GIF file

        Raises:
            RuntimeError: If no results found or download fails
        """
        results = self.search_gif(query, limit=3)
        if not results:
            raise RuntimeError(f"No Giphy results found for query: '{query}'")

        # Use the first (most relevant) result, original rendition for full-frame
        return self.download_gif(results[0], output_path, rendition="original")

    def search_and_download_sticker(self, query: str, output_path: Path) -> Path:
        """
        Search for a sticker and download the top result (transparent overlay, fixed_width rendition).

        Args:
            query: Search query for the sticker
            output_path: Where to save the downloaded sticker GIF

        Returns:
            Path to the downloaded sticker GIF file

        Raises:
            RuntimeError: If no results found or download fails
        """
        results = self.search_sticker(query, limit=3)
        if not results:
            raise RuntimeError(f"No Giphy sticker results found for query: '{query}'")

        # Use fixed_width rendition for stickers (smaller, still transparent)
        return self.download_gif(results[0], output_path, rendition="fixed_width")
