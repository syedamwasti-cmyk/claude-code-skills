---
name: ffmpeg xfade yuv444p bug
description: ffmpeg xfade filter chain silently converts yuv420p clips to yuv444p output, producing unplayable video in most players
type: bug_fix
date_discovered: 2026-03-16
---

## Problem

When chaining multiple `xfade` filters in ffmpeg's `-filter_complex`, the output pixel format silently changes to `yuv444p` even if all input clips are `yuv420p`. This produces an H.264 video with `High 4:4:4 Predictive` profile, which most video players (Windows Media Player, browser players, many mobile players) cannot decode.

The video file appears valid (ffprobe shows correct duration, resolution, codec) but simply won't play — a blank screen or error.

## Root Cause

The `xfade` filter internally promotes pixel formats for blending precision. After 11 chained xfade operations, the final output is `yuv444p` regardless of input format.

## Fix

**Always** add `format=yuv420p` as the final filter after the xfade chain, AND specify `-profile:v high -pix_fmt yuv420p` in the output encoding flags:

```python
# After building xfade chain with final output label [outv]:
filter_parts.append("[outv]format=yuv420p[outv2]")

# In ffmpeg command:
cmd = [
    "ffmpeg", "-y",
    *inputs,
    "-filter_complex", filter_str,
    "-map", "[outv2]",  # Use the format-converted label
    "-map", "[outa]",
    "-c:v", "libx264", "-profile:v", "high", "-level", "4.1",
    "-pix_fmt", "yuv420p",  # Belt and suspenders
    ...
]
```

## How to Verify

```bash
ffprobe -v error -select_streams v:0 -show_entries stream=pix_fmt,profile output.mp4
```

Expected: `pix_fmt=yuv420p`, `profile=High`
Bad: `pix_fmt=yuv444p`, `profile=High 4:4:4 Predictive`

## Applies To

Any video assembly workflow that uses ffmpeg xfade transitions — not just video-style-cloner. This affects article-video-generator, youtube-shorts-creator, cartoon-story-video, or any skill that chains xfade filters.
