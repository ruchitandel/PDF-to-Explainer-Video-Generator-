import requests
from voice.base import VoiceService

class ElevenLabsVoiceService(VoiceService):
    def __init__(self, api_key: str):
        self.api_key = api_key

    def generate(self, text: str, voice_id: str, output_path: str) -> str:
        if output_path.endswith(".wav"):
            output_path = output_path.replace(".wav", ".mp3")

        url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
        headers = {
            "xi-api-key": self.api_key,
            "Content-Type": "application/json"
        }

        response = requests.post(url, json={"text": text}, headers=headers)
        response.raise_for_status()

        with open(output_path, "wb") as f:
            f.write(response.content)

        return output_path
