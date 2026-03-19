# Blotato API Reference

## Base URL
```
https://backend.blotato.com/v2
```

## Authentication
All requests require the `blotato-api-key` header:
```
blotato-api-key: YOUR_API_KEY
```

---

## Endpoints

### GET /users/me/accounts
Fetch connected social media accounts.

**Response:**
```json
{
  "items": [
    {
      "id": "9102",
      "platform": "twitter",
      "fullname": "Mike Eckmeier",
      "username": "@mikeeckmeier"
    }
  ]
}
```

---

### POST /media
Upload media file to Blotato's servers.

**Rate Limit:** 10 requests per minute

**Request:**
```json
{
  "url": "https://example.com/image.jpg"
}
```

Or with base64:
```json
{
  "url": "data:image/jpeg;base64,/9j/4AAQ..."
}
```

**Response (201):**
```json
{
  "url": "https://database.blotato.com/path-to-uploaded-media.jpg"
}
```

**Max file size:** 200MB

---

### POST /posts
Create and schedule a post.

**Rate Limit:** 30 requests per minute

**Request:**
```json
{
  "post": {
    "accountId": "9102",
    "content": {
      "text": "Hello world!",
      "mediaUrls": ["https://database.blotato.com/uploaded.jpg"],
      "platform": "twitter"
    },
    "target": {
      "targetType": "twitter"
    }
  },
  "scheduledTime": "2026-02-10T09:00:00"
}
```

**Response (201):**
```json
{
  "postSubmissionId": "sub_abc123"
}
```

---

## Platform-Specific Target Objects

### Twitter / Threads / Bluesky
```json
{
  "targetType": "twitter"
}
```

### Facebook (Page)
```json
{
  "targetType": "facebook",
  "pageId": "100224776504039"
}
```

### LinkedIn
```json
{
  "targetType": "linkedin",
  "pageId": "optional-page-id"
}
```

### Instagram
```json
{
  "targetType": "instagram",
  "mediaType": "reel",  // optional: "reel", "story"
  "collaborators": []   // optional
}
```

### YouTube
```json
{
  "targetType": "youtube",
  "title": "Video Title (required)",
  "privacyStatus": "public",
  "shouldNotifySubscribers": true,
  "isMadeForKids": false
}
```

### TikTok
```json
{
  "targetType": "tiktok",
  "privacyLevel": "PUBLIC_TO_EVERYONE",
  "disabledComments": false,
  "disabledDuet": false,
  "disabledStitch": false
}
```

---

## Error Responses

### 401 Unauthorized
```json
{
  "code": 401,
  "message": "Unauthorized access"
}
```

### 429 Rate Limit
```json
{
  "statusCode": 429,
  "message": "Rate limit exceeded, retry in 49 seconds"
}
```

### 500 Server Error
```json
{
  "code": 9999,
  "message": "An unknown error occurred."
}
```

---

## Useful Links

- Dashboard: https://my.blotato.com
- Queue: https://my.blotato.com/queue
- Failed Posts: https://my.blotato.com/failed
- API Settings: https://my.blotato.com/settings/api
