
from pathlib import Path

from resume_analyzer import analyze_resume


resume_path = Path("sample_resume.pdf")

with open(resume_path, "rb") as file:
    pdf_bytes = file.read()

profile = analyze_resume(pdf_bytes)

print("\nRESUME ANALYSIS RESULT")
print(profile.model_dump_json(indent=2))
