from fastapi import FastAPI, UploadFile, File, Query
import uuid
import os

from services.pdf_extractor import extract_text
from services.scene_generator import generate_scenes
from services.translator import translate_scene
from services.slide_renderer import render_slide
from services.audio_generator import generate_audio
from services.video_composer import compose_video

app = FastAPI()

@app.post("/generate-video")
async def generate_video(
    file: UploadFile = File(...),
    ln: str = Query("en")
):
    # 1. Save uploaded PDF
    temp_pdf = f"temp_{uuid.uuid4()}.pdf"
    with open(temp_pdf, "wb") as f:
        f.write(await file.read())

    # 2. Extract text (CRITICAL CHANGE HERE)
    # We now capture the text instead of ignoring it
    pdf_text = extract_text(temp_pdf)

    # 3. Generate scenes using the extracted text
    # Pass the 'pdf_text' variable to the generator
    scenes = generate_scenes(text=pdf_text, language=ln)

    final_scenes = []

    for scene in scenes:
        # Translate first
        scene = translate_scene(scene, ln)
        scene["language"] = ln

        # Render Slide
        slide_path = render_slide(scene)
        scene["slide"] = slide_path

        # Generate Audio
        generate_audio(scene, language=ln)

        final_scenes.append(scene)

    # 4. Compose Video
    video_path = compose_video(final_scenes)

    # Cleanup temp file
    if os.path.exists(temp_pdf):
        os.remove(temp_pdf)

    return {
        "status": "success",
        "video": video_path
    }