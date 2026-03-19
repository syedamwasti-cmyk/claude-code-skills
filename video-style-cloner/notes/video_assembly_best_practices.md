# Video Assembly Best Practices

Lessons learned from assembling style-cloned image+audio videos with ffmpeg.

## Critical: Always Enforce yuv420p Output

**Rule:** Every final video output MUST be `yuv420p` with H.264 `High` profile (not `High 4:4:4 Predictive`).

Most players cannot decode yuv444p. Always:
1. Add `format=yuv420p` as the last video filter in any filter chain
2. Set `-profile:v high -level 4.1 -pix_fmt yuv420p` in output encoding flags
3. Verify with: `ffprobe -v error -select_streams v:0 -show_entries stream=pix_fmt,profile output.mp4`

See `../memory/ffmpeg_yuv420p_fix.md` for the full bug report.

## Ken Burns Effect via zoompan

- Upscale the source image to 2x target resolution BEFORE zoompan (e.g., `scale=3840:2160` for 1920x1080 output) to avoid aliasing during zoom
- Use `zoompan` filter with interpolated `z` (zoom), `x`, `y` expressions
- Always specify `fps=30` and `s=1920x1080` explicitly in zoompan
- Vary the Ken Burns preset per scene for visual variety (zoom in, zoom out, pan L→R, pan R→L)

## Crossfade Transitions with xfade

- **NEVER chain more than 3-4 xfade operations** in a single filter_complex — it corrupts timestamps
- **USE pairwise tree-merge instead:** merge pairs → merge pairs of pairs → etc. (see `../memory/xfade_tree_merge.md`)
- `xfade=transition=fade:duration=0.6` is optimal — 1.0s causes visible ghosting, 0.6s is clean
- Always add `format=yuv420p` after each xfade operation
- Audio uses `acrossfade=d=0.6:c1=tri:c2=tri`
- Use `-preset fast` for merge rounds (re-encoding large clips is slow)
- Set generous timeouts (600s) for later merge rounds

## Transition Strategy: Sequential vs Crossfade

**User-preferred approach: Sequential fade-through-black (NO crossfade)**
- Each clip fades in from black (0.4s), plays voiceover fully, has 0.8s silence, fades out to black (0.4s)
- Clips joined with simple concat demuxer — zero overlap
- The next scene's image and voice NEVER appear until the previous scene has completely finished
- This prevents voiceover overlap which is the #1 user complaint with crossfade approach

**Crossfade approach (use only when specifically requested):**
- Crossfade causes the next scene's image/audio to bleed in before the current finishes
- Even with padding, the overlapping audio is noticeable and feels rushed
- If used: pairwise tree-merge only, 0.6s max duration

## Audio Handling

- Gemini TTS outputs 24000Hz mono WAV — ffmpeg handles resampling to 44100Hz AAC automatically
- Add 0.8s padding after each narration for breathing room before fade-out begins
- 0.4s fade-out on both audio and video at end of each clip
- Use `-b:a 192k` for good quality AAC

## Scene Duration Calculation

```
scene_duration = audio_narration_duration + 0.8s_padding + 0.4s_fade_out
# With 0.4s fade-in: total clip = 0.4 + audio + 0.8 + 0.4 = audio + 1.6s
# Use concat demuxer for assembly (no overlap)
total_video = sum(scene_durations)
```

## Don't Delete Temp Clips Until Verified

Always verify the final output plays correctly BEFORE deleting temp clips. Run:
```bash
ffprobe -v error -select_streams v:0 -show_entries stream=pix_fmt,profile output.mp4
```
If `pix_fmt=yuv420p` and `profile=High`, it's safe to delete temps.

## Recommended Output Settings

```
-c:v libx264 -profile:v high -level 4.1 -preset medium -crf 18
-pix_fmt yuv420p
-c:a aac -b:a 192k
-movflags +faststart
```

`-movflags +faststart` moves the moov atom to the beginning of the file for faster streaming/playback start.

## Gemini TTS Voice Selection

For documentary/narrator style: `Kore` voice works well — deep, serious, clear.
Other good options: `Charon` (deeper), `Aoede` (female narrator).
