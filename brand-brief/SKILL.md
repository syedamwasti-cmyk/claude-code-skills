---
name: brand-brief
description: "One-time setup that captures the business, customer, CTA, recent story, voice, and contrarian wedge into a reusable brand-brief.md. Use when the user wants to set up their brand for content, define their voice, says 'brand-brief', 'set up my brand', 'create a brand brief', or when another content skill (content-coach, post-writer, repurpose) needs a brand brief that doesn't exist yet."
version: 1.0.0
metadata:
  tags: brand, voice, setup, content, social media, intake, brief
allowed-tools: [Read, Write, Edit, Glob, Grep]
---

# Brand Brief

Capture everything the other content skills need to write in the user's voice, save it once to `brand-brief.md`, and reuse it forever. This is the one-time setup at the front of the content pack.

## When to Activate

Trigger this skill when the user:
- Is setting up the content pack for the first time
- Wants to define or update their brand voice, business details, or audience
- Says "brand-brief", "set up my brand", "create a brand brief"
- Is invoked silently by another skill (`content-coach`, `post-writer`, `repurpose`) because no `brand-brief.md` exists in the working folder

## First: Check if a Brief Already Exists

Before asking anything, look for an existing brief:

1. Use Glob to check for `brand-brief.md` in the current working directory.
2. If it exists and the user did NOT explicitly ask to redo it, read it and confirm: "You already have a brand brief for {business}. Want to update it, or use it as-is?" Stop here unless they want changes.
3. If it does not exist, run the intake below.

## Intake: 5 Short Questions

Ask these one at a time (or as a short batch if the user prefers). Keep it fast — this should take two minutes. Use the user's own words; do not over-polish their answers into corporate copy.

1. **What do you sell?** The product or service, in one or two plain sentences.
2. **Who buys it?** The specific customer — who they are, what they want, what they struggle with. Specific beats broad ("first-time home bakers" beats "people who like food").
3. **What is your one CTA?** The single action most posts should drive toward (book a call, join the list, buy, DM, follow, visit a link). Pick one primary.
4. **Recent story.** One real, recent thing that happened — a customer win, a mistake you made, a behind-the-scenes moment, a result. Stories fuel non-generic posts.
5. **Vibe / voice.** How should the posts sound? Three to five adjectives, plus anyone whose style they admire.

Then ask the one question that makes the content polarizing and memorable:

6. **What is your strong opinion or wedge?** The thing you believe that most people in your space get wrong — your contrarian belief. This fuels the high-virality "reverse" and "receipts" hooks. If they don't have one, probe: "What advice in your industry do you think is wrong?"

## Output: brand-brief.md

Write the answers to `brand-brief.md` in the current working directory using this exact structure so every other skill can parse it:

```markdown
# Brand Brief

## Business
{what you sell — 1-2 sentences}

## Customer
{who buys — specific description, their desires and pains}

## Primary CTA
{the one action posts should drive}

## Voice
- Tone: {3-5 adjectives}
- Admires: {creators/brands whose style they like, if any}

## Contrarian Wedge
{the strong opinion / what most people in the space get wrong}

## Stories
- {recent story 1 — one line each, add more over time}

## Voice Rules (universal — applied to every post)
- Contractions always ("don't", not "do not")
- Active voice, short sentences
- Address the reader as "you"
- Numbers as digits ("3 tips", not "three tips")
- No em dashes
- One concrete idea per post
- Specific details over generic statements
```

## After Saving

1. Show the user the saved brief in a clean summary.
2. Tell them where it lives: `./brand-brief.md`.
3. Explain they can edit it any time, or re-run `brand-brief` when the business changes.
4. If this skill was invoked by `content-coach`, hand control back so the coach can move on to ideation. Otherwise suggest: "Ready to write your first post? Just tell me what it's about, or say 'give me ideas'."

## Notes

- The brief is the single source of truth for voice. `post-writer`, `post-grader`, and `repurpose` all read it.
- Keep it short. A long brief is a brief nobody updates. The Contrarian Wedge and Stories sections are the highest-leverage parts — they make posts specific and polarizing instead of generic.
- Append new stories to the Stories section over time rather than overwriting; a growing story bank makes future posts easier.
