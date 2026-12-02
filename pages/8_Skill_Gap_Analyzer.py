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
    page_title="Skill Gap Analyzer - CareerLens AI",
    page_icon="🎯",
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
    padding: 8px;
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

/* EXPANDERS */

div[data-testid="stExpander"] {
    background: rgba(255,255,255,0.78);
    border: 1px solid #E0DDF3;
    border-radius: 15px;
    margin-bottom: 10px;
    overflow: hidden;
}

div[data-testid="stExpander"] summary {
    color: #393B78;
    font-weight: 650;
}

div[data-testid="stExpander"] summary:hover {
    color: #777BCF;
}

/* SUBHEADINGS */

div[data-testid="stSubheader"] {
    color: #393B78;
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

/* ALERTS */

div[data-testid="stAlert"] {
    border-radius: 14px;
}

/* DIVIDER */

hr {
    border-color: #DCD9EF !important;
}

/* HERO HEADER */

.gap-hero {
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

.gap-hero::before {
    content: "";
    position: absolute;
    width: 230px;
    height: 230px;
    border-radius: 50%;
    background: rgba(255,255,255,0.10);
    right: 55px;
    top: -125px;
}

.gap-hero::after {
    content: "";
    position: absolute;
    width: 170px;
    height: 170px;
    border-radius: 50%;
    background: rgba(255,255,255,0.09);
    right: -35px;
    bottom: -105px;
}

.gap-hero-content {
    position: relative;
    z-index: 1;
}

.gap-hero h1 {
    color: #FFFFFF !important;
    font-size: 35px !important;
    font-weight: 750 !important;
    margin: 0 0 10px 0 !important;
    padding: 0 !important;
}

.gap-hero p {
    color: rgba(255,255,255,0.93) !important;
    font-size: 15px !important;
    margin: 0 !important;
    max-width: 700px;
    line-height: 1.7;
}

.gap-hero-tag {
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

    .gap-hero {
        padding: 27px 22px;
        border-radius: 19px;
    }

    .gap-hero h1 {
        font-size: 27px !important;
    }

    .gap-hero p {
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
<div class="gap-hero">
    <div class="gap-hero-content">

        <div class="gap-hero-tag">
            CAREERLENS AI | SKILL DEVELOPMENT
        </div>

        <h1>🎯 Skill Gap Analyzer</h1>

        <p>
            Discover the skills you need to learn, understand
            your current skill gaps and build a stronger
            professional profile.
        </p>

    </div>
</div>
""")


# =====================================================
# FETCH SAVED ANALYSIS
# =====================================================

try:

    analysis = get_latest_analysis(user_id)

    if analysis is not None:
        analysis = dict(analysis)

except Exception:

    logger.exception(
        "Unable to retrieve saved skill gap analysis."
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
# EXTRACT SKILLS
# =====================================================

missing_skills = safe_skill_list(
    analysis.get("missing_skills")
)

matching_skills = safe_skill_list(
    analysis.get("matching_skills")
)


# =====================================================
# CALCULATE SKILL GAP
# =====================================================

total = (
    len(missing_skills) +
    len(matching_skills)
)


if total > 0:

    gap_percentage = (
        len(missing_skills) / total
    ) * 100

    match_percentage = (
        len(matching_skills) / total
    ) * 100

else:

    gap_percentage = 0.0
    match_percentage = 0.0


gap_percentage = max(
    0.0,
    min(100.0, gap_percentage)
)

match_percentage = max(
    0.0,
    min(100.0, match_percentage)
)


# =====================================================
# SKILL GAP OVERVIEW
# =====================================================

st.subheader("📊 Your Skill Gap Overview")

col1, col2, col3 = st.columns(3)

with col1:

    st.metric(
        label="⚠️ Missing Skills",
        value=len(missing_skills)
    )

    st.caption(
        "Skills you need to improve"
    )


with col2:

    st.metric(
        label="✅ Matching Skills",
        value=len(matching_skills)
    )

    st.caption(
        "Skills already in your profile"
    )


with col3:

    st.metric(
        label="🎯 Skill Gap",
        value=f"{gap_percentage:.1f}%"
    )

    st.caption(
        "Percentage of required skills missing"
    )


# =====================================================
# SKILL COVERAGE
# =====================================================

st.subheader("📈 Your Current Skill Coverage")

with st.container(border=True):

    st.metric(
        label="Skill Coverage",
        value=f"{match_percentage:.1f}%"
    )

    st.progress(match_percentage / 100)

    st.caption(
        f"You currently match {len(matching_skills)} "
        f"out of {total} required skills."
    )


# =====================================================
# MISSING SKILLS
# =====================================================

st.subheader("⚠️ Skills You Need to Improve")

if missing_skills:

    st.write(
        "Expand each skill to explore its suggested learning approach."
    )

    for index, skill in enumerate(
        missing_skills,
        start=1
    ):

        with st.expander(
            f"📘 {index}. {skill}"
        ):

            st.subheader(
                f"🎯 Learning Plan for {skill}"
            )

            st.markdown(
                "**Step 1 — Understand the Basics**"
            )

            st.write(
                f"Learn the fundamentals and important concepts "
                f"of {skill}."
            )

            st.markdown(
                "**Step 2 — Practice**"
            )

            st.write(
                f"Solve beginner-level exercises and problems "
                f"using {skill}."
            )

            st.markdown(
                "**Step 3 — Build Something**"
            )

            st.write(
                f"Create a small practical project to apply "
                f"your knowledge of {skill}."
            )

            st.markdown(
                "**Step 4 — Demonstrate Your Learning**"
            )

            st.write(
                f"Add your project and demonstrated knowledge "
                f"of {skill} to your resume."
            )

else:

    st.success(
        "🎉 No missing predefined technical skills were detected!"
    )


# =====================================================
# EXISTING STRENGTHS
# =====================================================

st.subheader("✅ Your Existing Strengths")

if matching_skills:

    with st.container(border=True):

        st.caption(
            "These are the skills already matching your target job."
        )

        for skill in matching_skills:

            st.markdown(
                f"- ✓ **{skill}**"
            )

else:

    st.info(
        "No matching skills found yet."
    )


# =====================================================
# RECOMMENDED NEXT STEPS
# =====================================================

st.subheader("💡 Recommended Next Steps")

if missing_skills:

    with st.container(border=True):

        st.markdown(
            "### 🚀 Build Your Skills Step by Step"
        )

        st.write(
            "Start with one missing skill at a time. "
            "Understand its basics, practice regularly, "
            "and build a small project."
        )

        st.metric(
            label="Skills to Focus On",
            value=len(missing_skills)
        )

        st.markdown(
            "**Suggested approach:**"
        )

        st.markdown(
            "- Start with the fundamentals."
        )

        st.markdown(
            "- Practice using small exercises."
        )

        st.markdown(
            "- Build practical projects."
        )

        st.markdown(
            "- Add demonstrated skills to your resume."
        )

    st.info(
        "These are general learning suggestions. "
        "They are not generated from a personalized AI learning model."
    )

else:

    st.success(
        "🎉 Continue strengthening your existing skills "
        "through practical projects and revision."
    )


# =====================================================
# FOOTER
# =====================================================

st.divider()

st.caption(
    "CareerLens AI | Skill Gap Analyzer"
)

show_dashboard_button()