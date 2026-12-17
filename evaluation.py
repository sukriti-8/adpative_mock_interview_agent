
import os

from dotenv import load_dotenv
from google import genai

from schemas import InterviewSession, TurnEvaluation, EvaluationResult


# Load API key from .env
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")

if not API_KEY:
    raise ValueError("Gemini API key not found in .env")


# Gemini configuration
client = genai.Client(api_key=API_KEY)
MODEL_NAME = "gemini-3.5-flash-lite"


# Evaluation rubric: equal weight for all four criteria
RUBRIC = {
    "relevance": 25,
    "technical_accuracy": 25,
    "clarity": 25,
    "problem_solving": 25,
}

import json


def evaluate_answer(
    question_id: str,
    question: str,
    answer: str,
    topic: str,
    difficulty: str,
) -> TurnEvaluation:

    if not answer or not answer.strip():
        raise ValueError("Cannot evaluate an empty answer.")

    prompt = f"""
You are an expert technical interview evaluator.

Evaluate the candidate's answer using these four criteria.
Give each applicable criterion a score from 0 to 100.

1. Relevance: Does the answer address the question?
2. Technical accuracy: Are the technical concepts correct?
3. Clarity: Is the explanation clear and understandable?
4. Problem-solving: Does the candidate demonstrate logical reasoning?

If problem-solving cannot reasonably be assessed from the question,
return null for its score. Do not penalise the candidate for this.

INTERVIEW DETAILS:
Topic: {topic}
Difficulty: {difficulty}

QUESTION:
{question}

CANDIDATE ANSWER:
{answer}

Return ONLY valid JSON in this exact structure:

{{
    "relevance": 80,
    "technical_accuracy": 75,
    "clarity": 85,
    "problem_solving": 70,
    "feedback": "Your overall feedback here.",
    "strengths": ["Strength 1", "Strength 2"],
    "improvements": ["Improvement 1", "Improvement 2"]
}}
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
    )

    result = json.loads(response.text)

    # Collect applicable criterion scores
    criteria = [
        result["relevance"],
        result["technical_accuracy"],
        result["clarity"],
        result["problem_solving"],
    ]

    applicable_scores = []

    for score in criteria:
        if score is not None:
            if isinstance(score, bool) or not isinstance(score, (int, float)):
                raise ValueError("Invalid rubric score returned by Gemini.")

            if not 0 <= score <= 100:
                raise ValueError("Rubric scores must be between 0 and 100.")

            applicable_scores.append(score)

    if not applicable_scores:
        raise ValueError("Gemini returned no applicable rubric scores.")

    # Equal weighting among applicable criteria
    overall_score = round(
        sum(applicable_scores) / len(applicable_scores), 2
    )

    # Return the existing shared Pydantic model
    return TurnEvaluation(
        question_id=question_id,
        score=overall_score,
        feedback=result["feedback"],
        strengths=result["strengths"],
        improvements=result["improvements"],
    )
