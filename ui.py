
import streamlit as st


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
            st.session_state["resume_file"] = resume
            st.session_state["job_description"] = job_description
            st.session_state["interview_duration"] = duration

            st.success("Your interview setup is ready!")
            st.info(
                "Next, we'll connect resume analysis and the "
                "interview engine to begin your personalized session."
            )
