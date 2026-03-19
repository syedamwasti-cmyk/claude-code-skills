import React from "react";
import {
  AbsoluteFill,
  Img,
  useCurrentFrame,
  useVideoConfig,
  interpolate,
  Easing,
} from "remotion";
import type { KenBurnsPreset } from "../lib/types";
import { KEN_BURNS_PRESETS } from "../lib/ken-burns-presets";

type Props = {
  src: string;
  preset: KenBurnsPreset;
};

export const KenBurnsImage: React.FC<Props> = ({ src, preset }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();

  const config = KEN_BURNS_PRESETS[preset];

  const progress = interpolate(frame, [0, durationInFrames], [0, 1], {
    easing: Easing.inOut(Easing.quad),
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const scale = interpolate(
    progress,
    [0, 1],
    [config.startScale, config.endScale],
  );
  const translateX = interpolate(
    progress,
    [0, 1],
    [config.startX, config.endX],
  );
  const translateY = interpolate(
    progress,
    [0, 1],
    [config.startY, config.endY],
  );

  return (
    <AbsoluteFill style={{ overflow: "hidden", backgroundColor: "#000" }}>
      <Img
        src={src}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          transform: `scale(${scale}) translate(${translateX}%, ${translateY}%)`,
        }}
      />
    </AbsoluteFill>
  );
};
