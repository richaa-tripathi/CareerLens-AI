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
    page_title="Skill Analysis - CareerLens AI",
    page_icon="🧩",
    layout="wide"
)


# =====================================================
# HELPER FUNCTIONS
# =====================================================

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

    unique_skills = []
    seen = set()

    for skill in value:

        if not isinstance(skill, str):
            continue

        skill = skill.strip()

        if not skill:
            continue

        normalized = skill.casefold()

        if normalized not in seen:
            unique_skills.append(skill)
            seen.add(normalized)

    return unique_skills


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

/* CHART AREA */

div[data-testid="stVegaLiteChart"],
div[data-testid="stArrowVegaLiteChart"] {
    background: rgba(255,255,255,0.72);
    border: 1px solid #E0DDF3;
    border-radius: 18px;
    padding: 12px;
}

/* PROGRESS BAR */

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

.skill-hero {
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

.skill-hero::before {
    content: "";
    position: absolute;
    width: 230px;
    height: 230px;
    border-radius: 50%;
    background: rgba(255,255,255,0.10);
    right: 55px;
    top: -125px;
}

.skill-hero::after {
    content: "";
    position: absolute;
    width: 170px;
    height: 170px;
    border-radius: 50%;
    background: rgba(255,255,255,0.09);
    right: -35px;
    bottom: -105px;
}

.skill-hero-content {
    position: relative;
    z-index: 1;
}

.skill-hero h1 {
    color: #FFFFFF !important;
    font-size: 35px !important;
    font-weight: 750 !important;
    margin: 0 0 10px 0 !important;
    padding: 0 !important;
}

.skill-hero p {
    color: rgba(255,255,255,0.93) !important;
    font-size: 15px !important;
    margin: 0 !important;
    max-width: 700px;
    line-height: 1.7;
}

.skill-hero-tag {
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

    .skill-hero {
        padding: 27px 22px;
        border-radius: 19px;
    }

    .skill-hero h1 {
        font-size: 27px !important;
    }

    .skill-hero p {
        font-size: 14px !important;
    }

    div[data-testid="stMetric"] {
        padding: 14px;
    }
}

</style>
""", unsafe_allow_html=True)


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
<div class="skill-hero">
    <div class="skill-hero-content">

        <div class="skill-hero-tag">
            CAREERLENS AI | SKILL ANALYTICS
        </div>

        <h1>🧩 Skill Analysis</h1>

        <p>
            Explore your technical strengths, understand your
            skill profile and discover the skills you need
            to improve for your target career.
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
        "Unable to retrieve skill analysis."
    )

    st.error(
        "Unable to load your skill analysis. Please try again."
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
# EXTRACT SKILLS
# =====================================================

matching = safe_skill_list(
    analysis.get("matching_skills")
)

missing = safe_skill_list(
    analysis.get("missing_skills")
)


resume_skills = safe_skill_list(
    st.session_state.get("resume_skills", [])
)


required_skills = safe_skill_list(
    matching + missing
)


if not resume_skills:

    st.caption(
        "Resume skill details are available in the current "
        "analysis session. Saved matching and missing skills "
        "are retrieved from your analysis history."
    )


# =====================================================
# SUMMARY METRICS
# =====================================================

st.subheader("📊 Your Skill Overview")

col1, col2, col3 = st.columns(3)

with col1:

    st.metric(
        label="📄 Resume Skills",
        value=len(resume_skills)
    )

    st.caption(
        "Skills detected in your resume"
    )


with col2:

    st.metric(
        label="💼 Required Skills",
        value=len(required_skills)
    )

    st.caption(
        "Skills detected in target job"
    )


with col3:

    st.metric(
        label="✨ Matching Skills",
        value=len(matching)
    )

    st.caption(
        "Skills matching your profile"
    )


# =====================================================
# SKILL COMPARISON
# =====================================================

st.subheader("🎯 Your Skill Breakdown")

col1, col2 = st.columns(2)

with col1:

    with st.container(border=True):

        st.subheader("✅ Your Matching Skills")

        st.metric(
            label="Skills Matched",
            value=len(matching)
        )

        st.caption(
            "Skills already present in your profile"
        )

        st.divider()

        if matching:

            for skill in matching:
                st.markdown(f"- ✓ **{skill}**")

        else:

            st.info("No matching skills found.")


with col2:

    with st.container(border=True):

        st.subheader("⚠️ Skills to Improve")

        st.metric(
            label="Missing Skills",
            value=len(missing)
        )

        st.caption(
            "Skills you can focus on learning"
        )

        st.divider()

        if missing:

            for skill in missing:
                st.markdown(f"- + **{skill}**")

        else:

            st.success(
                "No missing predefined skills!"
            )


# =====================================================
# SKILL DISTRIBUTION
# =====================================================

st.subheader("📈 Skill Distribution")

st.caption(
    "Compare the number of matching and missing skills "
    "detected for your target job."
)

if required_skills:

    chart_data = {
        "Skill Type": [
            "Matching Skills",
            "Missing Skills"
        ],
        "Number of Skills": [
            len(matching),
            len(missing)
        ]
    }

    st.bar_chart(
        chart_data,
        x="Skill Type",
        y="Number of Skills",
        color="#8588D9"
    )

    col1, col2 = st.columns(2)

    with col1:

        st.caption(
            f"✅ Matching: {len(matching)} skills"
        )

    with col2:

        st.caption(
            f"⚠️ Missing: {len(missing)} skills"
        )

else:

    st.info(
        "No skill data available for the chart."
    )


# =====================================================
# SKILL ANALYSIS INSIGHTS
# =====================================================

st.subheader("💡 Your Skill Analysis Insight")

if required_skills:

    percentage = (
        len(matching) / len(required_skills)
    ) * 100

    percentage = max(
        0.0,
        min(100.0, percentage)
    )

    with st.container(border=True):

        st.metric(
            label="Your Skill Match",
            value=f"{percentage:.2f}%"
        )

        st.progress(percentage / 100)

        st.write(
            f"You currently match **{percentage:.2f}%** "
            "of the predefined technical skills detected "
            "in your target job description."
        )

        st.divider()

        if percentage >= 80:

            st.success(
                "🌟 Excellent! You have a strong match "
                "with the required skills."
            )

        elif percentage >= 60:

            st.success(
                "✨ Good progress! Keep strengthening "
                "your existing technical skills."
            )

        elif percentage >= 40:

            st.info(
                "📚 You have a moderate skill match. "
                "Focus on improving the missing skills."
            )

        else:

            st.warning(
                "💡 Your skill match needs improvement. "
                "Start by learning the important missing skills."
            )

        if missing:

            st.info(
                "Focus on learning the missing skills "
                "to improve your job readiness."
            )

        else:

            st.success(
                "🎉 You have all the predefined technical skills "
                "detected in this job description."
            )

else:

    st.info(
        "Complete a valid job analysis to see your skill insights."
    )


# =====================================================
# FOOTER
# =====================================================

st.divider()

st.caption(
    "CareerLens AI | Skill Analysis"
)

show_dashboard_button()