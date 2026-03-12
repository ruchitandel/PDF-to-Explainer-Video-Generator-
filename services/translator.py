from deep_translator import GoogleTranslator


SUPPORTED = {
    "en": None,
    "hi": "hi",
    "gu": "gu"
}


def translate_text(text: str, target: str) -> str:
    if not text or target == "en":
        return text

    try:
        return GoogleTranslator(source="auto", target=target).translate(text)
    except Exception:
        return text  


def translate_scene(scene: dict, target: str) -> dict:
    if target == "en":
        return scene

    scene["title"] = translate_text(scene["title"], target)

    if "bullets" in scene:
        scene["bullets"] = [
            translate_text(b, target) for b in scene["bullets"]
        ]

    if "table" in scene:
        scene["table"] = {
            translate_text(k, target): translate_text(v, target)
            for k, v in scene["table"].items()
        }

    scene["narration"] = translate_text(scene["narration"], target)

    return scene
