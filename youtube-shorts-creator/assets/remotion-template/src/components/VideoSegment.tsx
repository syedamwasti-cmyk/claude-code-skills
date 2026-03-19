import React from "react";
import { AbsoluteFill, useVideoConfig } from "remotion";
import { Video } from "@remotion/media";

type Props = {
  src: string;
  durationInFrames?: number;
};

export const VideoSegment: React.FC<Props> = ({ src, durationInFrames }) => {
  const { fps } = useVideoConfig();
  // If segment visual duration is longer than the clip, loop it.
  // Veo clips are max 8s; segment may be longer if narration is long.
  const loopDuration = durationInFrames
    ? durationInFrames / fps
    : undefined;

  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <Video
        src={src}
        muted
        loop={loopDuration != null && loopDuration > 8}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
        }}
      />
    </AbsoluteFill>
  );
};
