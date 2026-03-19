# Storyboard JSON Schema (v3.0)

## Overview

The storyboard JSON is the central data structure that flows through the entire pipeline: from Claude's generation, through the audio-first asset pipeline, to Remotion rendering. v3.0 adds background music, transition SFX, WhisperX captions, advanced transitions, spring animations, progress bar, loop ending, and configurable caption styling.

## Full Schema

```json
{
  "meta": {
    "idea": "Original user idea text",
    "title": "Video title for the Short",
    "generated_at": "2026-02-24T10:30:00Z",
    "target_duration_seconds": 45,
    "fps": 30,
    "width": 1080,
    "height": 1920,
    "voice_id": "21m00Tcm4TlvDq8ikWAM",
    "voice_name": "Rachel",
    "tts_model": "eleven_turbo_v2_5",
    "style": "Educational, dramatic lighting, cinematic",
    "visual_mode": "mixed",
    "music": {
      "prompt": "upbeat lo-fi ambient background music, chill vibes",
      "filename": null,
      "volume": 0.15,
      "duck_volume": 0.05,
      "fade_in_ms": 1000,
      "fade_out_ms": 2000
    },
    "show_progress_bar": false,
    "progress_bar_color": "#FFD700",
    "use_whisper_captions": true,
    "loop_ending": false,
    "caption_style": {
      "highlight_color": "#FFD700",
      "text_color": "#FFFFFF",
      "font_size": 52
    }
  },
  "segments": [
    {
      "id": "segment-01",
      "type": "image",
      "narration_text": "Here are 5 space facts that will blow your mind...",
      "duration_seconds": 5,
      "visual_prompt": "Bold 3D text '5 MIND-BLOWING SPACE FACTS' floating over a deep space nebula...",
      "negative_prompt": null,
      "ken_burns_preset": "zoom-in-slow",
      "transition": "fade",
      "asset_filename": null,
      "actual_duration_seconds": null,
      "text_overlay": null,
      "audio_filename": null,
      "audio_duration_seconds": null,
      "padding_seconds": 0.3,
      "transition_sfx": null,
      "is_hook": true,
      "giphy_search": null,
      "giphy_overlay": null
    }
  ],
  "narration": {
    "full_script": "Complete narration text...",
    "estimated_duration_seconds": 45,
    "audio_filename": null,
    "actual_duration_seconds": null,
    "captions_filename": null
  },
  "thumbnail": {
    "prompt": "Eye-catching YouTube thumbnail...",
    "aspect_ratio": "16:9",
    "filename": "thumbnail.png"
  }
}
```

## Field Descriptions

### meta

| Field | Type | Required | Default | Description |
|---|---|---|---|---|
| `idea` | string | yes | — | The user's original idea input |
| `title` | string | yes | — | Title for the YouTube Short |
| `generated_at` | string (ISO 8601) | yes | — | Timestamp of storyboard creation |
| `target_duration_seconds` | number | yes | — | Target video length (30-60) |
| `fps` | number | yes | 30 | Frames per second |
| `width` | number | yes | 1080 | Video width in pixels |
| `height` | number | yes | 1920 | Video height in pixels |
| `voice_id` | string | yes | — | Voice name for Gemini TTS |
| `voice_name` | string | yes | — | Human-readable voice name |
| `tts_model` | string | yes | `gemini-2.5-flash-preview-tts` | TTS model identifier |
| `style` | string | yes | — | Visual style description for consistency |
| `visual_mode` | enum | yes | `mixed` | `"mixed"`, `"images-only"`, or `"videos-only"` |
| `music` | object or null | no | null | Background music configuration (see below) |
| `show_progress_bar` | boolean | no | false | Show thin progress bar at top of video |
| `progress_bar_color` | string | no | `#FFD700` | CSS color for progress bar |
| `use_whisper_captions` | boolean | no | true | Use WhisperX for accurate captions (falls back to proportional) |
| `loop_ending` | boolean | no | false | Cross-dissolve to first segment in last 0.5s for seamless loop |
| `caption_style` | object or null | no | null | Custom caption colors/sizing (see below) |

### meta.music (optional)

| Field | Type | Required | Default | Description |
|---|---|---|---|---|
| `prompt` | string | yes | — | Descriptive prompt for FFmpeg synthetic audio generation |
| `filename` | string or null | no | null | Populated by pipeline (e.g., `background_music.mp3`) |
| `volume` | number | no | 0.15 | Volume during pauses between narration (0.0-1.0) |
| `duck_volume` | number | no | 0.05 | Reduced volume while narration is playing |
| `fade_in_ms` | number | no | 1000 | Fade in duration at video start (ms) |
| `fade_out_ms` | number | no | 2000 | Fade out duration at video end (ms) |

### meta.caption_style (optional)

| Field | Type | Required | Default | Description |
|---|---|---|---|---|
| `highlight_color` | string | no | `#FFD700` | Color for the currently spoken word |
| `text_color` | string | no | `#FFFFFF` | Color for non-active caption words |
| `font_size` | number | no | 52 | Font size for captions in pixels |

### segments[]

| Field | Type | Required | Default | Description |
|---|---|---|---|---|
| `id` | string | yes | — | Unique segment ID (`segment-01`, `segment-02`, ...) |
| `type` | `"video"`, `"image"`, or `"gif"` | yes | — | Whether this is a Veo clip, Gemini image, or Giphy GIF |
| `narration_text` | string | yes | — | What is spoken during this segment |
| `duration_seconds` | number | yes | — | Initial estimated duration (4-8 seconds) |
| `visual_prompt` | string | yes | — | Detailed prompt for Veo or Gemini |
| `negative_prompt` | string or null | no | null | For Veo: what to exclude from generation |
| `ken_burns_preset` | string or null | no | null | Only for `image` type segments |
| `transition` | string | yes | `fade` | Transition effect (see Transitions table) |
| `asset_filename` | string or null | no | null | Populated after generation |
| `actual_duration_seconds` | number or null | no | null | Final visual duration (audio + padding), set by pipeline |
| `text_overlay` | object or null | no | null | Optional on-screen text overlay |
| `audio_filename` | string or null | no | null | Per-segment audio file, set by pipeline |
| `audio_duration_seconds` | number or null | no | null | Actual measured audio duration, set by pipeline |
| `padding_seconds` | number | yes | 0.3 | Silence gap after narration (range 0.1-0.5) |
| `transition_sfx` | object or null | no | null | Sound effect for this segment's transition |
| `is_hook` | boolean | no | false | Mark first segment as hook for algorithm optimization |
| `giphy_search` | string or null | no | null | Giphy search query (only used when `type === "gif"`) |
| `giphy_overlay` | object or null | no | null | Animated sticker overlay from Giphy (see below) |

### transition_sfx (optional per segment)

| Field | Type | Required | Default | Description |
|---|---|---|---|---|
| `prompt` | string | no | — | Descriptive prompt for FFmpeg synthetic audio generation |
| `filename` | string or null | no | null | Populated by pipeline (e.g., `segment-02_sfx.mp3`) |
| `volume` | number | no | 0.5 | SFX playback volume (0.0-1.0) |

### giphy_overlay (optional per segment)

| Field | Type | Required | Default | Description |
|---|---|---|---|---|
| `search` | string | yes | — | Giphy sticker search query |
| `position` | string | no | `"bottom-right"` | Anchor position: `"top-left"`, `"top-right"`, `"bottom-left"`, `"bottom-right"`, `"center"` |
| `scale` | number | no | 0.25 | Fraction of frame width (0.0-1.0). Default 0.25 = 270px on 1080px frame |
| `offset_x` | number | no | 0 | Horizontal pixel offset from anchor position |
| `offset_y` | number | no | 0 | Vertical pixel offset from anchor position |
| `delay_frames` | number | no | 0 | Frames to wait before showing sticker |
| `duration_frames` | number or null | no | null | How long to show sticker (null = entire segment) |
| `filename` | string or null | no | null | Populated by pipeline (e.g., `segment-02_sticker.gif`) |

### text_overlay (optional per segment)

| Field | Type | Required | Default | Description |
|---|---|---|---|---|
| `text` | string | yes | — | Short text to display (1-8 words) |
| `position` | `"top"`, `"center"`, `"bottom"` | no | `"center"` | Where to show the text |
| `style` | string | no | `"bold-fact"` | Visual preset (see below) |
| `animateIn` | string | no | `"slide-up"` | Animation (see below) |
| `color` | string | no | — | Text color override (CSS color) |
| `backgroundColor` | string | no | — | Background color override (CSS color) |
| `fontSize` | number | no | — | Font size override (pixels) |
| `delayFrames` | number | no | 0 | Frames to wait before appearing (at 30fps: 15 = 0.5s) |

### Text Overlay Styles

| Style | Font Size | Description |
|---|---|---|
| `bold-fact` | 56px | Large bold white text with heavy shadow (key statistics) |
| `subtitle-bar` | 36px | Text on semi-transparent dark bar (explanations) |
| `callout` | 44px | Uppercase gold text with shadow (emphasis/warnings) |
| `highlight-box` | 48px | White text on colored box with rounded corners (labels) |
| `minimal` | 32px | Small italic translucent text (subtle annotations) |

### Text Overlay Animations

| Animation | Description |
|---|---|
| `fade` | Simple opacity fade in |
| `slide-up` | Slide up from below with cubic easing |
| `scale-pop` | Pop in with bounce effect |
| `typewriter` | Characters appear one by one |
| `spring-pop` | Spring-based pop with natural bounce (Remotion spring) |
| `spring-slide` | Spring-based slide up with natural overshoot |

### Transitions

| Transition | Description |
|---|---|
| `fade` | Cross-fade (default, most natural) |
| `slide-left` | Slide in from right |
| `slide-up` | Slide up from bottom |
| `wipe-left` | Wipe effect from right to left |
| `wipe-right` | Wipe effect from left to right |
| `wipe-up` | Wipe effect from bottom to top |
| `clock-wipe` | Circular clock wipe effect |
| `flip` | 3D flip transition |
| `none` | Hard cut |

### Ken Burns Presets

| Preset | Start Scale | End Scale | Motion |
|---|---|---|---|
| `zoom-in-slow` | 1.0 | 1.15 | Slowly zoom into center |
| `zoom-out-slow` | 1.15 | 1.0 | Slowly zoom out from center |
| `pan-left` | 1.1 | 1.1 | Pan from right to left |
| `pan-right` | 1.1 | 1.1 | Pan from left to right |
| `zoom-in-top-left` | 1.0 | 1.2 | Zoom into upper-left corner |
| `zoom-out-center` | 1.2 | 1.0 | Zoom out from center |
| `pan-up` | 1.1 | 1.1 | Pan from bottom to top |
| `pan-down` | 1.1 | 1.1 | Pan from top to bottom |
| `zoom-in-bottom-right` | 1.0 | 1.2 | Zoom into bottom-right corner |
| `drift-diagonal` | 1.08 | 1.14 | Gentle diagonal drift with zoom |

### narration

| Field | Type | Required | Description |
|---|---|---|---|
| `full_script` | string | yes | Complete narration text (all segments concatenated) |
| `estimated_duration_seconds` | number | yes | Estimated based on ~150 wpm |
| `audio_filename` | string or null | no | Concatenated voiceover file (`voiceover.mp3`) |
| `actual_duration_seconds` | number or null | no | Actual total audio duration |
| `captions_filename` | string or null | no | Word-level captions JSON (`captions.json`) |

### thumbnail

| Field | Type | Required | Description |
|---|---|---|---|
| `prompt` | string | yes | Gemini image generation prompt for thumbnail |
| `aspect_ratio` | string | yes | Always `"16:9"` for YouTube thumbnails |
| `filename` | string | yes | Output filename (always `thumbnail.png`) |

## Audio-First Timing Flow

The pipeline adjusts timing based on actual audio:

1. **Claude generates storyboard** with `duration_seconds` as initial estimates (~150 wpm)
2. **Phase 1**: Per-segment TTS generates `audio_filename` and measures `audio_duration_seconds`
3. **Phase 1B**: Background music generated via FFmpeg synthetic audio (looped to target duration)
4. **Phase 2**: Updates `actual_duration_seconds` = `audio_duration_seconds` + `padding_seconds`
5. **Phase 2B**: Giphy asset download (GIF segments + sticker overlays, if any)
6. **Phase 3**: Visual generation (Veo + Gemini), **Phase 3B**: Transition SFX generation
7. **Phase 4**: Caption generation — WhisperX per-segment (falls back to proportional)
8. **Remotion renders**: Each segment's visual duration uses `audio_duration_seconds` + `padding_seconds`
9. **Per-segment audio**: Each segment plays its own audio at its start frame (not a global voiceover)

This ensures a scene **never changes** while its narration is still playing.

## Notes

- Fields marked `null` are populated by `generate_assets.py` after API calls complete
- The storyboard JSON is passed directly to Remotion as `--props` for rendering
- All v3.0 features are optional and default to off — v2.0 storyboards work unchanged
- `padding_seconds` controls the silence gap between narration ending and next scene
- Use larger padding (0.5s) for dramatic pauses, smaller (0.1s) for fast-paced content
- The `narration.audio_filename` is a concatenated reference file; actual playback uses per-segment files
- Audio is normalized to -14 LUFS (YouTube standard) when FFmpeg is available
