import torch
import torchaudio
from voice.base import VoiceService

class ChatterboxVoiceService(VoiceService):
    def __init__(self):
        print("⏳ Initializing Chatterbox...")
        from chatterbox.tts import ChatterboxTTS
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = ChatterboxTTS.from_pretrained(device=self.device)
        print(f"Chatterbox loaded on {self.device}")

    def generate(self, text: str, voice_id: str, output_path: str) -> str:
        if output_path.endswith(".mp3"):
            output_path = output_path.replace(".mp3", ".wav")

        audio = self.model.generate(text)
        torchaudio.save(output_path, audio, self.model.sr)
        return output_path
