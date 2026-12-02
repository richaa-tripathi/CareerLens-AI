import streamlit as st
import sys
import logging
from pathlib import Path
from io import BytesIO

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from auth import get_cookie_manager, restore_login
from database import get_latest_resume
from resume_parser import process_resume
from navigation import show_dashboard_button


logger = logging.getLogger(__name__)


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Career Recommendations - CareerLens AI",
    page_icon="🚀",
    layout="wide"
)


# =====================================================
# HELPER FUNCTIONS
# =====================================================

def normalize_skills(skills):
    """Normalize extracted skills and remove duplicates."""

    if not isinstance(skills, (list, tuple)):
        return []

    normalized_skills = []
    seen = set()

    for skill in skills:
        if not isinstance(skill, str):
            continue

        skill = skill.strip().casefold()

        if skill and skill not in seen:
            normalized_skills.append(skill)
            seen.add(skill)

    return normalized_skills


def calculate_career_matches(resume_skills, career_roles):
    """Compare resume skills with predefined career requirements."""

    recommendations = []
    resume_skill_set = set(resume_skills)

    for role, required_skills in career_roles.items():

        matched_skills = [
            skill for skill in required_skills
            if skill in resume_skill_set
        ]

        missing_skills = [
            skill for skill in required_skills
            if skill not in resume_skill_set
        ]

        total_required = len(required_skills)

        score = (
            len(matched_skills) / total_required * 100
            if total_required > 0
            else 0.0
        )

        recommendations.append({
            "role": role,
            "score": score,
            "matched": matched_skills,
            "missing": missing_skills
        })

    recommendations.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return recommendations


def render_skill_chips(skills, chip_type="matched"):
    """Display skills using native Streamlit components."""

    if not skills:
        return

    st.markdown(" ".join(
        f"`{skill.title()}`" for skill in skills
    ))


# =====================================================
# LOGIN PROTECTION
# =====================================================

cookie_manager = get_cookie_manager()

if not restore_login(cookie_manager):
    st.warning("Please login to continue.")
    st.switch_page("pages/0_Login.py")
    st.stop()


user_id = st.session_state.get("user_id")

if not user_id:
    st.warning("Please login again.")
    st.switch_page("pages/0_Login.py")
    st.stop()


# =====================================================
# DREAMY INDIGO BLUE - LAVENDER THEME
# SAME AS AI MOCK INTERVIEW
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

/* Career Recommendations Hero */
.recommend-hero {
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
    border: 1px solid rgba(255,255,255,0.25);
}

.recommend-hero::before {
    content: "";
    position: absolute;
    width: 230px;
    height: 230px;
    right: -65px;
    top: -115px;
    border-radius: 50%;
    background: rgba(255,255,255,.12);
}

.recommend-hero::after {
    content: "";
    position: absolute;
    width: 150px;
    height: 150px;
    right: 100px;
    bottom: -110px;
    border-radius: 50%;
    background: rgba(255,255,255,.09);
}

.recommend-hero-content {
    position: relative;
    z-index: 2;
}

.recommend-hero-label {
    display: inline-block;
    color: #FFFFFF;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.5px;
    margin-bottom: 14px;
    padding: 8px 14px;
    border-radius: 30px;
    background: rgba(255,255,255,.16);
    border: 1px solid rgba(255,255,255,.25);
}

.recommend-hero-title {
    color: #FFFFFF !important;
    font-size: 36px !important;
    font-weight: 800 !important;
    margin: 0 0 10px 0 !important;
    line-height: 1.3 !important;
}

.recommend-hero-subtitle {
    color: #F8F7FF !important;
    font-size: 16px;
    margin: 0;
    line-height: 1.7;
}

/* Section headings */
h2, h3 {
    color: #393B78 !important;
    font-weight: 750 !important;
}

/* Expander cards */
div[data-testid="stExpander"] {
    background: rgba(255,255,255,0.94);
    border-radius: 16px;
    border: 1px solid #E0DDF3 !important;
    margin-bottom: 14px;
    box-shadow: 0 4px 14px rgba(85,83,160,0.06);
}

div[data-testid="stExpander"] summary {
    color: #393B78 !important;
    font-weight: 650 !important;
}

/* Metric cards */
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

/* Progress bar */
div[data-testid="stProgress"] > div > div {
    background: linear-gradient(
        110deg,
        #686FC5 0%,
        #8588D9 55%,
        #B99AD8 100%
    ) !important;
}

div[data-testid="stProgress"] {
    margin-bottom: 12px;
}

/* All buttons */
.stButton button {
    border-radius: 11px !important;
    font-weight: 650 !important;
    min-height: 43px;
    transition: all 0.2s ease-in-out;
}

/* Indigo button theme */
.stButton button {
    background: linear-gradient(
        110deg,
        #686FC5 0%,
        #8588D9 55%,
        #B99AD8 100%
    ) !important;

    background-color: #8588D9 !important;
    color: #FFFFFF !important;
    border: none !important;
}

/* Button hover */
.stButton button:hover {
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

/* Alerts */
div[data-testid="stAlert"] {
    border-radius: 12px;
}

/* Info text */
.stCaption {
    color: #73739A;
}

/* Dividers */
hr {
    border-color: #DDD9EF !important;
}

/* Responsive design */
@media (max-width: 768px) {

    .recommend-hero {
        padding: 25px 22px;
        border-radius: 20px;
    }

    .recommend-hero-title {
        font-size: 26px !important;
    }

    .recommend-hero-subtitle {
        font-size: 14px;
    }

    .recommend-hero-label {
        font-size: 10px;
    }

}

</style>
""", unsafe_allow_html=True)


# =====================================================
# HEADER
# =====================================================

st.html("""
<div class="recommend-hero">
    <div class="recommend-hero-content">

        <div class="recommend-hero-label">
            CAREERLENS AI | CAREER GUIDANCE
        </div>

        <h1 class="recommend-hero-title">
            🚀 Career Recommendations
        </h1>

        <p class="recommend-hero-subtitle">
            Explore career paths that match your technical skills
            and discover what you can learn next.
        </p>

    </div>
</div>
""")


# =====================================================
# RESUME CHECK
# =====================================================

try:
    resume = get_latest_resume(user_id)

    if resume is not None:
        resume = dict(resume)

except Exception:
    logger.exception("Unable to retrieve saved resume.")

    st.error(
        "Unable to load your saved resume. Please try again."
    )

    show_dashboard_button()
    st.stop()


if not resume:
    st.warning(
        "Please upload your resume first to get career recommendations."
    )

    st.info(
        "Go to Resume Upload and upload your PDF resume."
    )

    show_dashboard_button()
    st.stop()


# =====================================================
# PROCESS RESUME
# =====================================================

file_data = resume.get("file_data")

if not isinstance(
    file_data,
    (bytes, bytearray, memoryview)
) or not file_data:

    st.error(
        "The saved resume file is unavailable. "
        "Please upload your resume again."
    )

    show_dashboard_button()
    st.stop()


try:
    with st.spinner("Extracting skills from your resume..."):

        resume_result = process_resume(
            BytesIO(bytes(file_data))
        )

        if not isinstance(resume_result, dict):
            raise ValueError(
                "Unexpected resume processing result."
            )

        resume_skills = normalize_skills(
            resume_result.get("resume_skills")
        )

except Exception:
    logger.exception(
        "Resume processing failed on Career Recommendations page."
    )

    st.error(
        "Unable to process your resume. "
        "Please check your PDF and try again."
    )

    show_dashboard_button()
    st.stop()


# =====================================================
# RESUME SKILLS SECTION
# =====================================================

st.subheader("🧩 Your Extracted Skills")

if resume_skills:

    with st.container(border=True):
        st.caption(
            f"{len(resume_skills)} technical skills detected in your resume"
        )

        render_skill_chips(resume_skills)

else:
    st.warning(
        "No predefined technical skills were detected in your resume."
    )

    show_dashboard_button()
    st.stop()


# =====================================================
# CAREER ROLES AND REQUIRED SKILLS
# =====================================================

career_roles = {

    "Python Developer": [
        "python",
        "sql",
        "git",
        "mysql"
    ],

    "Data Analyst": [
        "python",
        "sql",
        "mysql",
        "pandas",
        "numpy",
        "data analysis"
    ],

    "Machine Learning Engineer": [
        "python",
        "machine learning",
        "deep learning",
        "numpy",
        "pandas"
    ],

    "Web Developer": [
        "html",
        "css",
        "javascript"
    ],

    "Full Stack Developer": [
        "html",
        "css",
        "javascript",
        "react",
        "node.js",
        "express",
        "mongodb"
    ],

    "Cloud / DevOps Beginner": [
        "git",
        "github",
        "docker",
        "aws"
    ],

    "Database Developer": [
        "sql",
        "mysql",
        "mongodb"
    ],

    "Java Developer": [
        "java",
        "sql",
        "git"
    ]

}


# =====================================================
# CALCULATE CAREER MATCHING
# =====================================================

recommendations = calculate_career_matches(
    resume_skills,
    career_roles
)

if not recommendations:
    st.warning(
        "No career recommendations are currently available."
    )

    show_dashboard_button()
    st.stop()


# =====================================================
# CAREER MATCH OVERVIEW
# =====================================================

st.subheader("📊 Career Match Overview")

best_match = recommendations[0]

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Career Paths Analyzed",
        len(recommendations)
    )

with col2:
    st.metric(
        "Best Match",
        f"{best_match['score']:.1f}%"
    )

with col3:
    st.metric(
        "Skills Identified",
        len(resume_skills)
    )


# =====================================================
# CAREER RECOMMENDATIONS
# =====================================================

st.subheader("🎯 Recommended Career Paths")

st.caption(
    "Career paths are ranked according to the skills "
    "detected in your resume."
)


for index, item in enumerate(recommendations, start=1):

    role = item["role"]
    score = item["score"]
    matched = item["matched"]
    missing = item["missing"]

    total_required = len(career_roles[role])

    with st.expander(
        f"{index}. {role} — {score:.1f}% Match",
        expanded=(index == 1)
    ):

        with st.container(border=True):

            st.markdown(f"### {role}")

            st.caption("Your current skill compatibility")

            st.subheader(f"{score:.1f}%")

            st.progress(score / 100)

            st.caption(
                f"{len(matched)} out of {total_required} "
                "required skills matched."
            )

        st.markdown("**✅ Matching Skills**")

        if matched:
            render_skill_chips(matched)
        else:
            st.info(
                "No matching skills found for this role yet."
            )

        st.markdown("**📚 Skills to Learn**")

        if missing:
            render_skill_chips(missing, "missing")
        else:
            st.success(
                "You have all the listed required skills!"
            )


# =====================================================
# FINAL CAREER INSIGHT
# =====================================================

st.subheader("💡 Your Career Insight")

with st.container(border=True):

    if best_match["score"] >= 70:

        st.success(
            f"Your strongest current match is {best_match['role']}. "
            "You already have a good foundation for this career path."
        )

    elif best_match["score"] >= 40:

        st.info(
            f"{best_match['role']} is currently your strongest match. "
            "Focus on learning the missing skills to improve your readiness."
        )

    else:

        st.info(
            "Your resume currently has limited matches with the listed "
            "career paths. Building more relevant technical skills "
            "can improve your career options."
        )

    st.caption(
        "Note: These recommendations are based on rule-based skill "
        "matching. Actual job requirements may vary by company and role. "
        "A match percentage is not a guarantee of job eligibility."
    )


# =====================================================
# FOOTER
# =====================================================

st.divider()

st.caption(
    "CareerLens AI | Career Recommendations"
)

st.divider()

# Back to Dashboard at bottom
show_dashboard_button()