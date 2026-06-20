---
name: post-grader
description: "Score a social post draft out of 10 and list the top 3 fixes. Weights hook strength at 50%, with curiosity, emotional charge, share-worthiness, voice match, polarity, and platform fit splitting the rest. Use when the user says 'post-grader', 'is this post any good?', 'grade this', 'rate my caption', or pastes a draft and wants feedback. Also auto-invoked by post-writer and repurpose to loop drafts to 8+/10."
version: 1.0.0
metadata:
  tags: grading, scoring, feedback, virality, hook, social media, rubric, quality
allowed-tools: [Read, Write, Edit, Glob, Grep]
---

# Post Grader

Score a draft for virality and return the top 3 fixes that would raise the score most. The grader is the quality loop behind the whole pack — `post-writer` and `repurpose` call it automatically and loop until a post hits 8+/10.

## When to Activate

Trigger when the user:
- Pastes a draft and asks "is this any good?", "grade this", "rate my post"
- Says "post-grader"
- Is invoked by `post-writer` or `repurpose` to score a generated draft

## Inputs

- **Draft** (required) — the post text to score.
- **Platform** (optional but ideal) — affects the Platform Fit dimension. If unknown, infer or ask.
- **Brand brief** — read `brand-brief.md` if present, for the Voice Match dimension. If absent, score voice against the universal voice rules only and note the brief is missing.

## The Rubric

The pack is tuned for **virality, not clean copy alone**. The first 3 words decide whether the post gets read, so the hook dominates the score.

| Dimension | Weight | What it measures |
|-----------|--------|------------------|
| **Hook strength** | **50** | Do the first 3 words / first line stop the scroll? Is there a specific, irresistible promise? Strong hook patterns (receipts, reverse, stolen lessons) score high; generic openers ("In today's world...", "I wanted to share...") score low. |
| Curiosity | 10 | Is there an open loop the reader needs closed? Does it create a gap between what they know and want to know? |
| Emotional charge | 8 | Does it make the reader feel something (surprise, validation, indignation, aspiration)? Flat = low. |
| Share-worthiness | 8 | Would someone send this to a friend or repost it? Social currency, practical value, resonance. |
| Voice match | 8 | Does it match the brand brief's voice and follow the universal voice rules? |
| Polarity | 8 | Does it take a real stance? Fence-sitting scores low; a clear, defensible opinion (ideally the brief's wedge) scores high. |
| Platform fit | 8 | Right length, format, hashtag count, and a CTA matched to the platform's algorithm. |

Total: **100 points → report as X/10** (e.g., 84/100 → 8.4/10, round to one decimal).

## Scoring Process

1. **Score the hook first and hardest.** Read only the first line/3 words as a scroll would. Would it stop you? Identify the hook pattern (or note the absence of one). Half the total score lives here, so be rigorous.
2. **Score each remaining dimension** against the table.
3. **Check the universal voice rules** as part of Voice Match:
   - Contractions always
   - Active voice, short sentences
   - Addresses the reader as "you"
   - Numbers as digits
   - No em dashes
   - One concrete idea per post
   - Specific details over generic statements
4. **Check the CTA** under Platform Fit: it should drive shares, saves, or polarizing comments — not "what do you think?". Match it to the platform metric (LinkedIn=comments, IG=saves, FB=shares, TikTok=completion).
5. **Sum, convert to X/10, and pick the top 3 fixes** — the three changes that would raise the score the most. Lead with the hook if it's weak, because it moves the score most.

## Output Format

```
=== Post Grade: {X}/10 ===

Hook (50%):            {score}/50  — {one line: pattern used or what's missing}
Curiosity (10%):       {score}/10
Emotional charge (8%): {score}/8
Share-worthiness (8%): {score}/8
Voice match (8%):      {score}/8
Polarity (8%):         {score}/8
Platform fit (8%):     {score}/8

Top 3 fixes (in priority order):
1. {highest-leverage fix — usually the hook} — {concrete suggestion, ideally a rewritten line}
2. {second fix} — {concrete suggestion}
3. {third fix} — {concrete suggestion}

{If asked or if auto-invoked: a rewritten version applying the fixes.}
```

Always make fixes **concrete**. Don't say "make the hook stronger" — show a rewritten hook. Don't say "improve the CTA" — write the CTA.

## Loop Mode (auto-invoked)

When `post-writer` or `repurpose` calls this skill, return the score and the top 3 fixes so the caller can apply them and re-submit. Keep grading consistently across passes so the score reflects real improvement. The target is **8+/10**; once a draft clears it, report the final score and stop.

## Standalone Mode (user pasted a draft)

When the user pastes their own draft:
1. Score it and show the breakdown.
2. List the top 3 fixes inline.
3. Offer the rewritten version. If they accept, they can then say "schedule this" → `post-scheduler`.

## Example

```
User: is this caption any good? "I wanted to share some thoughts on productivity. I think it's really important to stay focused these days."

Post Grader:
=== Post Grade: 3.1/10 ===

Hook (50%):            8/50  — "I wanted to share some thoughts" is throat-clearing, no promise
Curiosity (10%):       2/10
Emotional charge (8%): 1/8
Share-worthiness (8%): 1/8
Voice match (8%):      4/8   — "do not" would break the contractions rule; vague
Polarity (8%):         1/8   — no stance
Platform fit (8%):     3/8

Top 3 fixes:
1. Replace the hook. Try a Reverse pattern: "Most productivity advice makes you
   slower. Here's the one habit that actually worked." — specific, stance, promise.
2. Take a side. Name the productivity belief you think is wrong and back it with one example.
3. Add a CTA that drives saves: "Save this if your to-do list runs your day."

Rewritten:
"Most productivity advice makes you slower.

I tried time-blocking, the Pomodoro thing, 5 different apps. None stuck. The one
change that actually worked: I pick 1 task the night before and do it before email.
That's it.

Save this if your to-do list has been running your day."
```

## Customizing

The rubric weights live in this file. If a user cares more about CTA than hook, adjust the weights here (keep the total at 100). The default heavily favors the hook because that's what drives virality.
