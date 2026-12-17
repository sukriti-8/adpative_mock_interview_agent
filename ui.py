import io
import streamlit as st
import speech_recognition as sr
from gtts import gTTS

from resume_analyzer import analyze_resume
from interview_planner import create_interview_plan

from interview_engine import (
    create_interview_session,
    generate_first_question,
    record_answer,
)

@st.cache_data
def generate_question_audio(question):
    """Convert interview question into speech."""

    audio_buffer = io.BytesIO()

    tts = gTTS(text=question, lang="en")
    tts.write_to_fp(audio_buffer)

    audio_buffer.seek(0)

    return audio_buffer.read()


def transcribe_answer():
    """Convert recorded speech into text."""

    audio_file = st.session_state.get("voice_recording")

    if audio_file is None:
        st.session_state["speech_error"] = "Please record your answer first."
        return

    recognizer = sr.Recognizer()

    try:
        audio_bytes = io.BytesIO(audio_file.getvalue())

        with sr.AudioFile(audio_bytes) as source:
            audio = recognizer.record(source)

        text = recognizer.recognize_google(
            audio,
            language="en-IN"
        )

        st.session_state["candidate_transcript"] = text
        st.session_state["candidate_answer"] = text
        st.session_state["speech_error"] = None

    except sr.UnknownValueError:
        st.session_state["speech_error"] = (
            "Could not understand the recording. Please try again."
        )

    except sr.RequestError:
        st.session_state["speech_error"] = (
            "Speech recognition service is unavailable. "
            "Please check your internet connection."
        )

    except Exception as e:
        st.session_state["speech_error"] = (
            f"Could not process the recording: {e}"
        )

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
                with st.spinner("Analyzing your resume and preparing your interview..."):

                    resume_bytes = resume.getvalue()

                    profile = analyze_resume(resume_bytes)

                    plan = create_interview_plan(
                        profile,
                        job_description
                    )

                    session = create_interview_session(
                        plan.job_role
                    )

                    first_question = generate_first_question(
                        profile,
                        plan
                    )

                    session.turns.append(first_question)

                    st.session_state["candidate_profile"] = profile
                    st.session_state["interview_plan"] = plan
                    st.session_state["interview_session"] = session
                    st.session_state["current_question"] = first_question
                    st.session_state["interview_started"] = True
                    st.session_state["interview_duration"] = duration
                    st.session_state["interview_start_time"] = None

                st.rerun()

            except Exception as e:
                st.error(f"Could not prepare the interview: {e}")




def render_interview_page():

    session = st.session_state["interview_session"]
    question = st.session_state["current_question"]
    plan = st.session_state["interview_plan"]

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
    "Your transcription will be saved for feedback after the interview."
)

    st.audio_input(
        "Record your answer",
        key="voice_recording"
    )

    st.button(
        "Convert Speech to Text",
        on_click=transcribe_answer
    )

    speech_error = st.session_state.get("speech_error")

    if speech_error:
        st.warning(speech_error)

    st.markdown("### Your Answer")

    answer = st.text_area(
    "Your Answer",
    placeholder="Type your answer here, or record it using the microphone...",
    height=180,
    key="candidate_answer"
)

    if st.button("Submit Answer"):

        if not answer or not answer.strip():
            st.warning("Please enter or record your answer.")

        else:
            try:
                record_answer(
                    session=session,
                    question_id=question.question_id,
                    answer=answer
                )

                st.session_state["interview_session"] = session
                st.session_state["answer_submitted"] = True

                st.success(
                    "Your answer has been recorded successfully!"
                )

            except ValueError as e:
                st.error(str(e))


def render_app_flow():

    if st.session_state.get("interview_started", False):
        render_interview_page()
    else:
        render_input_page()
