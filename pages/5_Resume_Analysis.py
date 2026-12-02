import streamlit as st
import sys
import logging
from pathlib import Path
from io import BytesIO

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from navigation import show_dashboard_button
from resume_parser import process_resume
from jd_processor import process_job_description
from matcher import analyze_match

from database import (
    get_latest_resume,
    get_latest_job_description,
    save_analysis,
    get_latest_analysis
)

from auth import get_cookie_manager, restore_login


logger = logging.getLogger(__name__)


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Resume Analysis - CareerLens AI",
    page_icon="🔍",
    layout="wide"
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
    st.error("User session not found. Please login again.")
    st.switch_page("pages/0_Login.py")
    st.stop()


# =====================================================
# DREAMY INDIGO STYLING
# =====================================================

st.markdown("""
<style>

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1250px;
    }

    /* HERO */

    .analysis-hero {
        background: linear-gradient(
            120deg,
            #777BCB,
            #9292DB,
            #C69BD7
        );
        padding: 32px 35px;
        border-radius: 22px;
        margin: 5px 0 27px 0;
        box-shadow: 0 8px 25px rgba(105, 100, 180, 0.16);
    }

    .analysis-hero-tag {
        display: inline-block;
        background: rgba(255,255,255,0.18);
        border: 1px solid rgba(255,255,255,0.3);
        color: white;
        padding: 5px 12px;
        border-radius: 20px;
        font-size: 12px;
        margin-bottom: 12px;
    }

    .analysis-hero-title {
        color: white;
        font-size: 31px;
        font-weight: 750;
        margin-bottom: 9px;
    }

    .analysis-hero-description {
        color: white;
        font-size: 15px;
        line-height: 1.7;
        margin: 0;
        max-width: 800px;
    }


    /* SECTION HEADINGS */

    .analysis-section-title {
        color: #55558F;
        font-size: 21px;
        font-weight: 750;
        margin: 10px 0 5px 0;
    }

    .analysis-section-subtitle {
        color: #8585A3;
        font-size: 13px;
        margin-bottom: 15px;
    }


    /* NATIVE STREAMLIT CONTAINERS */

    div[data-testid="stVerticalBlockBorderWrapper"] {
        border-color: #DEDCF4;
        border-radius: 16px;
        background: linear-gradient(
            145deg,
            #FAF9FF,
            #F2F0FC
        );
    }


    /* METRICS */

    div[data-testid="stMetric"] {
        background: linear-gradient(
            135deg,
            #F4F2FF,
            #ECEBFA
        );
        border: 1px solid #DEDCF4;
        padding: 18px;
        border-radius: 15px;
    }

    div[data-testid="stMetricLabel"] {
        color: #66668F;
        font-weight: 650;
    }

    div[data-testid="stMetricValue"] {
        color: #6265B5;
        font-weight: 750;
    }


    /* INPUT AND BUTTONS */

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
        border: none;
        color: white;
    }


    /* PROGRESS */

    div[data-testid="stProgressBar"] > div {
        background-color: #E8E6F7;
        border-radius: 20px;
    }

    div[data-testid="stProgressBar"] > div > div {
        background: linear-gradient(
            90deg,
            #8588D9,
            #C69BD7
        );
        border-radius: 20px;
    }


    /* FOOTER */

    .analysis-footer {
        text-align: center;
        color: #8989A5;
        font-size: 12px;
        padding: 14px;
        line-height: 1.8;
    }


    @media (max-width: 768px) {

        .block-container {
            padding-top: 1rem;
        }

        .analysis-hero {
            padding: 24px 20px;
            border-radius: 17px;
        }

        .analysis-hero-title {
            font-size: 25px;
        }

    }

</style>
""", unsafe_allow_html=True)


# =====================================================
# HELPER FUNCTIONS
# =====================================================

def normalize_record(record):
    """Convert database records into dictionaries safely."""

    if record is None:
        return None

    try:
        return dict(record)
    except (TypeError, ValueError):
        return None


def safe_skill_list(value):
    """Return a clean list of skill names."""

    if not isinstance(value, (list, tuple)):
        return []

    return [
        str(skill).strip()
        for skill in value
        if skill and str(skill).strip()
    ]


def safe_semantic_matches(value):
    """Validate semantic match records before displaying them."""

    if not isinstance(value, (list, tuple)):
        return []

    valid_matches = []

    for item in value:

        if not isinstance(item, dict):
            continue

        resume_skill = item.get("resume_skill")
        required_skill = item.get("required_skill")
        similarity = item.get("similarity")

        if not resume_skill or not required_skill:
            continue

        try:
            similarity = float(similarity)
        except (TypeError, ValueError):
            continue

        if not 0 <= similarity <= 100:
            continue

        valid_matches.append({
            "resume_skill": str(resume_skill),
            "required_skill": str(required_skill),
            "similarity": similarity
        })

    return valid_matches


def get_safe_score(value):

    try:
        score = float(value)
    except (TypeError, ValueError):
        return 0.0

    return max(0.0, min(100.0, score))


# =====================================================
# PAGE HEADER
# =====================================================

st.markdown("""
<div class="analysis-hero">
    <div class="analysis-hero-tag">
        CAREERLENS AI • INTELLIGENT ANALYSIS
    </div>
    <div class="analysis-hero-title">
        🔍 Resume Analysis
    </div>
    <p class="analysis-hero-description">
        Discover how well your resume matches your target job.
        CareerLens AI identifies your skills, highlights gaps
        and helps you understand your career readiness.
    </p>
</div>
""", unsafe_allow_html=True)


# =====================================================
# LOAD SAVED RESUME AND JOB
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
        "Unable to load resume or job description."
    )

    st.error(
        "Unable to load your saved information. Please try again."
    )

    st.stop()


# =====================================================
# CHECK REQUIRED DATA
# =====================================================

if not resume:

    st.warning("📄 Please upload your resume first.")
    st.stop()


if not job:

    st.warning("💼 Please save your Job Description first.")
    st.stop()


if not resume.get("file_data"):

    st.error(
        "Your saved resume file is unavailable. "
        "Please upload your resume again."
    )

    st.stop()


if not job.get("description") or not str(
    job.get("description")
).strip():

    st.error(
        "Your saved Job Description is empty. "
        "Please update it before analysis."
    )

    st.stop()


# =====================================================
# PREVENT STALE RESULTS
# =====================================================

current_analysis_context = (
    resume.get("id"),
    job.get("id")
)

previous_context = st.session_state.get(
    "analysis_context"
)

if previous_context != current_analysis_context:

    st.session_state["analysis_completed"] = False

    st.session_state.pop("match_result", None)
    st.session_state.pop("resume_skills", None)
    st.session_state.pop("jd_skills", None)
    st.session_state.pop("resume_text", None)
    st.session_state.pop("analysis_id", None)

    st.session_state["analysis_context"] = (
        current_analysis_context
    )


# =====================================================
# RESUME AND JOB INFORMATION
# =====================================================

st.markdown(
    '<div class="analysis-section-title">'
    '📋 Your Analysis Overview'
    '</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="analysis-section-subtitle">'
    'Your saved resume and target job are ready for analysis.'
    '</div>',
    unsafe_allow_html=True
)


resume_name = str(
    resume.get("file_name") or "Resume"
)

job_title = str(
    job.get("job_title") or "Target Job"
)

company_name = str(
    job.get("company_name") or "Not specified"
)


col1, col2, col3 = st.columns(3)

with col1:

    with st.container(border=True):
        st.subheader("📄 Your Resume")
        st.write(resume_name)
        st.caption("Uploaded resume document")

with col2:

    with st.container(border=True):
        st.subheader("🎯 Target Job")
        st.write(job_title)
        st.caption("Selected job role")

with col3:

    with st.container(border=True):
        st.subheader("🏢 Company")
        st.write(company_name)
        st.caption("Target organization")


st.write("")


# =====================================================
# START ANALYSIS
# =====================================================

st.markdown(
    '<div class="analysis-section-title">'
    '🚀 Analyze Your Resume'
    '</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="analysis-section-subtitle">'
    'Compare your resume skills with the requirements '
    'of your target job.'
    '</div>',
    unsafe_allow_html=True
)


if st.button(
    "🚀 Start Resume Analysis",
    type="primary",
    use_container_width=True,
    key="start_resume_analysis_button"
):

    # Clear previous displayed results before a new analysis.

    st.session_state["analysis_completed"] = False

    st.session_state.pop("match_result", None)
    st.session_state.pop("resume_skills", None)
    st.session_state.pop("jd_skills", None)
    st.session_state.pop("resume_text", None)
    st.session_state.pop("analysis_id", None)

    with st.spinner("Analyzing your resume..."):

        try:

            # -----------------------------------------
            # STEP 1: PROCESS RESUME
            # -----------------------------------------

            resume_file = BytesIO(
                bytes(resume["file_data"])
            )

            resume_result = process_resume(resume_file)

            if not isinstance(resume_result, dict):

                st.error(
                    "Resume processing returned an invalid result."
                )

                st.stop()


            resume_text = resume_result.get(
                "resume_text", ""
            )

            if not resume_text:

                st.error(
                    "Could not extract text from your PDF. "
                    "Please upload a text-based PDF."
                )

                st.stop()


            resume_skills = safe_skill_list(
                resume_result.get("resume_skills", [])
            )


            # -----------------------------------------
            # STEP 2: PROCESS JOB DESCRIPTION
            # -----------------------------------------

            jd_result = process_job_description(
                job["description"]
            )

            if not isinstance(jd_result, dict):

                st.error(
                    "Job Description processing returned "
                    "an invalid result."
                )

                st.stop()


            jd_skills = safe_skill_list(
                jd_result.get("jd_skills", [])
            )


            if not jd_skills:

                st.warning(
                    "No supported technical skills were detected "
                    "in the Job Description. Please check your JD."
                )

                st.stop()


            if not resume_skills:

                st.warning(
                    "No supported technical skills were detected "
                    "in your resume. Please check your resume content."
                )

                st.stop()


            # -----------------------------------------
            # STEP 3: MATCH SKILLS
            # -----------------------------------------

            match_result = analyze_match(
                resume_skills,
                jd_skills
            )

            if not isinstance(match_result, dict):

                st.error(
                    "Skill matching returned an invalid result."
                )

                st.stop()


            required_keys = [
                "match_score",
                "matching_skills",
                "missing_skills"
            ]

            if not all(
                key in match_result
                for key in required_keys
            ):

                st.error(
                    "The matching result is incomplete. "
                    "Please try again."
                )

                st.stop()


            match_score = get_safe_score(
                match_result["match_score"]
            )

            matching_skills = safe_skill_list(
                match_result["matching_skills"]
            )

            missing_skills = safe_skill_list(
                match_result["missing_skills"]
            )

            semantic_matches = safe_semantic_matches(
                match_result.get("semantic_matches", [])
            )


            # -----------------------------------------
            # STEP 4: PREPARE RESULT
            # -----------------------------------------

            match_result["match_score"] = match_score

            match_result["matching_skills"] = (
                matching_skills
            )

            match_result["missing_skills"] = (
                missing_skills
            )

            match_result["semantic_matches"] = (
                semantic_matches
            )


            # -----------------------------------------
            # STEP 5: SAVE RESULT IN DATABASE
            # -----------------------------------------

            analysis_id = save_analysis(
                user_id,
                resume["id"],
                job["id"],
                match_score,
                matching_skills,
                missing_skills,
                semantic_matches
            )


            # -----------------------------------------
            # STEP 6: SAVE RESULT IN SESSION
            # -----------------------------------------

            st.session_state["resume_text"] = resume_text

            st.session_state["resume_skills"] = (
                resume_skills
            )

            st.session_state["jd_skills"] = jd_skills

            st.session_state["match_result"] = match_result

            st.session_state["analysis_completed"] = True

            st.session_state["analysis_id"] = analysis_id

            st.session_state["analysis_context"] = (
                current_analysis_context
            )

            st.success(
                "Analysis saved successfully!"
            )


        except Exception:

            logger.exception(
                "Resume analysis failed."
            )

            st.error(
                "Resume analysis could not be completed. "
                "Please check your saved files and try again."
            )


# =====================================================
# DISPLAY ANALYSIS RESULTS
# =====================================================

if st.session_state.get("analysis_completed", False):

    st.divider()

    st.markdown(
        '<div class="analysis-section-title">'
        '🎉 Resume Analysis Results'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="analysis-section-subtitle">'
        'Here is a breakdown of your resume and job skill comparison.'
        '</div>',
        unsafe_allow_html=True
    )


    resume_skills = safe_skill_list(
        st.session_state.get("resume_skills", [])
    )

    jd_skills = safe_skill_list(
        st.session_state.get("jd_skills", [])
    )

    match_result = st.session_state.get(
        "match_result", {}
    )

    if not isinstance(match_result, dict):
        match_result = {}


    # -----------------------------------------
    # SKILL METRICS
    # -----------------------------------------

    col1, col2 = st.columns(2)

    with col1:

        st.metric(
            "📄 Extracted Resume Skills",
            len(resume_skills)
        )

    with col2:

        st.metric(
            "💼 Required Job Skills",
            len(jd_skills)
        )


    st.divider()


    # -----------------------------------------
    # MATCH SCORE
    # -----------------------------------------

    score = get_safe_score(
        match_result.get("match_score", 0)
    )

    st.subheader("📊 Your Resume Match Score")

    score_col1, score_col2, score_col3 = st.columns(
        [1, 2, 1]
    )

    with score_col2:

        st.metric(
            "Resume Compatibility",
            f"{score:.1f}%"
        )

        st.progress(int(round(score)))

        if score >= 75:
            st.success("Strong match with your target job.")

        elif score >= 50:
            st.info("Moderate match. Some skills can be improved.")

        else:
            st.warning("Your resume needs improvement for this role.")


    # -----------------------------------------
    # SKILL COMPARISON
    # -----------------------------------------

    st.divider()

    st.markdown(
        '<div class="analysis-section-title">'
        '🧩 Skill Comparison'
        '</div>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)


    matching_skills = safe_skill_list(
        match_result.get("matching_skills", [])
    )

    missing_skills = safe_skill_list(
        match_result.get("missing_skills", [])
    )


    with col1:

        with st.container(border=True):

            st.subheader("✅ Matching Skills")

            st.caption(
                "Skills found in your resume and required by the job."
            )

            if matching_skills:

                for skill in matching_skills:
                    st.success(skill)

            else:

                st.info("No matching skills found.")


    with col2:

        with st.container(border=True):

            st.subheader("⚠️ Missing Skills")

            st.caption(
                "Required skills not detected in your resume."
            )

            if missing_skills:

                for skill in missing_skills:
                    st.warning(skill)

            else:

                st.success("No missing skills found!")


    # -----------------------------------------
    # SEMANTIC MATCHES
    # -----------------------------------------

    st.divider()

    st.markdown(
        '<div class="analysis-section-title">'
        '🧠 Semantic Skill Matches'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="analysis-section-subtitle">'
        'Related skills identified through semantic similarity.'
        '</div>',
        unsafe_allow_html=True
    )

    semantic_matches = safe_semantic_matches(
        match_result.get("semantic_matches", [])
    )

    if semantic_matches:

        for item in semantic_matches:

            resume_skill = item["resume_skill"]
            required_skill = item["required_skill"]
            similarity = item["similarity"]

            with st.container(border=True):

                st.write(
                    f"**{resume_skill}**  →  **{required_skill}**"
                )

                st.progress(int(round(similarity)))

                st.caption(
                    f"Similarity: {similarity:.1f}%"
                )

    else:

        st.info("No semantic matches detected.")


    # -----------------------------------------
    # SCORE EXPLANATION
    # -----------------------------------------

    st.divider()

    st.markdown(
        '<div class="analysis-section-title">'
        '📊 Match Score Explanation'
        '</div>',
        unsafe_allow_html=True
    )

    explanation = match_result.get(
        "score_explanation",
        "Your match score is based on the skills detected "
        "in your resume and the skills required by the "
        "job description."
    )

    st.info(str(explanation))


# =====================================================
# PREVIOUS SAVED ANALYSIS
# =====================================================

st.divider()

st.markdown(
    '<div class="analysis-section-title">'
    '📚 Previous Saved Analysis'
    '</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="analysis-section-subtitle">'
    'Your latest analysis saved in your account.'
    '</div>',
    unsafe_allow_html=True
)


try:

    previous_analysis = normalize_record(
        get_latest_analysis(user_id)
    )

except Exception:

    logger.exception(
        "Unable to retrieve previous analysis."
    )

    previous_analysis = None

    st.warning(
        "Previous analysis history is temporarily unavailable."
    )


if previous_analysis:

    previous_score = get_safe_score(
        previous_analysis.get("match_score", 0)
    )

    previous_date = previous_analysis.get(
        "analyzed_at",
        "Date not available"
    )

    prev_job_title = str(
        previous_analysis.get(
            "job_title"
        ) or "Not specified"
    )


    col1, col2 = st.columns(2)

    with col1:

        st.metric(
            "Latest Match Score",
            f"{previous_score:.1f}%"
        )

    with col2:

        st.metric(
            "Analysis Date",
            str(previous_date)
        )


    with st.container(border=True):

        st.subheader("🎯 Previously Analyzed Job")
        st.write(prev_job_title)

else:

    st.info("No previous analysis found.")


# =====================================================
# FOOTER
# =====================================================

st.divider()

st.markdown("""
<div class="analysis-footer">
    <b>CareerLens AI</b> | Resume Analysis Engine
    <br>
    Extract • Compare • Analyze • Improve
</div>
""", unsafe_allow_html=True)


# =====================================================
# BACK TO DASHBOARD
# =====================================================

st.divider()

show_dashboard_button()