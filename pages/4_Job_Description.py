import streamlit as st
import sys
import logging
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from database import (
    save_job_description,
    get_latest_job_description
)
from navigation import show_dashboard_button
from auth import get_cookie_manager, restore_login


logger = logging.getLogger(__name__)


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Job Description - CareerLens AI",
    page_icon="💼",
    layout="wide"
)


# =====================================================
# LOGIN CHECK
# =====================================================

cookie_manager = get_cookie_manager()

if not restore_login(cookie_manager):
    st.warning("Please login first.")
    st.switch_page("pages/0_Login.py")
    st.stop()

if not st.session_state.get("logged_in", False):
    st.warning("Please login first.")
    st.switch_page("pages/0_Login.py")
    st.stop()

user_id = st.session_state.get("user_id")

if not user_id:
    st.error("User session not found. Please login again.")
    st.switch_page("pages/0_Login.py")
    st.stop()


# =====================================================
# INITIALIZE INPUT STATE
# =====================================================

st.session_state.setdefault(
    "job_title_input",
    st.session_state.get("job_title", "")
)

st.session_state.setdefault(
    "company_name_input",
    st.session_state.get("company_name", "")
)

st.session_state.setdefault(
    "job_description_input",
    st.session_state.get("job_description", "")
)


# =====================================================
# DREAMY INDIGO THEME
# =====================================================

st.markdown("""
<style>

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1250px;
    }

    /* HERO */

    .job-hero {
        background: linear-gradient(
            120deg,
            #777BCB,
            #9292DB,
            #C69BD7
        );
        padding: 32px 35px;
        border-radius: 22px;
        margin-bottom: 25px;
        box-shadow: 0 8px 24px rgba(105, 100, 180, 0.16);
    }

    .job-hero-title {
        color: white;
        font-size: 31px;
        font-weight: 750;
        margin-bottom: 10px;
    }

    .job-hero-description {
        color: white;
        font-size: 15px;
        line-height: 1.7;
        margin: 0;
    }

    .job-hero-tag {
        display: inline-block;
        color: white;
        background: rgba(255,255,255,0.18);
        border: 1px solid rgba(255,255,255,0.3);
        padding: 5px 12px;
        border-radius: 20px;
        font-size: 12px;
        margin-bottom: 12px;
    }


    /* SECTION HEADINGS */

    .section-heading {
        color: #55558F;
        font-size: 21px;
        font-weight: 750;
        margin: 12px 0 5px 0;
    }

    .section-description {
        color: #8585A3;
        font-size: 13px;
        margin-bottom: 15px;
    }


    /* INFORMATION CARDS */

    .info-card {
        background: linear-gradient(
            145deg,
            #F7F5FF,
            #ECEBFA
        );
        border: 1px solid #DEDCF4;
        border-radius: 16px;
        padding: 20px;
        min-height: 155px;
        margin-bottom: 10px;
    }

    .info-card-title {
        color: #55558F;
        font-size: 16px;
        font-weight: 700;
        margin-bottom: 10px;
    }

    .info-card-description {
        color: #777995;
        font-size: 13px;
        line-height: 1.6;
    }


    /* SAVED JOB */

    .saved-job-box {
        background: linear-gradient(
            135deg,
            #F0F5FF,
            #F5F0FF
        );
        border: 1px solid #D8D8F1;
        border-radius: 16px;
        padding: 18px;
        margin: 10px 0;
    }


    /* INPUTS */

    div[data-testid="stTextInput"] input,
    div[data-testid="stTextArea"] textarea {
        border-radius: 10px;
        border-color: #D9D7EC;
    }

    div[data-testid="stTextInput"] label,
    div[data-testid="stTextArea"] label {
        color: #505184;
        font-weight: 650;
    }

    div[data-testid="stTextInput"] input:focus,
    div[data-testid="stTextArea"] textarea:focus {
        border-color: #9693D8;
        box-shadow: 0 0 0 1px #9693D8;
    }


    /* BUTTONS */

    div.stButton > button {
        border-radius: 11px;
        min-height: 44px;
        font-weight: 650;
        transition: 0.2s ease;
    }

    div.stButton > button[kind="primary"] {
        background: linear-gradient(
            110deg,
            #8588D9,
            #A99BE6
        );
        border: none;
        color: white;
    }

    div.stButton > button[kind="primary"]:hover {
        background: linear-gradient(
            110deg,
            #7478CB,
            #9689D9
        );
        color: white;
        border: none;
    }


    /* FOOTER */

    .job-footer {
        text-align: center;
        color: #8989A5;
        font-size: 12px;
        padding: 14px;
        line-height: 1.8;
    }

    @media (max-width: 768px) {

        .job-hero {
            padding: 23px 20px;
        }

        .job-hero-title {
            font-size: 25px;
        }

        .info-card {
            min-height: 125px;
        }
    }

</style>
""", unsafe_allow_html=True)


# =====================================================
# PAGE HEADER
# =====================================================

st.markdown("""
<div class="job-hero">
    <div class="job-hero-tag">
        CAREERLENS AI • JOB MATCHING
    </div>
    <div class="job-hero-title">
        💼 Job Description
    </div>
    <p class="job-hero-description">
        Tell CareerLens AI about your dream job.
        Add your target role, company details and job requirements
        to discover how well your resume matches the opportunity.
    </p>
</div>
""", unsafe_allow_html=True)


# =====================================================
# INFORMATION CARDS
# =====================================================

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    <div class="info-card">
        <div class="info-card-title">🎯 Target Role</div>
        <div class="info-card-description">
            Define the job title you want to apply for
            and set your career direction.
        </div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="info-card">
        <div class="info-card-title">🏢 Company Details</div>
        <div class="info-card-description">
            Add the company name to organize and
            personalize your job analysis.
        </div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="info-card">
        <div class="info-card-title">📋 Job Requirements</div>
        <div class="info-card-description">
            Share the job description to identify
            important skills and qualifications.
        </div>
    </div>
    """, unsafe_allow_html=True)


st.write("")


# =====================================================
# LOAD SAVED JOB
# =====================================================

st.markdown(
    '<div class="section-heading">📂 Your Saved Job</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-description">'
    'Continue working with a job description saved earlier.'
    '</div>',
    unsafe_allow_html=True
)

saved_job = None

try:
    saved_job = get_latest_job_description(user_id)

    if saved_job:
        saved_job = dict(saved_job)

except Exception:
    logger.exception("Unable to retrieve saved job description.")
    st.error("Unable to retrieve your saved job details right now.")


if saved_job:

    st.info(
        "✅ A previously saved Job Description is available."
    )

    st.markdown(
        f"**Job Title:** {saved_job.get('job_title') or 'Untitled Job'}"
    )

    st.markdown(
        f"**Company:** {saved_job.get('company_name') or 'Not specified'}"
    )

    if st.button(
        "📂 Use Saved Job Description",
        use_container_width=True,
        key="use_saved_job_button"
    ):

        st.session_state["job_title_input"] = (
            saved_job.get("job_title") or ""
        )

        st.session_state["company_name_input"] = (
            saved_job.get("company_name") or ""
        )

        st.session_state["job_description_input"] = (
            saved_job.get("description") or ""
        )

        st.session_state["job_title"] = (
            saved_job.get("job_title") or ""
        )

        st.session_state["company_name"] = (
            saved_job.get("company_name") or ""
        )

        st.session_state["job_description"] = (
            saved_job.get("description") or ""
        )

        st.success("Saved Job Description loaded successfully!")
        st.rerun()

else:

    st.info(
        "No saved Job Description found. Add your target job details below."
    )


st.write("")


# =====================================================
# JOB DETAILS INPUT
# =====================================================

st.markdown(
    '<div class="section-heading">✍️ Enter Your Target Job Details</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-description">'
    'Complete the information below to begin your personalized job analysis.'
    '</div>',
    unsafe_allow_html=True
)


job_title = st.text_input(
    "Job Title *",
    placeholder="Example: Python Developer",
    max_chars=150,
    key="job_title_input"
)


company_name = st.text_input(
    "Company Name (Optional)",
    placeholder="Example: Google",
    max_chars=150,
    key="company_name_input"
)


job_description = st.text_area(
    "Paste Job Description *",
    height=270,
    placeholder=(
        "Paste the complete job description here...\n\n"
        "Include required skills, qualifications, responsibilities "
        "and experience."
    ),
    key="job_description_input"
)


st.caption(
    f"📝 Description length: {len(job_description):,} characters"
)

st.info(
    "💡 Tip: Include required skills, responsibilities, "
    "qualifications and experience for better job matching."
)


# =====================================================
# SAVE JOB DESCRIPTION
# =====================================================

st.write("")

if st.button(
    "💾 Save Job Description",
    type="primary",
    use_container_width=True,
    key="save_job_description_button"
):

    cleaned_title = job_title.strip()
    cleaned_company = company_name.strip()
    cleaned_description = job_description.strip()

    if not cleaned_title:

        st.error("Please enter the Job Title.")

    elif not cleaned_description:

        st.error("Please paste the Job Description.")

    else:

        try:

            job_id = save_job_description(
                user_id,
                cleaned_title,
                cleaned_company,
                cleaned_description
            )

            st.session_state["job_id"] = job_id
            st.session_state["job_title"] = cleaned_title
            st.session_state["company_name"] = cleaned_company
            st.session_state["job_description"] = cleaned_description

            st.success(
                "🎉 Job Description saved successfully!"
            )

        except Exception:

            logger.exception(
                "Unable to save job description."
            )

            st.error(
                "Could not save Job Description. Please try again."
            )


# =====================================================
# FOOTER
# =====================================================

st.divider()

st.markdown("""
<div class="job-footer">
    <b>CareerLens AI</b> | Intelligent Resume & Job Matching System
    <br>
    Discover • Match • Improve • Grow
</div>
""", unsafe_allow_html=True)


# =====================================================
# BACK TO DASHBOARD
# =====================================================

st.divider()

show_dashboard_button()