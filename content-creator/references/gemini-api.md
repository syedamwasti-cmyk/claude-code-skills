# Gemini Image Generation API Reference

## Model
- **Model name:** `gemini-3.1-flash-image-preview` (Nano Banana 2)
- **SDK:** `google-genai` Python package (`pip install google-genai`)
- **Auth:** API key via `GEMINI_API_KEY` environment variable

## Python Usage

```python
from google import genai
from google.genai import types

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

response = client.models.generate_content(
    model="gemini-3.1-flash-image-preview",
    contents="your image prompt here",
    config=types.GenerateContentConfig(
        response_modalities=["IMAGE"],
        image_config=types.ImageConfig(
            aspect_ratio="16:9",
            image_size="2K",
        ),
    ),
)

for part in response.parts:
    if part.inline_data is not None:
        image = part.as_image()
        image.save("output.jpg", format="JPEG", quality=90)
```

## Supported Aspect Ratios
`"1:1"`, `"2:3"`, `"3:2"`, `"3:4"`, `"4:3"`, `"4:5"`, `"5:4"`, `"9:16"`, `"16:9"`, `"21:9"`

## Image Sizes
`"1K"` (1024px), `"2K"` (2048px), `"4K"` (4096px) - uppercase K required

## Rate Limits (Paid Tier)
- ~10 requests per minute
- Use 7-second delay between requests for safety
- On 429 response: wait 60 seconds, retry

## Pricing
- ~$0.04 per image (Nano Banana 2)
- No free tier for this model

## Image Prompt Best Practices

### Core Principles
- **Narrative over keywords**: Describe scenes in flowing sentences, not keyword lists. Gemini's strength is deep language understanding.
- **Post context is mandatory**: Every prompt must reference the specific content/topic of the post it accompanies. Generic scenes are unacceptable.
- **Be specific**: Include subject, action, scene, composition, lighting, and style. Vague descriptions produce vague images.

### Text Rendering
Gemini handles text rendering well. Use it strategically for social media graphics:
- Describe the text content FIRST, then the image around it
- Specify font style: "bold sans-serif", "modern geometric", "clean uppercase"
- Specify placement: "centered", "top third", "bottom banner"
- Add readability aids: "dark gradient overlay", "frosted glass bar behind text", "drop shadow"
- Best for: title cards, quote posts, stat callouts, listicle headers, carousel title slides
- Avoid text on: behind-the-scenes shots, action photos, mood/atmosphere images

### Photography Language (produces best results)
- Camera angles: eye-level, overhead/flat-lay, low-angle, high-angle, Dutch angle
- Lens types: wide-angle (environment), 85mm portrait (people), macro (details)
- Depth of field: shallow (blurred background), deep (everything sharp)
- Lighting: golden hour, studio, dramatic side-light, neon-lit, soft window light
- Composition: rule of thirds, centered, leading lines, negative space

### Visual Variety
Cycle through 6 approaches to prevent repetitive imagery:
1. **Scene** — Real-world environment with photography language
2. **Conceptual** — Metaphorical/abstract representation
3. **Text-overlay** — Bold typography on styled background
4. **Infographic** — Icons, diagrams, flowcharts, numbered steps
5. **Close-up** — Macro/detail shot of specific element
6. **Split/Comparison** — Before/after, side-by-side

### Aspect Ratio
Always match the prompt's composition language to the aspect ratio:
- 16:9 → "wide landscape", "cinematic widescreen"
- 1:1 → "square format", "square composition"
- 4:5 → "portrait format", "tall portrait"
- 9:16 → "vertical mobile format", "full-screen vertical"

### Notes
- All generated images include SynthID watermark
- Simple, direct prompts with one clear goal produce the best results
- Avoid overloading prompts with conflicting instructions

## Output Format
- Images returned as base64 in `response.parts[].inline_data`
- Use `part.as_image()` to get PIL Image object
- Save with `image.save(path, format="JPEG", quality=90)`
