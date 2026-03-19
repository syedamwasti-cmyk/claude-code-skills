import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig, interpolate } from "remotion";

type Props = {
  color?: string;
  height?: number;
  position?: "top" | "bottom";
};

/**
 * ProgressBar — thin bar showing video progress from 0% to 100%.
 * Useful for YouTube Shorts to indicate how much of the video remains.
 */
export const ProgressBar: React.FC<Props> = ({
  color = "#FFD700",
  height = 4,
  position = "top",
}) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();

  const progress = interpolate(frame, [0, durationInFrames], [0, 100], {
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill
      style={{
        justifyContent: position === "top" ? "flex-start" : "flex-end",
        pointerEvents: "none",
      }}
    >
      <div
        style={{
          width: `${progress}%`,
          height,
          backgroundColor: color,
          boxShadow: `0 0 8px ${color}80`,
        }}
      />
    </AbsoluteFill>
  );
};
