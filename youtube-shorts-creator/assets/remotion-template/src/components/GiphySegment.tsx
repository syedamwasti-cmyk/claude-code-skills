import React from "react";
import { AbsoluteFill, useVideoConfig } from "remotion";
import { Gif } from "@remotion/gif";

type Props = {
  src: string;
};

/**
 * GiphySegment — Full-frame GIF renderer for "gif" type segments.
 * Uses @remotion/gif to render a GIF that fills the entire 1080x1920 frame.
 * Loops automatically for the segment duration.
 */
export const GiphySegment: React.FC<Props> = ({ src }) => {
  const { width, height } = useVideoConfig();

  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <Gif
        src={src}
        width={width}
        height={height}
        fit="cover"
        loopBehavior="loop"
      />
    </AbsoluteFill>
  );
};
