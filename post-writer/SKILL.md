---
name: post-writer
description: "Write a single graded, polished social post for a specific platform from an idea. Reads the brand brief for voice, opens with a tested hook from viral-hooks, drafts hook/body/CTA, then auto-runs post-grader and applies fixes until the post scores 8+/10. Use when the user says 'post-writer', 'write me a post about X', 'draft a post for Instagram/LinkedIn/X', or hands over an idea to turn into a post."
version: 1.0.0
metadata:
  tags: post, writing, copywriting, social media, hooks, virality, drafting
allowed-tools: [Read, Write, Edit, Glob, Grep]
---

# Post Writer

Turn one idea into one polished, high-virality post for a specific platform. Every post is built hook-first, written in the user's voice, and graded before it ships.

## When to Activate

Trigger when the user:
- Has an idea and wants it written ("write me a post about X for Instagram")
- Says "post-writer", "draft a post", "make me a post"
- Is handed an idea + platform by `content-coach`

## Inputs

- **Idea** (required) — the topic or angle for the post.
- **Platform** (required) — Instagram, LinkedIn, X/Twitter, Facebook, TikTok, Threads, Bluesky, or YouTube. If missing, ask.
- **Brand brief** — read `brand-brief.md` from the working folder. If it's missing, invoke the `brand-brief` skill first (a post written without voice is generic).

## Step 1: Load Voice

Read `brand-brief.md`. Extract:
- Voice tone and who they admire
- The **Contrarian Wedge** (fuel for polarizing hooks)
- The **Customer** (who you're writing to)
- The **Primary CTA** (what the post drives toward)
- Any **Stories** (concrete material beats generic claims)

## Step 2: Build the Hook (this is 50% of the post)

The first 3 words decide whether the post gets read. Invoke the `viral-hooks` skill (or read `viral-hooks/SKILL.md`) and choose a framework that fits the idea. Favor frameworks with high virality ceilings:

- **Receipts** — "I tested 47 cold emails. 3 patterns made all the replies."
- **Reverse** — "Most bakers think you need expensive ovens. Here's why they're wrong."
- **Stolen lessons** — "I copied a $40M brand's launch. Here's what actually worked."

Write 2-3 candidate hooks, pick the strongest, and lead the post with it. The hook must promise a specific payoff the body delivers.

## Step 3: Draft Hook / Body / CTA

- **Hook:** The chosen opening line. Specific, scroll-stopping, no throat-clearing.
- **Body:** Deliver on the hook's promise. One concrete idea. Use a story or specific detail from the brief where possible. Short sentences, line breaks for skimmability.
- **CTA:** Drive shares, saves, or polarizing comments — matched to the platform's algorithm and the brief's Primary CTA. Never "what do you think?"

## Step 4: Apply Universal Voice Rules

Every post must follow these (from the brand brief):

- Contractions always ("don't", not "do not")
- Active voice, short sentences
- Address the reader as "you"
- Numbers as digits ("3 tips", not "three tips")
- No em dashes
- One concrete idea per post
- Specific details over generic statements

## Step 5: Platform Fit

Tune the draft to the platform's algorithm and conventions:

| Platform | Algorithm rewards | CTA aims for | Length / format |
|----------|-------------------|--------------|-----------------|
| LinkedIn | Comments | Spark debate, ask for a take that invites replies | 1-3 short paragraphs, line breaks, 0-5 hashtags |
| Instagram | Saves | "Save this for later", carousel-worthy lists | Strong caption hook, 15-30 hashtags |
| Facebook | Shares | "Share with someone who needs this" | Conversational, community framing |
| TikTok | Completion | Open loop that pays off at the end | Script with a hook in the first 2 seconds |
| X/Twitter | Replies + reposts | Hot take, quotable closing line | <=280 chars or a thread |
| Threads | Replies | Casual, conversational prompt | <=500 chars, 0-3 hashtags |
| Bluesky | Reposts | Conversational | <=300 chars, 0-3 hashtags |
| YouTube | Watch time | Subscribe / watch next | Title + description |

## Step 6: Auto-Grade and Loop to 8+/10

This is mandatory. Do not present a post until it has been graded.

1. Invoke the `post-grader` skill on the draft. It returns a score out of 10 (hook weighted 50%) and the top 3 fixes.
2. Apply the fixes — usually a stronger hook, a sharper CTA, or cutting a generic line.
3. Re-grade. Loop until the post scores **8 or higher**.
4. If after 3 passes it's still below 8, present the best version and tell the user honestly what's holding the score down (often: the idea itself is generic, or the brief lacks a wedge/story to anchor it).

## Step 7: Present

Show the final post exactly as it will publish, plus:
- The platform it's tuned for
- Its grader score and the hook framework used
- A one-line note on what makes it work

Then offer next steps: schedule it (`post-scheduler`), write another, or tweak.

## Example

```
User: write me a post about how I switched my candle business to soy wax, for Instagram

Post Writer:
[reads brand-brief.md — voice: warm, honest; wedge: "scented candles shouldn't poison your air"]
[picks Reverse hook from viral-hooks; drafts; auto-grades 6/10 hook → 9/10 after fix]

Final post (Instagram, scored 9/10, hook framework: Reverse):

Your "clean" candle is probably dirtying your air.

I sold paraffin candles for 2 years before I learned what they release when
they burn. So I switched my whole line to soy wax. Slower burn, no soot on
the ceiling, and the scent throw is actually better.

Here's the test: light it, blow it out, look at the smoke. Black and oily? That's
what you're breathing.

Save this before you buy your next candle.

#soycandles #cleanburning #candlemaker ...

What makes it work: Reverse hook challenges the "clean candle" assumption,
the smoke test is a save-worthy concrete detail, CTA drives saves (Instagram's metric).

Want me to schedule this, or write another?
```

## Principles

- **Hook first, always.** A 10/10 body behind a 4/10 hook is a 4/10 post.
- **Specific over clever.** Real stories and numbers from the brief beat generic wisdom.
- **Match the metric.** The CTA should drive whatever the platform's algorithm rewards.
- **Never ship ungraded.** The grader is part of writing, not an optional extra.
