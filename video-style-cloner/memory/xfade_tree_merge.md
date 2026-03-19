---
name: xfade pairwise tree-merge approach
description: Chaining 10+ xfade filters corrupts timestamps; use pairwise tree-merge instead for reliable crossfades
type: bug_fix
date_discovered: 2026-03-16
---

## Problem

Chaining many `xfade` filters in a single ffmpeg `-filter_complex` (e.g., 11 xfade operations for 12 clips) produces corrupted output — timestamps are scrambled, video duration collapses (e.g., 104s reported by ffprobe but only 11s of actual content), and backward timestamp jumps occur.

## Root Cause

ffmpeg's xfade filter chain becomes unreliable when chaining more than ~3-4 operations. The intermediate buffer management and timestamp propagation breaks down with long chains.

## Fix: Pairwise Tree-Merge

Instead of chaining all xfades in one filter graph, merge clips in a **binary tree structure**:

```
Round 1: [1+2] [3+4] [5+6] [7+8] [9+10] [11+12]  → 6 merged clips
Round 2: [1-2 + 3-4] [5-6 + 7-8] [9-10 + 11-12]   → 3 merged clips
Round 3: [1-4 + 5-8] [9-12 carried]                  → 2 clips
Round 4: [1-8 + 9-12]                                → 1 final clip
```

Each merge is a single `xfade` between exactly 2 inputs — completely reliable. Max chain depth = log2(N) = 4 for 12 clips.

### Code Pattern

```python
current_clips = list(individual_clips)
while len(current_clips) > 1:
    next_clips = []
    for i in range(0, len(current_clips), 2):
        if i+1 < len(current_clips):
            xfade_two(current_clips[i], current_clips[i+1], output)
            next_clips.append(output)
        else:
            next_clips.append(current_clips[i])  # carry forward odd one
    current_clips = next_clips
```

### Important Notes

- Use `-preset fast` for merge rounds (re-encoding gets slow on large clips)
- Set generous timeout (600s) for later rounds as clips get large
- Always verify timestamps after final merge
- 0.6s crossfade duration is better than 1.0s (less ghosting)
- Always add `format=yuv420p` in the xfade filter

## Applies To

Any video assembly needing crossfade transitions between more than 3-4 clips.
