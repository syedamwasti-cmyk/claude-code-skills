---
name: video-thumbnail-generator
description: "Generate an accurate YouTube thumbnail for a video by first analyzing the video with Gemini video understanding, then iteratively generating a thumbnail that reflects the actual content, visual style, topics, and key moments. Use when the user says 'video-thumbnail-generator', 'generate thumbnail for video', 'make a thumbnail from this video', 'create thumbnail based on video', or wants a thumbnail that accurately represents a video's content."
version: 1.0.0
metadata:
  tags: thumbnail, video, youtube, gemini, video understanding, creative, image generation, iterative
allowed-tools: [Bash, Read, Write, Edit, Glob, Grep, Agent]
---

# Video Thumbnail Generator

Generate accurate, content-aware YouTube thumbnails by analyzing a video with **Gemini 3.1 Pro** video understanding and then iteratively generating a matching thumbnail with **Gemini Nano Banana 2** image generation.

## When to Activate

Trigger this skill when the user wants to:
- Generate a thumbnail for an existing video file
- Create a YouTube thumbnail that accurately reflects a video's content
- Make a thumbnail based on video analysis
- Replace a generic thumbnail with one that matches the actual video
- Says "video-thumbnail-generator" or "generate thumbnail for video"

## Prerequisites

```bash
pip install google-genai 2>/dev/null || pip install google-genai
export GEMINI_API_KEY="YOUR_KEY_HERE"
```

## Inputs

This skill accepts two possible input scenarios:

### Scenario A: Video analysis already provided (workflow mode)
When this skill is preceded by `video-analyzer` in a workflow, the video analysis text is already available in the conversation context. **Skip directly to Phase 2.**

### Scenario B: Starting from scratch
When invoked standalone, the skill runs the full pipeline starting from Phase 1.

**Required input:**
- **Video file path** - absolute path to an MP4/MOV/AVI/WebM/MKV file
- **Output path** (optional) - where to save the thumbnail. Default: `thumbnail.png` in the same directory as the video.

**Optional input:**
- **Style override** - if the user wants a specific visual style instead of matching the video's style
- **Text override** - specific text to put on the thumbnail instead of auto-generated text
- **Aspect ratio** - default is `16:9` for YouTube thumbnails

## Workflow

### Phase 1: Video Analysis (skip if analysis already available)

If no video analysis exists in the conversation, run the video-analyzer skill first:

```bash
export GEMINI_API_KEY="YOUR_KEY_HERE"
python ~/.claude/skills/video-analyzer/scripts/analyze.py "<video_path>" "Give me a comprehensive analysis of this video for thumbnail creation. Include: 1) What is the video about — main topic and specific subject matter. 2) Key visual style — color palette, rendering style, lighting, aesthetic. 3) Text that appears on screen — titles, captions, key phrases. 4) The overall mood and tone. 5) What would make a compelling, accurate YouTube thumbnail — suggest specific compositions, text, and visual elements that represent the actual content."
```

**Also gather visual context** by reading source images if this is a Remotion project:
- Check for `storyboard_original.json` or `storyboard.json` in the project directory
- Read 3-5 key segment images from `remotion-project/public/` to understand the actual visual style
- Read the storyboard JSON to understand the narration, segments, and visual prompts

### Phase 2: Extract Thumbnail Requirements from Analysis

From the video analysis (whether provided or just generated), extract these key elements:

1. **Topic/Subject** — What is the video specifically about? (e.g., "Origins of the Hells Angels Motorcycle Club", not just "biker documentary")
2. **Visual Style** — What does the video actually look like? (e.g., "3D rendered neon-rim holographic figures, red-orange glowing subjects, cyan-blue silhouettes, pure black backgrounds")
3. **Color Palette** — The dominant colors used in the video
4. **Key Text/Phrases** — Important text that appears in the video or compelling phrases from the narration
5. **Mood/Tone** — The emotional register (e.g., "intense, legendary, cinematic")
6. **Iconic Moments** — The most visually striking scenes or compositions

### Phase 3: Design the Thumbnail Concept

Based on the extracted requirements, design a thumbnail that:

1. **Accurately represents the content** — A viewer should know what the video is about from the thumbnail
2. **Matches the visual style** — Use the same aesthetic, color palette, and rendering style as the video
3. **Has clear, readable text** — Include a title/hook that communicates the specific topic
4. **Is YouTube-optimized** — High contrast, bold elements, readable at small sizes, 16:9 aspect ratio

**Thumbnail text strategy:**
- **Top line:** Context/category (shorter, slightly smaller)
- **Main line:** The specific subject (largest, boldest, with glow/bloom effects)
- **Bottom line (optional):** A compelling detail, date, or hook (smaller, accent color)

**Example from the Hells Angels video:**
- Top: "THE ORIGIN OF THE"
- Main: "HELLS ANGELS"
- Bottom: "1948 - BORN FROM WAR"

### Phase 4: Iterative Thumbnail Generation (4 iterations)

Use the creative-generator's image generation script for each iteration.

#### Iteration 1: Initial Generation

**Step 1a.** Craft a detailed initial prompt that combines:
- The video's exact visual style (colors, rendering, lighting)
- The designed thumbnail composition and text layout
- YouTube thumbnail best practices (high contrast, bold, readable)
- Specific text with positioning, font weight, and glow/shadow effects

```bash
export GEMINI_API_KEY="YOUR_KEY_HERE"
python ~/.claude/skills/creative-generator/scripts/generate_creative.py single "<detailed_prompt>" "<output_dir>/thumbnail-v1.png" 16:9
```

**Step 1b.** View with the Read tool and analyze:
- Does the composition match the video's visual style?
- Is text legible and correctly spelled?
- Does it accurately represent the video's content?
- Would a viewer understand what the video is about?

#### Iteration 2: First Refinement

Based on v1 analysis, refine the prompt:
- Fix any text rendering issues (be more explicit about exact characters, font weight, positioning)
- Adjust composition if elements overlap or are poorly placed
- Correct color matching if it doesn't match the video's palette
- Improve spacing between text and visual elements

```bash
python ~/.claude/skills/creative-generator/scripts/generate_creative.py single "<refined_prompt>" "<output_dir>/thumbnail-v2.png" 16:9
```

View and analyze v2.

#### Iteration 3: Second Refinement

Focus on:
- Fine-tuning text glow/bloom effects
- Perfecting the composition balance
- Ensuring the visual style precisely matches the video
- Adding polish details (reflections, depth, lighting effects)

```bash
python ~/.claude/skills/creative-generator/scripts/generate_creative.py single "<polished_prompt>" "<output_dir>/thumbnail-v3.png" 16:9
```

View and analyze v3.

#### Iteration 4: Final Polish

Only if v3 still has issues. Focus on:
- Professional-grade finish
- Any remaining text or composition issues
- Final glow, contrast, and detail adjustments

```bash
python ~/.claude/skills/creative-generator/scripts/generate_creative.py single "<final_prompt>" "<output_dir>/thumbnail-v4.png" 16:9
```

View and select the best version as the final thumbnail.

### Phase 5: Deploy the Thumbnail

1. **Copy the best version** to the output location(s):

```bash
# Copy to project root
cp "<output_dir>/thumbnail-v<best>.png" "<video_dir>/thumbnail.png"

# If this is a Remotion project, also copy to the public directory
cp "<output_dir>/thumbnail-v<best>.png" "<video_dir>/remotion-project/public/thumbnail.png"
```

2. **Save the winning prompt** for reproducibility:

```bash
# Write the final prompt to a file
echo "<final_prompt>" > "<output_dir>/thumbnail-prompt.txt"
```

3. **Present the result** to the user:
   - Show the final thumbnail using the Read tool
   - Briefly describe the refinement journey (what changed across iterations)
   - Explain how the thumbnail reflects the video's actual content
   - Note where the files were saved

## Prompt Construction Template

When building the thumbnail generation prompt, follow this structure:

```
Cinematic [style matching video] YouTube thumbnail in 16:9 landscape format.
[Main visual element matching video's aesthetic — central figure/object/scene].
[Background elements matching video's visual language].
[Lighting and rendering style matching video].
TOP TEXT: [Context line] in [font description] with [effects], positioned at the very top.
MAIN TEXT: [Subject/title] in [larger font description] with [intense glow/bloom effects], clearly readable.
BOTTOM TEXT: [Detail/hook] in [accent color] with [subtle glow].
[Background description matching video's color palette].
[Mood description]. Professional YouTube thumbnail quality, high resolution, sharp details.
```

## Key Principles

1. **Content accuracy over clickbait** — The thumbnail must reflect what the video is actually about, not a generic hook
2. **Style consistency** — Match the video's visual language, not a generic "YouTube thumbnail" look
3. **Specificity** — "THE ORIGIN OF THE HELLS ANGELS" is better than "THEY REFUSED TO STOP FIGHTING" because it tells the viewer the actual topic
4. **Text hierarchy** — Clear visual hierarchy with the most important text being the largest and brightest
5. **Video-first design** — Every design decision should be informed by what's actually in the video

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Video analysis too slow | Large files (>100MB) can take 5-10 min to upload/process. Be patient or use Scenario A (pre-analyzed) |
| Text renders incorrectly | Be hyper-specific: exact characters, font weight (bold/extra-bold), color (#hex), size (large), position (top-center), effects (white glow, black outline) |
| Style doesn't match video | Read actual segment images from the project to see the real visual style, don't rely only on text descriptions |
| Generic-looking thumbnail | Add more specific visual elements from the video — character poses, color schemes, compositions that appear in the actual footage |
| Glow/bloom not intense enough | Use phrases like "very intense bloom", "white-hot glow halo radiating outward", "brightest element in the image" |

## Output

- `thumbnail.png` — Final thumbnail in the video's directory
- `thumbnail-v1.png` through `thumbnail-v4.png` — All iterations in a `creatives/` subdirectory
- `thumbnail-prompt.txt` — The winning prompt for reproducibility
- If Remotion project: also `remotion-project/public/thumbnail.png`
