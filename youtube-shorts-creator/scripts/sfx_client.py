"""
Sound Effects Client

Generates background music and transition sound effects using FFmpeg
synthetic audio (lavfi inputs). No external API keys required.

Uses sine waves, noise generators, and filters to create ambient music,
transition whooshes, and other sound effects locally.
"""

import shutil
import subprocess
from pathlib import Path


class SFXClient:
    MAX_RETRIES = 3

    def __init__(self):
        if not shutil.which("ffmpeg"):
            raise RuntimeError(
                "FFmpeg is required for synthetic sound generation. "
                "Please install FFmpeg and ensure it is on your PATH."
            )

    def generate_sound(
        self,
        text: str,
        output_path: Path,
        duration_seconds: float = None,
        loop: bool = False,
    ) -> Path:
        """
        Generate a synthetic sound effect using FFmpeg lavfi inputs.

        Args:
            text: Descriptive prompt — keywords are parsed to choose a style
            output_path: Where to save the generated audio file
            duration_seconds: Target duration in seconds (default: 10)
            loop: If True and duration > generated clip, loop with FFmpeg

        Returns:
            Path to the generated audio file
        """
        duration = duration_seconds or 10.0
        prompt_lower = text.lower()

        # Choose FFmpeg filter graph based on prompt keywords
        filter_graph = self._select_filter_graph(prompt_lower, duration)

        output_path.parent.mkdir(parents=True, exist_ok=True)

        for attempt in range(self.MAX_RETRIES):
            try:
                cmd = [
                    "ffmpeg", "-y",
                    "-f", "lavfi",
                    "-i", filter_graph,
                    "-t", str(duration),
                    "-codec:a", "libmp3lame",
                    "-b:a", "192k",
                    str(output_path),
                ]
                subprocess.run(
                    cmd,
                    capture_output=True,
                    check=True,
                    timeout=60,
                )

                # If loop requested and target duration exceeds generated clip
                if loop and duration_seconds:
                    actual_dur = self._get_duration(output_path)
                    if actual_dur > 0 and duration_seconds > actual_dur + 1.0:
                        output_path = self._loop_audio(
                            output_path, duration_seconds
                        )

                print(f"  [SFX] Generated synthetic audio -> {output_path.name}")
                return output_path

            except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as e:
                if attempt < self.MAX_RETRIES - 1:
                    print(f"  [SFX] FFmpeg attempt {attempt + 1} failed, retrying...")
                else:
                    stderr = ""
                    if hasattr(e, "stderr") and e.stderr:
                        stderr = e.stderr.decode("utf-8", errors="replace")
                    raise RuntimeError(
                        f"FFmpeg synthetic audio generation failed: {stderr}"
                    ) from e

    def _select_filter_graph(self, prompt: str, duration: float) -> str:
        """
        Select an FFmpeg lavfi filter graph based on prompt keywords.

        Returns a filter graph string for use with -f lavfi -i.
        """
        # Transition / whoosh sounds (short bursts)
        if any(kw in prompt for kw in ["whoosh", "transition", "swipe", "swoosh"]):
            return (
                "anoisesrc=d={dur}:c=pink:r=44100:a=0.3,"
                "highpass=f=800,"
                "lowpass=f=4000,"
                "afade=t=in:ss=0:d=0.1,"
                "afade=t=out:st={fade_out}:d=0.3,"
                "aecho=0.6:0.3:20:0.4"
            ).format(dur=min(duration, 2.0), fade_out=max(0.1, min(duration, 2.0) - 0.3))

        # Upbeat / energetic music
        if any(kw in prompt for kw in ["upbeat", "energetic", "driving", "fast", "high energy"]):
            return (
                "sine=f=220:d={dur},"
                "amod=sine=f=4,"
                "volume=0.15"
                "[s1];"
                "sine=f=330:d={dur},"
                "amod=sine=f=6,"
                "volume=0.1"
                "[s2];"
                "sine=f=440:d={dur},"
                "amod=sine=f=8,"
                "volume=0.08"
                "[s3];"
                "anoisesrc=d={dur}:c=pink:r=44100:a=0.05,"
                "highpass=f=2000,"
                "lowpass=f=6000"
                "[n1];"
                "[s1][s2][s3][n1]amix=inputs=4:duration=longest,"
                "afade=t=in:ss=0:d=1,"
                "afade=t=out:st={fade_out}:d=2"
            ).format(dur=duration, fade_out=max(0, duration - 2))

        # Dramatic / cinematic music
        if any(kw in prompt for kw in ["dramatic", "cinematic", "tension", "epic", "dark", "intense"]):
            return (
                "sine=f=55:d={dur},"
                "volume=0.2"
                "[bass];"
                "sine=f=110:d={dur},"
                "amod=sine=f=0.5,"
                "volume=0.12"
                "[sub];"
                "sine=f=165:d={dur},"
                "amod=sine=f=0.3,"
                "volume=0.08"
                "[mid];"
                "anoisesrc=d={dur}:c=brown:r=44100:a=0.08,"
                "lowpass=f=400"
                "[rumble];"
                "[bass][sub][mid][rumble]amix=inputs=4:duration=longest,"
                "afade=t=in:ss=0:d=2,"
                "afade=t=out:st={fade_out}:d=2"
            ).format(dur=duration, fade_out=max(0, duration - 2))

        # Inspiring / motivational / hopeful
        if any(kw in prompt for kw in ["inspiring", "hopeful", "motivational", "uplifting", "building"]):
            return (
                "sine=f=130.81:d={dur},"
                "volume=0.12"
                "[c3];"
                "sine=f=164.81:d={dur},"
                "amod=sine=f=0.8,"
                "volume=0.10"
                "[e3];"
                "sine=f=196:d={dur},"
                "amod=sine=f=1.2,"
                "volume=0.08"
                "[g3];"
                "sine=f=261.63:d={dur},"
                "amod=sine=f=0.5,"
                "volume=0.06"
                "[c4];"
                "[c3][e3][g3][c4]amix=inputs=4:duration=longest,"
                "afade=t=in:ss=0:d=1.5,"
                "afade=t=out:st={fade_out}:d=2"
            ).format(dur=duration, fade_out=max(0, duration - 2))

        # Ambient / lo-fi / chill (default for most music prompts)
        if any(kw in prompt for kw in ["ambient", "lo-fi", "lofi", "chill", "gentle", "calm", "soft", "subtle"]):
            return (
                "sine=f=80:d={dur},"
                "volume=0.12"
                "[bass];"
                "sine=f=160:d={dur},"
                "amod=sine=f=0.3,"
                "volume=0.08"
                "[pad1];"
                "sine=f=240:d={dur},"
                "amod=sine=f=0.2,"
                "volume=0.05"
                "[pad2];"
                "anoisesrc=d={dur}:c=brown:r=44100:a=0.04,"
                "lowpass=f=800"
                "[warmth];"
                "[bass][pad1][pad2][warmth]amix=inputs=4:duration=longest,"
                "afade=t=in:ss=0:d=1,"
                "afade=t=out:st={fade_out}:d=2"
            ).format(dur=duration, fade_out=max(0, duration - 2))

        # Default: ambient brown noise drone with sine sub-bass
        return (
            "sine=f=75:d={dur},"
            "volume=0.12"
            "[sub];"
            "sine=f=150:d={dur},"
            "amod=sine=f=0.4,"
            "volume=0.07"
            "[tone];"
            "anoisesrc=d={dur}:c=brown:r=44100:a=0.06,"
            "lowpass=f=600"
            "[noise];"
            "[sub][tone][noise]amix=inputs=3:duration=longest,"
            "afade=t=in:ss=0:d=1,"
            "afade=t=out:st={fade_out}:d=2"
        ).format(dur=duration, fade_out=max(0, duration - 2))

    def _loop_audio(self, audio_path: Path, target_seconds: float) -> Path:
        """Loop an audio file to reach target duration using FFmpeg."""
        if not shutil.which("ffmpeg"):
            print("  [SFX] FFmpeg not available, skipping loop")
            return audio_path

        looped_path = audio_path.with_name(
            audio_path.stem + "_looped" + audio_path.suffix
        )

        try:
            # Use FFmpeg stream_loop + duration trim for seamless looping
            subprocess.run(
                [
                    "ffmpeg", "-y",
                    "-stream_loop", "-1",
                    "-i", str(audio_path),
                    "-t", str(target_seconds),
                    "-af", f"afade=t=out:st={target_seconds - 2}:d=2",
                    "-codec:a", "libmp3lame",
                    "-b:a", "192k",
                    str(looped_path),
                ],
                capture_output=True,
                check=True,
                timeout=60,
            )
            # Replace original with looped version
            looped_path.replace(audio_path)
            return audio_path

        except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as e:
            print(f"  [SFX] Loop failed: {e}")
            looped_path.unlink(missing_ok=True)
            return audio_path

    @staticmethod
    def _get_duration(audio_path: Path) -> float:
        """Get audio duration using ffprobe."""
        try:
            result = subprocess.run(
                [
                    "ffprobe", "-v", "error",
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
            return 0.0
