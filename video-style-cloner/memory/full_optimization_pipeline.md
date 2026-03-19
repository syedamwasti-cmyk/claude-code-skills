---
name: Complete video optimization pipeline for Teal Noir Mannequin Cinema
description: All optimizations that produce 9.6/10 rated documentary videos — Ken Burns, film grain, ambient drone, foley SFX, brightness boost, sequential transitions
type: feedback
---

## Complete Optimization Pipeline (Proven 9.6/10)

When creating videos in the Teal Noir Mannequin Cinema style, apply ALL of the following optimizations by default. This pipeline was iteratively developed and validated through Gemini video analysis across 3 improvement rounds (8.5 → 9.2 → 9.6/10).

### 1. Ken Burns Zoom/Pan (25% range)
- Scale source image to 2x resolution before zoompan
- Use 20-25% zoom range (NOT 10-15% — too subtle to notice)
- Vary presets per scene: zoom-in+drift, zoom-out, pan-left+zoom, pan-right, diagonal
- 10 preset variations cycling through scenes

### 2. Film Grain Overlay (8% opacity)
- Generate 10s grain loop: `color=gray → noise=alls=25:allf=t → eq=contrast=1.5:brightness=-0.1`
- Blend over each scene with `blend=all_mode=overlay:all_opacity=0.08`
- Creates 1970s archival footage feel, unifies AI-generated images

### 3. Atmospheric Dark Ambient Drone (12% volume)
- Generate with: `anoisesrc=pink → lowpass=200 → highpass=30 → bass=g=3:f=80 → volume=0.4`
- Mix at 12% volume underneath narration
- Fills silence gaps between sentences, adds tension without overpowering voice
- Use different time offsets per scene to avoid repetition: `atrim=start={(i-1)*12}`

### 4. Foley Sound Effects (8% volume, scene-specific)
- **Typewriter clicks**: Newsroom/journalist scenes — `anoisesrc=white → highpass=2000 → lowpass=6000 → agate`
- **Tape reel whir**: Recording/tape scenes — `anoisesrc=pink → lowpass=800 → tremolo=f=4`
- **Camera shutters**: Press/photography scenes — `anoisesrc=white → highpass=1000 → agate`
- **Gavel thuds**: Court/hearing scenes — `anoisesrc=brown → lowpass=300 → agate`
- Mix at 8% volume — subtle texture, never competing with narration
- **Lesson**: Keep foley 1-2dB below narration to ensure voice stays focal

### 5. Brightness Boost on Dark Scenes
- Apply `eq=brightness=0.04:contrast=1.05` on scenes with very dark environments
- Target: break-in scenes, parking garages, alleys, prison scenes
- Maintains noir atmosphere while preventing detail crushing

### 6. Tighter Text Scene Pacing
- Regular scenes: 0.8s silence after narration + 0.4s fade-out
- Text-only scenes: 0.4s silence after narration + 0.4s fade-out
- Text cards should feel like "sharp punctuation marks" not lingering slides

### 7. Sequential Fade-Through-Black Transitions (NO crossfade)
- Each clip: 0.4s fade-in from black → full voiceover → silence → 0.4s fade-out to black
- Concat with demuxer — ZERO overlap between scenes
- **Critical**: Next scene's image/voice must NEVER appear before previous scene fully fades out

### 8. Technical Requirements
- Always yuv420p, H.264 High profile, level 4.1
- `-preset fast -crf 18` for clips, stream copy for concat
- `-movflags +faststart` on final output
- Verify timestamps with ffprobe after assembly

### Audio Pipeline Per Clip
```
[narration] → aformat=mono/44100 → [voice]
[drone] → atrim → volume=0.12 → aformat → [bg]
[foley] → atrim → volume=0.08 → aformat → [sfx]  (optional)
[voice][bg][sfx] → amix → afade=out → [final_audio]
```

### Video Pipeline Per Clip
```
[image] → scale=2x → zoompan(25%) → [main]
[grain] → loop → trim → scale → [grain]
[main][grain] → blend=overlay:0.08 → [blended]
[blended] → eq=brightness (if dark) → fade_in → fade_out → yuv420p → [final_video]
```

**How to apply:** Use ALL of these by default when building Teal Noir Mannequin Cinema videos. This is the proven, user-validated formula that produces YouTube-ready 9.6/10 content.
