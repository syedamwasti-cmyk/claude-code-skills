import React, { useState, useEffect, useCallback, useMemo } from "react";
import {
  AbsoluteFill,
  Sequence,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
  useDelayRender,
  interpolate,
} from "remotion";
import type { Caption, TikTokPage } from "@remotion/captions";
import { createTikTokStyleCaptions } from "@remotion/captions";
import type { CaptionStyleConfig } from "../lib/types";

const SWITCH_CAPTIONS_EVERY_MS = 1200;

type Props = {
  captionsFile: string;
  captionStyle?: CaptionStyleConfig | null;
};

const CaptionPage: React.FC<{
  page: TikTokPage;
  highlightColor: string;
  textColor: string;
  fontSize: number;
}> = ({ page, highlightColor, textColor, fontSize }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const currentTimeMs = (frame / fps) * 1000;
  const absoluteTimeMs = page.startMs + currentTimeMs;

  // Entrance fade
  const entranceOpacity = interpolate(frame, [0, 4], [0, 1], {
    extrapolateRight: "clamp",
  });

  // Exit fade
  const exitOpacity = interpolate(
    frame,
    [durationInFrames - 4, durationInFrames],
    [1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
  );

  const opacity = Math.min(entranceOpacity, exitOpacity);

  return (
    <AbsoluteFill
      style={{
        justifyContent: "flex-end",
        alignItems: "center",
        paddingBottom: 200,
        opacity,
      }}
    >
      <div
        style={{
          fontSize,
          fontWeight: "bold",
          fontFamily: "Inter, Montserrat, sans-serif",
          whiteSpace: "pre-wrap",
          textAlign: "center",
          maxWidth: "90%",
          lineHeight: 1.35,
          textShadow:
            "0 2px 8px rgba(0,0,0,0.9), 0 0 24px rgba(0,0,0,0.6), 2px 2px 0 rgba(0,0,0,0.4)",
        }}
      >
        {page.tokens.map((token, idx) => {
          const isActive =
            token.fromMs <= absoluteTimeMs && token.toMs > absoluteTimeMs;

          return (
            <span
              key={`${token.fromMs}-${idx}`}
              style={{
                color: isActive ? highlightColor : textColor,
                transform: isActive ? "scale(1.08)" : "scale(1)",
                display: "inline-block",
                transition: "none",
              }}
            >
              {token.text}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

export const CaptionOverlay: React.FC<Props> = ({
  captionsFile,
  captionStyle,
}) => {
  const [captions, setCaptions] = useState<Caption[] | null>(null);
  const { fps } = useVideoConfig();
  const { delayRender, continueRender, cancelRender } = useDelayRender();
  const [handle] = useState(() => delayRender());

  const highlightColor = captionStyle?.highlight_color ?? "#FFD700";
  const textColor = captionStyle?.text_color ?? "#FFFFFF";
  const fontSize = captionStyle?.font_size ?? 52;

  const fetchCaptions = useCallback(async () => {
    try {
      const response = await fetch(staticFile(captionsFile));
      const data = await response.json();
      setCaptions(data);
      continueRender(handle);
    } catch (e) {
      // If captions fail to load, continue without them
      console.warn("Failed to load captions:", e);
      setCaptions([]);
      continueRender(handle);
    }
  }, [captionsFile, continueRender, handle]);

  useEffect(() => {
    fetchCaptions();
  }, [fetchCaptions]);

  const pages = useMemo(() => {
    if (!captions || captions.length === 0) return [];
    const { pages: p } = createTikTokStyleCaptions({
      captions,
      combineTokensWithinMilliseconds: SWITCH_CAPTIONS_EVERY_MS,
    });
    return p;
  }, [captions]);

  if (!captions || pages.length === 0) {
    return null;
  }

  return (
    <AbsoluteFill>
      {pages.map((page, index) => {
        const nextPage = pages[index + 1] ?? null;
        const startFrame = Math.round((page.startMs / 1000) * fps);
        const endFrame = Math.round(
          nextPage
            ? (nextPage.startMs / 1000) * fps
            : startFrame + (SWITCH_CAPTIONS_EVERY_MS / 1000) * fps,
        );
        const durationInFrames = Math.max(1, endFrame - startFrame);

        return (
          <Sequence
            key={index}
            from={startFrame}
            durationInFrames={durationInFrames}
          >
            <CaptionPage
              page={page}
              highlightColor={highlightColor}
              textColor={textColor}
              fontSize={fontSize}
            />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
