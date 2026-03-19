"""
Text-to-Speech Client

Primary: Gemini TTS (gemini-2.5-flash-preview-tts) - uses GEMINI_API_KEY
Fallback: Google Cloud TTS (Chirp 3 HD) - uses GOOGLE_APPLICATION_CREDENTIALS

Supports both full-script and per-segment audio generation for perfect sync.
"""

import os
import json
import base64
import wave
import struct
import shutil
import time
import subprocess
import urllib.request
import urllib.error
from pathlib import Path


# Mapping from user-friendly voice names to Gemini TTS voice names
VOICE_NAME_TO_GEMINI = {
    "Rachel": "Sulafat",       # Female, Warm
    "Domi": "Laomedeia",       # Female, Upbeat
    "Bella": "Achernar",       # Female, Soft
    "Antoni": "Sadaltager",    # Male, Knowledgeable
    "Josh": "Charon",          # Male, Informative
    "Arnold": "Alnilam",       # Male, Firm
    "Adam": "Iapetus",         # Male, Clear
    "Sam": "Fenrir",           # Male, Dynamic
}


class TTSClient:
    GEMINI_TTS_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent"
    GOOGLE_TTS_URL = "https://texttospeech.googleapis.com/v1/text:synthesize"
    MAX_RETRIES = 3

    def __init__(
        self,
        gemini_key: str = None,
        google_credentials: str = None,
    ):
        # Build list of API keys for rotation on quota exhaustion
        self._gemini_keys = []
        primary = gemini_key or os.environ.get("GEMINI_API_KEY", "")
        if primary:
            self._gemini_keys.append(primary)
        secondary = os.environ.get("GEMINI_API_KEY_2", "")
        if secondary and secondary not in self._gemini_keys:
            self._gemini_keys.append(secondary)
        self.gemini_key = self._gemini_keys[0] if self._gemini_keys else ""
        self._current_key_index = 0
        self.google_credentials = google_credentials or os.environ.get(
            "GOOGLE_APPLICATION_CREDENTIALS", ""
        )

    def _rotate_gemini_key(self) -> bool:
        """Try switching to the next available Gemini API key. Returns True if rotated."""
        if len(self._gemini_keys) <= 1:
            return False
        self._current_key_index = (self._current_key_index + 1) % len(self._gemini_keys)
        self.gemini_key = self._gemini_keys[self._current_key_index]
        print(f"  [TTS] Rotated to API key #{self._current_key_index + 1}")
        return True

    def generate_segment_audio(
        self,
        text: str,
        output_path: Path,
        voice_id: str = "21m00Tcm4TlvDq8ikWAM",
        model_id: str = "eleven_turbo_v2_5",
        voice_name: str = "Josh",
    ) -> dict:
        """
        Generate TTS audio for a single segment's narration text.
        Returns dict with: path (Path), duration (float), filename (str).
        """
        actual_path = self.generate_voiceover(
            text=text,
            output_path=output_path,
            voice_id=voice_id,
            model_id=model_id,
            voice_name=voice_name,
        )
        duration = self.get_audio_duration(actual_path)
        return {
            "path": actual_path,
            "duration": duration,
            "filename": actual_path.name,
        }

    def generate_voiceover(
        self,
        text: str,
        output_path: Path,
        voice_id: str = "21m00Tcm4TlvDq8ikWAM",
        model_id: str = "eleven_turbo_v2_5",
        voice_name: str = "Josh",
    ) -> Path:
        """Generate voiceover audio. Gemini TTS -> OpenAI TTS -> Google Cloud TTS."""
        # Primary: Gemini TTS
        if self.gemini_key:
            try:
                gemini_voice = VOICE_NAME_TO_GEMINI.get(voice_name, "Charon")
                result = self._gemini_tts(text, output_path, gemini_voice)
                if result:
                    return result
            except Exception as e:
                print(f"  [TTS] Gemini TTS failed: {e}")

        # Fallback 1: OpenAI TTS
        openai_key = os.environ.get("OPENAI_API_KEY", "")
        if openai_key:
            try:
                print(f"  [TTS] Falling back to OpenAI TTS...")
                return self._openai_tts(text, output_path, openai_key)
            except Exception as e:
                print(f"  [TTS] OpenAI TTS failed: {e}")

        # Fallback 2: Google Cloud TTS
        if self.google_credentials:
            try:
                print(f"  [TTS] Falling back to Google Cloud TTS...")
                return self._google_tts(text, output_path)
            except Exception as e:
                raise RuntimeError(
                    f"All TTS providers failed. Google TTS error: {e}"
                ) from e

        raise RuntimeError(
            "No TTS provider available. Set GEMINI_API_KEY, OPENAI_API_KEY, or GOOGLE_APPLICATION_CREDENTIALS."
        )

    def _gemini_tts(
        self,
        text: str,
        output_path: Path,
        voice_name: str = "Charon",
    ) -> Path:
        """Generate audio using Gemini TTS API. Returns PCM converted to MP3."""
        url = f"{self.GEMINI_TTS_URL}?key={self.gemini_key}"

        body = {
            "contents": [
                {
                    "parts": [{"text": text}]
                }
            ],
            "generationConfig": {
                "responseModalities": ["AUDIO"],
                "speechConfig": {
                    "voiceConfig": {
                        "prebuiltVoiceConfig": {
                            "voiceName": voice_name
                        }
                    }
                },
            },
        }

        data = json.dumps(body).encode("utf-8")

        for attempt in range(self.MAX_RETRIES):
            try:
                req = urllib.request.Request(
                    url,
                    data=data,
                    headers={
                        "Content-Type": "application/json",
                    },
                    method="POST",
                )

                with urllib.request.urlopen(req, timeout=180) as response:
                    result = json.loads(response.read().decode("utf-8"))

                # Extract audio data from response
                audio_data = None
                try:
                    candidates = result.get("candidates", [])
                    for candidate in candidates:
                        parts = candidate.get("content", {}).get("parts", [])
                        for part in parts:
                            inline_data = part.get("inlineData", {})
                            if inline_data.get("mimeType", "").startswith("audio/"):
                                audio_data = inline_data.get("data")
                                break
                        if audio_data:
                            break
                except (KeyError, IndexError, TypeError):
                    pass

                if not audio_data:
                    raise RuntimeError("No audio data in Gemini TTS response")

                # Decode base64 PCM data (s16le, 24000 Hz, mono)
                pcm_bytes = base64.b64decode(audio_data)
                output_path.parent.mkdir(parents=True, exist_ok=True)

                # Write as WAV file
                wav_path = output_path.with_suffix(".wav")
                with wave.open(str(wav_path), "wb") as wf:
                    wf.setnchannels(1)
                    wf.setsampwidth(2)
                    wf.setframerate(24000)
                    wf.writeframes(pcm_bytes)

                # Convert to MP3 if ffmpeg available
                if shutil.which("ffmpeg") and output_path.suffix.lower() == ".mp3":
                    try:
                        subprocess.run(
                            [
                                "ffmpeg", "-y",
                                "-i", str(wav_path),
                                "-codec:a", "libmp3lame",
                                "-b:a", "192k",
                                str(output_path),
                            ],
                            capture_output=True,
                            check=True,
                        )
                        wav_path.unlink()
                        print(f"  [TTS] Gemini TTS: Generated with voice '{voice_name}' -> {output_path.name}")
                        return output_path
                    except (subprocess.CalledProcessError, FileNotFoundError):
                        pass

                # Fall back to WAV
                final_path = output_path.with_suffix(".wav")
                if final_path != wav_path and wav_path.exists():
                    os.rename(str(wav_path), str(final_path))
                print(f"  [TTS] Gemini TTS: Generated with voice '{voice_name}' -> {final_path.name}")
                return final_path

            except urllib.error.HTTPError as e:
                if e.code == 429:
                    # Try rotating to secondary key before retrying
                    if self._rotate_gemini_key():
                        url = f"{self.GEMINI_TTS_URL}?key={self.gemini_key}"
                        print(f"  [TTS] Quota exceeded, switched API key. Retrying...")
                        continue
                    if attempt < self.MAX_RETRIES - 1:
                        wait = 30 * (attempt + 1)
                        print(f"  [TTS] Rate limited. Waiting {wait}s before retry...")
                        time.sleep(wait)
                    else:
                        error_body = e.read().decode("utf-8") if e.fp else ""
                        raise RuntimeError(
                            f"Gemini TTS API error {e.code}: {error_body}"
                        ) from e
                elif attempt < self.MAX_RETRIES - 1:
                    print(f"  [TTS] Gemini TTS error {e.code}, retrying in 10s...")
                    time.sleep(10)
                else:
                    error_body = e.read().decode("utf-8") if e.fp else ""
                    raise RuntimeError(
                        f"Gemini TTS API error {e.code}: {error_body}"
                    ) from e

    def _google_tts(self, text: str, output_path: Path) -> Path:
        """Generate audio using Google Cloud TTS (Chirp 3 HD)."""
        try:
            token_result = subprocess.run(
                ["gcloud", "auth", "print-access-token"],
                capture_output=True,
                text=True,
                check=True,
            )
            access_token = token_result.stdout.strip()
        except (subprocess.CalledProcessError, FileNotFoundError) as e:
            raise RuntimeError(
                "Failed to get Google Cloud access token. "
                "Ensure gcloud CLI is installed and authenticated."
            ) from e

        body = {
            "input": {"text": text},
            "voice": {
                "languageCode": "en-US",
                "name": "en-US-Chirp3-HD-Charon",
            },
            "audioConfig": {
                "audioEncoding": "MP3",
            },
        }

        data = json.dumps(body).encode("utf-8")
        req = urllib.request.Request(
            self.GOOGLE_TTS_URL,
            data=data,
            headers={
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json",
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(req, timeout=120) as response:
                result = json.loads(response.read().decode("utf-8"))

            audio_content = result.get("audioContent", "")
            if not audio_content:
                raise RuntimeError("No audio content in Google TTS response")

            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, "wb") as f:
                f.write(base64.b64decode(audio_content))

            return output_path

        except urllib.error.HTTPError as e:
            error_body = e.read().decode("utf-8") if e.fp else ""
            raise RuntimeError(
                f"Google TTS API error {e.code}: {error_body}"
            ) from e

    def _openai_tts(self, text: str, output_path: Path, api_key: str) -> Path:
        """Generate audio using OpenAI TTS API (tts-1-hd, onyx voice)."""
        url = "https://api.openai.com/v1/audio/speech"
        body = {
            "model": "tts-1-hd",
            "input": text,
            "voice": "onyx",  # Deep male voice, good for documentary
            "response_format": "mp3",
        }
        data = json.dumps(body).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=data,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )

        for attempt in range(self.MAX_RETRIES):
            try:
                with urllib.request.urlopen(req, timeout=120) as response:
                    output_path.parent.mkdir(parents=True, exist_ok=True)
                    with open(output_path, "wb") as f:
                        while True:
                            chunk = response.read(8192)
                            if not chunk:
                                break
                            f.write(chunk)
                print(f"  [TTS] OpenAI TTS: Generated with voice 'onyx' -> {output_path.name}")
                return output_path
            except urllib.error.HTTPError as e:
                if e.code == 429 and attempt < self.MAX_RETRIES - 1:
                    wait = 10 * (attempt + 1)
                    print(f"  [TTS] OpenAI rate limited. Waiting {wait}s...")
                    time.sleep(wait)
                elif attempt < self.MAX_RETRIES - 1:
                    print(f"  [TTS] OpenAI error {e.code}, retrying...")
                    time.sleep(5)
                else:
                    error_body = e.read().decode("utf-8") if e.fp else ""
                    raise RuntimeError(
                        f"OpenAI TTS API error {e.code}: {error_body}"
                    ) from e

    @staticmethod
    def get_audio_duration(audio_path: Path) -> float:
        """Get duration of audio file in seconds using ffprobe, with fallbacks."""
        try:
            result = subprocess.run(
                [
                    "ffprobe",
                    "-v", "error",
                    "-show_entries", "format=duration",
                    "-of", "default=noprint_wrappers=1:nokey=1",
                    str(audio_path),
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            return float(result.stdout.strip())
        except (subprocess.CalledProcessError, FileNotFoundError, ValueError):
            pass

        # Fallback: read WAV header
        if audio_path.suffix.lower() == ".wav":
            try:
                with wave.open(str(audio_path), "rb") as wf:
                    return wf.getnframes() / wf.getframerate()
            except Exception:
                pass

        # Last resort: estimate from file size (MP3 ~128kbps)
        try:
            file_size = audio_path.stat().st_size
            return file_size / (128 * 1000 / 8)
        except Exception:
            return 5.0  # Safe default

    @staticmethod
    def concatenate_audio_files(
        audio_files: list,
        output_path: Path,
        silence_between: float = 0.0,
    ) -> Path:
        """
        Concatenate multiple audio files into one using ffmpeg.
        Optionally insert silence between each file.
        Returns the output path.
        """
        if not audio_files:
            raise ValueError("No audio files to concatenate")

        if len(audio_files) == 1:
            # Single file — just copy it
            shutil.copy2(str(audio_files[0]), str(output_path))
            return output_path

        if not shutil.which("ffmpeg"):
            raise RuntimeError("ffmpeg is required for audio concatenation")

        output_path.parent.mkdir(parents=True, exist_ok=True)

        if silence_between > 0:
            # Build a complex filter that adds silence gaps
            inputs = []
            filter_parts = []
            for i, f in enumerate(audio_files):
                inputs.extend(["-i", str(f)])
                # Normalize each input to same format
                filter_parts.append(f"[{i}:a]aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=mono[a{i}];")
                if i < len(audio_files) - 1:
                    # Add silence after each segment except the last
                    filter_parts.append(
                        f"aevalsrc=0:d={silence_between}:s=44100:c=mono[s{i}];"
                    )

            # Build concat string
            concat_inputs = []
            for i in range(len(audio_files)):
                concat_inputs.append(f"[a{i}]")
                if i < len(audio_files) - 1:
                    concat_inputs.append(f"[s{i}]")

            n = len(audio_files) * 2 - 1  # segments + silences
            filter_str = "".join(filter_parts)
            filter_str += f"{''.join(concat_inputs)}concat=n={n}:v=0:a=1[out]"

            cmd = [
                "ffmpeg", "-y",
                *inputs,
                "-filter_complex", filter_str,
                "-map", "[out]",
                "-codec:a", "libmp3lame",
                "-b:a", "192k",
                str(output_path),
            ]
        else:
            # Simple concat using file list
            concat_list = output_path.parent / "_concat_list.txt"
            with open(concat_list, "w") as f:
                for audio_file in audio_files:
                    # ffmpeg concat requires forward slashes and escaped single quotes
                    safe_path = str(audio_file).replace("\\", "/").replace("'", "'\\''")
                    f.write(f"file '{safe_path}'\n")

            cmd = [
                "ffmpeg", "-y",
                "-f", "concat",
                "-safe", "0",
                "-i", str(concat_list),
                "-codec:a", "libmp3lame",
                "-b:a", "192k",
                str(output_path),
            ]

        try:
            subprocess.run(cmd, capture_output=True, check=True, timeout=120)
        except subprocess.CalledProcessError as e:
            stderr = e.stderr.decode("utf-8", errors="replace") if e.stderr else ""
            raise RuntimeError(f"Audio concatenation failed: {stderr}") from e
        finally:
            # Clean up temp file
            concat_list = output_path.parent / "_concat_list.txt"
            if concat_list.exists():
                concat_list.unlink()

        return output_path
