
import pymupdf


def extract_resume_text(pdf_bytes: bytes) -> str:
    """Extract text from a resume PDF."""
    if not pdf_bytes:
        raise ValueError("The uploaded PDF is empty.")

    with pymupdf.open(stream=pdf_bytes, filetype="pdf") as document:
        text = "\n".join(page.get_text("text") for page in document)

    if not text.strip():
        raise ValueError("No readable text found in the PDF.")

    return text.strip()
