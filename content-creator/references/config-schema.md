# Content Config Schema Reference (v3.0.0)

The `content-config.json` file is the configuration input for the content-creator skill. It can be generated via the CLI questionnaire or the companion web app. Version 3.0.0 uses **per-platform configurations** — each platform has its own complete content strategy.

## Top-Level Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `version` | string | Yes | Schema version. Current: `"3.0.0"` |
| `created_at` | string | Yes | ISO 8601 datetime of when the config was created |
| `platforms` | object | Yes | Platform selection and per-platform configurations |
| `schedule` | object | Yes | Duration, start date, timezone (shared across all platforms) |

---

## `platforms`

### `platforms.selected`
- **Type:** `string[]`
- **Valid values:** `twitter`, `instagram`, `linkedin`, `facebook`, `bluesky`, `youtube`, `threads`, `tiktok`
- **Description:** Which platforms to generate content for. Only selected platforms get posts.

### `platforms.configs.<platform>`

Each selected platform has its own complete configuration object containing posting settings, content strategy, series, carousels, and visual style.

#### Posting Settings

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `posts_per_day` | number (0-10) | Varies | How many posts per day on this platform |
| `time_slots` | string[] | Varies | Array of `"HH:MM"` times (24-hour format) |
| `content_types` | string[] | Varies | What types of content to generate |
| `hashtag_count` | `{ min, max }` | Varies | Hashtag range for this platform |

**Default posts_per_day by platform:**
- Twitter: 3
- Instagram: 2
- LinkedIn: 1
- Facebook: 1
- Bluesky: 1
- Threads: 1
- YouTube: 0
- TikTok: 0

**Default time_slots by platform:**
- Twitter: `["09:00", "13:00", "17:00"]`
- Instagram: `["10:00", "19:00"]`
- LinkedIn: `["08:30"]`
- Facebook: `["12:00"]`
- Bluesky: `["11:00"]`
- Threads: `["14:00"]`

**Valid content_types:**

| Category | Types |
|----------|-------|
| Informational | `educational`, `how-to`, `listicle`, `case-study` |
| Engagement | `engagement`, `community`, `conversational` |
| Brand | `behind-the-scenes`, `motivational`, `thought-leadership` |
| Sales | `promotional`, `value` |
| Format | `carousel` |

#### Content Strategy

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `niche` | string | Required | The niche, industry, or topic area for this platform |
| `themes` | string[] | `[]` | Specific sub-topics or themes. Empty = let Claude decide |
| `topics_to_avoid` | string[] | `[]` | Topics to exclude from this platform's content |
| `tone` | string | `"professional-casual"` | Writing voice for this platform's posts |
| `ctas` | string[] | `[]` | Calls to action for this platform |

**Valid tone values:**
- `professional` — Authoritative, polished, formal
- `casual` — Like talking to a friend, relaxed
- `professional-casual` — Knowledgeable but approachable (recommended default)
- `humorous` — Witty, uses humor and wordplay
- `inspirational` — Motivating, uplifting, encouraging
- `authoritative` — Expert-level, commanding
- `friendly` — Warm, welcoming, community-oriented

#### Series Configuration

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `series.enabled` | boolean | `false` | Whether to include series posts on this platform |
| `series.plans` | array | `[]` | Array of series plan objects |

**Series plan object:**

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Series title (e.g., "5 Days of AI Tools") |
| `total_days` | number (2-7) | How many consecutive days the series runs |
| `start_day` | number | Which day of the content period to start (1-based) |
| `theme_per_day` | string[] | Description/theme for each day of the series |
| `hook_style` | string | How each post teases the next |
| `content_type` | string | Content type for series posts |

**Valid hook_style values:**
- `cliffhanger` — Each post ends with a teaser for tomorrow's reveal
- `daily-reveal` — Each day unveils a new item in a list or sequence
- `countdown` — Counting down to a final reveal
- `challenge` — Each day is a task or challenge for the audience
- `story-arc` — Posts tell a connected narrative across days

#### Carousel Configuration

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `carousels.enabled` | boolean | `false` (true for Instagram/LinkedIn) | Whether this platform uses carousels |
| `carousels.preferred_slide_count` | `{ min, max }` | `{ "min": 3, "max": 5 }` | Slide range |
| `carousels.aspect_ratio` | string | `"1:1"` | Aspect ratio for carousel slides |

**Valid aspect ratios:** `"1:1"`, `"2:3"`, `"3:2"`, `"3:4"`, `"4:3"`, `"4:5"`, `"5:4"`, `"9:16"`, `"16:9"`, `"21:9"`

#### Visual Style

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `visuals.style` | string | `"clean-modern"` | Overall image aesthetic for this platform |
| `visuals.color_palette` | string | `"blue-and-white"` | Dominant colors for this platform's images |
| `visuals.mood` | string | `"professional"` | Mood/feeling of images |
| `visuals.custom_notes` | string | `""` | Free-text notes for image generation |

**Valid style values:**
- `clean-modern` — Minimalist, white space, modern sans-serif feel
- `bold-vibrant` — Bright colors, energetic, eye-catching
- `minimalist` — Ultra-simple, one or two elements, lots of negative space
- `dark-moody` — Dark backgrounds, neon or muted accents, dramatic
- `warm-earthy` — Natural tones, warm lighting, organic feel
- `tech-futuristic` — Circuits, gradients, futuristic elements
- `hand-drawn` — Sketch-like, illustrated, artistic

---

## `schedule`

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `duration_days` | number (1-30) | 7 | Number of days to generate content for |
| `start_date` | string | Tomorrow | `"YYYY-MM-DD"` format start date |
| `timezone` | string | `"America/Toronto"` | IANA timezone for scheduling |

> The schedule is shared across all platforms.

---

## Validation Rules

1. Every platform in `selected` must have a corresponding entry in `configs`
2. `time_slots` arrays should have exactly `posts_per_day` entries
3. `start_date` must be today or in the future
4. `series.plans[].total_days` must not exceed `schedule.duration_days`
5. `series.plans[].start_day + total_days - 1` must not exceed `schedule.duration_days`
6. `series.plans[].theme_per_day` length must equal `total_days`
7. `hashtag_count.min` must be <= `hashtag_count.max`
8. `carousels.preferred_slide_count.min` must be <= `.max`
9. Each platform must have a `niche` specified (required field)

---

## Migration from v2.0.0

If loading a v2.0.0 config (has `platforms.settings` instead of `platforms.configs`):

1. For each platform in `platforms.settings`, create a new entry in `platforms.configs`
2. Copy the platform's `posts_per_day`, `time_slots`, `content_types`, `hashtag_count` from `platforms.settings`
3. Copy the global `content.niche`, `content.themes`, `content.topics_to_avoid`, `content.tone`, `content.ctas` into each platform's config
4. Copy the global `series` into each platform's config (only the plans targeting that platform)
5. Copy the global `carousels` into each platform's config (set `enabled` based on whether platform was in `platforms_with_carousels`)
6. Copy the global `visuals` into each platform's config
7. Remove the global `content`, `series`, `carousels`, `visuals`, `cross_posting` fields
8. Rename `platforms.settings` to `platforms.configs`
9. Update `version` to `"3.0.0"`
