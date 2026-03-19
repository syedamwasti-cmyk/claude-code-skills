# Video Style Cloner — Skill Memory Index

Pointers to lessons learned, bug fixes, and process improvements.

## Optimization Pipeline (START HERE)
- [full_optimization_pipeline.md](full_optimization_pipeline.md) — **Complete proven pipeline for 9.6/10 videos**: Ken Burns 25%, film grain, ambient drone, foley SFX, brightness boost, sequential transitions. Apply ALL by default.

## User Feedback
- [user_quality_feedback.md](user_quality_feedback.md) — User confirmed excellent quality, sequential transitions are the approved approach

## Bug Fixes
- [ffmpeg_yuv420p_fix.md](ffmpeg_yuv420p_fix.md) — xfade filter chain outputs yuv444p, breaking playback
- [xfade_tree_merge.md](xfade_tree_merge.md) — Chaining 10+ xfade filters corrupts timestamps; use pairwise tree-merge instead

## Process Notes
- [video_assembly_best_practices.md](../notes/video_assembly_best_practices.md) — Best practices for assembling image+audio videos with ffmpeg
