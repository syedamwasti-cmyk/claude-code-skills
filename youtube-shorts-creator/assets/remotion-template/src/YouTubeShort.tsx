import React from "react";
import {
  AbsoluteFill,
  Sequence,
  staticFile,
  useVideoConfig,
} from "remotion";
import { Audio } from "@remotion/media";
import { TransitionSeries, linearTiming } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";
import { slide } from "@remotion/transitions/slide";
import { wipe } from "@remotion/transitions/wipe";
import { clockWipe } from "@remotion/transitions/clock-wipe";
import { flip } from "@remotion/transitions/flip";
import { VideoSegment } from "./components/VideoSegment";
import { KenBurnsImage } from "./components/KenBurnsImage";
import { CaptionOverlay } from "./components/CaptionOverlay";
import { TextOverlay } from "./components/TextOverlay";
import { GiphySegment } from "./components/GiphySegment";
import { GiphyOverlay } from "./components/GiphyOverlay";
import { BackgroundMusic } from "./components/BackgroundMusic";
import { ProgressBar } from "./components/ProgressBar";
import { LoopEnding } from "./components/LoopEnding";
import type {
  StoryboardProps,
  TransitionType,
  KenBurnsPreset,
} from "./lib/types";

const TRANSITION_SECONDS = 0.5;

function getTransitionPresentation(
  type: TransitionType,
  width: number,
  height: number,
) {
  switch (type) {
    case "slide-left":
      return slide({ direction: "from-left" });
    case "slide-up":
      return slide({ direction: "from-bottom" });
    case "wipe-left":
      return wipe({ direction: "from-left" });
    case "wipe-right":
      return wipe({ direction: "from-right" });
    case "wipe-up":
      return wipe({ direction: "from-bottom" });
    case "clock-wipe":
      return clockWipe({ width, height });
    case "flip":
      return flip({ direction: "from-left" });
    case "fade":
      return fade();
    case "none":
      return fade();
    default:
      return fade();
  }
}

/**
 * Compute the BASE duration for a segment in frames (audio + padding).
 * This is used for audio timing — how long the audio content lasts.
 */
function getSegmentFrames(
  segment: StoryboardProps["segments"][number],
  fps: number,
): number {
  if (
    segment.audio_duration_seconds != null &&
    segment.audio_duration_seconds > 0
  ) {
    const totalSec =
      segment.audio_duration_seconds + (segment.padding_seconds ?? 0.3);
    return Math.round(totalSec * fps);
  }
  return Math.round(
    (segment.actual_duration_seconds ?? segment.duration_seconds) * fps,
  );
}

/**
 * Compute the VISUAL duration for a segment in frames.
 * Adds extra frames for transition overlap so that the transition
 * only starts AFTER the audio + padding has completed.
 * Without this buffer, TransitionSeries subtracts TRANSITION_FRAMES
 * from the visual timeline, causing transitions to start during voiceover.
 */
function getVisualSegmentFrames(
  segment: StoryboardProps["segments"][number],
  fps: number,
  transitionFrames: number,
  hasTransition: boolean,
): number {
  const baseFrames = getSegmentFrames(segment, fps);
  // Add transition buffer only if this segment has a transition to the next
  return hasTransition ? baseFrames + transitionFrames : baseFrames;
}

export const YouTubeShort: React.FC<StoryboardProps> = ({
  segments,
  narration,
  meta,
}) => {
  const { fps, width, height } = useVideoConfig();
  const TRANSITION_FRAMES = Math.round(TRANSITION_SECONDS * fps);

  // Pre-compute each segment's start frame for visuals (with transition overlap).
  // Each segment's visual duration includes a transition buffer so the transition
  // overlap only starts AFTER audio + padding is complete.
  const segmentStartFrames: number[] = [];
  let cumulativeFrame = 0;
  for (let i = 0; i < segments.length; i++) {
    segmentStartFrames.push(cumulativeFrame);
    const hasTransition = i < segments.length - 1 && segments[i].transition !== "none";
    const frames = getVisualSegmentFrames(segments[i], fps, TRANSITION_FRAMES, hasTransition);
    cumulativeFrame += frames;
    // Transitions overlap with the next segment visually — this now only
    // subtracts from the extra buffer, not from audio/padding time.
    if (hasTransition) {
      cumulativeFrame -= TRANSITION_FRAMES;
    }
  }

  // Pre-compute audio start frames SEPARATELY — no transition overlap subtracted.
  // This ensures each segment's voiceover finishes completely before the next one starts.
  const audioStartFrames: number[] = [];
  let audioCumulativeFrame = 0;
  for (let i = 0; i < segments.length; i++) {
    audioStartFrames.push(audioCumulativeFrame);
    const frames = getSegmentFrames(segments[i], fps);
    audioCumulativeFrame += frames;
  }

  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      {/* Layer 1: Visual segments with transitions */}
      <TransitionSeries>
        {segments.map((segment, i) => {
          const hasTransition = i < segments.length - 1 && segment.transition !== "none";
          const segmentFrames = getVisualSegmentFrames(segment, fps, TRANSITION_FRAMES, hasTransition);

          return (
            <React.Fragment key={segment.id}>
              <TransitionSeries.Sequence durationInFrames={segmentFrames}>
                <AbsoluteFill>
                  {/* Visual layer */}
                  {segment.type === "video" && segment.asset_filename ? (
                    <VideoSegment
                      src={staticFile(segment.asset_filename)}
                      durationInFrames={segmentFrames}
                    />
                  ) : segment.type === "image" && segment.asset_filename ? (
                    <KenBurnsImage
                      src={staticFile(segment.asset_filename)}
                      preset={
                        (segment.ken_burns_preset as KenBurnsPreset) ??
                        "zoom-in-slow"
                      }
                    />
                  ) : segment.type === "gif" && segment.asset_filename ? (
                    <GiphySegment
                      src={staticFile(segment.asset_filename)}
                    />
                  ) : (
                    /* Fallback: gradient background with narration text */
                    <AbsoluteFill
                      style={{
                        background:
                          "linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%)",
                        justifyContent: "center",
                        alignItems: "center",
                        padding: 60,
                      }}
                    >
                      <div
                        style={{
                          color: "#e0e0e0",
                          fontSize: 32,
                          textAlign: "center",
                          fontFamily: "Inter, sans-serif",
                          fontWeight: 500,
                          lineHeight: 1.5,
                          textShadow:
                            "0 2px 12px rgba(0,0,0,0.6)",
                        }}
                      >
                        {segment.narration_text}
                      </div>
                    </AbsoluteFill>
                  )}

                  {/* Text overlay layer */}
                  {segment.text_overlay && (
                    <TextOverlay config={segment.text_overlay} />
                  )}

                  {/* Giphy sticker overlay layer */}
                  {segment.giphy_overlay?.filename && (
                    <GiphyOverlay
                      config={segment.giphy_overlay}
                      src={staticFile(segment.giphy_overlay.filename)}
                    />
                  )}
                </AbsoluteFill>
              </TransitionSeries.Sequence>
              {i < segments.length - 1 &&
                segment.transition !== "none" && (
                  <TransitionSeries.Transition
                    presentation={getTransitionPresentation(
                      segments[i + 1]?.transition ?? "fade",
                      width,
                      height,
                    )}
                    timing={linearTiming({
                      durationInFrames: TRANSITION_FRAMES,
                    })}
                  />
                )}
            </React.Fragment>
          );
        })}
      </TransitionSeries>

      {/* Layer 2: Per-segment audio (sequential — no overlap, each voiceover completes before the next starts) */}
      {segments.map((segment, i) => {
        if (!segment.audio_filename) return null;
        const startFrame = audioStartFrames[i];
        return (
          <Sequence key={`audio-${segment.id}`} from={startFrame}>
            <Audio src={staticFile(segment.audio_filename)} volume={1} />
          </Sequence>
        );
      })}

      {/* Layer 3: Captions overlay */}
      {narration.captions_filename && (
        <CaptionOverlay
          captionsFile={narration.captions_filename}
          captionStyle={meta.caption_style}
        />
      )}

      {/* Layer 4: Background music with volume ducking */}
      {meta.music?.filename && (
        <BackgroundMusic
          music={meta.music}
          segments={segments}
          segmentStartFrames={segmentStartFrames}
          audioStartFrames={audioStartFrames}
        />
      )}

      {/* Layer 5: Progress bar */}
      {meta.show_progress_bar && (
        <ProgressBar color={meta.progress_bar_color} />
      )}

      {/* Layer 6: Transition sound effects */}
      {segments.map((segment, i) => {
        const sfx = segment.transition_sfx;
        if (!sfx?.filename || i === 0) return null;
        // Play SFX starting at the transition point (end of previous segment overlap)
        const startFrame = Math.max(0, segmentStartFrames[i] - TRANSITION_FRAMES);
        return (
          <Sequence key={`sfx-${segment.id}`} from={startFrame}>
            <Audio
              src={staticFile(sfx.filename)}
              volume={sfx.volume ?? 0.5}
            />
          </Sequence>
        );
      })}

      {/* Layer 7: Loop ending (cross-dissolve to first segment) */}
      {meta.loop_ending && segments[0] && (
        <LoopEnding firstSegment={segments[0]} />
      )}
    </AbsoluteFill>
  );
};
