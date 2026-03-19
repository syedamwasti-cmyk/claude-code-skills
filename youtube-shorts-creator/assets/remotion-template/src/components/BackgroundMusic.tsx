import React, { useCallback } from "react";
import { staticFile, useVideoConfig, useCurrentFrame, interpolate } from "remotion";
import { Audio } from "@remotion/media";
import type { MusicConfig, Segment } from "../lib/types";

type Props = {
  music: MusicConfig;
  segments: Segment[];
  segmentStartFrames: number[];
  audioStartFrames?: number[];
};

/**
 * BackgroundMusic component — plays background music with volume ducking.
 *
 * - Full volume (`music.volume`) during pauses between segments
 * - Reduced to `music.duck_volume` when narration is playing
 * - Fade in at video start, fade out at video end
 */
export const BackgroundMusic: React.FC<Props> = ({
  music,
  segments,
  segmentStartFrames,
  audioStartFrames,
}) => {
  // Use audioStartFrames (no transition overlap) for accurate ducking
  const effectiveStartFrames = audioStartFrames ?? segmentStartFrames;
  const { fps, durationInFrames } = useVideoConfig();
  const filename = music.filename ?? "background_music.mp3";

  const fadeInFrames = Math.round((music.fade_in_ms / 1000) * fps);
  const fadeOutFrames = Math.round((music.fade_out_ms / 1000) * fps);

  const getVolume = useCallback(
    (frame: number) => {
      // Fade in at start
      const fadeIn = interpolate(frame, [0, fadeInFrames], [0, 1], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
      });

      // Fade out at end
      const fadeOut = interpolate(
        frame,
        [durationInFrames - fadeOutFrames, durationInFrames],
        [1, 0],
        { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
      );

      // Determine if narration is currently playing
      let isNarrationPlaying = false;
      for (let i = 0; i < segments.length; i++) {
        const segStart = effectiveStartFrames[i];
        const audioDur = segments[i].audio_duration_seconds;
        if (audioDur != null && audioDur > 0) {
          const audioEndFrame = segStart + Math.round(audioDur * fps);
          if (frame >= segStart && frame < audioEndFrame) {
            isNarrationPlaying = true;
            break;
          }
        }
      }

      const baseVolume = isNarrationPlaying ? music.duck_volume : music.volume;
      return baseVolume * fadeIn * fadeOut;
    },
    [
      fadeInFrames,
      fadeOutFrames,
      durationInFrames,
      segments,
      effectiveStartFrames,
      fps,
      music.duck_volume,
      music.volume,
    ],
  );

  return <Audio loop src={staticFile(filename)} volume={getVolume} />;
};
