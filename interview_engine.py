from schemas import InterviewSession


def create_interview_session(job_role: str) -> InterviewSession:
    """Create a new interview session for the specified job role."""

    return InterviewSession(job_role=job_role)