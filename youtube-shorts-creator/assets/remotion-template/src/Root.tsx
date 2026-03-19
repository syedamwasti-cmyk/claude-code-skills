import { Composition } from "remotion";
import { YouTubeShort } from "./YouTubeShort";
import { StoryboardSchema } from "./lib/types";
import { calculateMetadata } from "./lib/calculate-metadata";

export const RemotionRoot = () => {
  return (
    <>
      <Composition
        id="YouTubeShort"
        component={YouTubeShort}
        width={1080}
        height={1920}
        fps={30}
        durationInFrames={30 * 45}
        schema={StoryboardSchema}
        defaultProps={{
          meta: {
            idea: "Example idea",
            title: "Example Short",
            generated_at: new Date().toISOString(),
            target_duration_seconds: 45,
            fps: 30,
            width: 1080,
            height: 1920,
            voice_id: "21m00Tcm4TlvDq8ikWAM",
            voice_name: "Rachel",
            tts_model: "eleven_turbo_v2_5",
            style: "Cinematic, dramatic",
          },
          segments: [],
          narration: {
            full_script: "",
            estimated_duration_seconds: 45,
            audio_filename: null,
            actual_duration_seconds: null,
            captions_filename: null,
          },
          thumbnail: {
            prompt: "",
            aspect_ratio: "16:9",
            filename: "thumbnail.png",
          },
        }}
        calculateMetadata={calculateMetadata}
      />
    </>
  );
};
