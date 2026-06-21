---
name: content-coach
description: "The front door for beginners who don't know what to post. Checks for a brand brief (creates one if missing), brainstorms specific post ideas tied to the user's business and audience, then orchestrates post-writer, post-grader, and post-scheduler end to end. Use when the user says 'content-coach', 'I don't know what to post', 'help me start posting', 'give me content ideas', or wants to go from blank page to scheduled post."
version: 1.0.0
metadata:
  tags: content, ideation, orchestration, social media, beginner, coach, brainstorm
allowed-tools: [Read, Write, Edit, Glob, Grep]
---

# Content Coach

The one skill a beginner needs to know. Take someone from "I don't know what to post" to a scheduled, polished post in a single conversation. The coach calls the other skills in the Starter pack behind the scenes.

## When to Activate

Trigger when the user:
- Doesn't know what to post and wants help starting
- Says "content-coach", "help me start posting", "give me ideas", "I have nothing to post"
- Wants the full guided flow from idea to scheduled post

If the user already has a specific idea ("write me a post about X"), you can skip straight to `post-writer`. If they have a long blog post / transcript to break apart, point them to `repurpose` instead.

## The Orchestrated Flow

```
content-coach
   ↓ (no brand brief yet?)
brand-brief        → saves brand-brief.md
   ↓
content-coach      → brainstorms 5 ideas
   ↓ (user picks one)
post-writer        → drafts hook, body, CTA
   ↓ (auto-runs)
post-grader        → scores, lists fixes, post-writer applies them, loops to 8+/10
   ↓ (user approves)
post-scheduler     → schedules via Blotato
```

## Step 1: Ensure a Brand Brief Exists

Use Glob to look for `brand-brief.md` in the working folder.

- **Missing:** Silently invoke the `brand-brief` skill to run intake. Do not make a fuss about it — just say "First, a couple quick questions so I can write in your voice" and run the brief. When it finishes, continue.
- **Exists:** Read it. Skip intake entirely and jump to ideation. (This is why session 2 is faster than session 1.)

## Step 2: Brainstorm 5 Specific Ideas

Read the brand brief. Generate exactly **5 post ideas** that are:

- **Specific to this business and audience** — not "post a tip", but "the customer who used your candle in a proposal".
- **Tied to the brief's stories and contrarian wedge** — at least one idea should lean on the user's strong opinion (these make the most engaging posts).
- **Varied in angle** — mix a story, a contrarian take, a practical how-to, a behind-the-scenes, and a result/receipt.
- **One concrete idea each** — each should be postable on its own.

Present them as a numbered list, each with a one-line "why this works" note. Then ask the user to pick one (or ask for 5 more).

## Step 3: Pick Platform

Once they choose an idea, ask which platform (Instagram, LinkedIn, X/Twitter, Facebook, TikTok, Threads, Bluesky, YouTube). If they're unsure, recommend based on their audience and CTA:

- B2B / professional CTA → LinkedIn
- Visual product / saves-driven → Instagram
- Fast takes / threads → X/Twitter
- Community / local → Facebook

## Step 4: Call post-writer

Hand the chosen idea, the brand brief, and the platform to the `post-writer` skill. It will:
1. Draft hook, body, and CTA.
2. Auto-invoke `post-grader`, which scores the draft and lists the top 3 fixes.
3. Apply the fixes and loop until the post scores 8+/10.

Do not duplicate post-writer's work — let it run and surface its final result.

## Step 5: Approve and Ship

Show the user the final, graded post. Ask: **"Approve and ship?"**

- **Yes:** Call the `post-scheduler` skill. Pass the finished copy, the platform, and any timing the user mentioned ("tomorrow morning", "now"). Report back the scheduled time and dashboard link (or the fallback file path if Blotato isn't connected).
- **Changes:** Pass the user's notes back to `post-writer` for another pass, then re-confirm.

## Standalone Shortcuts

Once `brand-brief.md` exists, the user can skip the coach and call any skill directly. Recognize and route these:

- "Write me a post about X" → `post-writer`
- "Is this any good?" + a draft → `post-grader`
- "Schedule this" + finished copy → `post-scheduler`
- "Turn this blog post into a week of content" → `repurpose`

## Beginner Walkthrough (reference)

A first-timer types "I want to start posting but I don't know what to do."

1. Coach checks for a brief, finds none, silently runs `brand-brief` (5 quick questions + wedge).
2. Coach reads the brief, generates 5 specific ideas.
3. User picks one. Coach asks the platform.
4. Coach calls `post-writer` → draft → auto `post-grader` → fixes applied → 8+/10.
5. Coach shows the final post, asks "Approve and ship?"
6. User says yes. Coach calls `post-scheduler`. Done.

Blank page to scheduled post, one conversation.

## Principles

- **One question at a time.** Beginners get overwhelmed by walls of options.
- **Lean on the brief.** Every idea should feel like it could only have come from this user's business.
- **Don't re-ask what's in the brief.** If the brief exists, never re-run intake.
- **Quality loop is automatic.** Never ship a post under 8/10 without telling the user it's below bar.
