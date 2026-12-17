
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
