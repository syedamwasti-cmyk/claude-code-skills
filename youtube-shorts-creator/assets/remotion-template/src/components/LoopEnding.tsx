import React from "react";
import {
  AbsoluteFill,
  OffthreadVideo,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
  interpolate,
} from "remotion";
import type { Segment, KenBurnsPreset } from "../lib/types";
import { KenBurnsImage } from "./KenBurnsImage";
import { GiphySegment } from "./GiphySegment";

type Props = {
  firstSegment: Segment;
};

/**
 * LoopEnding — cross-dissolves to the first segment's visual in the last 0.5 seconds,
 * creating a seamless loop effect that encourages rewatching.
 */
export const LoopEnding: React.FC<Props> = ({ firstSegment }) => {
  const frame = useCurrentFrame();
  const { durationInFrames, fps } = useVideoConfig();

  const loopFrames = Math.round(0.5 * fps); // 0.5 seconds
  const loopStart = durationInFrames - loopFrames;

  if (frame < loopStart) return null;

  const opacity = interpolate(frame, [loopStart, durationInFrames], [0, 0.7], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const filename = firstSegment.asset_filename;
  if (!filename) return null;

  return (
    <AbsoluteFill style={{ opacity }}>
      {firstSegment.type === "image" ? (
        <KenBurnsImage
          src={staticFile(filename)}
          preset={
            (firstSegment.ken_burns_preset as KenBurnsPreset) ?? "zoom-in-slow"
          }
        />
      ) : firstSegment.type === "gif" ? (
        <GiphySegment src={staticFile(filename)} />
      ) : (
        <OffthreadVideo
          src={staticFile(filename)}
          style={{ width: "100%", height: "100%", objectFit: "cover" }}
          muted
        />
      )}
    </AbsoluteFill>
  );
};
