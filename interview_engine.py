from datetime import datetime, timezone
import os

from dotenv import load_dotenv
from google import genai

from schemas import (
    CandidateProfile,
    InterviewPlan,
    InterviewSession,
    InterviewTurn,
    TurnEvaluation,
)
from evaluation import evaluate_answer


def create_interview_session(job_role: str) -> InterviewSession:
    """Create a new interview session for the specified job role."""

    return InterviewSession(job_role=job_role)


def generate_first_question(
    session: InterviewSession,
    candidate_profile: CandidateProfile,
    interview_plan: InterviewPlan,
) -> InterviewTurn:
    """Generate the first interview question using Gemini."""

    if session.turns:
        raise ValueError("The interview session already has questions.")

    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY")
    model = os.getenv("GEMINI_MODEL")

    if not api_key or not model:
        raise ValueError("Gemini API key or model is missing.")

    if not interview_plan.topics:
        raise ValueError("Interview plan has no topics.")

    first_topic = interview_plan.topics[0]

    client = genai.Client(api_key=api_key)

    prompt = f"""
    You are a professional technical interviewer.

    Candidate profile:
    {candidate_profile.model_dump_json(indent=2)}

    Target job role:
    {interview_plan.job_role}

    Interview topic:
    {first_topic.name}

    Topic objective:
    {first_topic.objective}

    Difficulty:
    {first_topic.initial_difficulty}

    Generate exactly ONE interview question.

    Requirements:
    - Make it relevant to the candidate's background.
    - Assess the specified topic.
    - Match the requested difficulty.
    - Do not include the answer or explanations.
    - Return only the question.
    """

    response = client.models.generate_content(
        model=model,
        contents=prompt,
    )

    question = (response.text or "").strip()

    if not question:
        raise RuntimeError("Gemini returned an empty question.")

    turn = InterviewTurn(
        turn_number=1,
        topic=first_topic.name,
        question=question,
        question_type="main",
        difficulty=first_topic.initial_difficulty,
    )

    session.turns.append(turn)

    return turn


def record_answer(
    session: InterviewSession,
    question_id: str,
    answer: str,
) -> InterviewSession:
    """Record a candidate's answer for an interview question."""

    if not answer or not answer.strip():
        raise ValueError("Answer cannot be empty.")

    for turn in session.turns:
        if turn.question_id == question_id:
            if turn.answer is not None:
                raise ValueError("This question has already been answered.")

            turn.answer = answer.strip()
            turn.answered_at = datetime.now(timezone.utc)

            return session

    raise ValueError("Question ID not found in this session.")


def adjust_difficulty(
    current_difficulty: str,
    score: float,
) -> str:
    """Adjust interview difficulty based on the candidate's score."""

    difficulty_levels = ["easy", "medium", "hard"]

    if current_difficulty not in difficulty_levels:
        raise ValueError("Invalid difficulty level.")

    if isinstance(score, bool) or not isinstance(score, (int, float)):
        raise ValueError("Score must be a number between 0 and 100.")

    if not 0 <= score <= 100:
        raise ValueError("Score must be a number between 0 and 100.")

    current_index = difficulty_levels.index(current_difficulty)

    if score < 40:
        next_index = max(0, current_index - 1)
    elif score >= 75:
        next_index = min(2, current_index + 1)
    else:
        next_index = current_index

    return difficulty_levels[next_index]


def evaluate_and_adjust_difficulty(
    turn: InterviewTurn,
    answer: str,
) -> tuple[TurnEvaluation, str]:
    """Evaluate an answer and determine the next difficulty level."""

    evaluation = evaluate_answer(
        question_id=turn.question_id,
        question=turn.question,
        answer=answer,
        topic=turn.topic,
        difficulty=turn.difficulty,
    )

    next_difficulty = adjust_difficulty(
        current_difficulty=turn.difficulty,
        score=evaluation.score,
    )

    return evaluation, next_difficulty
