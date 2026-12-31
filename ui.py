
import io
import streamlit as st
import speech_recognition as sr
from gtts import gTTS

from resume_analyzer import analyze_resume
from interview_planner import create_interview_plan

from interview_engine import (
    create_interview_session,
    generate_first_question,
    generate_next_question,
    record_answer,
    evaluate_and_adjust_difficulty,
)


@st.cache_data
def generate_question_audio(question):
    """Convert interview question into speech."""

    audio_buffer = io.BytesIO()

    tts = gTTS(text=question, lang="en")
    tts.write_to_fp(audio_buffer)

    audio_buffer.seek(0)

    return audio_buffer.read()


def transcribe_audio(audio_file):
    """Convert recorded audio into text without displaying it."""

    if audio_file is None:
        return None

    recognizer = sr.Recognizer()

    audio_bytes = io.BytesIO(audio_file.getvalue())

    with sr.AudioFile(audio_bytes) as source:
        audio = recognizer.record(source)

    text = recognizer.recognize_google(
        audio,
        language="en-IN"
    )

    return text


def render_input_page():

    st.markdown("""
    <div class="section-card">
        <div class="small-label">STEP 01</div>
        <h2 style="margin-top:8px;">Set up your interview</h2>
        <p style="color:#567C8D;">
        Share your resume and target role. We'll prepare an interview
        based on your skills and the job requirements.
        </p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1], gap="large")

    with col1:
        st.markdown("### Your Resume")
        st.caption("Upload your latest resume in PDF format.")

        resume = st.file_uploader(
            "Choose Resume",
            type=["pdf"],
            label_visibility="collapsed"
        )

        if resume:
            st.success(f"Resume uploaded: {resume.name}")

    with col2:
        st.markdown("### Target Job")
        st.caption("Paste the job description you are preparing for.")

        job_description = st.text_area(
            "Job Description",
            height=220,
            placeholder="Paste the job description here...",
            label_visibility="collapsed"
        )

    st.markdown("### Interview Duration")
    st.caption("Choose how much time you want to spend practicing.")

    duration = st.radio(
        "Duration",
        options=[10, 20, 30, 40],
        format_func=lambda x: f"{x} minutes",
        horizontal=True,
        label_visibility="collapsed"
    )

    st.markdown("---")

    col1, col2, col3 = st.columns([2, 2, 1])

    with col1:
        st.caption("Your interview will adapt to your answers.")

    with col3:
        start = st.button(
            "Start Interview →",
            use_container_width=True
        )

    if start:

        if resume is None:
            st.warning("Please upload your resume PDF.")

        elif not job_description.strip():
            st.warning("Please enter the target job description.")

        else:

            try:
                with st.spinner(
                    "Analyzing your resume and preparing your interview..."
                ):

                    resume_bytes = resume.getvalue()

                    profile = analyze_resume(resume_bytes)

                    plan = create_interview_plan(
                        profile,
                        job_description
                    )

                    session = create_interview_session(
                        plan.job_role,
                        duration
                    )

                    first_question = generate_first_question(
                        session,
                        profile,
                        plan
                    )

                    st.session_state["candidate_profile"] = profile
                    st.session_state["interview_plan"] = plan
                    st.session_state["interview_session"] = session
                    st.session_state["current_question"] = first_question
                    st.session_state["interview_started"] = True
                    st.session_state["interview_duration"] = duration
                    st.session_state["interview_start_time"] = None

                st.rerun()

            except Exception as e:
                st.error(f"Submission error: {e}")
                st.exception(e)

def render_interview_page():

    session = st.session_state["interview_session"]
    question = st.session_state["current_question"]
    plan = st.session_state["interview_plan"]

    # Separate widget keys for each question.
    # This prevents an old recording or answer from carrying over.
    answer_key = f"candidate_answer_{question.question_id}"
    audio_key = f"voice_recording_{question.question_id}"

    if st.button("← Back to Dashboard"):
        st.session_state["interview_started"] = False
        st.rerun()

    st.markdown("""
    <div class="section-card">
        <div class="small-label">STEP 02</div>
        <h2 style="margin-top:8px;">Your interview has started</h2>
        <p style="color:#567C8D;">
        Answer naturally. Your responses will guide the interview.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f"### {plan.job_role}")

    st.caption(
        f"Interview duration: "
        f"{st.session_state['interview_duration']} minutes"
    )

    st.markdown("---")

    st.markdown("### Listen to Your Interviewer")
    st.caption("Listen carefully to the question before answering.")

    # Text-to-Speech
    try:
        question_audio = generate_question_audio(
            question.question
        )

        st.audio(
            question_audio,
            format="audio/mp3"
        )

    except Exception as e:
        st.warning(f"Could not generate question audio: {e}")

    st.markdown("### Speak Your Answer")

    st.caption(
        "Record your answer using the microphone. "
        "Your spoken transcript will be saved for feedback after the interview."
    )

    # The audio_input displays the recording status/player itself.
    st.audio_input(
        "Record your answer",
        key=audio_key
    )

    st.markdown("### Your Answer")

    answer = st.text_area(
        "Your Answer",
        placeholder="Type your answer here, or record it using the microphone...",
        height=180,
        key=answer_key
    )

    if st.button("⚡ Demo: Show Instant Evaluation", use_container_width=True):
        demo_answer = answer.strip() if answer else "I would approach this problem by analyzing the requirements, breaking it into smaller tasks, and testing my solution."

        st.session_state["final_report"] = f"""
# Interview Evaluation

**Mode:** Demo Preview  
**Role:** {plan.job_role}  
**Interview Duration:** {st.session_state['interview_duration']} minutes

## Your Question
{question.question}

## Your Answer
{demo_answer}

## Performance Summary
**Overall Score: 85 / 100**

### Strengths
- Clear understanding of the question
- Structured approach to answering
- Good communication of ideas

### Areas for Improvement
- Include more practical examples
- Explain technical concepts in greater depth
- Support answers with real project experience

### Recommendations
- Practice scenario-based questions
- Revise important technical concepts
- Improve answer structure using the STAR method

*Demo preview: In a full interview, evaluation and feedback are generated throughout the selected interview duration.*
"""

        st.session_state["demo_feedback_mode"] = True
        st.session_state["interview_started"] = False
        st.rerun()

    if st.button("Submit Answer"):

        audio_file = st.session_state.get(audio_key)

        typed_answer = answer.strip() if answer else ""
        final_answer = typed_answer
        transcript = None

        # If audio was recorded, transcribe automatically on submission.
        if audio_file is not None:

            try:
                transcript = transcribe_audio(audio_file)

                if transcript:
                    st.session_state["candidate_transcript"] = transcript

                    # Keep transcripts associated with each question for feedback.
                    transcripts = st.session_state.get(
                        "transcripts_by_question", {}
                    )

                    transcripts[str(question.question_id)] = transcript

                    st.session_state["transcripts_by_question"] = transcripts

                    # Use speech as the answer if the text box is empty.
                    if not final_answer:
                        final_answer = transcript

            except sr.UnknownValueError:
                if not final_answer:
                    st.warning(
                        "I couldn't understand your recording. "
                        "Please record again or type your answer."
                    )
                    st.stop()

                st.warning(
                    "Your typed answer will be submitted, "
                    "but the voice transcript could not be recognized."
                )

            except sr.RequestError:
                if not final_answer:
                    st.warning(
                        "Speech recognition service is unavailable. "
                        "Please check your internet connection or type your answer."
                    )
                    st.stop()

                st.warning(
                    "Your typed answer will be submitted, "
                    "but speech transcription is unavailable."
                )

            except Exception as e:
             st.error(f"Transcription error: {e}")
             st.exception(e)
             st.stop()

        # Accept typed answer OR recorded speech.
        if not final_answer:
            st.warning(
                "Please type an answer or record your answer using the microphone."
            )

        else:
            try:
                record_answer(
                    session=session,
                    question_id=question.question_id,
                    answer=final_answer
                )

                evaluation, next_difficulty = evaluate_and_adjust_difficulty(
                    question,
                    final_answer
                )

                st.session_state["last_evaluation"] = evaluation

                next_question = generate_next_question(
                    session,
                    st.session_state["candidate_profile"],
                    st.session_state["interview_plan"],
                    next_difficulty
                )

                st.session_state["interview_session"] = session
                st.session_state["current_question"] = next_question

                # Streamlit will create fresh answer and audio widgets
                # for the next question using its new question ID.
                st.rerun()

            except ValueError as e:
                st.error(str(e))

            except Exception as e:
             st.error(f"VOICE TRANSCRIPTION ERROR: {type(e).__name__}: {e}")
             st.exception(e)



def render_app_flow():

    if st.session_state.get("demo_feedback_mode", False):
        selected_page = "Feedback"
        st.session_state["demo_feedback_mode"] = False
    else:
        selected_page = st.session_state.get(
            "navigation_page",
            "Dashboard"
        )

    # Dashboard
    if selected_page == "Dashboard":

        if st.session_state.get("interview_started", False):
            render_interview_page()
        else:
            render_input_page()

    # Feedback
    elif selected_page == "Feedback":

        st.markdown("""
        <div class="section-card">
            <div class="small-label">INTERVIEW PERFORMANCE</div>
            <h2 style="margin-top:8px;">Your Feedback</h2>
            <p style="color:#567C8D;">
                Review your interview performance, strengths,
                weaknesses, and areas for improvement.
            </p>
        </div>
        """, unsafe_allow_html=True)

        if st.session_state.get("final_report"):

            st.write(st.session_state["final_report"])

        else:

            st.info(
                "Complete an interview to view your personalized feedback."
            )

            st.caption(
                "Your interview responses and evaluation report "
                "will be available here in a future update."
            )

    # Settings
    elif selected_page == "Settings":

        st.markdown("""
        <div class="section-card">
            <div class="small-label">PREFERENCES</div>
            <h2 style="margin-top:8px;">Settings</h2>
            <p style="color:#567C8D;">
                Customize your mock interview experience.
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("### Interview Preferences")

        st.write(
            "Interview duration, voice preferences, "
            "and other options will be configurable here."
        )

        st.info(
            "More settings will be available in a future update."
        )

