import streamlit as st
import sys
import json
import logging
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from navigation import show_dashboard_button
from auth import get_cookie_manager, restore_login
from database import get_latest_analysis


logger = logging.getLogger(__name__)


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Job Match Score - CareerLens AI",
    page_icon="📊",
    layout="wide"
)


# =====================================================
# DREAMY INDIGO BLUE - LAVENDER THEME
# =====================================================

st.markdown("""
<style>

/* MAIN BACKGROUND */

.stApp {
    background: linear-gradient(
        135deg,
        #F3F2FC 0%,
        #EAE8F8 50%,
        #F5F0FA 100%
    );
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1250px;
}

/* GENERAL TEXT */

h1, h2, h3 {
    color: #393B78 !important;
}

p, li, label {
    color: #454663;
}

[data-testid="stCaptionContainer"] p {
    color: #77779B !important;
}

/* METRIC CARDS */

div[data-testid="stMetric"] {
    background: rgba(255,255,255,0.82);
    border: 1px solid #E0DDF3;
    border-radius: 18px;
    padding: 20px;
    box-shadow: 0 5px 18px rgba(85,83,160,0.07);
    transition: all 0.25s ease;
}

div[data-testid="stMetric"]:hover {
    transform: translateY(-3px);
    box-shadow: 0 9px 22px rgba(85,83,160,0.12);
}

div[data-testid="stMetricLabel"] {
    color: #7776BD !important;
}

div[data-testid="stMetricValue"] {
    color: #393B78 !important;
    font-weight: 750;
}

/* CONTAINERS */

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255,255,255,0.72);
    border: 1px solid #E0DDF3;
    border-radius: 18px;
    box-shadow: 0 5px 18px rgba(85,83,160,0.06);
}

/* PROGRESS BARS */

div[data-testid="stProgressBar"] {
    background: #E5E2F5;
    border-radius: 20px;
    overflow: hidden;
}

div[data-testid="stProgressBar"] > div > div {
    background: linear-gradient(
        90deg,
        #686FC5 0%,
        #8588D9 55%,
        #B99AD8 100%
    );
    border-radius: 20px;
}

/* ALERTS */

div[data-testid="stAlert"] {
    border-radius: 14px;
}

/* BUTTONS */

.stButton > button {
    background: linear-gradient(
        110deg,
        #686FC5 0%,
        #8588D9 55%,
        #B99AD8 100%
    ) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    font-weight: 650 !important;
    transition: all 0.25s ease;
}

.stButton > button:hover {
    background: linear-gradient(
        110deg,
        #5B62B5 0%,
        #777BCF 55%,
        #A98BCB 100%
    ) !important;
    color: white !important;
    border: none !important;
    box-shadow: 0 5px 14px rgba(85,83,160,0.18);
}

/* DIVIDER */

hr {
    border-color: #DCD9EF !important;
}

/* MAIN HERO HEADER */

.match-hero {
    position: relative;
    overflow: hidden;
    padding: 36px 40px;
    margin: 8px 0 30px 0;
    border-radius: 24px;
    background: linear-gradient(
        110deg,
        #686FC5 0%,
        #8588D9 55%,
        #B99AD8 100%
    );
    box-shadow: 0 12px 30px rgba(85,83,160,0.17);
}

.match-hero::before {
    content: "";
    position: absolute;
    width: 230px;
    height: 230px;
    border-radius: 50%;
    background: rgba(255,255,255,0.10);
    right: 55px;
    top: -125px;
}

.match-hero::after {
    content: "";
    position: absolute;
    width: 170px;
    height: 170px;
    border-radius: 50%;
    background: rgba(255,255,255,0.09);
    right: -35px;
    bottom: -105px;
}

.match-hero-content {
    position: relative;
    z-index: 1;
}

.match-hero h1 {
    color: #FFFFFF !important;
    font-size: 35px !important;
    font-weight: 750 !important;
    margin: 0 0 10px 0 !important;
    padding: 0 !important;
}

.match-hero p {
    color: rgba(255,255,255,0.93) !important;
    font-size: 15px !important;
    margin: 0 !important;
    max-width: 700px;
    line-height: 1.7;
}

.match-hero-tag {
    display: inline-block;
    padding: 6px 13px;
    margin-bottom: 15px;
    border-radius: 20px;
    background: rgba(255,255,255,0.17);
    color: #FFFFFF;
    font-size: 11px;
    font-weight: 650;
    letter-spacing: 1px;
}

/* RESPONSIVE DESIGN */

@media (max-width: 600px) {

    .match-hero {
        padding: 27px 22px;
        border-radius: 19px;
    }

    .match-hero h1 {
        font-size: 27px !important;
    }

    .match-hero p {
        font-size: 14px !important;
    }

    div[data-testid="stMetric"] {
        padding: 14px;
    }
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# HELPER FUNCTIONS
# =====================================================

def safe_score(value):

    try:
        score = float(value)
    except (TypeError, ValueError):
        return 0.0

    return max(0.0, min(100.0, score))


def safe_skill_list(value):

    if not value:
        return []

    if isinstance(value, str):

        try:
            decoded = json.loads(value)

            if isinstance(decoded, list):
                value = decoded
            else:
                value = value.split(",")

        except (ValueError, TypeError):
            value = value.split(",")

    if not isinstance(value, (list, tuple)):
        return []

    return [
        str(skill).strip()
        for skill in value
        if skill and str(skill).strip()
    ]


def load_semantic_matches(value):

    if not value:
        return []

    try:

        if isinstance(value, str):
            value = json.loads(value)

        if not isinstance(value, list):
            return []

        valid_matches = []

        for item in value:

            if not isinstance(item, dict):
                continue

            resume_skill = item.get("resume_skill")
            required_skill = item.get("required_skill")

            try:
                similarity = float(
                    item.get("similarity", 0)
                )
            except (TypeError, ValueError):
                continue

            if not resume_skill or not required_skill:
                continue

            if not 0 <= similarity <= 100:
                continue

            valid_matches.append({
                "resume_skill": str(resume_skill),
                "required_skill": str(required_skill),
                "similarity": similarity
            })

        return valid_matches

    except (ValueError, TypeError, json.JSONDecodeError):

        logger.exception(
            "Unable to decode saved semantic matches."
        )

        return []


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
# MAIN HEADER
# =====================================================

st.html("""
<div class="match-hero">
    <div class="match-hero-content">

        <div class="match-hero-tag">
            CAREERLENS AI | CAREER ANALYTICS
        </div>

        <h1>📊 Job Match Score</h1>

        <p>
            Discover how closely your resume aligns with your
            target job requirements and identify opportunities
            to improve your career profile.
        </p>

    </div>
</div>
""")


# =====================================================
# FETCH LATEST ANALYSIS
# =====================================================

try:

    analysis = get_latest_analysis(user_id)

    if analysis is not None:
        analysis = dict(analysis)

except Exception:

    logger.exception(
        "Unable to retrieve latest analysis."
    )

    st.error(
        "Unable to load your analysis. Please try again."
    )

    st.stop()


if not analysis:

    st.warning("No saved analysis found.")

    st.info(
        "Please complete Resume Analysis first."
    )

    show_dashboard_button()
    st.stop()


# =====================================================
# SCORE
# =====================================================

score = safe_score(
    analysis.get("match_score", 0)
)

if score >= 80:

    score_message = "Excellent Match! 🌟"
    score_description = (
        "Your resume aligns strongly with the job requirements."
    )

elif score >= 60:

    score_message = "Good Match! ✨"
    score_description = (
        "Your resume matches several important job requirements."
    )

elif score >= 40:

    score_message = "Moderate Match"
    score_description = (
        "There are some matching skills, but improvement is possible."
    )

else:

    score_message = "Needs Improvement"
    score_description = (
        "Consider improving your relevant skills and resume."
    )


st.subheader("🎯 Overall Resume Match")

with st.container(border=True):

    st.metric(
        label="YOUR OVERALL RESUME MATCH",
        value=f"{score:.2f}%"
    )

    st.progress(score / 100)

    st.subheader(score_message)

    st.caption(score_description)


# =====================================================
# JOB INFORMATION
# =====================================================

st.subheader("💼 Target Job Information")

job_title = str(
    analysis.get("job_title") or "Not specified"
)

company = str(
    analysis.get("company_name") or "Not specified"
)


col1, col2 = st.columns(2)

with col1:

    with st.container(border=True):

        st.caption("🎯 TARGET ROLE")
        st.subheader(job_title)


with col2:

    with st.container(border=True):

        st.caption("🏢 COMPANY")
        st.subheader(company)


# =====================================================
# SKILL DATA
# =====================================================

matching = safe_skill_list(
    analysis.get("matching_skills")
)

missing = safe_skill_list(
    analysis.get("missing_skills")
)

semantic_matches = load_semantic_matches(
    analysis.get("semantic_matches")
)


# =====================================================
# SKILL COMPARISON
# =====================================================

st.subheader("🧩 Skill Comparison")

col1, col2 = st.columns(2)

with col1:

    with st.container(border=True):

        st.subheader("✅ Matching Skills")

        st.metric(
            label="Skills Matched",
            value=len(matching)
        )

        st.caption(
            "Skills matched with job requirements"
        )

        if matching:

            for skill in matching:
                st.markdown(f"- ✓ **{skill}**")

        else:

            st.info("No matching skills found.")


with col2:

    with st.container(border=True):

        st.subheader("⚠️ Missing Skills")

        st.metric(
            label="Skills to Improve",
            value=len(missing)
        )

        st.caption(
            "Skills that need your attention"
        )

        if missing:

            for skill in missing:
                st.markdown(f"- + **{skill}**")

        else:

            st.success(
                "No missing predefined skills!"
            )


# =====================================================
# SEMANTIC SKILL MATCHES
# =====================================================

st.subheader("🧠 Semantic Skill Matches")

st.caption(
    "These matches identify skills with similar meaning, "
    "even when their wording is different."
)


if semantic_matches:

    for item in semantic_matches:

        resume_skill = item["resume_skill"]
        required_skill = item["required_skill"]
        similarity = item["similarity"]

        with st.container(border=True):

            st.markdown(
                f"**{resume_skill} → {required_skill}**"
            )

            st.caption(
                f"Similarity: {similarity:.2f}%"
            )

            st.progress(similarity / 100)

else:

    st.info(
        "No semantic matches were detected in the saved analysis. "
        "This can happen when no skill pair crosses the similarity threshold."
    )


# =====================================================
# SCORE EXPLANATION
# =====================================================

st.subheader("📌 Understanding Your Score")

total_matched = len(matching)
total_missing = len(missing)

total_required = total_matched + total_missing


if total_required > 0:

    score_explanation = (
        f"The resume matches {total_matched} out of "
        f"{total_required} required skills."
    )

else:

    score_explanation = (
        "No required skills were available for comparison."
    )


with st.container(border=True):

    st.markdown("### How is your match score calculated?")

    st.write(
        "CareerLens AI compares the skills detected in your resume "
        "with the required skills detected in the job description. "
        "It uses exact skill matching and semantic similarity matching."
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Matching Skills",
            total_matched
        )

    with col2:

        st.metric(
            "Semantic Skill Pairs",
            len(semantic_matches)
        )

    with col3:

        st.metric(
            "Missing Skills",
            total_missing
        )

    st.info(score_explanation)

    st.warning(
        "Semantic similarity identifies related skill descriptions. "
        "It does not independently verify your actual proficiency "
        "in those skills. This score is a resume-to-job matching "
        "indicator, not a guarantee of job selection."
    )


# =====================================================
# FOOTER
# =====================================================

st.divider()

st.caption(
    "CareerLens AI | Job Match Score"
)

show_dashboard_button()