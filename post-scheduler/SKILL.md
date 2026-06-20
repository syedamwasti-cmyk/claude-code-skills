---
name: post-scheduler
description: "Ship a finished post to a platform via the Blotato MCP server (schedule for a time or post now). Falls back to writing the post to a copy-paste file when Blotato isn't connected. Use when the user says 'post-scheduler', 'schedule this', 'post this to LinkedIn', 'ship it', 'schedule for tomorrow morning', or hands over finished copy to publish."
version: 1.0.0
metadata:
  tags: scheduling, blotato, publishing, social media, mcp, automation
allowed-tools: [Read, Write, Edit, Glob, Grep, Bash]
---

# Post Scheduler

Take finished post copy and ship it — scheduled or immediate — through Blotato. If Blotato isn't connected, fall back gracefully to a copy-paste file so the user is never blocked.

## When to Activate

Trigger when the user:
- Has finished copy and wants it published or scheduled
- Says "post-scheduler", "schedule this", "post this to {platform}", "ship it", "schedule for tomorrow 9am"
- Is handed an approved post by `content-coach`, `post-writer`, or `repurpose`

## Inputs

- **Post text** (required) — the finished copy. If it came from `post-writer`/`repurpose`, use that.
- **Platform(s)** (required) — Instagram, LinkedIn, X/Twitter, Facebook, TikTok, Threads, Bluesky, YouTube. If missing, ask.
- **When** (optional) — a date/time, a natural phrase ("tomorrow morning", "now"), or nothing (then ask or default to the next sensible slot).
- **Media** (optional) — image/video file path or URL to attach.

## Step 1: Detect Blotato

Check whether the Blotato MCP server is available (look for `mcp__blotato__*` tools, or a configured Blotato API key / MCP connection).

- **Available** → Step 2 (schedule via Blotato).
- **Not available** → Step 5 (fallback file). Tell the user once that Blotato isn't connected and you're saving a copy-paste file instead, with a pointer to setup.

## Step 2: Resolve Account + Time

1. **Account:** Fetch connected accounts (Blotato `GET /users/me/accounts`) and match the requested platform to an `accountId`. If multiple accounts exist for one platform, ask which.
2. **Time:** Convert the user's "when" to an ISO timestamp.
   - "now" → post immediately (or the earliest the API allows).
   - "tomorrow morning" → next day at the platform's default morning slot (e.g., 09:00 local).
   - An explicit time → use it as given.
   - Nothing → ask, or propose the next open slot and confirm.

## Step 3: Upload Media (if any)

If the post has media, upload it first via Blotato `POST /media` (accepts a URL or base64 data URL), and capture the returned hosted URL for the post payload. Respect the media rate limit (about 10/min).

## Step 4: Schedule the Post

Create the post via Blotato `POST /posts`:

```json
{
  "post": {
    "accountId": "{accountId}",
    "content": {
      "text": "{post text}",
      "mediaUrls": ["{hosted media url, if any}"],
      "platform": "{platform}"
    },
    "target": { "targetType": "{platform}" }
  },
  "scheduledTime": "{ISO timestamp}"
}
```

Platform-specific target notes:
- **Facebook:** include `pageId`.
- **YouTube:** `title` is required (use the first ~100 chars or ask).
- **Instagram:** optional `mediaType` ("reel"/"story").
- **TikTok:** posts may land as drafts in the mobile app; tell the user.

Respect the posting rate limit (about 30/min) and retry on 429 after the indicated wait.

## Step 5: Fallback (no Blotato)

When Blotato isn't connected, write the post to a file the user can paste manually:

1. Create `scheduled-posts/` in the working folder if needed.
2. Write `scheduled-posts/{platform}-{YYYY-MM-DD-HHMM}.md` containing:
   - The platform and intended time
   - The full post text (ready to copy)
   - Any media file paths
3. Tell the user the file path and that they can paste it directly, or connect Blotato to automate this. Point them to the Blotato MCP setup.

## Step 6: Confirm

Report clearly:

- **Scheduled via Blotato:**
  ```
  Scheduled to {platform} for {time}.
  Queue: https://my.blotato.com/queue
  ```
- **Posted now:** confirm it's live and link the queue/dashboard.
- **Fallback:** the saved file path and a one-line "connect Blotato to schedule automatically next time."

## Error Handling

- **401 Unauthorized:** the Blotato API key is missing or invalid. Tell the user to check API settings (https://my.blotato.com/settings/api), then fall back to a file so they aren't blocked.
- **No account for platform:** the platform isn't connected in Blotato. List the connected platforms and offer the fallback file.
- **429 Rate limit:** wait the indicated seconds and retry.
- **Media too large / upload failed:** report it, offer to schedule text-only or fall back to a file.
- **YouTube without title:** ask for a title before scheduling.

## Example

```
User: schedule this to LinkedIn for tomorrow morning

Post Scheduler:
[detects Blotato MCP] [matches LinkedIn account 8251] [tomorrow morning → 09:00]
[POST /posts → scheduled]

Scheduled to LinkedIn for 2026-06-21 at 09:00.
Queue: https://my.blotato.com/queue
```

```
User: schedule this to LinkedIn

Post Scheduler:
Blotato isn't connected, so I saved your post as a copy-paste file:
  ./scheduled-posts/linkedin-2026-06-21-0900.md
Open it, copy the text, and paste it into LinkedIn. To automate scheduling next
time, connect the Blotato MCP server (see MCP setup).
```

## Notes

- Six of the seven skills in the pack work without Blotato. This is the only one that needs it, and even here the fallback file keeps the user unblocked.
- When called by `repurpose` with many posts, batch them: upload media first, then schedule across days/times, respecting rate limits, and report a single summary.
