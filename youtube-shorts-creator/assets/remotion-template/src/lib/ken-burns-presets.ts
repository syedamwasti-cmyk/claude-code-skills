import type { KenBurnsPreset } from "./types";

export type KenBurnsConfig = {
  startScale: number;
  endScale: number;
  startX: number;
  endX: number;
  startY: number;
  endY: number;
};

export const KEN_BURNS_PRESETS: Record<KenBurnsPreset, KenBurnsConfig> = {
  "zoom-in-slow": {
    startScale: 1.0,
    endScale: 1.15,
    startX: 0,
    endX: 0,
    startY: 0,
    endY: 0,
  },
  "zoom-out-slow": {
    startScale: 1.15,
    endScale: 1.0,
    startX: 0,
    endX: 0,
    startY: 0,
    endY: 0,
  },
  "pan-left": {
    startScale: 1.1,
    endScale: 1.1,
    startX: 3,
    endX: -3,
    startY: 0,
    endY: 0,
  },
  "pan-right": {
    startScale: 1.1,
    endScale: 1.1,
    startX: -3,
    endX: 3,
    startY: 0,
    endY: 0,
  },
  "zoom-in-top-left": {
    startScale: 1.0,
    endScale: 1.2,
    startX: 0,
    endX: -5,
    startY: 0,
    endY: -5,
  },
  "zoom-out-center": {
    startScale: 1.2,
    endScale: 1.0,
    startX: 0,
    endX: 0,
    startY: 0,
    endY: 0,
  },
  "pan-up": {
    startScale: 1.1,
    endScale: 1.1,
    startX: 0,
    endX: 0,
    startY: 3,
    endY: -3,
  },
  "pan-down": {
    startScale: 1.1,
    endScale: 1.1,
    startX: 0,
    endX: 0,
    startY: -3,
    endY: 3,
  },
  "zoom-in-bottom-right": {
    startScale: 1.0,
    endScale: 1.2,
    startX: 0,
    endX: 4,
    startY: 0,
    endY: 4,
  },
  "drift-diagonal": {
    startScale: 1.08,
    endScale: 1.14,
    startX: -2,
    endX: 2,
    startY: -2,
    endY: 2,
  },
};
