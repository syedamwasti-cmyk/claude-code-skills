# Content Creator — How-To Guide

## Getting Started

### Prerequisites

1. **Claude Code** — Anthropic's CLI tool with the content-creator skill installed
2. **Python 3.8+** — With `google-genai` package (`pip install google-genai`)
3. **Gemini API Key** — Set as `GEMINI_API_KEY` in `~/.claude/settings.json`
4. **Node.js 18+** — Only needed if using the web app

### API Key Setup

Add your Gemini API key to Claude Code settings:

```json
// ~/.claude/settings.json
{
  "env": {
    "GEMINI_API_KEY": "your-api-key-here"
  }
}
```

---

## CLI Workflow (Claude Code Terminal)

### Starting the Skill

There are five ways to invoke the content-creator:

```
/content-creator                          → Interactive questionnaire (recommended)
/content-creator --url "post-url"         → Single-post virality rewrite (paste any link)
/content-creator --config "path.json"     → Use existing config file
/content-creator --posts-csv "path.csv"   → Assess & rewrite viral posts from CSV
/content-creator "topic" --days 7         → Legacy shortcut with defaults
```

### Interactive Questionnaire

The questionnaire uses a per-platform approach — each platform gets its own complete content strategy.

**Step 1 — Platforms & Schedule**
- Which platforms to post on (Twitter, Instagram, LinkedIn, Facebook, Bluesky, Threads)
- How many days of content (7, 14, 30, or custom)
- Start date

**Step 2 — Per-Platform Configuration**

For each selected platform, you configure everything independently:

- **P1: Posts per day** — How many posts per day on this platform
- **P2: Time slots** — When to post (morning, afternoon, evening, or custom times)
- **P3: Niche** — What this platform's content is about
- **P4: Themes** — Specific sub-topics to focus on
- **P5: Topics to avoid** — What to exclude from this platform
- **P6: Content types** — Educational, engagement, value, thought-leadership, etc.
- **P7: Tone** — Writing voice for this platform (professional, casual, humorous, etc.)
- **P8: CTAs** — Calls to action for this platform's posts
- **P9: Series** — Multi-day series posts (5-day, 3-day, or none) with hook style
- **P10: Carousels** — Slide count and aspect ratio (only for platforms that support carousels)
- **P11: Visual style** — Image style, color palette, and mood for this platform

When configuring the 2nd+ platform, you'll see a "Same as [Previous Platform]" option for convenience.

**Step 3 — Review**
- Claude presents a per-platform summary of the full configuration
- Approve or request changes before content generation begins

### After the Questionnaire

1. **Research** — Claude searches the web for trending topics in each platform's niche.
2. **Content Plan** — A full day-by-day plan is generated with post text, hashtags, and image prompts — each post tailored to its platform's specific strategy.
3. **Content Summary** — A human-readable `content-summary.txt` is generated alongside the `content-draft.json`.
4. **Review** — Approve the plan, modify specific posts, or regenerate.
5. **Image Generation** — Gemini Nano Banana Pro generates each image (~7 seconds each).
6. **Final Output** — `posts.csv` + `media/` folder assembled, ready for `/blotato-scheduler`.

### Using the Output

Schedule the generated content:

```
/blotato-scheduler "C:\path\to\output-folder"
```

Preview first without scheduling:

```
/blotato-scheduler "C:\path\to\output-folder" --dry-run
```

---

## Web App Workflow

### Starting the Web App

```bash
cd C:\Users\eckme\content-creator-app
npm run dev
```

Open `http://localhost:3000` in your browser.

### Home Screen

Two options:
- **New Configuration** — Start fresh with the 3-step wizard
- **Load Existing** — Import a previously saved `content-config.json` to modify

### 3-Step Wizard

**Step 1: Platforms**
Click platform cards to select/deselect. Each platform shows its name, description, and default posting frequency.

**Step 2: Configure**
This step has two levels:

*Platform Hub* — Shows all your selected platforms as clickable cards. Each card displays:
- Configured status (green check with summary) or unconfigured (amber warning)
- A shared schedule section at the top (duration, start date)
- A counter showing "X of Y platforms configured"

*Per-Platform Config* — Click any platform card to enter its full configuration page with 4 tabbed sections:

- **Schedule Tab** — Posts per day slider, time slot management (add/remove), hashtag range
- **Content Tab** — Niche input, content type multi-select grid, tone picker cards, theme tags, topics to avoid tags, CTA tags
- **Series Tab** — Toggle series on/off, add series plans with name, total days, hook style (cliffhanger, daily-reveal, countdown, challenge, story-arc), and per-day theme descriptions
- **Visuals Tab** — Visual style preset cards (clean-modern, bold-vibrant, dark-moody, etc.), color palette, mood, custom notes, carousel toggle with slide count range and aspect ratio

When done, click **Save** then **Back** to return to the Platform Hub. Then click into the next platform. All platforms must be configured before proceeding.

**Step 3: Review & Export**
- Review the full per-platform configuration summary
- Each platform shows its own card with all settings
- Check for any validation warnings
- Click **Download Config** to save `content-config.json`

### Using Your Config with the CLI

After downloading the config from the web app:

```
/content-creator --config "C:\path\to\content-config.json"
```

This skips the questionnaire and goes directly to research + content generation using your settings.

---

## Single Post Rewrite Mode (`--url`)

The fastest way to study and reproduce viral content. Paste any social media post link and the skill handles everything.

### Prerequisites (in addition to standard prerequisites)

- **Chrome browser** open with the Claude extension (claude-in-chrome) active

### Running Single Post Rewrite

**Basic — same platform:**
```
/content-creator --url "https://x.com/user/status/123456"
```

**Cross-platform — rewrite for different platforms:**
```
/content-creator --url "https://x.com/user/status/123456" --platforms linkedin,instagram
```

**Custom output location:**
```
/content-creator --url "https://x.com/user/status/123456" --output-dir "C:\Users\eckme\rewrites"
```

### Supported Platforms

Twitter/X, Instagram, LinkedIn, Facebook, TikTok, YouTube, Bluesky, Threads — the platform is auto-detected from the URL.

### The Workflow

1. **URL Detection** — Auto-detects the source platform from the link
2. **Post Visit** — Opens the post via browser automation
3. **Deep Assessment** — Reads the post text, hashtags, format, and engagement metrics
4. **Image Analysis** — Analyzes image layout, colors, typography, text on image, style mood, and aspect ratio
5. **Virality Analysis** — 6-dimension deep analysis:
   - **Hook analysis** — What pattern stops the scroll (question, bold claim, contrarian take, etc.)
   - **Content structure** — How the body is organized (list, story arc, comparison, etc.)
   - **Engagement triggers** — What drives likes, comments, shares, and saves
   - **Visual contribution** — How the image amplifies the post's message
   - **Platform factors** — How the post leverages platform-specific conventions
   - **Timing & context** — Whether it's trend-riding or evergreen
6. **Assessment Review** — Presents the full analysis with a proposed rewrite strategy. You can approve, adjust the angle, change platforms, or add notes.
7. **Rewrite Generation** — Creates an original rewrite following strict anti-plagiarism rules:
   - Same structure, completely different content
   - Same viral mechanics, fresh material
   - New image with same structural template but different colors/subjects
8. **Rewrite Review** — Presents the rewrite with viral elements applied. Approve, modify, or regenerate.
9. **Image Generation** — Gemini generates the new image
10. **Final Output** — `posts.csv` + `media/` folder, ready for blotato-scheduler

### Important Notes

- **Not copying** — We study viral mechanics (structure, hooks, engagement triggers) and apply them to create completely original content. No phrases are copied.
- **Cross-platform adaptation** — Use `--platforms` to adapt a post from one platform to others (e.g., a Twitter thread → LinkedIn article + Instagram carousel)
- **Login walls** — Some posts (especially Instagram) may require login. You'll be offered options: log in manually, provide a different URL, or provide a screenshot.
- **Video posts** — Videos are analyzed via their thumbnail and rewritten as static image posts.
- **"Same shelf, different book"** — The rewrite looks like it belongs in the same content category but is visually and textually distinct.

### Quick Pipeline

```
/content-creator --url "https://x.com/user/status/123"  → Analyze & rewrite
/blotato-scheduler "output-folder/"                      → Schedule the post
```

---

## Assess & Rewrite Mode (`--posts-csv`)

This mode lets you rewrite viral posts instead of creating content from scratch. You provide a CSV of post URLs and content-creator visits each post, analyzes it, and generates an original rewritten version.

### Prerequisites (in addition to standard prerequisites)

- **Chrome browser** open with the Claude extension (claude-in-chrome) active
- A CSV file with at least `url` and `platform` columns

### Getting a CSV

**Option A — From content-research skill:**
```
/content-research "AI productivity"
```
This outputs `viral-posts.csv` in the research folder.

**Option B — Create your own:**
```csv
url,platform,notes
https://x.com/user/status/123456,twitter,Great thread structure
https://www.instagram.com/p/ABC123/,instagram,Love this carousel layout
https://www.linkedin.com/posts/user_slug-activity-789,linkedin,Strong hook
```

### Running Assess & Rewrite

**Basic — process all posts in CSV:**
```
/content-creator --posts-csv "viral-posts.csv"
```

**Filter to specific platforms:**
```
/content-creator --posts-csv "viral-posts.csv" --platforms twitter,linkedin
```

**Custom output location:**
```
/content-creator --posts-csv "viral-posts.csv" --output-dir "C:\Users\eckme\rewrites"
```

### The Workflow

1. **CSV Loading** — Reads the CSV and reports how many posts per platform
2. **Post Assessment** — Visits each URL via browser automation:
   - Reads the post text, hashtags, format
   - Views and analyzes images (layout, colors, typography, structure)
   - Checks visible engagement metrics
   - Analyzes why the post went viral
3. **Assessment Review** — Presents a summary of all assessed posts with planned rewrite approach. You can approve, skip posts, or adjust the approach.
4. **Rewrite Generation** — Creates original rewritten versions:
   - Same structure, completely different content (anti-plagiarism rules apply)
   - Images follow the same structural template but with different colors and subjects
5. **Draft Review** — Full day-by-day content plan with source attribution
6. **Image Generation** — Gemini generates all images
7. **Final Output** — `posts.csv` + `media/` folder, ready for blotato-scheduler

### Important Notes for Assess & Rewrite

- **Login walls:** Some posts (especially Instagram) may require login. These are marked as inaccessible — you can remove them from the CSV or provide alternatives.
- **Video posts:** TikTok, YouTube, and Reels posts are rewritten as static image posts.
- **Anti-plagiarism:** Rewrites follow strict rules — same structure/format, but completely different text and visuals. No phrases are copied.
- **Curation recommended:** Review the CSV before running. Remove posts you don't want to rewrite.

### Full Pipeline

```
/content-research "AI tools"                                    → Find viral posts
/content-creator --posts-csv "ai-tools-research/viral-posts.csv" → Assess & rewrite
/blotato-scheduler "output-folder/"                             → Schedule posts
```

### Bypass Pipeline (your own posts)

```
# Create my-posts.csv with url and platform columns
/content-creator --posts-csv "my-posts.csv"                     → Assess & rewrite
/blotato-scheduler "output-folder/"                             → Schedule posts
```

---

## Tips & Best Practices

### Per-Platform Strategies

Each platform can have a completely different content strategy. For example:
- **Twitter** — Quick tips, casual tone, AI tools niche, 3 posts/day
- **LinkedIn** — Thought leadership, professional tone, enterprise AI niche, 1 post/day
- **Instagram** — Visual tutorials, energetic visuals, bold-vibrant style, carousel-heavy

This gives you fine-grained control — your LinkedIn audience sees different content than your Twitter followers.

### Image Quality

The skill writes detailed prompts that include:
- Your per-platform visual style preferences (style, color palette, mood)
- The specific content context of each post
- Photography language (camera angles, lighting, composition)
- Text overlays when appropriate (title cards, stat callouts, quotes)

Images cycle through 6 visual approaches to keep your feed varied:
1. **Scene** — Real-world environment with people/objects
2. **Conceptual** — Metaphorical/abstract representation
3. **Text-overlay** — Bold typography on styled background
4. **Infographic** — Icons, diagrams, flowcharts
5. **Close-up** — Macro/detail shots
6. **Split/Comparison** — Before/after, side-by-side

### Series Posts

Series create "appointment viewing" — followers return each day. Strategies:
- **Cliffhanger** — Tease tomorrow's topic at the end of each post
- **Daily-reveal** — Unveil one piece of a larger picture each day
- **Countdown** — Build toward a big reveal
- **Challenge** — Give followers a daily task, ask them to share results
- **Story-arc** — Posts tell a connected narrative

Best platforms for series: Instagram (carousel + feed) or Twitter (daily posts).

### Output Structure

```
output-dir/
├── content-config.json    # Your configuration
├── content-draft.json     # Generated content plan
├── content-summary.txt    # Human-readable content overview
├── posts.csv              # Scheduler-ready CSV
└── media/                 # Generated images
    ├── day1-linkedin-post.jpg
    ├── day1-ig-carousel-01.jpg
    └── ...
```

The `content-summary.txt` file shows all generated content in plain readable text, organized by day and platform, so you can quickly review everything without parsing JSON.
