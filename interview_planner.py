
import json

from gemini_client import generate_response
from schemas import CandidateProfile, InterviewPlan


def create_interview_plan(
    profile: CandidateProfile,
    job_description: str
) -> InterviewPlan:
    """Generate a personalized interview plan using Gemini."""

    prompt = f"""
You are a professional technical interview planner.

Analyze the candidate's resume and the target job description.

Create a personalized interview plan in JSON format.

Return ONLY valid JSON with these fields:

{{
    "job_role": "Target job role",
    "job_description_summary": "Brief summary of the job",
    "required_skills": [],
    "topics": [
        {{
            "name": "Interview topic",
            "objective": "What this topic evaluates",
            "priority": "high",
            "initial_difficulty": "medium"
        }}
    ],
    "total_questions": 10
}}

Rules:
- Identify the job role from the job description.
- Select relevant technical and professional interview topics.
- Consider the candidate's existing skills and projects.
- Include topics that test both existing knowledge and required skills.
- Assign priority as high, medium, or low.
- Assign difficulty as easy, medium, or hard.
- Use around 5 to 8 interview topics.
- Set total_questions to 10.
- Do not invent job requirements.
- Return JSON only.

CANDIDATE PROFILE:
{profile.model_dump_json(indent=2)}

JOB DESCRIPTION:
{job_description}
"""

    response = generate_response(prompt)

    plan_data = json.loads(response)

    plan = InterviewPlan.model_validate(plan_data)

    return plan
