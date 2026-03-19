# Video Style Cloner

Clone the visual style of ANY video and produce **reusable, topic-agnostic style templates** that can be passed to downstream video/image creation workflows. The style is extracted from the video — the topic, story, and subject matter are completely stripped out. The final output is a portable **Style Template Kit** containing prompt templates with placeholders, ready to be filled with any new topic.

## When to Activate

Trigger this skill when the user:
- Wants to clone/copy/reproduce the visual style of a video
- Provides a YouTube URL and asks to "match the style" or "make images like this"
- Says "video-style-cloner" or "clone this video style"
- Wants to extract the aesthetic/look of a video and apply it to different scenes
- Asks to create images that look like a specific video or channel's style

## Prerequisites

```bash
# Required tools
pip install google-genai yt-dlp 2>/dev/null

# ffmpeg must be available on PATH (for frame extraction)
# The creative-generator skill must be installed at ~/.claude/skills/creative-generator/

# Set API key
export GEMINI_API_KEY="YOUR_GEMINI_API_KEY_HERE"
```

## Workflow Overview

```
INPUT: Video URL or local file
  → Step 1: Extract frames
  → Step 2: Analyze visual STYLE (strip out all topic/content)
  → Step 3: Write Style Profile + Template Kit
  → Step 4: Test templates with generic scenes (5 test images)
  → Step 5: Compare test images against original style frames
  → Step 6: Refine templates based on comparison
  → Step 7: Iterate (up to 10 rounds of 5 images)
  → Step 8: Finalize and save the Style Template Kit
OUTPUT: Style Template Kit (portable, topic-agnostic prompt templates)
```

---

## Step 1: Extract Frames from the Video

```bash
export GEMINI_API_KEY="YOUR_GEMINI_API_KEY_HERE"
python ~/.claude/skills/video-style-cloner/scripts/extract_frames.py "<video_url_or_path>" "<output_dir>" --skip-start 10 --num-frames 12
```

- `--skip-start 10` skips the first 10 seconds (recording setup, intros). Adjust if user specifies.
- `--num-frames 12` extracts 12 evenly-spaced frames.
- For YouTube URLs, uses `yt-dlp` to download first.
- Output: `<output_dir>/frames/` directory with JPEG frames + `extraction_metadata.json`

---

## Step 2: Visually Analyze the Style (NOT the Topic)

**This is the most critical step.** Use the **Read** tool to view each extracted frame. You are analyzing ONLY the visual rendering technique — completely ignore what the video is about.

View at least 8-10 frames using the Read tool.

### Style Analysis Checklist

| Dimension | What to Look For |
|-----------|-----------------|
| **Rendering technique** | 3D rendered, 2D illustrated, cel-shaded, photorealistic, digital painting, low-poly, vector, mixed media? |
| **Color palette** | Dominant colors (with approximate hex values)? Warm/cool? Saturated/muted? Monochromatic/complementary? |
| **Color coding system** | Are different element types rendered in different colors? What is the abstract coding scheme (e.g., "primary subjects = color A, secondary subjects = color B, background elements = color C")? |
| **Lighting style** | Rim lighting? Soft ambient? Hard shadows? Volumetric? Neon glow? Subsurface scattering? Direction? |
| **Background treatment** | Pure black void? Gradient? Detailed environment? Minimal? Relationship to foreground? |
| **Surface/floor treatment** | Reflective floor? Textured ground? Floating in void? Reflection style? |
| **Figure/subject style** | Proportions? Face detail level? Skin texture? Body type? Level of stylization? |
| **Composition patterns** | Camera angles (eye-level, aerial, isometric, low-angle)? Framing? Aspect ratio? Letterboxing? |
| **Special effects** | Glow? Particles? Depth of field? Motion blur? Bloom? Grain? |
| **Contrast and tone** | High/low contrast? Dark/moody or bright/airy? Tonal range? |
| **Typography** | Font style, color, effects (glow, shadow), placement pattern? |
| **Unique signatures** | The 3-5 most distinctive visual quirks that make this style instantly recognizable? |

### CRITICAL RULES:
- **NEVER** describe what is happening in the video (story, events, people, locations, topic)
- **NEVER** reference the video's subject matter in any template or profile
- **ALWAYS** describe in abstract visual terms: "primary subject figures glow in monochromatic warm color" NOT "the drug lord glows red"
- **ALWAYS** use role-based placeholders: "primary subject", "secondary figures", "background elements", "environment" — NOT specific characters or places
- **FOCUS** on HOW things are rendered, not WHAT things are

---

## Step 3: Write the Style Profile + Template Kit

After analyzing frames, create TWO files:

### File 1: `style_profile.md` — The Reference Document

```markdown
# Style Profile: [Descriptive Name based on visual aesthetic, NOT topic]

**Source:** [URL or filename — for reference only]
**Date extracted:** [date]
**Frames analyzed:** [number]

## Core Style Identity
[2-3 sentence summary of the overall aesthetic in topic-agnostic terms]

## Rendering Technique
[Detailed description]

## Color System
- **Primary palette:** [colors with hex approximations]
- **Color roles:** [how colors map to abstract element types]
  - Primary subject/focus: [color]
  - Secondary subjects/allies: [color]
  - Opposing/contrasting subjects: [color]
  - Background/ambient elements: [color]
  - Environment/structures: [color]
- **Color temperature:** [warm/cool/mixed]
- **Saturation level:** [high/medium/low]
- **Contrast level:** [extreme/high/medium/low]

## Lighting
[Detailed description]

## Backgrounds & Environments
[How backgrounds are treated]

## Surfaces & Reflections
[Floor/ground treatment]

## Figure/Subject Styling
[How characters/subjects are rendered]

## Composition Patterns
[Camera angles, framing, aspect ratio]

## Special Effects
[Glow, particles, depth of field, etc.]

## Typography (if applicable)
[Text rendering style]

## Signature Elements
[The 3-5 most distinctive/recognizable elements]
```

### File 2: `style_templates.md` — The Portable Template Kit (PRIMARY DELIVERABLE)

This is the main output. It contains **topic-agnostic prompt templates** with clearly marked placeholders that downstream skills can fill in with any topic.

```markdown
# Style Template Kit: [Style Name]

**Source style:** [URL — reference only]
**Date:** [date]
**Aspect ratio:** [e.g., 16:9]
**Intended use:** Pass these templates to video/image generation workflows. Replace all {PLACEHOLDERS} with your topic-specific content.

---

## Placeholders Reference

| Placeholder | Description | Example |
|-------------|-------------|---------|
| {SCENE_DESCRIPTION} | Full scene description with subjects, actions, environment | "A detective interrogating a suspect in a dark room" |
| {PRIMARY_SUBJECT} | The main focus figure or object | "a woman in a lab coat", "a sports car" |
| {PRIMARY_SUBJECT_ACTION} | What the primary subject is doing | "standing defiantly", "speeding through rain" |
| {SECONDARY_SUBJECTS} | Supporting figures or objects | "two bodyguards flanking her", "three police cruisers in pursuit" |
| {ENVIRONMENT} | The setting or location | "a neon-lit Tokyo alley", "a vast desert" |
| {TEXT_OVERLAY} | Optional text to display on screen | "Chapter 1: The Beginning", "" |
| {MOOD} | Emotional tone of the scene | "tense and foreboding", "triumphant" |

---

## Master Template

This is the universal template. Use this to generate ANY scene in this style:

```
[Full master prompt template with all {PLACEHOLDERS} — this is the most important output of the entire skill. It must be comprehensive enough that replacing the placeholders with any topic produces an image that is visually indistinguishable from the source style.]
```

---

## Scene Type Templates

These are pre-structured variants of the Master Template optimized for common scene types. Each one has the style baked in — just fill in the topic-specific placeholders.

### Template 1: Single Subject Portrait
**Use for:** Introducing a character, hero shot, title card
```
[Full prompt template with {PRIMARY_SUBJECT}, {PRIMARY_SUBJECT_ACTION}, {TEXT_OVERLAY}, {MOOD} placeholders — all style elements hardcoded]
```

### Template 2: Group/Confrontation Scene
**Use for:** Multiple characters interacting, factions facing off, meetings
```
[Full prompt template with {PRIMARY_SUBJECT}, {SECONDARY_SUBJECTS}, {MOOD} placeholders — color coding from the style applied to subject roles]
```

### Template 3: Environment/Establishing Shot
**Use for:** Setting the scene, location reveal, aerial/wide shots
```
[Full prompt template with {ENVIRONMENT} placeholder — uses the style's background/environment rendering approach]
```

### Template 4: Action/Dynamic Scene
**Use for:** Chase scenes, confrontations, dramatic moments
```
[Full prompt template with {PRIMARY_SUBJECT}, {SECONDARY_SUBJECTS}, {PRIMARY_SUBJECT_ACTION}, {ENVIRONMENT}, {MOOD} placeholders]
```

### Template 5: Object/Vehicle Focus
**Use for:** Showcasing a vehicle, device, building, or key object
```
[Full prompt template with {PRIMARY_SUBJECT}, {ENVIRONMENT}, {MOOD} placeholders — uses the style's surface/lighting approach]
```

### Template 6: Text/Title Card
**Use for:** Chapter titles, name reveals, episode titles
```
[Full prompt template with {PRIMARY_SUBJECT}, {TEXT_OVERLAY} placeholders — uses the style's typography approach]
```

---

## Quick-Start Examples

To show how the templates work, here are examples with the placeholders filled in for a COMPLETELY DIFFERENT topic than the source video:

**Example topic: "The History of Space Exploration"**

### Single Subject Portrait filled in:
```
[Master template with placeholders replaced: {PRIMARY_SUBJECT} = "an astronaut in a bulky spacesuit", {TEXT_OVERLAY} = "Neil Armstrong", etc.]
```

### Group Scene filled in:
```
[Master template with placeholders replaced for a space topic]
```

[Include 3-5 filled-in examples using a topic that is COMPLETELY DIFFERENT from the source video, proving the templates are topic-agnostic]
```

---

## Step 4: Test Templates with Generic Scenes

To validate that the templates actually produce the right style, generate 5 test images using the Scene Type Templates with a **completely unrelated topic** from the source video. Pick something obviously different (e.g., if the source was about history, test with sci-fi; if it was about crime, test with cooking or sports).

For each test scene, take the appropriate Scene Type Template and fill in the placeholders with the test topic.

```bash
export GEMINI_API_KEY="YOUR_GEMINI_API_KEY_HERE"
python ~/.claude/skills/creative-generator/scripts/generate_creative.py single "<filled_template>" "<output_dir>/generated/test_N-v1.png" <aspect_ratio>
```

---

## Step 5: Compare Test Images Against Original Style Frames

Use the **Read** tool to view each test image. Compare against the original frames — you are checking ONLY whether the visual STYLE matches, NOT whether the content matches (the content SHOULD be different).

### Style Match Scorecard — Score Each (1-5):

| Dimension | Score | Notes |
|-----------|-------|-------|
| Rendering technique match | /5 | Same rendering engine/method feel? |
| Color palette match | /5 | Colors right? Saturation? Temperature? |
| Lighting match | /5 | Same lighting approach? |
| Background match | /5 | Same background treatment? |
| Surface/reflection match | /5 | Same floor/ground treatment? |
| Figure/subject style match | /5 | Same proportions? Detail level? |
| Composition match | /5 | Same framing style? |
| Special effects match | /5 | Same glow? Contrast? |
| Overall "same style, different topic" | /5 | Would this pass as being from the same channel/creator? |

For each dimension below 4, write a **specific, actionable** improvement note.

---

## Step 6: Refine Templates

Based on the comparison, update the **templates themselves** (not just individual prompts). Every improvement must flow back into the Master Template and Scene Type Templates so they produce better results for ANY future topic.

### Refinement targets:
- **Style anchor keywords** — Strengthen or adjust the rendering technique descriptors
- **Color specifications** — Make hex values more precise, adjust saturation/brightness language
- **Lighting descriptions** — Be more explicit about light source, direction, intensity
- **Background/surface language** — Tighten the descriptions of void/floor/reflection treatment
- **Figure styling keywords** — Adjust proportions, skin texture, detail level language
- **Effect descriptions** — Refine glow, rim lighting, subsurface scattering language

**CRITICAL:** Every refinement must be made to the TEMPLATE, not just to the test prompt. The template is the deliverable — individual test prompts are throwaway.

Regenerate test images with updated templates:
```bash
python ~/.claude/skills/creative-generator/scripts/generate_creative.py single "<updated_filled_template>" "<output_dir>/generated/test_N-v2.png" <aspect_ratio>
```

---

## Step 7: Iterate (Up to 10 Rounds)

Repeat Steps 5-6. Each round refines the TEMPLATES.

### Iteration Strategy:
- **Rounds 1-3:** Nail the core style — rendering technique, color system, lighting, backgrounds
- **Rounds 4-6:** Refine details — figure styling, surface textures, effects, contrast
- **Rounds 7-10:** Polish — exact color matches, edge glow precision, maximize style fidelity

### When to Stop:
- All test scenes score 4+ on every dimension
- Two consecutive iterations show no template improvement
- User indicates satisfaction

### Per-Iteration Output:
Briefly report:
- Which dimensions improved
- What template changes were made
- Remaining issues for next round

---

## Step 8: Finalize and Save the Style Template Kit

### Output Directory Structure:

```
<output_dir>/
  frames/                    # Extracted reference frames
  generated/                 # All test images (v1 through final)
  final/                     # Best test image per scene type
  style_profile.md           # Detailed style reference document
  style_templates.md         # *** PRIMARY DELIVERABLE *** Portable template kit
  iteration_log.md           # Refinement journey summary
```

### Final `style_templates.md` Must Include:

1. **Master Template** — One universal prompt template with {PLACEHOLDERS} that produces the style for ANY scene
2. **6 Scene Type Templates** — Pre-structured variants for common scene types (portrait, group, environment, action, object, title card)
3. **Placeholder Reference Table** — What each placeholder means and how to fill it
4. **3-5 Filled Examples** — Using a topic COMPLETELY DIFFERENT from the source, proving portability
5. **Style Settings** — Aspect ratio, recommended image dimensions, any generation parameters
6. **Integration Notes** — How to pass these templates to other skills (creative-generator, article-video-generator, youtube-shorts-creator, cartoon-story-video, etc.)

### Integration Notes Section Format:

```markdown
## Integration with Other Skills

### With creative-generator:
Replace {PLACEHOLDERS} in any template, then run:
\`\`\`bash
python ~/.claude/skills/creative-generator/scripts/generate_creative.py single "<filled_template>" output.png <aspect_ratio>
\`\`\`

### With article-video-generator / youtube-shorts-creator / cartoon-story-video:
When these skills need to generate scene images, pass the Master Template as the style instruction and have the skill fill in {SCENE_DESCRIPTION} based on the script/storyboard. The template ensures every generated frame has visual consistency.

### With any image generation workflow:
1. Choose the appropriate Scene Type Template
2. Replace all {PLACEHOLDERS} with your topic content
3. Pass the filled prompt to your image generator
4. All outputs will share the same visual style
```

### Present Results to User:
- Show each final test image using the Read tool
- Summarize the style in 2-3 sentences
- Show the Master Template
- Explain that templates are ready to pass to any downstream skill
- Note any limitations (aspects of the style that were hard to reproduce)

---

## Important Guidelines

- **TEMPLATES ARE THE DELIVERABLE** — Not individual images. Images are just tests to validate the templates work.
- **TOPIC-AGNOSTIC IS NON-NEGOTIABLE** — If any template contains references to the source video's subject matter, it has failed. Every mention of content must use a {PLACEHOLDER}.
- **STYLE, NOT TOPIC** — Extract only visual technique. Strip out all content.
- **ALWAYS test with a different topic** — Never test templates using the same topic as the source video. This proves they're truly portable.
- **Refine templates, not just test prompts** — Every improvement must flow back into the template.
- **Templates must be self-contained** — Someone with zero context about the source video should be able to use the template kit and produce style-matched images.
- **Always view frames** with Read tool before analyzing.
- **Always view generated images** with Read tool before refining.
- **Keep what works** — When refining, preserve template elements that produced good results.
- **Name test files clearly** — `test_1-v1.png`, `test_1-v2.png`, etc.

## Troubleshooting

| Issue | Solution |
|-------|---------|
| yt-dlp not found | `pip install yt-dlp` |
| ffmpeg not found | Install ffmpeg and add to PATH |
| Video too long to download | Use `--skip-start`, script auto-selects 720p max |
| Style too complex to match | Focus on the 3-5 most distinctive signature elements |
| Templates produce generic results | Strengthen style anchor keywords — be more specific about rendering technique |
| Colors keep drifting | Use explicit hex-like descriptions ("saturated cyan #00DDFF") not vague terms |
| Topic bleeds into templates | Audit every template line — replace any specific nouns with {PLACEHOLDERS} |
| Rate limited on generation | Script auto-retries. Wait 2-3 minutes between iterations if persistent |
| google-genai not installed | `pip install google-genai` |
