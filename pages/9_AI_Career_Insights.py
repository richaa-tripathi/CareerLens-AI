import streamlit as st
import sys
import logging
from pathlib import Path
from io import BytesIO
from html import escape

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from navigation import show_dashboard_button
from auth import get_cookie_manager, restore_login
from database import get_latest_resume, get_latest_job_description
from resume_parser import process_resume
from ai_analyzer import analyze_resume


logger = logging.getLogger(__name__)


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="AI Career Insights - CareerLens AI",
    page_icon="🤖",
    layout="wide"
)


# =====================================================
# HELPER FUNCTIONS
# =====================================================

def normalize_record(record):
    """Convert database records into dictionaries."""

    if record is None:
        return None

    try:
        return dict(record)
    except (TypeError, ValueError):
        return None


def safe_text(value, default=""):
    """Return safe non-empty text."""

    if isinstance(value, str) and value.strip():
        return value.strip()

    return default


def safe_list(value):
    """
    Accept a list of text values.
    Ignore invalid and empty entries.
    """

    if not isinstance(value, (list, tuple)):
        return []

    return [
        item.strip()
        for item in value
        if isinstance(item, str) and item.strip()
    ]


def render_result_card(item, number=None):
    """Display one result inside a consistent visual card."""

    if not isinstance(item, str) or not item.strip():
        return

    content = escape(item.strip())

    if number is not None:
        content = f"<strong>{number}.</strong> {content}"

    st.markdown(
        f'<div class="result-card">{content}</div>',
        unsafe_allow_html=True
    )


# =====================================================
# LOGIN PROTECTION
# =====================================================

cookie_manager = get_cookie_manager()

if not restore_login(cookie_manager):
    st.warning("Please login first.")
    st.switch_page("pages/0_Login.py")
    st.stop()


user_id = st.session_state.get("user_id")

if not user_id:
    st.warning("Please login again.")
    st.switch_page("pages/0_Login.py")
    st.stop()


# =====================================================
# DREAMY INDIGO BLUE - LAVENDER THEME
# =====================================================

st.markdown("""
<style>

/* OVERALL PAGE BACKGROUND */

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


/* MAIN HEADING - DREAMY INDIGO BLUE */

.insights-header {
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
    margin: 8px 0 28px 0;

    box-shadow: 0 12px 32px rgba(85,83,160,0.20);
    border: 1px solid rgba(255,255,255,0.25);
}

.insights-header::before {
    content: "";
    position: absolute;
    width: 230px;
    height: 230px;
    border-radius: 50%;
    background: rgba(255,255,255,0.12);
    right: -65px;
    top: -115px;
}

.insights-header::after {
    content: "";
    position: absolute;
    width: 150px;
    height: 150px;
    border-radius: 50%;
    background: rgba(255,255,255,0.09);
    right: 100px;
    bottom: -110px;
}

.insights-header-content {
    position: relative;
    z-index: 2;
}

.insights-header h1 {
    font-size: 36px !important;
    font-weight: 800 !important;
    line-height: 1.3 !important;
    margin: 0 0 10px 0 !important;
    padding: 0;
    color: #FFFFFF !important;
}

.insights-header p {
    color: #F8F7FF !important;
    font-size: 16px;
    margin: 0;
    max-width: 700px;
    line-height: 1.7;
}

.insights-header-tag {
    display: inline-block;
    padding: 8px 14px;
    margin-bottom: 15px;
    border-radius: 30px;
    background: rgba(255,255,255,0.16);
    color: #FFFFFF;
    border: 1px solid rgba(255,255,255,0.25);
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.2px;
}


/* SECTION HEADINGS */

.section-heading {
    color: #393B78;
    font-size: 21px;
    font-weight: 750;
    margin-top: 12px;
    margin-bottom: 14px;
}


/* INFORMATION CARDS */

.info-card {
    background: #FFFFFF;
    border: 1px solid #E0DDF3;
    border-radius: 16px;
    padding: 19px;
    min-height: 105px;
    box-shadow: 0 4px 14px rgba(85,83,160,0.07);
}

.info-label {
    color: #77789B;
    font-size: 12px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.7px;
    margin-bottom: 9px;
}

.info-value {
    color: #393B78;
    font-size: 16px;
    font-weight: 650;
    overflow-wrap: anywhere;
}


/* RESULT CARDS */

.result-card {
    background: #FFFFFF;
    border: 1px solid #E0DDF3;
    border-radius: 15px;
    padding: 17px 19px;
    margin-bottom: 12px;
    box-shadow: 0 4px 14px rgba(85,83,160,0.06);
    color: #444666;
    line-height: 1.7;
    overflow-wrap: anywhere;
}


/* PROFESSIONAL SUMMARY CARD */

.summary-card {
    background: linear-gradient(
        120deg,
        #FFFFFF 0%,
        #F0EFFB 100%
    );
    border: 1px solid #E0DDF3;
    border-radius: 18px;
    padding: 23px;
    color: #414365;
    line-height: 1.8;
    box-shadow: 0 6px 20px rgba(85,83,160,0.08);
    overflow-wrap: anywhere;
}


/* STREAMLIT METRIC CARDS */

div[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #E0DDF3;
    padding: 18px;
    border-radius: 16px;
    box-shadow: 0 4px 14px rgba(85,83,160,0.07);
}

div[data-testid="stMetricLabel"] {
    color: #66678F !important;
}

div[data-testid="stMetricValue"] {
    color: #393B78 !important;
}


/* EXPANDER */

div[data-testid="stExpander"] {
    background: #FFFFFF;
    border: 1px solid #E0DDF3;
    border-radius: 15px;
}


/* BUTTONS */

.stButton > button {
    border-radius: 11px !important;
    min-height: 45px;
    font-weight: 650 !important;

    background: linear-gradient(
        110deg,
        #686FC5 0%,
        #8588D9 55%,
        #B99AD8 100%
    ) !important;

    color: #FFFFFF !important;
    border: none !important;

    transition: all 0.2s ease-in-out;
}

.stButton > button:hover {
    background: linear-gradient(
        110deg,
        #5B62B5 0%,
        #777BCF 55%,
        #A98BCB 100%
    ) !important;

    color: #FFFFFF !important;
    transform: translateY(-2px);
    box-shadow: 0 5px 14px rgba(85,83,160,0.22);
}


/* ALERTS */

div[data-testid="stAlert"] {
    border-radius: 13px;
}


/* DIVIDERS */

hr {
    border-color: #DDD9EF !important;
}


/* RESPONSIVE DESIGN */

@media (max-width: 768px) {

    .insights-header {
        padding: 25px 22px;
        border-radius: 20px;
    }

    .insights-header h1 {
        font-size: 27px !important;
    }

    .insights-header p {
        font-size: 14px;
    }

    .section-heading {
        font-size: 19px;
    }

    .info-card {
        margin-bottom: 10px;
    }

}

</style>
""", unsafe_allow_html=True)


# =====================================================
# PAGE HEADER
# =====================================================

st.html("""
<div class="insights-header">
    <div class="insights-header-content">

        <div class="insights-header-tag">
            CAREERLENS AI | AI-POWERED CAREER ANALYSIS
        </div>

        <h1>🤖 AI Career Insights</h1>

        <p>
            Discover your strengths, identify skill gaps and get
            AI-powered recommendations for your career growth.
        </p>

    </div>
</div>
""")


# =====================================================
# LOAD SAVED INFORMATION
# =====================================================

try:

    resume = normalize_record(
        get_latest_resume(user_id)
    )

    job = normalize_record(
        get_latest_job_description(user_id)
    )

except Exception:

    logger.exception(
        "Unable to retrieve resume or job description."
    )

    st.error(
        "Unable to load your saved information. Please try again."
    )

    show_dashboard_button()
    st.stop()


if not resume:

    st.warning("📄 Please upload your resume first.")
    show_dashboard_button()
    st.stop()


if not job:

    st.warning("💼 Please save your Job Description first.")
    show_dashboard_button()
    st.stop()


# =====================================================
# RESUME AND JOB DETAILS
# =====================================================

resume_file_name = safe_text(
    resume.get("file_name"),
    "Uploaded Resume"
)

job_title = safe_text(
    job.get("job_title"),
    "Not specified"
)

company = safe_text(
    job.get("company_name"),
    "Not specified"
)

job_description = safe_text(
    job.get("description")
)


st.markdown(
    '<div class="section-heading">'
    '📌 Analysis Overview'
    '</div>',
    unsafe_allow_html=True
)


col1, col2, col3 = st.columns(3)


with col1:

    st.markdown(f"""
    <div class="info-card">
        <div class="info-label">📄 Resume</div>
        <div class="info-value">
            {escape(resume_file_name)}
        </div>
    </div>
    """, unsafe_allow_html=True)


with col2:

    st.markdown(f"""
    <div class="info-card">
        <div class="info-label">💼 Target Job</div>
        <div class="info-value">
            {escape(job_title)}
        </div>
    </div>
    """, unsafe_allow_html=True)


with col3:

    st.markdown(f"""
    <div class="info-card">
        <div class="info-label">🏢 Company</div>
        <div class="info-value">
            {escape(company)}
        </div>
    </div>
    """, unsafe_allow_html=True)


st.write("")


# =====================================================
# MANAGE PREVIOUS AI RESULT
# =====================================================

analysis_context = (
    str(resume.get("id", resume_file_name)),
    str(job.get("id", job_title))
)

if (
    st.session_state.get("ai_insights_context")
    != analysis_context
):

    st.session_state.pop(
        "ai_career_insights",
        None
    )

    st.session_state["ai_insights_context"] = (
        analysis_context
    )


# =====================================================
# GENERATE AI INSIGHTS
# =====================================================

st.markdown(
    '<div class="section-heading">'
    '✨ AI-Powered Analysis'
    '</div>',
    unsafe_allow_html=True
)


st.write(
    "Generate a personalized analysis of your resume "
    "based on your saved job description."
)


if st.button(
    "✨ Generate AI Career Insights",
    type="primary",
    use_container_width=True
):

    file_data = resume.get("file_data")

    if not isinstance(
        file_data,
        (bytes, bytearray, memoryview)
    ) or not file_data:

        st.error(
            "The saved resume file is unavailable. "
            "Please upload your resume again."
        )

    elif not job_description:

        st.error(
            "The saved Job Description is empty. "
            "Please update it first."
        )

    else:

        try:

            with st.spinner(
                "🤖 AI is analyzing your resume..."
            ):

                resume_result = process_resume(
                    BytesIO(bytes(file_data))
                )

                if not isinstance(resume_result, dict):

                    raise ValueError(
                        "Unexpected resume processing result."
                    )

                resume_text = safe_text(
                    resume_result.get("resume_text")
                )

                if not resume_text:

                    raise ValueError(
                        "No readable text found in the resume."
                    )

                ai_result = analyze_resume(
                    resume_text,
                    job_description
                )

                if not isinstance(ai_result, dict):

                    raise ValueError(
                        "AI returned an unexpected response format."
                    )

                if ai_result.get("error"):

                    raise ValueError(
                        "AI analysis could not be completed."
                    )

                summary = safe_text(
                    ai_result.get("summary")
                )

                strengths = safe_list(
                    ai_result.get("strengths")
                )

                weaknesses = safe_list(
                    ai_result.get("weaknesses")
                )

                suggestions = safe_list(
                    ai_result.get("suggestions")
                )

                questions = safe_list(
                    ai_result.get("interview_questions")
                )

                action_plan = safe_list(
                    ai_result.get("action_plan")
                )

                if not any([
                    summary,
                    strengths,
                    weaknesses,
                    suggestions,
                    questions,
                    action_plan
                ]):

                    raise ValueError(
                        "AI did not return usable analysis."
                    )

                st.session_state["ai_career_insights"] = {
                    "summary": summary,
                    "strengths": strengths,
                    "weaknesses": weaknesses,
                    "suggestions": suggestions,
                    "interview_questions": questions,
                    "action_plan": action_plan
                }

                st.success(
                    "AI Career Insights generated successfully!"
                )

        except Exception:

            logger.exception(
                "AI Career Insights generation failed."
            )

            st.error(
                "Unable to generate AI insights. "
                "Please check your API configuration and try again."
            )


# =====================================================
# DISPLAY AI RESULTS
# =====================================================

ai_result = st.session_state.get(
    "ai_career_insights"
)


if isinstance(ai_result, dict):

    st.divider()

    # -------------------------------------------------
    # PROFESSIONAL SUMMARY
    # -------------------------------------------------

    st.markdown(
        '<div class="section-heading">'
        '📝 Professional Summary'
        '</div>',
        unsafe_allow_html=True
    )

    summary = safe_text(
        ai_result.get("summary"),
        "No professional summary available."
    )

    st.markdown(
        f'<div class="summary-card">'
        f'{escape(summary)}'
        f'</div>',
        unsafe_allow_html=True
    )

    st.write("")

    # -------------------------------------------------
    # STRENGTHS AND WEAKNESSES
    # -------------------------------------------------

    st.markdown(
        '<div class="section-heading">'
        '📊 Career Assessment'
        '</div>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)


    with col1:

        st.subheader("💪 Your Strengths")

        strengths = safe_list(
            ai_result.get("strengths")
        )

        if strengths:

            for item in strengths:
                render_result_card(f"🟢 {item}")

        else:

            st.info("No strengths available.")


    with col2:

        st.subheader("⚠️ Areas to Improve")

        weaknesses = safe_list(
            ai_result.get("weaknesses")
        )

        if weaknesses:

            for item in weaknesses:
                render_result_card(f"🟠 {item}")

        else:

            st.info("No improvement areas available.")


    st.divider()

    # -------------------------------------------------
    # IMPROVEMENT SUGGESTIONS
    # -------------------------------------------------

    st.markdown(
        '<div class="section-heading">'
        '💡 Improvement Suggestions'
        '</div>',
        unsafe_allow_html=True
    )

    suggestions = safe_list(
        ai_result.get("suggestions")
    )

    if suggestions:

        for index, suggestion in enumerate(
            suggestions,
            start=1
        ):

            render_result_card(
                suggestion,
                index
            )

    else:

        st.info("No improvement suggestions available.")


    st.divider()

    # -------------------------------------------------
    # INTERVIEW QUESTIONS
    # -------------------------------------------------

    st.markdown(
        '<div class="section-heading">'
        '🎤 Suggested Interview Questions'
        '</div>',
        unsafe_allow_html=True
    )

    questions = safe_list(
        ai_result.get("interview_questions")
    )

    if questions:

        for index, question in enumerate(
            questions,
            start=1
        ):

            render_result_card(
                question,
                index
            )

    else:

        st.info("No interview questions available.")


    st.divider()

    # -------------------------------------------------
    # ACTION PLAN
    # -------------------------------------------------

    st.markdown(
        '<div class="section-heading">'
        '🚀 Recommended Action Plan'
        '</div>',
        unsafe_allow_html=True
    )

    action_plan = safe_list(
        ai_result.get("action_plan")
    )

    if action_plan:

        for index, action in enumerate(
            action_plan,
            start=1
        ):

            render_result_card(
                action,
                index
            )

    else:

        st.info("No action plan available.")


else:

    st.info(
        "Your AI analysis will appear here. "
        "Click the Generate AI Career Insights button to begin."
    )


# =====================================================
# FOOTER
# =====================================================

st.divider()

st.caption(
    "CareerLens AI | AI Career Insights"
)

st.divider()

show_dashboard_button()