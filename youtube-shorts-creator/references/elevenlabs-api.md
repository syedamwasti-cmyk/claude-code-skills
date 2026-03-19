# ElevenLabs TTS API Reference

## Overview

ElevenLabs provides high-quality text-to-speech with voice cloning support. Used as the primary voiceover engine for YouTube Shorts.

## Authentication

Header: `xi-api-key: YOUR_API_KEY`

## Text-to-Speech Endpoint

```
POST https://api.elevenlabs.io/v1/text-to-speech/{voice_id}
```

### Request Headers

```
xi-api-key: YOUR_API_KEY
Content-Type: application/json
Accept: audio/mpeg
```

### Request Body

```json
{
  "text": "The full narration script text goes here...",
  "model_id": "eleven_turbo_v2_5",
  "voice_settings": {
    "stability": 0.5,
    "similarity_boost": 0.75,
    "style": 0.0,
    "use_speaker_boost": true
  },
  "output_format": "mp3_44100_128"
}
```

### Models

| Model ID | Latency | Quality | Languages |
|---|---|---|---|
| `eleven_turbo_v2_5` | ~250ms | High | 32 languages |
| `eleven_flash_v2_5` | ~75ms | Good | 32 languages |
| `eleven_multilingual_v2` | Standard | Highest | 29 languages |

### Output Formats

| Format | Description |
|---|---|
| `mp3_44100_128` | MP3, 44.1kHz, 128kbps (recommended) |
| `mp3_44100_64` | MP3, 44.1kHz, 64kbps |
| `pcm_16000` | PCM, 16kHz |
| `pcm_22050` | PCM, 22.05kHz |
| `pcm_24000` | PCM, 24kHz |
| `pcm_44100` | PCM, 44.1kHz |

### Voice Settings

| Parameter | Range | Default | Description |
|---|---|---|---|
| `stability` | 0.0 - 1.0 | 0.5 | Higher = more consistent, lower = more expressive |
| `similarity_boost` | 0.0 - 1.0 | 0.75 | How closely to match the original voice |
| `style` | 0.0 - 1.0 | 0.0 | Style exaggeration (higher = more dramatic) |
| `use_speaker_boost` | boolean | true | Enhance voice clarity |

## Voice IDs

| Voice Name | Voice ID | Gender | Style |
|---|---|---|---|
| Rachel | 21m00Tcm4TlvDq8ikWAM | Female | Calm, narration |
| Domi | AZnzlk1XvdvUeBnXmlld | Female | Energetic |
| Bella | EXAVITQu4vr4xnSDxMaL | Female | Soft, warm |
| Antoni | ErXwobaYiN019PkySvjV | Male | Calm, well-rounded |
| Josh | TxGEqnHWrfWFTfGW9XjX | Male | Deep, narration |
| Arnold | VR6AewLTigWG4xSOukaG | Male | Strong, confident |
| Adam | pNInz6obpgDQGcFmaJgB | Male | Deep, clear |
| Sam | yoZ06aMxZJJ28mfd3POQ | Male | Raspy, dynamic |

## Python Usage

```python
import requests

ELEVENLABS_API_KEY = "your_api_key"
VOICE_ID = "21m00Tcm4TlvDq8ikWAM"  # Rachel

url = f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}"

headers = {
    "xi-api-key": ELEVENLABS_API_KEY,
    "Content-Type": "application/json",
    "Accept": "audio/mpeg",
}

data = {
    "text": "Your narration text here...",
    "model_id": "eleven_turbo_v2_5",
    "voice_settings": {
        "stability": 0.5,
        "similarity_boost": 0.75,
        "style": 0.0,
        "use_speaker_boost": True,
    },
}

response = requests.post(url, json=data, headers=headers)

if response.status_code == 200:
    with open("voiceover.mp3", "wb") as f:
        f.write(response.content)
else:
    raise Exception(f"ElevenLabs API error: {response.status_code} {response.text}")
```

## Error Codes

| Status | Meaning | Action |
|---|---|---|
| 200 | Success | Save audio bytes |
| 401 | Invalid API key | Check ELEVENLABS_API_KEY |
| 422 | Invalid request | Check voice_id and model_id |
| 429 | Rate limited | Wait 30s, retry up to 3 times |
| 500 | Server error | Fall back to Google Cloud TTS |
