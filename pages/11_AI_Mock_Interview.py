import streamlit as st
import sys
import logging
import json
import sqlite3
from pathlib import Path
from io import BytesIO

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from navigation import show_dashboard_button
from auth import get_cookie_manager, restore_login

from database import (
    get_latest_resume,
    get_latest_job_description
)

from resume_parser import process_resume

from ai_analyzer import (
    generate_mock_interview,
    evaluate_interview_answer
)

logger = logging.getLogger(__name__)

st.set_page_config(
    page_title="AI Mock Interview | CareerLens AI",
    page_icon="🎤",
    layout="wide"
)


# =====================================================
# DREAMY INDIGO BLUE - LAVENDER THEME
# =====================================================

st.markdown("""
<style>

/* Overall page background */
.stApp {
    background: linear-gradient(
        135deg,
        #F3F2FC 0%,
        #EAE8F8 50%,
        #F5F0FA 100%
    ) !important;
}

.block-container {
    padding-top: 1.5rem;
    padding-bottom: 3rem;
    max-width: 1250px;
}

/* Main heading */
.interview-hero {
    position: relative;
    overflow: hidden;

    background: linear-gradient(
        110deg,
        #686FC5 0%,
        #8588D9 55%,
        #B99AD8 100%
    ) !important;

    padding: 38px;
    border-radius: 24px;
    color: #FFFFFF;
    margin-bottom: 27px;

    box-shadow: 0 12px 32px rgba(85, 83, 160, 0.20);
}

.interview-hero::before {
    content: "";
    position: absolute;
    width: 230px;
    height: 230px;
    right: -65px;
    top: -115px;
    border-radius: 50%;
    background: rgba(255,255,255,.12);
}

.interview-hero::after {
    content: "";
    position: absolute;
    width: 150px;
    height: 150px;
    right: 100px;
    bottom: -110px;
    border-radius: 50%;
    background: rgba(255,255,255,.09);
}

.hero-content {
    position: relative;
    z-index: 2;
}

.interview-hero h1 {
    color: #FFFFFF !important;
    font-size: 36px !important;
    font-weight: 800 !important;
    letter-spacing: 0 !important;
    line-height: 1.3 !important;
    margin: 0 !important;
    font-family: Arial, sans-serif !important;
}

.interview-hero p {
    color: #F8F7FF !important;
    font-size: 16px !important;
    margin: 12px 0 0 0 !important;
    line-height: 1.7;
}

/* Section headings */
h2, h3 {
    color: #393B78 !important;
    font-weight: 750 !important;
}

/* Cards */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255,255,255,.94);
    border-radius: 16px;
    border: 1px solid #E0DDF3 !important;
    box-shadow: 0 4px 14px rgba(85, 83, 160, 0.06);
}

/* Metric cards */
div[data-testid="stMetric"] {
    background: #FFFFFF;
    padding: 17px;
    border-radius: 15px;
    border: 1px solid #E0DDF3;
    box-shadow: 0 4px 12px rgba(85, 83, 160, 0.06);
}

div[data-testid="stMetricLabel"] {
    color: #66678F !important;
}

div[data-testid="stMetricValue"] {
    color: #393B78 !important;
}

/* General buttons */
.stButton button {
    border-radius: 11px !important;
    font-weight: 650 !important;
    min-height: 43px;
    transition: all 0.2s ease-in-out;
}

/* Primary buttons */
.stButton button[kind="primary"],
.stButton button[data-testid="stBaseButton-primary"] {
    background: linear-gradient(
        110deg,
        #686FC5 0%,
        #8588D9 55%,
        #B99AD8 100%
    ) !important;

    background-color: #8588D9 !important;
    border: none !important;
    color: #FFFFFF !important;
}

.stButton button[kind="primary"]:hover,
.stButton button[data-testid="stBaseButton-primary"]:hover {
    background: linear-gradient(
        110deg,
        #5B62B5 0%,
        #777BCF 55%,
        #A98BCB 100%
    ) !important;

    color: #FFFFFF !important;
    transform: translateY(-2px);
    box-shadow: 0 5px 14px rgba(85, 83, 160, 0.22);
}

/* Text areas */
.stTextArea textarea {
    border-radius: 12px;
    border: 1px solid #DCD8F0;
    background: #FFFFFF;
}

.stTextArea textarea:focus {
    border-color: #8588D9 !important;
    box-shadow: 0 0 0 1px #8588D9 !important;
}

/* Alerts */
div[data-testid="stAlert"] {
    border-radius: 12px;
}

/* Dividers */
hr {
    border-color: #DDD9EF !important;
}

/* Back to Dashboard button */
.st-key-dashboard_nav_container button {
    background: linear-gradient(
        110deg,
        #686FC5 0%,
        #8588D9 55%,
        #B99AD8 100%
    ) !important;

    background-color: #8588D9 !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 12px !important;
    font-weight: 700 !important;
    min-height: 48px !important;
    box-shadow: 0 4px 12px rgba(85, 83, 160, 0.18) !important;
}

.st-key-dashboard_nav_container button:hover {
    background: linear-gradient(
        110deg,
        #5B62B5 0%,
        #777BCF 55%,
        #A98BCB 100%
    ) !important;

    color: #FFFFFF !important;
}

.st-key-dashboard_nav_container button p {
    color: #FFFFFF !important;
    font-weight: 700 !important;
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# SAFE DATA HELPERS
# =====================================================

def record_to_dict(record):
    """
    Convert SQLite records into dictionaries.
    Never call .get() on sqlite3.Connection or sqlite3.Row.
    """

    if record is None:
        return {}

    if isinstance(record, dict):
        return record

    if isinstance(record, sqlite3.Row):
        return {
            key: record[key]
            for key in record.keys()
        }

    if isinstance(record, (tuple, list)):
        raise TypeError(
            "Database returned a tuple/list instead of a named record."
        )

    if hasattr(record, "keys") and callable(record.keys):
        return {
            key: record[key]
            for key in record.keys()
        }

    raise TypeError(
        f"Unsupported database record type: {type(record).__name__}"
    )


def get_field(record, field, default=None):
    data = record_to_dict(record)
    return data.get(field, default)


def normalize_ai_result(result):
    """
    Normalize common AI response formats into a dictionary.
    """

    if isinstance(result, dict):
        return result

    if isinstance(result, str):
        try:
            parsed = json.loads(result)
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            pass

        raise ValueError(
            "AI returned text instead of the expected structured response."
        )

    raise ValueError(
        f"Unexpected AI response type: {type(result).__name__}"
    )


def clean_display_text(value):
    if value is None:
        return ""

    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False, indent=2)

    return str(value).strip()


# =====================================================
# AUTHENTICATION
# =====================================================

try:
    cookie_manager = get_cookie_manager()
    restore_login(cookie_manager)
except Exception:
    logger.exception("Authentication error")

if not st.session_state.get("logged_in", False):
    st.warning("Please login to access AI Mock Interview.")
    st.stop()

user_id = st.session_state.get("user_id")

if user_id is None:
    st.error("User session not found. Please login again.")
    st.stop()


# =====================================================
# HERO
# =====================================================

st.markdown("""
<div class="interview-hero">
    <div class="hero-content">
        <h1>🎤 AI Mock Interview</h1>
        <p>
            Practice interview questions, improve your answers
            and build confidence for your next opportunity.
        </p>
    </div>
</div>
""", unsafe_allow_html=True)


# =====================================================
# SESSION STATE
# =====================================================

defaults = {
    "mock_questions": [],
    "mock_answers": {},
    "mock_feedback": {},
    "mock_interview_started": False,
    "mock_interview_completed": False,
    "mock_score": 0
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =====================================================
# LOAD INTERVIEW DATA
# =====================================================

def load_interview_data():

    resume_record = get_latest_resume(user_id)
    job_record = get_latest_job_description(user_id)

    resume = record_to_dict(resume_record)
    job = record_to_dict(job_record)

    if not resume:
        raise ValueError(
            "Resume not found. Please upload your resume first."
        )

    if not job:
        raise ValueError(
            "Job Description not found. Please add a job description first."
        )

    file_data = resume.get("file_data")

    if not file_data:
        raise ValueError(
            "Resume PDF data is missing. Please upload your resume again."
        )

    if isinstance(file_data, memoryview):
        file_data = file_data.tobytes()

    if isinstance(file_data, str):
        raise ValueError(
            "Resume file data is stored as text instead of PDF bytes."
        )

    resume_result = process_resume(BytesIO(file_data))

    if isinstance(resume_result, str):
        resume_text = resume_result.strip()

    elif isinstance(resume_result, dict):
        if resume_result.get("error"):
            raise ValueError(str(resume_result["error"]))

        resume_text = str(
            resume_result.get("resume_text", "")
        ).strip()

    else:
        raise ValueError(
            "Resume parser returned an unsupported response."
        )

    if not resume_text:
        raise ValueError(
            "Unable to extract text from your resume PDF."
        )

    job_description = str(
        job.get("description", "")
    ).strip()

    if not job_description:
        raise ValueError(
            "Job description is empty. Please add a valid description."
        )

    return resume_text, job_description, job


# =====================================================
# OVERVIEW
# =====================================================

st.subheader("📋 Interview Overview")

c1, c2, c3 = st.columns(3)

with c1:
    st.metric("Interview Type", "Technical + HR")

with c2:
    st.metric("Question Format", "AI Generated")

with c3:
    st.metric("Mode", "AI Assisted")

st.divider()


# =====================================================
# GENERATE QUESTIONS
# =====================================================

st.subheader("🚀 Start Your Interview")

st.write(
    "Generate personalized questions based on your uploaded resume "
    "and job description."
)

if st.button(
    "🎯 Generate Interview Questions",
    type="primary",
    use_container_width=True
):

    try:
        with st.spinner("Generating your personalized interview questions..."):

            resume_text, job_description, job = load_interview_data()

            result = generate_mock_interview(
                resume_text,
                job_description
            )

            result = normalize_ai_result(result)

            if result.get("error"):
                raise ValueError(str(result["error"]))

            questions = result.get("questions")

            if not isinstance(questions, list) or not questions:
                raise ValueError(
                    "AI did not return a valid questions list."
                )

            questions = [
                clean_display_text(question)
                for question in questions
                if clean_display_text(question)
            ]

            if not questions:
                raise ValueError("Generated questions are empty.")

            st.session_state.mock_questions = questions
            st.session_state.mock_answers = {}
            st.session_state.mock_feedback = {}
            st.session_state.mock_interview_started = True
            st.session_state.mock_interview_completed = False
            st.session_state.mock_score = 0

            for i in range(30):
                key = f"mock_answer_{i}"
                if key in st.session_state:
                    del st.session_state[key]

        st.success(
            f"Successfully generated {len(questions)} questions!"
        )
        st.rerun()

    except Exception as e:
        logger.exception("Question generation failed")
        st.error(f"Unable to generate questions: {str(e)}")


# =====================================================
# DISPLAY QUESTIONS
# =====================================================

questions = st.session_state.mock_questions

if questions:

    st.divider()
    st.subheader("📝 Your Interview Questions")

    st.info(
        "Write your answer for each question and evaluate it "
        "to receive AI feedback."
    )

    for index, question in enumerate(questions):

        with st.container(border=True):

            st.markdown(f"### Question {index + 1}")

            st.write(clean_display_text(question))

            answer = st.text_area(
                "Your Answer",
                key=f"mock_answer_{index}",
                height=140,
                placeholder="Type your answer here..."
            )

            st.session_state.mock_answers[index] = answer

            if st.button(
                "✨ Evaluate Answer",
                key=f"evaluate_{index}",
                use_container_width=True
            ):

                if not answer.strip():
                    st.warning("Please write your answer first.")

                else:
                    try:
                        with st.spinner("AI is evaluating your answer..."):

                            _, job_description, _ = load_interview_data()

                            feedback_result = evaluate_interview_answer(
                                question,
                                answer,
                                job_description
                            )

                            feedback_result = normalize_ai_result(
                                feedback_result
                            )

                            if feedback_result.get("error"):
                                raise ValueError(
                                    str(feedback_result["error"])
                                )

                            st.session_state.mock_feedback[index] = (
                                feedback_result
                            )

                        st.success("Answer evaluated successfully!")
                        st.rerun()

                    except Exception as e:
                        logger.exception(
                            "Answer evaluation failed: question %s",
                            index + 1
                        )
                        st.error(
                            f"Unable to evaluate answer: {str(e)}"
                        )

            feedback = st.session_state.mock_feedback.get(index)

            if feedback:

                st.divider()
                st.markdown("#### 📊 AI Evaluation")

                try:
                    score = float(feedback.get("score", 0))
                except (TypeError, ValueError):
                    score = 0

                st.metric("Your Score", f"{score:g}/10")

                strengths = feedback.get("strengths", [])
                improvements = feedback.get("improvements", [])

                st.markdown("#### ✅ Strengths")

                if isinstance(strengths, list):
                    for item in strengths:
                        st.write(f"• {clean_display_text(item)}")
                else:
                    st.write(clean_display_text(strengths))

                st.markdown("#### 📌 Areas for Improvement")

                if isinstance(improvements, list):
                    for item in improvements:
                        st.write(f"• {clean_display_text(item)}")
                else:
                    st.write(clean_display_text(improvements))

                st.markdown("#### 💬 AI Feedback")
                st.write(
                    clean_display_text(
                        feedback.get("feedback", "No feedback available.")
                    )
                )

                st.markdown("#### 🌟 Sample Answer")
                st.write(
                    clean_display_text(
                        feedback.get(
                            "sample_answer",
                            "No sample answer available."
                        )
                    )
                )


# =====================================================
# PERFORMANCE SUMMARY
# =====================================================

if questions:

    st.divider()
    st.subheader("📈 Interview Performance")

    feedback_data = st.session_state.mock_feedback

    evaluated = len(feedback_data)
    total = len(questions)

    c1, c2, c3 = st.columns(3)

    with c1:
        st.metric("Total Questions", total)

    with c2:
        st.metric("Evaluated Answers", evaluated)

    with c3:
        st.metric("Remaining", max(total - evaluated, 0))

    scores = []

    for item in feedback_data.values():
        try:
            scores.append(float(item.get("score", 0)))
        except (TypeError, ValueError):
            continue

    if scores:

        average_score = sum(scores) / len(scores)

        st.session_state.mock_score = round(average_score, 2)

        st.metric(
            "Average Interview Score",
            f"{average_score:.1f}/10"
        )

        st.progress(
            min(max(average_score / 10, 0), 1)
        )

    if evaluated == total:
        st.session_state.mock_interview_completed = True
        st.success(
            "🎉 Congratulations! You have completed your mock interview."
        )
    else:
        st.info(
            f"Evaluate all {total} answers to complete your interview."
        )


# =====================================================
# BACK TO DASHBOARD - BOTTOM
# =====================================================

st.divider()



# =====================================================
# FOOTER
# =====================================================

st.divider()

st.caption(
    "CareerLens AI | AI-Powered Resume & Interview Preparation"
)

show_dashboard_button()