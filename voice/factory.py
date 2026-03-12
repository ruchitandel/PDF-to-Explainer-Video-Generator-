from voice.providers.edgetts import EdgeVoiceService
from voice.providers.chatterbox import ChatterboxVoiceService
from voice.providers.elevenlabs import ElevenLabsVoiceService


def get_voice_service(language: str):
    """
    Returns appropriate voice service based on language
    """

    language = language.lower()

    if language in ("hi", "gu"):
        # BEST free, natural, MALE Indian voices
        return EdgeVoiceService(language=language)

    # fallback for English
    return EdgeVoiceService(language="en")
