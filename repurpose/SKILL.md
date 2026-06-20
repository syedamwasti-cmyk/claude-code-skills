---
name: repurpose
description: "Turn one long piece of content (blog post, newsletter, or YouTube transcript) into a full week of posts: 3 LinkedIn posts, 5 X threads, and 2 short-form video scripts. Extracts core themes, opens each post with a viral-hooks framework, and auto-grades every post with post-grader to 8+/10. Use when the user says 'repurpose', 'turn this blog post into a week of content', 'make posts from this transcript', or hands over a long article/newsletter/transcript."
version: 1.0.0
metadata:
  tags: repurpose, content, blog, newsletter, transcript, threads, linkedin, video scripts, virality
allowed-tools: [Read, Write, Edit, Glob, Grep]
---

# Repurpose

Take one long piece of content and multiply it into a week of platform-native posts, each opened with a tested hook and graded to 8+/10. This is the front door of the Creator Multiplier tier — start here when you have a blog post, newsletter, or transcript to break apart.

## When to Activate

Trigger when the user:
- Has a long piece (blog post, newsletter, YouTube/podcast transcript) to turn into many posts
- Says "repurpose", "turn this into a week of content", "make posts from this"
- Hands over an article, newsletter, or transcript file/URL

## Default Output (configurable)

From one source, produce:
- **3 LinkedIn posts**
- **5 X threads**
- **2 short-form video scripts** (TikTok / Reels / Shorts)

The user can change these counts. To change defaults permanently, edit the counts in this file.

## Inputs

- **Source** (required) — a file path, pasted text, or URL of the long content.
- **Brand brief** — read `brand-brief.md` for voice and the contrarian wedge. If missing, invoke `brand-brief` first.
- **Counts** (optional) — override the 3 / 5 / 2 defaults.

## Step 1: Read the Source and Extract Themes

1. Read the full source.
2. Extract the **core themes** — the 5-8 distinct, standalone ideas worth a post each. Each theme should be:
   - A single concrete idea
   - Genuinely valuable on its own (a reader who never sees the source still gets something)
   - Mappable to a hook
3. Pull out the raw material that makes posts non-generic: surprising stats, quotable lines, mistakes, before/after results, strong opinions. Cross-reference with the brief's wedge.

Present the extracted themes to the user as a quick list and confirm the angle before writing everything (saves a full regeneration if the framing is off).

## Step 2: Map Themes to Outputs

Distribute themes across the formats so nothing repeats:

| Output | Count | Best themes for it |
|--------|-------|--------------------|
| LinkedIn post | 3 | Professional insights, lessons, contrarian takes, data points — comment-driving |
| X thread | 5 | Step-by-step breakdowns, listicles, story arcs, receipts — repost/reply-driving |
| Short-form video script | 2 | The two most visual / punchy hooks — completion-driving |

## Step 3: Write Each Output (hook-first)

For **every** output:

1. **Open with a hook.** Invoke `viral-hooks` and pick a framework that fits the theme. Favor Receipts, Reverse, and Stolen Lessons. No two outputs should reuse the same hook framework if avoidable.
2. **Write in the brand voice** and follow the universal voice rules:
   - Contractions always
   - Active voice, short sentences
   - Address the reader as "you"
   - Numbers as digits
   - No em dashes
   - One concrete idea per output
   - Specific details over generic statements
3. **Format per platform:**
   - **LinkedIn:** hook line, short paragraphs with line breaks, one idea, CTA that drives comments, 0-5 hashtags.
   - **X thread:** tweet 1 is the hook + promise; each following tweet is one beat; last tweet is a quotable closer + CTA (repost / follow). Keep each tweet <=280 chars.
   - **Video script:** a 2-second hook on screen, then beats with on-screen text cues and voiceover lines, ending on an open-loop payoff (TikTok rewards completion). Mark `[HOOK]`, `[BEAT]`, `[PAYOFF]`, `[CTA]`.

## Step 4: Auto-Grade Every Post to 8+/10

This is mandatory and applies to all outputs, including each thread and each script.

1. Invoke `post-grader` on each output (hook weighted 50%).
2. Apply the top 3 fixes.
3. Re-grade and loop until each scores **8+/10**.
4. For threads/scripts, grade primarily on the opening hook (tweet 1 / the 2-second open) plus overall structure and CTA.

> `post-grader` lives in the Starter pack. If it isn't installed, tell the user the quality loop is disabled and recommend installing the Starter pack; still produce the posts, but note they're ungraded.

## Step 5: Present the Week

Lay out all outputs grouped by format, each labeled with its score and hook framework:

```
=== Repurposed: "{source title}" → a week of content ===
Themes extracted: {N}

--- LinkedIn (3) ---
1. [9.1/10 | Reverse] {hook line}
   {full post}
2. ...

--- X Threads (5) ---
1. [8.7/10 | Receipts] {hook tweet}
   {full thread, numbered}
2. ...

--- Short-form Video Scripts (2) ---
1. [9.0/10 | Curiosity Gap] {on-screen hook}
   [HOOK] ... [BEAT] ... [PAYOFF] ... [CTA] ...
2. ...
```

## Step 6: Schedule (optional)

Offer to ship them: "Want me to schedule these across the week?" If yes, hand the approved posts to `post-scheduler` (batch: it spaces them across days/times and reports one summary). The user can also pick a subset to ship.

## Example

```
User: turn this blog post into a week of content
[pastes a 2,000-word article: "Why we killed our discount strategy"]

Repurpose:
[reads brief — wedge: "discounts train customers to wait"]
Extracted 6 themes:
1. Discounts train customers to wait for the next sale
2. The one-week experiment that proved it
3. What replaced discounts (bundles + early access)
4. The revenue dip everyone fears (and what actually happened)
5. How to message a price hold to loyal customers
6. The metric we watched instead of conversion rate

Mapping to 3 LinkedIn + 5 X threads + 2 video scripts, opening each with a hook,
grading each to 8+/10. Confirm the angle and I'll write the full week.
```

## Principles

- **One source, many standalone pieces.** Every output stands on its own; none says "read my blog".
- **Hook every piece.** Threads and scripts live or die on the first line/first 2 seconds.
- **Grade everything.** The quality loop runs on all 10 outputs, not just the LinkedIn posts.
- **Vary the angles.** Don't reuse the same theme or the same hook framework across outputs.

## Customizing

- Change the counts (3 LinkedIn / 5 X threads / 2 video scripts) in Step 2 / the Default Output section.
- Add platforms by extending the mapping table and the per-platform formatting in Step 3.
