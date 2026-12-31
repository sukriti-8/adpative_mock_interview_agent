
from pathlib import Path

from resume_analyzer import analyze_resume
from interview_planner import create_interview_plan


# Analyze the resume
resume_path = Path("sample_resume.pdf")

with open(resume_path, "rb") as file:
    pdf_bytes = file.read()

profile = analyze_resume(pdf_bytes)


# Sample Job Description
job_description = """
We are looking for a Software Development Intern.

Requirements:
- Knowledge of Python or Java
- Understanding of Data Structures and Algorithms
- Basic SQL and database knowledge
- Familiarity with REST APIs
- Problem-solving and debugging skills
- Experience with Git and collaborative development

Responsibilities:
- Assist in developing software applications
- Write and test code
- Fix bugs and improve existing features
- Work with the engineering team
"""


# Create Interview Plan
plan = create_interview_plan(profile, job_description)

print("\nINTERVIEW PLAN")
print(plan.model_dump_json(indent=2))
