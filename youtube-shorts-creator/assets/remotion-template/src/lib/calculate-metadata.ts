import type { CalculateMetadataFunction } from "remotion";
import type { StoryboardProps } from "./types";

const TRANSITION_DURATION_SECONDS = 0.5;

export const calculateMetadata: CalculateMetadataFunction<
  StoryboardProps
> = async ({ props }) => {
  // Each segment's visual duration is driven by its audio duration + padding.
  // If per-segment audio is available, use it. Otherwise fall back to duration_seconds.
  const segmentDurations = props.segments.map((s) => {
    if (s.audio_duration_seconds != null && s.audio_duration_seconds > 0) {
      return s.audio_duration_seconds + (s.padding_seconds ?? 0.3);
    }
    return s.actual_duration_seconds ?? s.duration_seconds;
  });

  const totalSegmentSeconds = segmentDurations.reduce((a, b) => a + b, 0);

  // Visual segments include their own transition buffer (added in getVisualSegmentFrames),
  // so transitions don't shorten the timeline — no overlap subtraction needed.
  // The total duration is simply the sum of all audio durations + padding.
  const audioDuration = props.narration.actual_duration_seconds ?? 0;
  const totalSeconds = Math.max(totalSegmentSeconds, audioDuration) + 0.5; // +0.5s safety buffer

  return {
    durationInFrames: Math.ceil(totalSeconds * props.meta.fps),
    fps: props.meta.fps,
    width: props.meta.width,
    height: props.meta.height,
  };
};
