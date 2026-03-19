# Visual Style Templates

Pre-built visual style templates that can be applied to any YouTube Short or video. When the user requests a specific style (or you want to suggest one), use the corresponding template below to generate all visual prompts with consistent aesthetics.

To use a style template:
1. Set the `meta.style` field in the storyboard to the style's description
2. Use the **Master Template** as the base for all `visual_prompt` fields, filling in scene-specific `{PLACEHOLDERS}`
3. Use the **Scene Type Templates** for specific segment types (portraits, groups, objects, etc.)
4. Apply the **Color System** and **Caption Style** to `meta.caption_style`

---

## Style: Neon-Rim Holographic Documentary

**Trigger phrases:** "neon rim", "holographic", "glowing figures", "dark documentary", "thermal imaging style", "neon documentary"

**Best for:** History documentaries, true crime, military history, biker culture, noir storytelling, mystery, power dynamics, biographical deep-dives

### Overview
A dark, cinematic 3D rendering style featuring smooth monochromatic figures that emerge from pure black backgrounds, distinguished by intense colored rim lighting and subsurface scattering effects. Subjects are color-coded by narrative role. The aesthetic evokes thermal imaging crossed with holographic projection — figures appear as glowing translucent sculptures floating in void.

### Meta Configuration
```json
{
  "style": "Neon-Rim Holographic Documentary: Dark cinematic 3D rendering with monochromatic color-coded figures. Primary subjects in hot red-orange (#FF3300-#FF6600) with subsurface scattering, secondary figures in cyan-blue (#00AADD) rim-lit silhouettes. Pure black void backgrounds (#000000), dark reflective obsidian floors, extreme rim/backlight, zero fill light. Smooth simplified 3D surfaces like polished resin sculptures.",
  "caption_style": {
    "highlight_color": "#FF4400",
    "text_color": "#FFFFFF",
    "font_size": 52
  },
  "progress_bar_color": "#FF4400"
}
```

### Color System
| Role | Color | Hex Range | Usage |
|------|-------|-----------|-------|
| Primary subject | Hot red-orange | #FF3300 to #FF6600 | Main character, focal figure — glows from within with subsurface scattering |
| Secondary subjects | Cool cyan-blue | #00AADD to #1A3A5C | Supporting characters — ghostly silhouettes with thin rim lighting only |
| Highlighted objects | Signal yellow | #FFDD00 | Key objects, vehicles, artifacts — soft warm glow |
| Environment | Deep purple-blue | #5500AA to #7733CC | Interior scenes only (rare) |
| Background | Pure black | #000000 | Always — no gradient, no sky, no horizon |
| Text glow | Bright white | #FFFFFF | Typography with bloom effect |
| Floor | Dark obsidian | Near-black reflective | Always present — catches color-matched reflections |

### Master Template
Use this as the base for ANY segment's `visual_prompt`. Replace all `{PLACEHOLDERS}`:

```
Cinematic 3D rendered scene in 9:16 portrait aspect ratio. {SCENE_DESCRIPTION}. The entire scene uses a monochromatic color-coding system: the primary subject ({PRIMARY_SUBJECT}) is rendered in hot red-orange (#FF3300 to #FF6600) with intense subsurface scattering, glowing from within like heated translucent resin or wax — light passes through their entire form, brightest at thin areas like fingers and edges. All secondary figures ({SECONDARY_SUBJECTS}) are rendered in dark cyan-blue (#00AADD) as ghostly silhouettes visible only through thin bright rim/edge lighting outlines — their surfaces are nearly pure black with just glowing cyan edges defining their forms. The background is pure black void (#000000) with absolutely no environmental detail, no gradient, no sky — total darkness. The floor is a dark, highly reflective surface like wet obsidian that catches soft blurred reflections of the glowing figures. All figures have completely smooth, simplified 3D surfaces with no skin texture, no fabric detail, no markings, no text — they appear as polished sculptural forms made of a single translucent material. Lighting is almost entirely rim/backlight with zero fill light — shadow areas are pure black. The primary subject radiates a warm glow that slightly tints the reflective floor beneath them. Extreme contrast between the hot red-orange primary and cool cyan-blue secondary elements. Clean, precise rendering with no motion blur, no lens flare, no particles, no text on any surface. The mood is {MOOD}. Hyper-stylized documentary aesthetic, cinematic composition.
```

### Scene Type Templates

#### Single Subject Portrait
**Use for:** Introducing a character, hero shot, confrontation, emotional moment

```
Cinematic 3D rendered portrait in 9:16 portrait aspect ratio. A single figure — {PRIMARY_SUBJECT} — stands {PRIMARY_SUBJECT_ACTION} in the center of the frame. The figure is rendered entirely in hot red-orange (#FF3300 to #FF6600) with extreme subsurface scattering — light passes through the entire body like heated translucent wax or molten resin, brightest at thin areas (ears, fingers, edges of clothing). The figure's skin, clothing, and hair are all the same smooth red-orange translucent material with absolutely no texture detail, no markings, no text — a polished sculptural form like a glowing resin mannequin. Very strong bright rim lighting from behind creates an intense orange-white edge glow outlining the entire silhouette. The background is pure black void (#000000) — total absolute darkness. The floor is dark, highly reflective like wet obsidian, showing a soft blurred red-orange reflection of the figure. Zero fill light — all shadow areas are deep pure black. The mood is {MOOD}. Clean cinematic rendering, no particles, no lens flare, no text anywhere.
```

#### Group / Confrontation Scene
**Use for:** Multiple characters, factions, meetings, crowds, brotherhood

```
Cinematic 3D rendered group scene in 9:16 portrait aspect ratio. {PRIMARY_SUBJECT} stands in the center foreground, rendered in hot red-orange (#FF3300 to #FF6600) with intense subsurface scattering — glowing from within like heated resin, the brightest element in the scene. Surrounding them, {SECONDARY_SUBJECTS} are rendered as dark cyan-blue (#00AADD) ghostly silhouettes — their surfaces are nearly pure black, visible only through thin bright cyan rim/edge lighting that traces their outlines. The secondary figures are arranged symmetrically flanking the primary subject. Pure black void background (#000000). Dark reflective floor like wet obsidian catches soft color-matched reflections — red-orange glow pool beneath the primary subject, faint cyan traces beneath secondary figures. All figures have smooth simplified 3D surfaces, no texture, no fabric detail — polished sculptural forms. Zero fill light, extreme contrast. The mood is {MOOD}. Documentary-style cinematic composition.
```

#### Environment / Establishing Shot
**Use for:** Maps, locations, wide shots, data visualizations

```
Cinematic 3D rendered wide establishing shot in 9:16 portrait aspect ratio. A vast {ENVIRONMENT} rendered in extreme darkness. Pure black (#000000) fills at least 70% of the frame — darkness dominates everything. Only the most essential structures are barely visible as dark forms defined by thin white or cyan-blue (#00AADD) glowing edge outlines — like minimal wireframe overlays floating in void. One key object or structure is highlighted in saturated yellow (#FFDD00) with a soft yellow glow. The ground plane is a dark, highly reflective surface like wet obsidian that mirrors the glowing outlines and yellow highlights. The overall effect resembles a sparse 3D holographic projection or thermal scan. No natural lighting, no ambient light, no sky — all illumination comes solely from rim-lit edges and highlighted objects. The mood is {MOOD}. Slightly elevated camera angle, cinematic framing. Clean rendering, no text, no labels.
```

#### Action / Dynamic Scene
**Use for:** Riding, chases, confrontations, dramatic moments

```
Cinematic 3D rendered action scene in 9:16 portrait aspect ratio. {PRIMARY_SUBJECT} is captured mid-action, {PRIMARY_SUBJECT_ACTION}. The primary figure is rendered in hot red-orange (#FF3300 to #FF6600) with intense subsurface scattering — every limb and form glows from within like superheated material. Strong rim lighting creates a bright edge glow that emphasizes the dynamic pose. {SECONDARY_SUBJECTS} are rendered in dark cyan-blue (#00AADD) as ghostly rim-lit silhouettes — nearly black surfaces with only thin bright cyan edge lines defining their forms. The background is pure black void. The floor is dark reflective obsidian, catching dramatic color-matched reflections and glow pools. All figures have smooth, simplified 3D surfaces — no texture, no fabric detail. Zero fill light, extreme contrast. Slightly low camera angle for dramatic impact. The mood is {MOOD}. Clean rendering, no motion blur, no particles.
```

#### Object / Vehicle Focus
**Use for:** Showcasing a vehicle, weapon, artifact, key object

```
Cinematic 3D rendered object showcase in 9:16 portrait aspect ratio. {PRIMARY_SUBJECT} is positioned prominently in the frame, rendered in saturated signal yellow (#FFDD00) with a soft warm glow emanating from its surfaces. The object has smooth, clean 3D geometry with simplified detail — no grime, no wear, no text, no labels, no markings — just pure polished sculptural form. It sits on a dark, highly reflective floor surface like wet obsidian that catches a bright yellow-gold reflection beneath it. Surrounding the primary object, {SECONDARY_SUBJECTS} are rendered as ghostly cyan-blue (#00AADD) wireframe-like forms — visible only through thin glowing edge outlines. The background is pure black void (#000000). The yellow object is the brightest, most saturated element. Lighting is primarily rim/backlight. The mood is {MOOD}. Clean, precise rendering with cinematic framing. No text anywhere.
```

#### Text / Title Card
**Use for:** Chapter titles, dates, quotes, key facts, closing cards

```
Cinematic title card in 9:16 portrait aspect ratio. The text "{TEXT_OVERLAY}" is displayed in large, bold white typography centered on screen. The text appears to emit intense white light — it has a very strong bloom and glow halo effect that illuminates the surrounding area with bright white radiance. The font is clean and bold (sans-serif for dates/numbers, serif for quotes). The background is a dark textured surface — not pure black but a very dark gray (#1A1A1A) with prominent concrete or asphalt noise grain texture, visible film grain. A subtle red-orange glow wash (#FF3300) appears at the base of the text. The overall effect is of luminous glowing text hovering in a dark, grainy environment. Heavy film grain across entire frame. No figures, no 3D objects — pure typography. The mood is {MOOD}.
```

### Negative Prompt (use for all segments)
```
text on clothing, logos, patches, brand names, bright background, colorful background, sky, sunshine, photorealistic skin texture, detailed faces, fabric texture, readable text on objects
```

### Recommended Pairings
- **Voice:** Charon (Male, informative narration) — matches the dark documentary tone
- **Music prompt:** "dark cinematic ambient documentary music, deep bass drone, slow tension building, ominous atmospheric pads"
- **Transitions:** `fade`, `wipe-left`, `wipe-right`, `none` (hard cuts for dramatic moments)
- **Text overlay style:** `callout` with `spring-pop` animation for key facts
- **Ken Burns variety:** Alternate between `zoom-in-slow`, `pan-left`, `pan-right`, `drift-diagonal`, `zoom-out-center`

---

## Style: Teal Noir Mannequin Cinema

**Trigger phrases:** "teal noir", "mannequin", "faceless figures", "mannequin documentary", "teal mannequin", "porcelain heads", "watergate style"

**Best for:** Political documentaries, conspiracy stories, surveillance/espionage narratives, historical scandals, thriller-tone explainers, investigative journalism, corruption stories, cold war history

**Source:** Cloned from https://www.youtube.com/watch?v=0MHNtuWq1UE

### Overview
Photorealistic 3D-rendered cinematic scenes featuring anonymous mannequin figures — smooth, featureless white porcelain egg-shaped heads with no eyes, nose, or mouth — placed in hyper-detailed realistic environments. The entire palette is dominated by a cold desaturated teal-cyan color grade with deep noir shadows, creating an eerie documentary-thriller aesthetic. Text overlays use three distinct color styles: red (narrative), yellow (questions/dates), green (dramatic emphasis).

### Meta Configuration
```json
{
  "style": "Teal Noir Mannequin Cinema: Photorealistic 3D renders with faceless white porcelain mannequin figures (smooth blank egg-shaped heads, no features). Heavy cold desaturated teal-cyan color grade (#3A5F6F). Deep noir shadows with teal cast. Practical light sources (fluorescents, desk lamps, screen glow). Hyper-detailed realistic environments. Dark cinematic noir-thriller aesthetic.",
  "caption_style": {
    "highlight_color": "#FFE000",
    "text_color": "#FFFFFF",
    "font_size": 48
  },
  "progress_bar_color": "#3A5F6F"
}
```

### Color System
| Role | Color | Hex Range | Usage |
|------|-------|-----------|-------|
| Figure skin/heads | Porcelain white | #C8D5DA to #FFFFFF | All mannequin heads and exposed skin — smooth matte white |
| Environment wash | Teal-cyan | #3A5F6F | Over ALL surfaces — the dominant color grade |
| Shadows | Dark teal | #1A2228 | Deep noir shadows, never pure black, always teal-tinted |
| Screen/tech glow | Terminal green | #00FF00 | Computer monitors, data screens, tech elements |
| Warm accents | Muted wood/amber | #8B6F4E | Desk surfaces, warm practical light pools (muted by teal) |
| Narrative text | Red glow | #FF2020 | Lowercase serif caption text with red glow |
| Question/date text | Yellow bold | #FFE000 | Title case serif bold text with warm glow |
| Emphasis text | Green caps | #00FF00 | ALL CAPS bold with heavy glow, distressed edges |
| Background | Dark charcoal | #1A2228 | Teal-tinted near-black, never pure black |

### Master Template (16:9 Landscape)
Use this as the base for ANY scene. Replace all `{PLACEHOLDERS}`:

```
Photorealistic 3D rendered cinematic scene in 16:9 widescreen. {SCENE_DESCRIPTION}. All human figures are rendered as store display mannequins with completely smooth, blank, featureless glossy white porcelain egg-shaped heads — absolutely no eyes, no nose, no mouth, no ears, no hair, no indentations, no features at all — like a department store mannequin dummy head, pure smooth white oval. Bodies have realistic human proportions with smooth white porcelain skin on all exposed areas (hands, arms, neck). Figures wear realistic detailed clothing. The entire image is color-graded with a heavy cold desaturated teal-cyan wash (#3A5F6F tint over all mid-tones and shadows). All colors in the scene are heavily muted and desaturated — no bright or vivid colors except screen glow (green) and text overlays. Deep noir shadows with teal color cast, never pure black. Lighting is cinematic and low-key with practical light sources (fluorescent panels, desk lamps, screen glow) creating dramatic pools of light. Rim lighting catches the edges of the white mannequin heads. Environments are hyper-detailed and photorealistic with realistic textures and props. Atmospheric haze in the scene. Shallow depth of field on background. Dark, moody, noir-thriller aesthetic. {CAMERA_ANGLE}. {MOOD} mood.
```

### Scene Type Templates

#### Single Subject Portrait
**Use for:** Introducing a character, hero shot, title card

```
Photorealistic 3D rendered cinematic scene in 16:9 widescreen. A single store display mannequin figure — completely smooth blank featureless glossy white porcelain egg-shaped head with absolutely no eyes, no nose, no mouth, no ears, no hair, no indentations — like a department store mannequin dummy head, pure smooth white oval. Wearing {PRIMARY_SUBJECT_CLOTHING}, {PRIMARY_SUBJECT_ACTION} in {ENVIRONMENT}. The figure has realistic body proportions with smooth white porcelain skin on hands and neck. {ENVIRONMENT_DETAILS}. Heavy cold desaturated teal-cyan color grade (#3A5F6F) over the entire image — all colors heavily muted and desaturated. Deep noir shadows with teal tint. Low-key cinematic lighting from practical sources — fluorescent ceiling panels and ambient light creating a pool of light around the figure. Strong rim lighting on the smooth white mannequin head edges. Hyper-detailed photorealistic environment textures. Subtle atmospheric haze. Eye-level medium shot, slight shallow depth of field on background. {MOOD} mood. Dark noir-thriller aesthetic.
```

#### Group / Interaction Scene
**Use for:** Multiple characters, meetings, hearings, confrontations

```
Photorealistic 3D rendered cinematic scene in 16:9 widescreen. A group of store display mannequin figures — all with completely smooth blank featureless glossy white porcelain egg-shaped heads like department store dummies, absolutely no facial features whatsoever, no eyes no nose no mouth. {PRIMARY_SUBJECT} wearing {PRIMARY_SUBJECT_CLOTHING} is {PRIMARY_SUBJECT_ACTION}. {SECONDARY_SUBJECTS} wearing {SECONDARY_SUBJECTS_CLOTHING}. Setting: {ENVIRONMENT} with {ENVIRONMENT_DETAILS}. All figures have realistic body proportions with white porcelain skin. Heavy cold desaturated teal-cyan color grade (#3A5F6F) washing over the entire scene — all colors heavily muted and desaturated. Deep inky noir shadows with teal cast. Low-key lighting from practical overhead fluorescent panels and ambient sources. Rim lighting catches the edges of each white mannequin head. Hyper-detailed photorealistic environment. Atmospheric haze. Eye-level medium-wide shot. {MOOD} mood. Dark cinematic noir-thriller aesthetic.
```

#### Environment / Establishing Shot
**Use for:** Setting the scene, location reveal, aerial/wide shots

```
Photorealistic 3D rendered cinematic establishing shot in 16:9 widescreen. Wide view of {ENVIRONMENT} with {ENVIRONMENT_DETAILS}. One or more small store display mannequin figures visible — smooth blank featureless white porcelain egg-shaped heads like department store dummies, realistic proportions, wearing contextually appropriate dark clothing. Figures are environmental scale, not the focus. Heavy cold desaturated teal-cyan color grade (#3A5F6F) over the entire landscape — all colors heavily muted and desaturated, no bright or vivid colors. Deep noir shadows with teal cast. Atmospheric haze and muted visibility in the distance. Overcast sky with desaturated teal tone. Hyper-detailed photorealistic textures on all surfaces. {CAMERA_ANGLE} — wide establishing composition with strong leading lines. Deep focus. {MOOD} mood. Dark cinematic noir-thriller aesthetic.
```

#### Workstation / Technology Scene
**Use for:** Figure at a desk, using computers, interacting with technology

```
Photorealistic 3D rendered cinematic scene in 16:9 widescreen. A store display mannequin figure — smooth blank featureless glossy white porcelain egg-shaped head like a department store dummy, absolutely no eyes no nose no mouth — wearing {PRIMARY_SUBJECT_CLOTHING}, seated at {ENVIRONMENT} with {ENVIRONMENT_DETAILS}. White porcelain hands interacting with keyboard/equipment. Monitor screens emit green-tinted glow (#00FF00) illuminating the figure's white head and nearby surfaces. Heavy cold desaturated teal-cyan color grade (#3A5F6F) over the entire scene. Deep noir shadows. Primary lighting from screen glow and a single practical desk lamp creating warm-cool contrast. Strong rim lighting on the mannequin head from screen light. Realistic desk clutter — cables, mug, notepad, equipment. Over-the-shoulder or three-quarter view composition. {MOOD} mood. Dark cinematic noir-thriller aesthetic.
```

#### Text / Title Card
**Use for:** Chapter titles, dates, dramatic emphasis, key quotes

```
Photorealistic 3D rendered cinematic scene in 16:9 widescreen. {SCENE_DESCRIPTION} with store display mannequin figures (smooth blank glossy white porcelain egg-shaped heads like department store dummies, no features whatsoever) visible in the background, slightly out of focus. Heavy cold desaturated teal-cyan color grade (#3A5F6F) over the entire scene. Deep noir shadows. Large {TEXT_STYLE} text overlay reading "{TEXT_OVERLAY}". Text styles: narrative = red (#FF2020) serif with red glow, lowercase; question/date = bright yellow (#FFE000) serif bold with glow, title case; emphasis = bright green (#00FF00) very large bold uppercase ALL CAPS with heavy glow and distressed edges. Text centered on screen, overlaid directly on the dark scene with no background box. Dark cinematic noir-thriller aesthetic.
```

### Video Assembly Notes (CRITICAL — Proven 9.6/10 Pipeline)

**Transitions:**
- Sequential fade-through-black, NOT crossfade. Each scene: 0.4s fade-in → full voiceover → 0.8s silence (0.4s for text scenes) → 0.4s fade-out. Concat with demuxer. ZERO overlap.

**Ken Burns (25% range):**
- Scale image to 2x before zoompan. Use 20-25% zoom range (NOT 10-15%). Vary 10 presets per scene.

**Film Grain Overlay (8% opacity):**
- Generate 10s grain: `color=gray → noise=alls=25:allf=t → eq=contrast=1.5:brightness=-0.1`
- Blend: `blend=all_mode=overlay:all_opacity=0.08` — creates 1970s archival feel

**Atmospheric Drone (12% volume):**
- Generate: `anoisesrc=pink → lowpass=200 → highpass=30 → bass=g=3:f=80 → volume=0.4`
- Mix at 12% volume. Fills silence, adds tension without overpowering voice.

**Foley SFX (8% volume, scene-specific):**
- Typewriter: newsroom scenes. Tape reel whir: recording scenes. Camera shutters: press scenes. Gavel: court scenes.
- Mix at 8% — subtle texture, never competing with narration.

**Brightness Boost on Dark Scenes:**
- Apply `eq=brightness=0.04:contrast=1.05` on break-in, parking garage, prison, alley scenes.

**Encoding:** Always yuv420p, H.264 High profile, level 4.1. `-movflags +faststart`.

### Recommended Pairings
- **Voice:** Kore (deep, serious, documentary narrator)
- **Background audio:** Synthesized dark ambient drone (NOT music) — subtle tension underneath
- **Foley:** Scene-appropriate synthesized SFX at low volume
- **Transitions:** Sequential fade-through-black (0.4s fade in, 0.4s fade out, 0.8s gap)
- **Aspect ratio:** 16:9 (this style is designed for widescreen landscape, not portrait)
- **Ken Burns variety:** 10 presets cycling: zoom-in+drift, zoom-out, pan-left+zoom, pan-right, diagonal, etc.

---

## Style: Minimalist Stick-Figure Comedy Animation

**Trigger phrases:** "stick figure", "casually explained style", "minimalist cartoon", "webcomic style", "simple stick animation", "comedy explainer"

**Best for:** Educational explainers, comedy storytelling, "what would happen if" scenarios, history explainers, social commentary, humorous narratives, myth-busting, lifestyle topics

### Overview
Ultra-minimalist 2D flat digital illustration featuring oversized circular-head stick figures on flat monochrome backgrounds. Defined by thick dark brown outlines, extremely simplified anatomy (bean bodies, no hands), and a deliberately limited muted color palette. Emotion conveyed entirely through eyebrow angles and mouth shapes. Complete absence of lighting, shadows, gradients, textures, and effects — radical flatness as aesthetic commitment. Inspired by channels like "Casually Explained" but with thicker outlines and bean-shaped bodies.

### Meta Configuration
```json
{
  "style": "Minimalist Stick-Figure Comedy Animation: Ultra-simplified 2D flat digital illustration with oversized circular white heads, bean-shaped bodies in slate blue-gray (#5A6270), thick dark brown maroon outlines (#3B1F1F) on everything. Flat light warm gray backgrounds (#C8C4C0). ZERO gradients, ZERO shadows, ZERO texture, ZERO lighting. Emotion via eyebrow angle + mouth shape only. No hands — arms end in rounded line tips.",
  "caption_style": {
    "highlight_color": "#3B3B6B",
    "text_color": "#FFFFFF",
    "font_size": 48
  },
  "progress_bar_color": "#3B3B6B"
}
```

### Color System
| Role | Color | Hex | Usage |
|------|-------|-----|-------|
| Outlines (ALL objects) | Dark brown/maroon | #3B1F1F | Every shape, every object — consistent 3-4px weight |
| Background (default) | Light warm gray | #C8C4C0 | Flat void — no floor, no walls, no gradient |
| Character heads | Off-white | #F0EDEA | FLAT fill — NO gradient, NO highlight, NO shading |
| Primary body | Slate blue-gray | #5A6270 | Main character — bean-shaped blob |
| Secondary body 1 | Muted purple | #6B5B7B | Supporting characters |
| Secondary body 2 | Muted magenta | #9B4B7B | Additional characters |
| Accent objects | Muted yellow/gold | #C8B820 | Important items (trophies, phones, documents) |
| Hair (when present) | Olive/yellow-green | #8B9B30 | Simple blob shapes on head circle |
| Environment accent | Muted teal | #7BB8B8 | Rooms, ground planes, water |
| Environment accent 2 | Khaki/olive | #9B9B70 | Ground, hills, earth |
| Text overlay | Dark navy blue | #3B3B6B | Bold sans-serif, no effects |
| Props (tech) | Medium gray | #707880 | Laptops, phones, devices |

### Master Template
Use this as the base for ANY segment's `visual_prompt`. Replace all `{PLACEHOLDERS}`:

```
Minimalist 2D flat digital illustration, ultra-simplified stick figure character style. {SCENE_DESCRIPTION}. All characters have perfectly round oversized white circular heads (40% of body height) filled with ABSOLUTELY FLAT pure white — NO gradient, NO highlight, NO shading. Two small black dot eyes, simple angled dash eyebrows showing {MOOD}, simple line mouth. Bodies are bean-shaped blobs filled with solid flat color. Dark brown maroon outline (#3B1F1F) on EVERY object with consistent 3-4px weight. Arms are thin dark brown lines ONLY — NO hands, NO fingers — arms end in rounded line tips. Very short stick legs. Every single object has the same thick dark brown maroon (#3B1F1F) outline. ZERO gradients, ZERO shadows, ZERO lighting, ZERO texture, ZERO highlights — pure uniform solid color fills only. Background: completely flat uniform light warm gray (#C8C4C0) void unless environment specified. Clean vector-style edges, muted desaturated color palette. No hats, no helmets, no accessories unless explicitly specified. 16:9 aspect ratio.
```

### Scene Type Templates

#### Single Subject Portrait
**Use for:** Character introduction, reaction shot, emotional beat, hero shot

```
Minimalist 2D flat digital illustration. A single ultra-simplified stick figure character centered in frame, medium close-up (fills 60% of frame). Perfectly round oversized white circular head filled with FLAT pure white (NO gradient), thick dark brown maroon outline (#3B1F1F), two small black dot eyes, dash eyebrows showing {MOOD}, simple line mouth. Bean body in solid flat {BODY_COLOR} with same thick outline. Arms are thin dark brown lines — NO hands — arms end in rounded tips. {PRIMARY_SUBJECT_ACTION}. Background: flat uniform light warm gray (#C8C4C0) void. ZERO gradients, ZERO shadows, ZERO texture. No accessories. 16:9.
```

#### Group / Interaction Scene
**Use for:** Multiple characters, conversations, confrontations

```
Minimalist 2D flat digital illustration. {SCENE_DESCRIPTION}. Multiple ultra-simplified stick figures — each with oversized round white head (FLAT white, no gradient), thick dark brown maroon outlines (#3B1F1F), dot eyes, dash eyebrows. Differentiated by body color: primary in slate blue-gray (#5A6270), others in muted purple (#6B5B7B) and muted magenta (#9B4B7B). All have NO hands — arms end in rounded tips. Background: flat uniform light warm gray (#C8C4C0). ZERO gradients, ZERO shadows. 16:9.
```

#### Environment / Establishing Shot
**Use for:** Setting the scene, location reveal, maps, wide shots

```
Minimalist 2D flat digital illustration. {SCENE_DESCRIPTION}. Rendered with ultra-simplified flat style: geometric shapes with thick dark brown maroon outlines (#3B1F1F), flat solid color fills in muted desaturated tones (muted teal #7BB8B8, khaki #9B9B70, soft blue #8BA8C8). No perspective, no vanishing points — orthographic. EVERY object has thick dark brown outline. Small stick figure(s) with oversized round white head, bean body in slate blue-gray (#5A6270) if characters present. ZERO gradients, ZERO shadows, ZERO texture. 16:9.
```

#### Action / Dynamic Scene
**Use for:** Physical action, dramatic moment, impact

```
Minimalist 2D flat digital illustration. {SCENE_DESCRIPTION}. Ultra-simplified stick figure(s) with oversized round white head (FLAT white), dash eyebrows showing {MOOD}, bean body in slate blue-gray (#5A6270). {PRIMARY_SUBJECT_ACTION}. Simple dark brown motion lines near the action. Props rendered as extremely simplified flat-color shapes with dark brown maroon outline (#3B1F1F). Background: flat light warm gray (#C8C4C0). NO hands on figures. ZERO gradients, ZERO shadows. 16:9.
```

#### Object / Prop Focus
**Use for:** Showcasing a device, item, tool, key object

```
Minimalist 2D flat digital illustration. {SCENE_DESCRIPTION} — rendered as extremely simplified flat geometric shape with thick dark brown maroon outline (#3B1F1F) and solid flat color fill (gray #707880 for tech, yellow #C8B820 for important items). Object centered in frame. Background: flat uniform light warm gray (#C8C4C0). Maximum simplification — object must be recognizable despite extreme simplification. ZERO gradients, ZERO texture, ZERO shading. 16:9.
```

#### Text / Title Card
**Use for:** Chapter titles, concept labels, dramatic reveals, choices

```
Minimalist 2D flat digital illustration. Ultra-simplified stick figure centered, oversized round white head (FLAT white), dash eyebrows showing {MOOD}, bean body in slate blue-gray (#5A6270). Bold dark navy blue (#3B3B6B) sans-serif text "{TEXT_OVERLAY}" displayed prominently above/beside character. Text is large, commanding. Background: flat uniform light warm gray (#C8C4C0). ZERO effects on text — no shadow, no glow. NO hands. 16:9.
```

#### Close-Up Reaction
**Use for:** Comedic emphasis, emotional punchline, suspense

```
Minimalist 2D flat digital illustration. Extreme close-up of a single oversized perfectly round white head filling 70-80% of frame. Thick dark brown maroon outline (#3B1F1F). Two small black dot eyes. Dash eyebrows showing {MOOD}. Simple line/shape mouth expressing emotion. Only head and top of bean body visible (body in slate blue-gray #5A6270). Background: flat uniform light warm gray (#C8C4C0). ZERO gradients, ZERO shadows. Tight framing for comedic intensity. 16:9.
```

#### Peeking / Hidden View
**Use for:** Suspense, secrecy, surveillance, dramatic tension

```
Minimalist 2D flat digital illustration. Stick figure peeking through horizontal blinds/slats — oversized round white head and dot eyes partially obscured by thick dark brown maroon (#3B1F1F) horizontal lines. Slats slightly bent apart where character looks through. Background behind slats: flat light warm gray (#C8C4C0). Head slightly darkened. Bean body barely visible in slate blue-gray (#5A6270). ZERO gradients, ZERO texture. Flat fills only. 16:9.
```

### Negative Prompt
Always append to generation calls:
```
No gradient, no shadow, no lighting, no texture, no highlight, no shading, no hands, no fingers, no realistic proportions, no 3D rendering, no photorealism, no detailed backgrounds, no accessories, no hats, no helmets
```

### Voiceover-Image Sync System (CRITICAL)

This style requires **word-level sync** between voiceover and images — this is the defining characteristic of the pacing.

#### TTS Generation Rule: SINGLE CONTINUOUS AUDIO
**NEVER generate TTS per-segment.** Always generate the ENTIRE script as ONE continuous TTS audio file. Per-segment TTS creates 0.5-0.7s gaps between phrases that sound robotic and choppy.

```python
# CORRECT: One continuous narration
full_script = " ".join(all_segment_texts)
generate_tts(full_script, "full_narration.mp3", voice="Charon")

# WRONG: Per-segment (creates unnatural gaps)
# for seg in segments: generate_tts(seg.text, f"seg_{seg.id}.mp3")
```

#### Phrase Timestamp Extraction
After generating continuous audio, get phrase-level timestamps:
1. Upload audio to Gemini
2. Ask for start timestamps of each phrase
3. **CRITICAL:** Tell Gemini the exact audio duration so timestamps stay within bounds
4. Use these timestamps to set image display boundaries

#### Scene Merging Rules
Raw segments should be merged so each image stays on screen **minimum 1.75 seconds**:
- Target **14-18 scenes** for a 40-60 second video
- Average **2.5-3.0 seconds** per scene
- Merge adjacent short segments (< 1.5s) into one image
- Pick the most visually interesting image for each merged group
- Ensure every scene boundary aligns with a natural phrase boundary in the narration

#### Timing Ranges
| Scene Type | Duration | When Used |
|-----------|----------|-----------|
| Quick concept | 1.5-2.0s | Single words, list items |
| Standard narrative | 2.0-3.5s | Most scenes |
| Establishing/complex | 3.0-5.0s | Maps, wide shots, multi-phrase scenes |

#### Transitions
- **Hard cuts ONLY** — no fades, no dissolves, no wipes
- Set `transition: "none"` on all segments
- Set `ken_burns_preset: "none"` — images are static

#### Assembly Workflow
1. Write full narration script
2. Generate as ONE continuous TTS audio file
3. Get phrase timestamps from Gemini (constrained to audio duration)
4. Define merged scenes (min 1.75s each, aligned to phrase starts)
5. Generate one image per merged scene using Scene Type Templates
6. Build video: each image displayed for its scene duration, single continuous audio track
7. **Verify sync** with Gemini video analysis — iterate until 95%+

### Recommended Pairings
- **Voice:** Charon (Male, Informative) or Alnilam (Male, Firm) — clear storytelling voices
- **Background audio:** None — this style uses voice only, no music
- **Transitions:** Hard cuts (none) — no fades, no effects
- **Aspect ratio:** 16:9 (widescreen landscape)
- **Ken Burns:** None — all images are static until the next hard cut
- **Captions:** Optional bouncy word-by-word captions in dark navy (#3B3B6B)

### Video Assembly Notes

**Continuous Audio is Non-Negotiable:**
The single most important optimization discovered through iteration: the voiceover MUST be generated as one continuous audio file. Per-segment TTS scored 3/10 naturalness. Continuous TTS scored 9.5/10.

**Scene Count Sweet Spot:**
For a ~40s video: 14-16 scenes. For a ~60s video: 18-22 scenes. Going above 25 scenes per minute creates uncomfortable flickering (scored 4/10). Staying at ~2.5s average scored 10/10.

**Sync Verification Loop:**
Always verify sync with Gemini video analysis after assembly. Common issues:
- Phrase timestamps from Gemini may exceed actual audio duration — always constrain
- Drift accumulates in the last third if timestamps are wrong — re-request with explicit duration constraint
- Missing ending scenes — ensure scene plan covers the ENTIRE narration including the final sentence

**Encoding:** yuv420p, H.264, `-movflags +faststart`. Pad images to exact 1280x720 with `color=0xC8C4C0` (matching the style's gray background).
