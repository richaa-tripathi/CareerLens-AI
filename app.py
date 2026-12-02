import streamlit as st
import sys
from pathlib import Path

# =========================================
# PAGE CONFIGURATION
# =========================================

st.set_page_config(
    page_title="CareerLens AI",
    page_icon="🎯",
    layout="wide"
)

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))


# =========================================
# AUTHENTICATION PAGES
# =========================================

login_page = st.Page(
    "pages/0_Login.py",
    title="Login",
    icon="🔐"
)

create_account_page = st.Page(
    "pages/2_Create_Account.py",
    title="Create Account",
    icon="📝"
)


# =========================================
# CAREERLENS AI PAGES
# =========================================

dashboard_page = st.Page(
    "pages/1_Dashboard.py",
    title="Dashboard",
    icon="🏠"
)

resume_upload_page = st.Page(
    "pages/3_Resume_Upload.py",
    title="Resume Upload",
    icon="📄"
)

job_description_page = st.Page(
    "pages/4_Job_Description.py",
    title="Job Description",
    icon="💼"
)

resume_analysis_page = st.Page(
    "pages/5_Resume_Analysis.py",
    title="Resume Analysis",
    icon="🔍"
)

job_match_page = st.Page(
    "pages/6_Job_Match_Score.py",
    title="Job Match Score",
    icon="🎯"
)

skill_analysis_page = st.Page(
    "pages/7_Skill_Analysis.py",
    title="Skill Analysis",
    icon="📊"
)

skill_gap_page = st.Page(
    "pages/8_Skill_Gap_Analyzer.py",
    title="Skill Gap Analyzer",
    icon="🧩"
)

career_insights_page = st.Page(
    "pages/9_AI_Career_Insights.py",
    title="AI Career Insights",
    icon="💡"
)

career_recommendations_page = st.Page(
    "pages/10_Career_Recommendations.py",
    title="Career Recommendations",
    icon="🚀"
)

mock_interview_page = st.Page(
    "pages/11_AI_Mock_Interview.py",
    title="AI Mock Interview",
    icon="🎤"
)

learning_roadmap_page = st.Page(
    "pages/13_Learning_Roadmap.py",
    title="Learning Roadmap",
    icon="📚"
)

job_tracker_page = st.Page(
    "pages/14_Job_Tracker.py",
    title="Job Tracker",
    icon="📌"
)

career_report_page = st.Page(
    "pages/15_Final_Career_Report.py",
    title="Career Report",
    icon="📑"
)

profile_settings_page = st.Page(
    "pages/16_Profile_Settings.py",
    title="Profile Settings",
    icon="⚙️"
)

technical_assessment_page = st.Page(
    "pages/17_Technical_Skill_Assessment.py",
    title="Technical Skill Assessment",
    icon="🧠"
)


# =========================================
# CUSTOM NAVIGATION
# =========================================

navigation = st.navigation(
    {
        "🎯 CareerLens AI": [
            dashboard_page,
            resume_upload_page,
            job_description_page,
            resume_analysis_page,
            job_match_page,
            skill_analysis_page,
            skill_gap_page,
            career_insights_page,
            career_recommendations_page,
            mock_interview_page,
            learning_roadmap_page,
            job_tracker_page,
            career_report_page,
            profile_settings_page,
            technical_assessment_page
        ],

        "👤 Account": [
            login_page,
            create_account_page
        ]
    },
    position="sidebar"
)

navigation.run()