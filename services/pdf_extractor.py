import pdfplumber


def extract_text(pdf_path: str) -> str:
    text_blocks = []

    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            txt = page.extract_text()
            if txt:
                text_blocks.append(txt)

    # normalize spacing
    text = "\n".join(text_blocks)
    text = text.replace("\xa0", " ")
    return text
