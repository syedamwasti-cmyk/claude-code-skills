import { z } from "zod";

export const KenBurnsPresetSchema = z.enum([
  "zoom-in-slow",
  "zoom-out-slow",
  "pan-left",
  "pan-right",
  "zoom-in-top-left",
  "zoom-out-center",
  "pan-up",
  "pan-down",
  "zoom-in-bottom-right",
  "drift-diagonal",
]);

export type KenBurnsPreset = z.infer<typeof KenBurnsPresetSchema>;

export const TransitionTypeSchema = z.enum([
  "fade",
  "slide-left",
  "slide-up",
  "none",
  "wipe-left",
  "wipe-right",
  "wipe-up",
  "clock-wipe",
  "flip",
]);

export type TransitionType = z.infer<typeof TransitionTypeSchema>;

export const TextOverlaySchema = z.object({
  text: z.string(),
  position: z.enum(["top", "center", "bottom"]).default("center"),
  style: z
    .enum([
      "bold-fact",
      "subtitle-bar",
      "callout",
      "minimal",
      "highlight-box",
    ])
    .default("bold-fact"),
  animateIn: z
    .enum([
      "fade",
      "slide-up",
      "typewriter",
      "scale-pop",
      "spring-pop",
      "spring-slide",
    ])
    .default("slide-up"),
  color: z.string().optional(),
  backgroundColor: z.string().optional(),
  fontSize: z.number().optional(),
  delayFrames: z.number().optional(),
});

export type TextOverlayConfig = z.infer<typeof TextOverlaySchema>;

// Phase D: Transition sound effects
export const TransitionSFXSchema = z.object({
  prompt: z.string().optional(),
  filename: z.string().nullable().optional(),
  volume: z.number().default(0.5),
});

export type TransitionSFXConfig = z.infer<typeof TransitionSFXSchema>;

// Phase G: Giphy animated sticker overlays
export const GiphyOverlaySchema = z.object({
  search: z.string(),
  position: z.enum(["top-left", "top-right", "bottom-left", "bottom-right", "center"]).default("bottom-right"),
  scale: z.number().default(0.25),
  offset_x: z.number().default(0),
  offset_y: z.number().default(0),
  delay_frames: z.number().default(0),
  duration_frames: z.number().nullable().optional(),
  filename: z.string().nullable().optional(),
});

export type GiphyOverlayConfig = z.infer<typeof GiphyOverlaySchema>;

export const SegmentSchema = z.object({
  id: z.string(),
  type: z.enum(["video", "image", "gif"]),
  narration_text: z.string(),
  duration_seconds: z.number(),
  visual_prompt: z.string(),
  negative_prompt: z.string().nullable().optional(),
  ken_burns_preset: KenBurnsPresetSchema.nullable().optional(),
  transition: TransitionTypeSchema.default("fade"),
  asset_filename: z.string().nullable().optional(),
  actual_duration_seconds: z.number().nullable().optional(),
  text_overlay: TextOverlaySchema.nullable().optional(),
  // Per-segment audio fields for perfect sync
  audio_filename: z.string().nullable().optional(),
  audio_duration_seconds: z.number().nullable().optional(),
  padding_seconds: z.number().default(0.3),
  // Phase D: Transition sound effects
  transition_sfx: TransitionSFXSchema.nullable().optional(),
  // Phase E: Hook optimization
  is_hook: z.boolean().default(false),
  // Phase G: Giphy integration
  giphy_search: z.string().nullable().optional(),
  giphy_overlay: GiphyOverlaySchema.nullable().optional(),
});

export type Segment = z.infer<typeof SegmentSchema>;

// Phase A: Background music configuration
export const MusicSchema = z.object({
  prompt: z.string(),
  filename: z.string().nullable().optional(),
  volume: z.number().default(0.15),
  duck_volume: z.number().default(0.05),
  fade_in_ms: z.number().default(1000),
  fade_out_ms: z.number().default(2000),
});

export type MusicConfig = z.infer<typeof MusicSchema>;

// Phase F: Caption styling
export const CaptionStyleSchema = z.object({
  highlight_color: z.string().default("#FFD700"),
  text_color: z.string().default("#FFFFFF"),
  font_size: z.number().default(52),
});

export type CaptionStyleConfig = z.infer<typeof CaptionStyleSchema>;

export const MetaSchema = z.object({
  idea: z.string(),
  title: z.string(),
  generated_at: z.string(),
  target_duration_seconds: z.number(),
  fps: z.number().default(30),
  width: z.number().default(1080),
  height: z.number().default(1920),
  voice_id: z.string(),
  voice_name: z.string(),
  tts_model: z.string().default("eleven_turbo_v2_5"),
  style: z.string(),
  visual_mode: z
    .enum(["mixed", "images-only", "videos-only"])
    .default("mixed"),
  // Phase A: Background music
  music: MusicSchema.nullable().optional(),
  // Phase B: Progress bar
  show_progress_bar: z.boolean().default(false),
  progress_bar_color: z.string().default("#FFD700"),
  // Phase C: Whisper captions
  use_whisper_captions: z.boolean().default(true),
  // Phase E: Loop ending
  loop_ending: z.boolean().default(false),
  // Phase F: Caption styling
  caption_style: CaptionStyleSchema.nullable().optional(),
});

export const NarrationSchema = z.object({
  full_script: z.string(),
  estimated_duration_seconds: z.number(),
  audio_filename: z.string().nullable().optional(),
  actual_duration_seconds: z.number().nullable().optional(),
  captions_filename: z.string().nullable().optional(),
});

export const ThumbnailSchema = z.object({
  prompt: z.string(),
  aspect_ratio: z.string().default("16:9"),
  filename: z.string().default("thumbnail.png"),
});

export const StoryboardSchema = z.object({
  meta: MetaSchema,
  segments: z.array(SegmentSchema),
  narration: NarrationSchema,
  thumbnail: ThumbnailSchema,
});

export type StoryboardProps = z.infer<typeof StoryboardSchema>;
