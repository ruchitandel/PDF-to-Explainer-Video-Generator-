import os
from moviepy.editor import ImageClip, AudioFileClip, concatenate_videoclips

OUTPUT_DIR = "output/videos"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def compose_video(scenes: list, output_filename="final_video.mp4"):
    """
    Stitches images and audio into a final video file.
    """
    clips = []

    print(f"Composing video with {len(scenes)} scenes...")

    for scene in scenes:
        image_path = scene.get("slide")
        audio_path = scene.get("audio")

        if not image_path or not audio_path:
            print(f"Skipping scene {scene.get('scene_id')}: Missing audio or image.")
            continue

        if not os.path.exists(image_path) or not os.path.exists(audio_path):
             print(f"Skipping scene {scene.get('scene_id')}: File not found.")
             continue

        # 1. Load Audio
        audio_clip = AudioFileClip(audio_path)
        
        # 2. Load Image and set duration to match audio
        # We add a small buffer (0.5s) so the transition isn't too abrupt
        duration = audio_clip.duration + 0.5
        
        video_clip = ImageClip(image_path).set_duration(duration)
        video_clip = video_clip.set_audio(audio_clip)
        
        # 3. Add to list
        clips.append(video_clip)

    if not clips:
        raise ValueError("No valid clips were generated.")

    # 4. Concatenate all clips
    final_video = concatenate_videoclips(clips, method="compose")

    # 5. Write Output
    output_path = os.path.join(OUTPUT_DIR, output_filename)
    
    # fps=24 is standard for simple animation/slides
    final_video.write_videofile(
        output_path, 
        fps=24, 
        codec="libx264", 
        audio_codec="aac"
    )

    print(f"Video saved at: {output_path}")
    return output_path