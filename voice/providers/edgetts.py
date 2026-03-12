import asyncio
import edge_tts
import os
import nest_asyncio

nest_asyncio.apply()


VOICE_MAP = {
    "en": "en-IN-PrabhatNeural",   # Male, Indian English
    "hi": "hi-IN-MadhurNeural",    # Male Hindi
    "gu": "gu-IN-NiranjanNeural",  # Male Gujarati 
}


class EdgeVoiceService:
    def __init__(self, language="en"):
        self.language = language
        self.voice = VOICE_MAP.get(language, VOICE_MAP["en"])

    def generate(self, text: str, output_path: str):
        async def _run():
            communicate = edge_tts.Communicate(
                text=text,
                voice=self.voice
            )
            await communicate.save(output_path)

        asyncio.run(_run())
        return output_path
