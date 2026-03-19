# Veo 3.1 API Reference

## Overview

Google Veo 3.1 generates high-fidelity 8-second video clips from text prompts. Supports 9:16 portrait mode for YouTube Shorts.

## Models

| Model ID | Type | Notes |
|---|---|---|
| `veo-3.1-generate-001` | Stable | Primary model |
| `veo-3.1-fast-generate-001` | Stable | Faster, lower quality |
| `veo-3.1-generate-preview` | Preview | Latest features (4K, extensions) |

## Authentication

Header: `x-goog-api-key: $GEMINI_API_KEY`

## Endpoints

### Generate Video (Long-Running Operation)

```
POST https://generativelanguage.googleapis.com/v1beta/models/{MODEL_ID}:predictLongRunning
```

### Poll Operation Status

```
GET https://generativelanguage.googleapis.com/v1beta/{operation_name}
```

### Download Video

Use the URI from the completed operation response with `x-goog-api-key` header.

## Request Body

```json
{
  "instances": [{
    "prompt": "Detailed scene description with camera movement and lighting..."
  }],
  "parameters": {
    "aspectRatio": "9:16",
    "resolution": "720p",
    "durationSeconds": 8,
    "negativePrompt": "blurry, distorted, low quality",
    "sampleCount": 1,
    "personGeneration": "allow_adult"
  }
}
```

### Parameters

| Parameter | Values | Default | Notes |
|---|---|---|---|
| `aspectRatio` | `"16:9"`, `"9:16"` | `"16:9"` | Use `"9:16"` for YouTube Shorts |
| `resolution` | `"720p"`, `"1080p"`, `"4k"` | `"720p"` | Higher = more latency |
| `durationSeconds` | `4`, `6`, `8` | `8` | Max 8 seconds per clip |
| `negativePrompt` | string | none | What to exclude |
| `sampleCount` | `1`-`4` | `1` | Number of variations |
| `personGeneration` | `"allow_all"`, `"allow_adult"` | varies | Person generation policy |

## Response (Operation)

```json
{
  "name": "operations/generate-video-abc123",
  "done": false,
  "metadata": { ... }
}
```

When `done: true`:
```json
{
  "name": "operations/generate-video-abc123",
  "done": true,
  "response": {
    "generateVideoResponse": {
      "generatedSamples": [{
        "video": {
          "uri": "https://generativelanguage.googleapis.com/v1beta/files/...",
          "encoding": "video/mp4"
        }
      }]
    }
  }
}
```

## Python SDK Usage

```python
import time
from google import genai
from google.genai import types

client = genai.Client(api_key="YOUR_API_KEY")

operation = client.models.generate_videos(
    model="veo-3.1-generate-001",
    prompt="A cinematic scene description...",
    config=types.GenerateVideosConfig(
        aspect_ratio="9:16",
        resolution="720p",
        number_of_videos=1,
    ),
)

# Poll until done (10s intervals, up to 6 minutes)
while not operation.done:
    time.sleep(10)
    operation = client.operations.get(operation)

# Download
generated_video = operation.response.generated_videos[0]
client.files.download(file=generated_video.video)
generated_video.video.save("output.mp4")
```

## REST Usage (curl)

```bash
BASE_URL="https://generativelanguage.googleapis.com/v1beta"

# Start generation
operation_name=$(curl -s "${BASE_URL}/models/veo-3.1-generate-001:predictLongRunning" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H "Content-Type: application/json" \
  -X "POST" \
  -d '{
    "instances": [{"prompt": "Scene description..."}],
    "parameters": {"aspectRatio": "9:16"}
  }' | jq -r .name)

# Poll until done
while true; do
  status_response=$(curl -s -H "x-goog-api-key: $GEMINI_API_KEY" "${BASE_URL}/${operation_name}")
  is_done=$(echo "${status_response}" | jq .done)
  if [ "${is_done}" = "true" ]; then
    video_uri=$(echo "${status_response}" | jq -r '.response.generateVideoResponse.generatedSamples[0].video.uri')
    curl -L -o output.mp4 -H "x-goog-api-key: $GEMINI_API_KEY" "${video_uri}"
    break
  fi
  sleep 10
done
```

## Constraints

- Max clip duration: 8 seconds
- Polling interval: 10 seconds recommended
- Latency: 11 seconds to 6 minutes (depends on load)
- Videos stored for 2 days then auto-deleted
- SynthID watermark applied automatically
- Content safety filtering may block generation (no charge if blocked)
