
import streamlit as st
from ui import render_app_flow

st.set_page_config(
    page_title="Mock Interview Agent",
    page_icon="✳",
    layout="wide",
    initial_sidebar_state="expanded"
)
with st.sidebar:
    st.title("SIDEBAR TEST")
    st.write("If you can see this, sidebar is rendering.")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;500;600&family=Bodoni+Moda:wght@500;600&display=swap');

@font-face {
    font-family: 'Tan Buster';
    src: local('TAN BUSTER');
}

/* Colour Palette */
:root {
    --navy: #2F4156;
    --teal: #567C8D;
    --sky: #C8D9E6;
    --beige: #F5EFEB;
    --white: #FFFFFF;
}

/* Main Application */
html, body, [class*="css"] {
    font-family: 'Playfair Display', serif;
}

.stApp {
    background: var(--beige);
    color: var(--navy);
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: var(--navy);
    border-right: none;
}

[data-testid="stSidebar"] * {
    color: var(--white);
}

/* Sidebar Navigation */
[data-testid="stSidebar"] [role="radiogroup"] {
    gap: 12px;
}

[data-testid="stSidebar"] [role="radio"] {
    padding: 12px;
    border-radius: 10px;
}

/* Header */
[data-testid="stHeader"] {
    background: transparent;
}

/* Headings */
h1, h2, h3 {
    color: var(--navy);
    font-family: 'Bodoni Moda', serif;
}

/* Main Title */
.main-title {
    font-family: 'Tan Buster', 'Bodoni Moda', serif;
    font-size: 42px;
    color: var(--navy);
    line-height: 1.2;
}

/* Subtitle */
.subtitle {
    font-family: 'Playfair Display', serif;
    font-size: 16px;
    color: var(--teal);
    margin-bottom: 25px;
}

/* Section Card */
.section-card {
    background: white;
    padding: 28px;
    border-radius: 18px;
    border: 1px solid #E6E0DC;
    margin-bottom: 20px;
}

/* Small Labels */
.small-label {
    color: var(--teal);
    font-size: 12px;
    letter-spacing: 2px;
    text-transform: uppercase;
}

/* Doodle Profile */
.profile-doodle {
    width: 48px;
    height: 48px;
    background: #C8D9E6;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 12px;
    font-size: 28px;
    color: #2F4156;
}

/* Buttons */
.stButton > button {
    background: var(--navy);
    color: white;
    border-radius: 10px;
    border: 1px solid var(--navy);
    padding: 12px 22px;
    font-family: 'Playfair Display', serif;
    transition: 0.2s ease;
}

.stButton > button:hover {
    background: var(--teal);
    border-color: var(--teal);
    color: white;
}

/* Text Area */
.stTextArea textarea {
    color: #2F4156 !important;
    background-color: #FFFFFF !important;
    border: 1px solid #C8D9E6 !important;
    border-radius: 10px;
    font-family: 'Playfair Display', serif;
    font-size: 15px;
}

/* Text Area Placeholder */
.stTextArea textarea::placeholder {
    color: #567C8D !important;
    opacity: 1 !important;
}

/* Radio Button Container */
.stRadio [role="radiogroup"] {
    gap: 20px;
}

/* Radio Labels */
.stRadio label {
    color: #2F4156 !important;
    font-family: 'Playfair Display', serif;
    font-size: 16px;
}

/* Radio Text */
.stRadio [data-testid="stMarkdownContainer"] p {
    color: #2F4156 !important;
    font-family: 'Playfair Display', serif;
    font-size: 16px;
}

/* Radio Option Text and Containers */
.stRadio div[data-testid="stWidgetLabel"] p {
    color: #2F4156 !important;
}

/* File Uploader */
[data-testid="stFileUploader"] {
    background: #FAF9F7;
    border: 1px dashed #9BAFBD;
    border-radius: 12px;
    padding: 15px;
}

/* Divider */
hr {
    border-color: #DCE3E8;
}

/* Footer */
footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)



# Sidebar Navigation
with st.sidebar:

    st.markdown(
        """
        <div style="padding:12px 5px 25px 5px;">
            <div style="font-family:'Bodoni Moda',serif; font-size:25px; font-weight:600;">
                Mock Interview
            </div>
            <div style="font-size:12px; color:#C8D9E6; letter-spacing:2px;">
                AI INTERVIEW AGENT
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("### Workspace")

    selected_page = st.radio(
        "Navigation",
        options=["Dashboard", "Feedback", "Settings"],
        format_func=lambda page: {
            "Dashboard": "✳  Dashboard",
            "Feedback": "▤  Feedback",
            "Settings": "⚙  Settings"
        }[page],
        label_visibility="collapsed",
        key="navigation_page"
    )

    st.divider()

    st.markdown(
        """
        <div class="profile-doodle">♙</div>
        <div>Candidate</div>
        <div style="font-size:12px; color:#C8D9E6;">
            Your interview workspace
        </div>
        """,
        unsafe_allow_html=True
    )



# Main Page Header
st.markdown("""
<div class="small-label">PERSONALIZED INTERVIEW PRACTICE</div>

<div class="main-title">
    Prepare with confidence.
</div>

<div class="subtitle">
    Practice interviews tailored to your resume and the role you want.
</div>
""", unsafe_allow_html=True)


# Interview Setup and Interview Flow
render_app_flow()


# Footer
st.markdown("""
<div style="text-align:center;
            color:#567C8D;
            font-size:12px;
            padding:30px;">
    Your preparation. Your progress. Your next opportunity.
</div>
""", unsafe_allow_html=True)
