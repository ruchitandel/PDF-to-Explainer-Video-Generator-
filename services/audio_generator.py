import os
from voice.factory import get_voice_service

AUDIO_DIR = "output/audio"
os.makedirs(AUDIO_DIR, exist_ok=True)


def build_narration(scene: dict) -> str:
    parts = []

    if scene.get("title"):
        parts.append(scene["title"])

    for bullet in scene.get("bullets", []):
        if bullet and "Not specified" not in bullet:
            parts.append(bullet)

    narration = ". ".join(parts)
    return narration.strip()


def generate_audio(scene: dict, language="en"):
    narration = scene.get("narration")

   
    if not narration:
        narration = build_narration(scene)
        scene["narration"] = narration

    assert narration, "No text to speak"

    service = get_voice_service(language)

    audio_path = os.path.join(
        AUDIO_DIR,
        f"audio_{scene['scene_id']}.mp3"
    )

    service.generate(
        text=narration,
        output_path=audio_path
    )

    scene["audio"] = audio_path
    return audio_path
