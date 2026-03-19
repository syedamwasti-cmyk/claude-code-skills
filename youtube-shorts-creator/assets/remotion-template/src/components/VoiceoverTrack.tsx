import React from "react";
import { Audio } from "@remotion/media";

type Props = {
  src: string;
};

export const VoiceoverTrack: React.FC<Props> = ({ src }) => {
  return <Audio src={src} volume={1} />;
};
