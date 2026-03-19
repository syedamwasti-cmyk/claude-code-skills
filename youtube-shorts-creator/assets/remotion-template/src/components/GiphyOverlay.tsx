import React from "react";
import { useCurrentFrame, useVideoConfig, interpolate, Sequence } from "remotion";
import { Gif } from "@remotion/gif";
import type { GiphyOverlayConfig } from "../lib/types";

type Props = {
  config: GiphyOverlayConfig;
  src: string;
};

const FADE_FRAMES = 6; // 0.2s at 30fps

// Margins to avoid status bar (top) and captions (bottom)
const MARGIN_TOP = 80;
const MARGIN_BOTTOM = 280;
const MARGIN_SIDE = 40;

function getPositionStyle(
  position: GiphyOverlayConfig["position"],
  stickerSize: number,
  offsetX: number,
  offsetY: number,
): React.CSSProperties {
  const base: React.CSSProperties = {
    position: "absolute",
    width: stickerSize,
    height: stickerSize,
  };

  switch (position) {
    case "top-left":
      return { ...base, top: MARGIN_TOP + offsetY, left: MARGIN_SIDE + offsetX };
    case "top-right":
      return { ...base, top: MARGIN_TOP + offsetY, right: MARGIN_SIDE - offsetX };
    case "bottom-left":
      return { ...base, bottom: MARGIN_BOTTOM + offsetY, left: MARGIN_SIDE + offsetX };
    case "bottom-right":
      return { ...base, bottom: MARGIN_BOTTOM + offsetY, right: MARGIN_SIDE - offsetX };
    case "center":
      return {
        ...base,
        top: "50%",
        left: "50%",
        transform: `translate(calc(-50% + ${offsetX}px), calc(-50% + ${offsetY}px))`,
      };
    default:
      return { ...base, bottom: MARGIN_BOTTOM + offsetY, right: MARGIN_SIDE - offsetX };
  }
}

/**
 * GiphyOverlay — Transparent animated sticker overlay.
 * Renders a Giphy sticker on top of any segment type with configurable
 * position, scale, delay, and fade in/out animations.
 */
export const GiphyOverlay: React.FC<Props> = ({ config, src }) => {
  const frame = useCurrentFrame();
  const { width, durationInFrames } = useVideoConfig();

  const delayFrames = config.delay_frames ?? 0;
  const scale = config.scale ?? 0.25;
  const stickerSize = Math.round(width * scale);
  const totalDuration = config.duration_frames ?? (durationInFrames - delayFrames);
  const endFrame = delayFrames + totalDuration;

  // Don't render before delay or after duration
  if (frame < delayFrames || frame >= endFrame) return null;

  const localFrame = frame - delayFrames;

  // Fade in
  const fadeIn = interpolate(localFrame, [0, FADE_FRAMES], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // Fade out
  const framesBeforeEnd = endFrame - frame;
  const fadeOut = interpolate(framesBeforeEnd, [0, FADE_FRAMES], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const opacity = Math.min(fadeIn, fadeOut);

  const positionStyle = getPositionStyle(
    config.position ?? "bottom-right",
    stickerSize,
    config.offset_x ?? 0,
    config.offset_y ?? 0,
  );

  return (
    <div style={{ ...positionStyle, opacity }}>
      <Gif
        src={src}
        width={stickerSize}
        height={stickerSize}
        fit="contain"
        loopBehavior="loop"
      />
    </div>
  );
};
