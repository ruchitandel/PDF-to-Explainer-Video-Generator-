from abc import ABC, abstractmethod

class VoiceService(ABC):
    @abstractmethod
    def generate(self, text: str, voice_id: str, output_path: str) -> str:
        pass
