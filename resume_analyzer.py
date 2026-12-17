
import json
import fitz

from gemini_client import generate_response
from schemas import CandidateProfile


def extract_resume_text(pdf_bytes: bytes) -> str:
    """Extract text from an uploaded resume PDF."""

    document = fitz.open(stream=pdf_bytes, filetype="pdf")

    text = ""

    for page in document:
        text += page.get_text() + "\n"

    document.close()

    if not text.strip():
        raise ValueError("No readable text found in the resume PDF.")

    return text


def analyze_resume(pdf_bytes: bytes) -> CandidateProfile:
    """Analyze resume text using Gemini and return a CandidateProfile."""

    resume_text = extract_resume_text(pdf_bytes)

    prompt = f"""
You are a professional resume analyzer.

Analyze the following resume and extract the candidate's information.

Return ONLY valid JSON with these fields:

{{
    "candidate_name": "Name or null",
    "professional_summary": "Summary or null",
    "skills": [],
    "projects": [
        {{
            "name": "Project name",
            "description": "Project description",
            "technologies": []
        }}
    ],
    "experience": [
        {{
            "role": "Role",
            "organisation": "Organization or null",
            "description": "Description",
            "duration": "Duration or null"
        }}
    ],
    "achievements": []
}}

Rules:
- Do not invent information.
- Use null when optional information is missing.
- Use empty lists when information is unavailable.
- Extract skills, projects, experience and achievements accurately.
- Return JSON only.

RESUME:
{resume_text}
"""

    response = generate_response(prompt)

    profile_data = json.loads(response)

    profile = CandidateProfile.model_validate(profile_data)

    return profile
