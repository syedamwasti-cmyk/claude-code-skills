import React from "react";
import {
  AbsoluteFill,
  useCurrentFrame,
  useVideoConfig,
  interpolate,
  Easing,
  spring,
} from "remotion";

export type TextOverlayConfig = {
  text: string;
  position: "top" | "center" | "bottom";
  style: "bold-fact" | "subtitle-bar" | "callout" | "minimal" | "highlight-box";
  animateIn:
    | "fade"
    | "slide-up"
    | "typewriter"
    | "scale-pop"
    | "spring-pop"
    | "spring-slide";
  color?: string;
  backgroundColor?: string;
  fontSize?: number;
  delayFrames?: number;
};

type Props = {
  config: TextOverlayConfig;
};

export const TextOverlay: React.FC<Props> = ({ config }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const delay = config.delayFrames ?? 0;
  const adjustedFrame = Math.max(0, frame - delay);
  const animDuration = Math.round(0.4 * fps); // 0.4 second animation
  const fadeOutStart = durationInFrames - Math.round(0.3 * fps);

  // Entrance animation
  let opacity = 1;
  let translateY = 0;
  let scale = 1;

  if (adjustedFrame <= 0) {
    opacity = 0;
  } else {
    switch (config.animateIn) {
      case "fade":
        opacity = interpolate(adjustedFrame, [0, animDuration], [0, 1], {
          extrapolateRight: "clamp",
        });
        break;
      case "slide-up":
        opacity = interpolate(adjustedFrame, [0, animDuration], [0, 1], {
          extrapolateRight: "clamp",
        });
        translateY = interpolate(adjustedFrame, [0, animDuration], [40, 0], {
          easing: Easing.out(Easing.cubic),
          extrapolateRight: "clamp",
        });
        break;
      case "scale-pop":
        opacity = interpolate(adjustedFrame, [0, animDuration * 0.5], [0, 1], {
          extrapolateRight: "clamp",
        });
        scale = interpolate(
          adjustedFrame,
          [0, animDuration * 0.6, animDuration],
          [0.5, 1.1, 1],
          {
            easing: Easing.out(Easing.cubic),
            extrapolateRight: "clamp",
          },
        );
        break;
      case "spring-pop": {
        const springVal = spring({
          frame: adjustedFrame,
          fps,
          config: { mass: 0.6, damping: 8, stiffness: 200 },
        });
        opacity = Math.min(1, adjustedFrame / 3);
        scale = interpolate(springVal, [0, 1], [0.3, 1]);
        break;
      }
      case "spring-slide": {
        const springVal = spring({
          frame: adjustedFrame,
          fps,
          config: { mass: 0.8, damping: 12, stiffness: 150 },
        });
        opacity = Math.min(1, adjustedFrame / 4);
        translateY = interpolate(springVal, [0, 1], [60, 0]);
        break;
      }
      case "typewriter":
        opacity = interpolate(adjustedFrame, [0, 5], [0, 1], {
          extrapolateRight: "clamp",
        });
        break;
    }

    // Fade out at end
    const fadeOut = interpolate(
      frame,
      [fadeOutStart, durationInFrames],
      [1, 0],
      { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
    );
    opacity *= fadeOut;
  }

  // Typewriter effect: reveal characters progressively
  let displayText = config.text;
  if (config.animateIn === "typewriter" && adjustedFrame > 0) {
    const charsPerFrame = config.text.length / (animDuration * 1.5);
    const charsToShow = Math.min(
      config.text.length,
      Math.floor(adjustedFrame * charsPerFrame),
    );
    displayText = config.text.slice(0, charsToShow);
  }

  // Position
  const positionStyle: React.CSSProperties = {
    top: config.position === "top" ? 120 : undefined,
    bottom: config.position === "bottom" ? 280 : undefined,
    justifyContent: config.position === "center" ? "center" : undefined,
  };

  // Style presets
  const fontSize = config.fontSize ?? getDefaultFontSize(config.style);
  const textStyle = getTextStyle(config);

  return (
    <AbsoluteFill
      style={{
        ...positionStyle,
        alignItems: "center",
        padding: "0 40px",
        pointerEvents: "none",
      }}
    >
      <div
        style={{
          opacity,
          transform: `translateY(${translateY}px) scale(${scale})`,
          ...textStyle,
          fontSize,
          maxWidth: "95%",
          textAlign: "center",
        }}
      >
        {displayText}
      </div>
    </AbsoluteFill>
  );
};

function getDefaultFontSize(
  style: TextOverlayConfig["style"],
): number {
  switch (style) {
    case "bold-fact":
      return 56;
    case "subtitle-bar":
      return 36;
    case "callout":
      return 44;
    case "highlight-box":
      return 48;
    case "minimal":
      return 32;
    default:
      return 40;
  }
}

function getTextStyle(
  config: TextOverlayConfig,
): React.CSSProperties {
  const baseStyle: React.CSSProperties = {
    fontFamily: "Inter, Montserrat, Arial, sans-serif",
    lineHeight: 1.3,
    wordWrap: "break-word",
  };

  switch (config.style) {
    case "bold-fact":
      return {
        ...baseStyle,
        fontWeight: 900,
        color: config.color ?? "#FFFFFF",
        textShadow:
          "0 3px 12px rgba(0,0,0,0.9), 0 0 30px rgba(0,0,0,0.5)",
        letterSpacing: "-0.02em",
      };

    case "subtitle-bar":
      return {
        ...baseStyle,
        fontWeight: 600,
        color: config.color ?? "#FFFFFF",
        backgroundColor: config.backgroundColor ?? "rgba(0,0,0,0.75)",
        padding: "12px 24px",
        borderRadius: 8,
      };

    case "callout":
      return {
        ...baseStyle,
        fontWeight: 700,
        color: config.color ?? "#FFD700",
        textShadow:
          "0 2px 8px rgba(0,0,0,0.8), 2px 2px 0 rgba(0,0,0,0.4)",
        textTransform: "uppercase" as const,
        letterSpacing: "0.05em",
      };

    case "highlight-box":
      return {
        ...baseStyle,
        fontWeight: 700,
        color: config.color ?? "#FFFFFF",
        backgroundColor: config.backgroundColor ?? "rgba(255,59,48,0.85)",
        padding: "16px 28px",
        borderRadius: 12,
        boxShadow: "0 4px 20px rgba(0,0,0,0.4)",
      };

    case "minimal":
      return {
        ...baseStyle,
        fontWeight: 400,
        color: config.color ?? "rgba(255,255,255,0.85)",
        fontStyle: "italic",
      };

    default:
      return baseStyle;
  }
}
