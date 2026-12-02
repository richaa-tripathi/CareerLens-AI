import streamlit as st
import sys
import json
import logging
from pathlib import Path
from html import escape

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from ui_theme import apply_theme
from auth import get_cookie_manager, restore_login, logout_user
from database import (
    get_latest_resume,
    get_latest_job_description,
    get_connection
)

logger = logging.getLogger(__name__)

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="CareerLens AI - Dashboard",
    page_icon="🎯",
    layout="wide"
)

apply_theme()


# =====================================================
# CUSTOM DASHBOARD STYLING
# =====================================================

st.markdown("""
<style>

.dashboard-hero {
    background: linear-gradient(
        120deg,
        rgba(119,120,201,0.18),
        rgba(104,153,209,0.16),
        rgba(161,139,217,0.15)
    );
    border: 1px solid rgba(255,255,255,0.85);
    border-radius: 20px;
    padding: 24px;
    box-shadow: 0 8px 25px rgba(75,75,130,0.09);
}

.dashboard-hero p {
    color: #686987;
    font-size: 0.95rem;
    line-height: 1.65;
    margin-bottom: 8px;
}

.dashboard-section-title {
    color: #383b65;
    font-size: 1.28rem;
    font-weight: 800;
    margin-bottom: 3px;
}

.dashboard-subtitle {
    color: #686987;
    font-size: 0.83rem;
    margin-bottom: 14px;
}

.dashboard-card-title {
    color: #414477;
    font-size: 1rem;
    font-weight: 750;
    line-height: 1.4;
    min-height: 2.5em;
    overflow-wrap: anywhere;
}

.dashboard-card-description {
    color: #686987;
    font-size: 0.8rem;
    line-height: 1.5;
    min-height: 3em;
}

[data-testid="stMetric"] {
    min-height: 95px;
    display: flex;
    flex-direction: column;
    justify-content: center;
}

[data-testid="column"] {
    min-width: 0 !important;
}

[data-testid="stVegaLiteChart"] {
    width: 100%;
    overflow: visible !important;
}

@media (max-width: 768px) {

    .block-container {
        padding-left: 0.8rem;
        padding-right: 0.8rem;
    }

    .dashboard-hero {
        padding: 16px;
    }

    .dashboard-section-title {
        font-size: 1.12rem;
    }

    [data-testid="stMetric"] {
        min-height: 85px;
        padding: 8px !important;
    }

    [data-testid="stMetricValue"] {
        font-size: 1.15rem !important;
    }
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# LOGIN PROTECTION
# =====================================================

cookie_manager = get_cookie_manager()

try:
    if not restore_login(cookie_manager):
        st.warning("Please login first.")
        st.switch_page("pages/0_Login.py")
        st.stop()

except Exception:
    logger.exception("Dashboard login restoration failed")
    st.error("Unable to verify your login session. Please login again.")
    st.stop()


user_id = st.session_state.get("user_id")
user_name = st.session_state.get("user_name", "User")

if not user_id:
    st.error("User session not found. Please login again.")
    st.switch_page("pages/0_Login.py")
    st.stop()


# =====================================================
# DATABASE HELPERS
# =====================================================

def get_table_data(table_name):

    allowed_tables = [
        "analysis_history",
        "job_applications",
        "learning_roadmaps"
    ]

    if table_name not in allowed_tables:
        logger.warning("Invalid dashboard table requested.")
        return []

    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(f"PRAGMA table_info({table_name})")

        columns = [row[1] for row in cursor.fetchall()]

        if not columns or "user_id" not in columns:
            return []

        order_column = next(
            (
                col for col in [
                    "id",
                    "created_at",
                    "analyzed_at"
                ]
                if col in columns
            ),
            None
        )

        query = f"SELECT * FROM {table_name} WHERE user_id = ?"

        if order_column:
            query += f" ORDER BY {order_column} DESC"

        cursor.execute(query, (user_id,))
        records = cursor.fetchall()

        return [
            dict(zip(columns, row))
            for row in records
        ]

    except Exception:
        logger.exception("Unable to fetch dashboard table data.")
        return []

    finally:
        if conn is not None:
            conn.close()


def get_latest_record(records):
    return records[0] if records else None


def parse_list(value):

    if value is None:
        return []

    if isinstance(value, list):
        return value

    if isinstance(value, dict):
        return list(value.keys())

    if isinstance(value, str):

        value = value.strip()

        if not value:
            return []

        try:
            parsed = json.loads(value)

            if isinstance(parsed, list):
                return parsed

            if isinstance(parsed, dict):
                return list(parsed.keys())

            if isinstance(parsed, str):
                return [parsed] if parsed.strip() else []

        except (ValueError, TypeError):
            pass

        return [
            item.strip()
            for item in value.split(",")
            if item.strip()
        ]

    return []


def get_roadmap_progress(roadmap):

    if not roadmap:
        return 0, 0, 0

    try:
        completed = roadmap.get("completed_days", 0)
        roadmap_data = roadmap.get("roadmap_data")

        if isinstance(completed, str):
            try:
                completed = json.loads(completed)
            except ValueError:
                completed = 0

        if isinstance(completed, list):
            completed_count = len(completed)

        elif isinstance(completed, dict):
            completed_count = sum(
                1 for value in completed.values() if value
            )

        else:
            completed_count = int(completed or 0)

        if isinstance(roadmap_data, str):
            try:
                roadmap_data = json.loads(roadmap_data)
            except ValueError:
                roadmap_data = []

        if isinstance(roadmap_data, dict):
            roadmap_data = roadmap_data.get("days", [])

        if isinstance(roadmap_data, list):
            total_days = len(roadmap_data)

        else:
            total_days = int(
                roadmap.get("duration", 0) or 0
            )

        if total_days <= 0:
            return 0, 0, 0

        completed_count = max(
            0,
            min(completed_count, total_days)
        )

        return (
            completed_count,
            total_days,
            total_days - completed_count
        )

    except Exception:
        logger.exception("Roadmap progress calculation failed.")
        return 0, 0, 0


def safe_score(value):

    if value is None:
        return None

    try:
        score_value = float(value)

        if 0 <= score_value <= 100:
            return score_value

    except (ValueError, TypeError):
        pass

    return None


# =====================================================
# ALIGNED DONUT CHART FUNCTION
# =====================================================

def render_donut_chart(data, title, empty_message):

    st.markdown(f"**{title}**")

    chart_data = []

    for item in data:
        try:
            value = float(item.get("value", 0))

            if value > 0:
                chart_data.append({
                    "category": str(item["category"]),
                    "value": value
                })

        except (ValueError, TypeError, KeyError):
            continue

    if not chart_data:
        st.info(empty_message)
        return

    specification = {
        "$schema": "https://vega.github.io/schema/vega-lite/v5.json",

        "width": "container",
        "height": 230,

        "padding": {
            "left": 5,
            "right": 5,
            "top": 15,
            "bottom": 10
        },

        "mark": {
            "type": "arc",
            "innerRadius": 52,
            "outerRadius": 78,
            "stroke": "#ffffff",
            "strokeWidth": 3
        },

        "encoding": {
            "theta": {
                "field": "value",
                "type": "quantitative",
                "stack": True
            },

            "color": {
                "field": "category",
                "type": "nominal",

                "scale": {
                    "range": [
                        "#7778c9",
                        "#68a6d5",
                        "#a18bd9",
                        "#e6a9d6"
                    ]
                },

                "legend": {
                    "orient": "bottom",
                    "direction": "horizontal",
                    "title": None,
                    "columns": 2,
                    "labelLimit": 130,
                    "labelFontSize": 10,
                    "symbolSize": 75,
                    "padding": 4,
                    "rowPadding": 3,
                    "offset": 8
                }
            },

            "tooltip": [
                {
                    "field": "category",
                    "type": "nominal",
                    "title": "Category"
                },
                {
                    "field": "value",
                    "type": "quantitative",
                    "title": "Count"
                }
            ]
        },

        "config": {
            "view": {
                "stroke": None
            },

            "legend": {
                "labelColor": "#414477",
                "titleColor": "#414477"
            }
        }
    }

    st.vega_lite_chart(
        chart_data,
        specification,
        use_container_width=True
    )

# =====================================================
# BAR CHART FUNCTION
# =====================================================

def render_bar_chart(data, title, empty_message):

    st.markdown(f"**{title}**")

    if not data:
        st.info(empty_message)
        return

    specification = {

        "$schema": "https://vega.github.io/schema/vega-lite/v5.json",

        "width": "container",
        "height": 230,

        "padding": {
            "left": 10,
            "right": 10,
            "top": 10,
            "bottom": 10
        },

        "mark": {
            "type": "bar",
            "cornerRadiusTopLeft": 7,
            "cornerRadiusTopRight": 7
        },

        "encoding": {

            "x": {
                "field": "status",
                "type": "nominal",
                "axis": {
                    "title": None,
                    "labelAngle": -25,
                    "labelLimit": 120
                }
            },

            "y": {
                "field": "count",
                "type": "quantitative",
                "axis": {
                    "title": "Applications",
                    "tickMinStep": 1
                }
            },

            "color": {
                "field": "status",
                "type": "nominal",

                "scale": {
                    "range": [
                        "#7778c9",
                        "#68a6d5",
                        "#a18bd9",
                        "#e6a9d6",
                        "#8ab8a0"
                    ]
                },

                "legend": None
            },

            "tooltip": [
                {
                    "field": "status",
                    "type": "nominal"
                },
                {
                    "field": "count",
                    "type": "quantitative"
                }
            ]
        },

        "config": {
            "view": {
                "stroke": None
            }
        }
    }

    st.vega_lite_chart(
        data,
        specification,
        use_container_width=True
    )


# =====================================================
# FETCH USER DATA
# =====================================================

resume = None
job = None

try:
    resume = get_latest_resume(user_id)

    if resume:
        resume = dict(resume)

except Exception:
    logger.exception("Unable to fetch latest resume.")

try:
    job = get_latest_job_description(user_id)

    if job:
        job = dict(job)

except Exception:
    logger.exception("Unable to fetch latest job description.")


analyses = get_table_data("analysis_history")
applications = get_table_data("job_applications")
roadmaps = get_table_data("learning_roadmaps")

latest_analysis = get_latest_record(analyses)
latest_application = get_latest_record(applications)
latest_roadmap = get_latest_record(roadmaps)


# =====================================================
# MATCH SCORE
# =====================================================

score = None

if latest_analysis:
    score = safe_score(
        latest_analysis.get("match_score")
    )


# =====================================================
# SKILL ANALYTICS
# =====================================================

matched_skills = []
missing_skills = []

if latest_analysis:

    matched_skills = parse_list(
        latest_analysis.get("matching_skills")
    )

    missing_skills = parse_list(
        latest_analysis.get("missing_skills")
    )

matched_skills = list(dict.fromkeys(
    str(skill).strip()
    for skill in matched_skills
    if str(skill).strip()
))

missing_skills = list(dict.fromkeys(
    str(skill).strip()
    for skill in missing_skills
    if str(skill).strip()
))


# =====================================================
# APPLICATION STATISTICS
# =====================================================

application_status_counts = {}

for item in applications:

    status = str(
        item.get("status", "Unknown")
    ).strip()

    if not status:
        status = "Unknown"

    status = status.title()

    application_status_counts[status] = (
        application_status_counts.get(status, 0) + 1
    )


applied_count = application_status_counts.get("Applied", 0)
interview_count = application_status_counts.get("Interview", 0)
selected_count = application_status_counts.get("Selected", 0)
rejected_count = application_status_counts.get("Rejected", 0)

application_chart_data = [
    {
        "status": status,
        "count": count
    }
    for status, count in application_status_counts.items()
]


# =====================================================
# ROADMAP PROGRESS
# =====================================================

completed, total_days, remaining = get_roadmap_progress(
    latest_roadmap
)

progress = (
    completed / total_days
    if total_days > 0
    else 0
)


# =====================================================
# HEADER
# =====================================================

header_col1, header_col2 = st.columns([4, 1])

with header_col1:

    st.title("🎯 CareerLens AI")

    st.caption(
        "YOUR PERSONAL AI-POWERED CAREER COMPANION"
    )

with header_col2:

    st.write("")

    if st.button("🚪 Logout", use_container_width=True):

        try:
            logout_user(cookie_manager)
            st.switch_page("pages/0_Login.py")
            st.stop()

        except Exception:
            logger.exception("Logout failed.")
            st.error("Unable to logout. Please try again.")


# =====================================================
# WELCOME HERO
# =====================================================

st.divider()

safe_user_name = escape(str(user_name))

st.markdown(
    '<div class="dashboard-hero">',
    unsafe_allow_html=True
)

st.subheader(f"✨ Welcome back, {safe_user_name}!")

st.markdown(
    """
    <p>
    Your next career opportunity starts here.
    </p>

    <p>
    Analyze your resume, discover skill gaps,
    prepare for interviews and track your
    professional growth with CareerLens AI.
    </p>
    """,
    unsafe_allow_html=True
)

st.markdown("</div>", unsafe_allow_html=True)

st.write("")

st.info(
    "💡 Every small improvement brings you "
    "one step closer to your career goals."
)


# =====================================================
# CAREER OVERVIEW
# =====================================================

st.divider()

st.markdown(
    '<div class="dashboard-section-title">'
    '📊 Your Career Overview</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="dashboard-subtitle">'
    'Your career development at a glance.</div>',
    unsafe_allow_html=True
)

col1, col2, col3 = st.columns(3, gap="medium")

with col1:

    with st.container(border=True):

        st.subheader("📄 Resume")

        st.metric(
            "Total Analyses",
            len(analyses)
        )

        st.caption("Resume analysis history")


with col2:

    with st.container(border=True):

        st.subheader("🎯 Job Match")

        st.metric(
            "Latest Match Score",
            f"{score:.1f}%" if score is not None else "N/A"
        )

        st.caption("Resume and job compatibility")


with col3:

    with st.container(border=True):

        st.subheader("💼 Applications")

        st.metric(
            "Total Applications",
            len(applications)
        )

        st.caption("Your tracked job applications")


# =====================================================
# CAREER ANALYTICS
# =====================================================

st.divider()

st.markdown(
    '<div class="dashboard-section-title">'
    '📈 Career Analytics</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="dashboard-subtitle">'
    'Visual insights into your resume, skills and career progress.'
    '</div>',
    unsafe_allow_html=True
)


# =====================================================
# ALIGNED MATCH SCORE + SKILL DISTRIBUTION
# =====================================================

chart_col1, chart_col2 = st.columns(
    2,
    gap="large"
)

with chart_col1:

    with st.container(border=True, height=390):

        if score is not None:

            render_donut_chart(
                [
                    {
                        "category": "Match Score",
                        "value": score
                    },
                    {
                        "category": "Remaining",
                        "value": 100 - score
                    }
                ],
                "🎯 Resume Match Score",
                "No match score available."
            )

            st.metric(
                "Current Compatibility",
                f"{score:.1f}%"
            )

        else:

            st.subheader("🎯 Resume Match Score")

            st.info(
                "Complete Resume Analysis to generate your match score."
            )


with chart_col2:

    with st.container(border=True, height=390):

        if matched_skills or missing_skills:

            render_donut_chart(
                [
                    {
                        "category": "Matched Skills",
                        "value": len(matched_skills)
                    },
                    {
                        "category": "Missing Skills",
                        "value": len(missing_skills)
                    }
                ],
                "🧩 Skill Distribution",
                "No skill data available."
            )

            metric_col1, metric_col2 = st.columns(2)

            with metric_col1:
                st.metric(
                    "Matched Skills",
                    len(matched_skills)
                )

            with metric_col2:
                st.metric(
                    "Missing Skills",
                    len(missing_skills)
                )

        else:

            st.subheader("🧩 Skill Distribution")

            st.info(
                "Complete Resume Analysis to see your skill distribution."
            )


# =====================================================
# JOB APPLICATION BAR CHART
# =====================================================

st.divider()

with st.container(border=True):

    render_bar_chart(
        application_chart_data,
        "💼 Job Application Status",
        "Add job applications to see your application statistics."
    )

    if applications:

        metric_col1, metric_col2, metric_col3, metric_col4 = (
            st.columns(4)
        )

        with metric_col1:
            st.metric("Applied", applied_count)

        with metric_col2:
            st.metric("Interviews", interview_count)

        with metric_col3:
            st.metric("Selected", selected_count)

        with metric_col4:
            st.metric("Rejected", rejected_count)


# =====================================================
# APPLICATION JOURNEY
# =====================================================

st.divider()

st.markdown(
    '<div class="dashboard-section-title">'
    '💼 Application Journey</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="dashboard-subtitle">'
    'Keep track of your recruitment progress.</div>',
    unsafe_allow_html=True
)

col1, col2, col3 = st.columns(3, gap="medium")

journey_cards = [
    ("📨 Applied", "Applications", applied_count),
    ("🎤 Interviews", "Interviews", interview_count),
    ("🏆 Selected", "Selections", selected_count)
]

for column, card in zip(
    [col1, col2, col3],
    journey_cards
):

    title, label, value = card

    with column:

        with st.container(border=True):

            st.subheader(title)
            st.metric(label, value)


# =====================================================
# LEARNING ROADMAP ANALYTICS
# =====================================================

st.divider()

st.markdown(
    '<div class="dashboard-section-title">'
    '📚 Your Learning Journey</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="dashboard-subtitle">'
    'Track your progress and keep building new skills.</div>',
    unsafe_allow_html=True
)

with st.container(border=True):

    if total_days > 0:

        roadmap_col1, roadmap_col2 = st.columns(
            2,
            gap="large"
        )

        with roadmap_col1:

            st.markdown("**🚀 Roadmap Progress**")

            st.progress(progress)

            st.write(
                f"**{progress * 100:.0f}% completed**"
            )

            st.caption(
                "Keep going! Consistency is the key to improvement."
            )

            st.metric(
                "Remaining Days",
                remaining
            )

        with roadmap_col2:

            render_donut_chart(
                [
                    {
                        "category": "Completed",
                        "value": completed
                    },
                    {
                        "category": "Remaining",
                        "value": remaining
                    }
                ],
                "📊 Learning Progress",
                "No roadmap progress available."
            )

            st.metric(
                "Total Roadmap Days",
                total_days
            )

    else:

        st.info(
            "You haven't created a learning roadmap yet."
        )

        st.write(
            "Create a personalized learning plan "
            "to start improving your skills."
        )

        if st.button(
            "📚 Create Learning Roadmap",
            use_container_width=True
        ):

            st.switch_page(
                "pages/13_Learning_Roadmap.py"
            )


# =====================================================
# SAVED CAREER INFORMATION
# =====================================================

st.divider()

st.subheader("📁 Your Career Information")

st.caption(
    "Your saved resume and target job details."
)

col1, col2 = st.columns(2)

with col1:

    with st.container(border=True, height=250):

        st.subheader("📄 My Resume")

        if resume:

            st.success("Resume Available")

            st.write(
                "**File Name:**",
                resume.get("file_name", "Not available")
            )

            st.caption(
                "Uploaded: "
                + str(
                    resume.get(
                        "uploaded_at",
                        "Date not available"
                    )
                )
            )

        else:

            st.info("No resume uploaded yet.")

            if st.button(
                "📤 Upload Resume",
                use_container_width=True,
                key="dashboard_upload_resume"
            ):

                st.switch_page(
                    "pages/3_Resume_Upload.py"
                )


with col2:

    with st.container(border=True, height=250):

        st.subheader("💼 My Target Job")

        if job:

            st.success("Job Description Saved")

            st.write(
                "**Job Title:**",
                job.get("job_title", "Not available")
            )

            st.write(
                "**Company:**",
                job.get("company_name") or "Not specified"
            )

        else:

            st.info("No Job Description saved yet.")

            if st.button(
                "➕ Add Job Description",
                use_container_width=True,
                key="dashboard_add_job"
            ):

                st.switch_page(
                    "pages/4_Job_Description.py"
                )


# =====================================================
# RECENT ACTIVITY
# =====================================================

st.divider()

st.markdown(
    '<div class="dashboard-section-title">'
    '🕒 Recent Activity</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="dashboard-subtitle">'
    'A quick look at your latest career activities.</div>',
    unsafe_allow_html=True
)

activities = []

if resume:

    activities.append(
        (
            "📄 Resume uploaded",
            resume.get("uploaded_at", "Date not available")
        )
    )

if job:

    activities.append(
        (
            "💼 Job description saved",
            job.get("created_at", "Date not available")
        )
    )

if latest_analysis:

    activities.append(
        (
            "📊 Resume analysis completed",
            latest_analysis.get(
                "analyzed_at",
                latest_analysis.get(
                    "created_at",
                    "Date not available"
                )
            )
        )
    )

if latest_application:

    activities.append(
        (
            "📨 Job application added",
            latest_application.get(
                "created_at",
                "Date not available"
            )
        )
    )


if activities:

    with st.container(border=True):

        for activity, activity_date in activities:

            col1, col2 = st.columns(
                [3, 2],
                gap="medium"
            )

            with col1:
                st.write(f"**{activity}**")

            with col2:
                st.caption(str(activity_date))

            st.divider()

else:

    with st.container(border=True):

        st.info(
            "Your recent activities will appear here "
            "once you start using CareerLens AI."
        )


# =====================================================
# EXPLORE CAREER FEATURES
# =====================================================

st.divider()

st.markdown(
    '<div class="dashboard-section-title">'
    '🚀 Explore CareerLens AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="dashboard-subtitle">'
    'Everything you need to move forward in your career.</div>',
    unsafe_allow_html=True
)


pages = [

    (
        "📄 Resume Upload",
        "pages/3_Resume_Upload.py",
        "Upload and manage your resume"
    ),

    (
        "💼 Job Description",
        "pages/4_Job_Description.py",
        "Add your target job requirements"
    ),

    (
        "🔍 Resume Analysis",
        "pages/5_Resume_Analysis.py",
        "Analyze your resume"
    ),

    (
        "🎯 Job Match Score",
        "pages/6_Job_Match_Score.py",
        "Check your job compatibility"
    ),

    (
        "📈 Skill Analysis",
        "pages/7_Skill_Analysis.py",
        "Explore your existing skills"
    ),

    (
        "🧩 Skill Gap Analyzer",
        "pages/8_Skill_Gap_Analyzer.py",
        "Identify missing job skills"
    ),

    (
        "🤖 AI Career Insights",
        "pages/9_AI_Career_Insights.py",
        "Get personalized AI insights"
    ),

    (
        "💡 Career Recommendations",
        "pages/10_Career_Recommendations.py",
        "Discover suitable career paths"
    ),

    (
        "🎤 AI Mock Interview",
        "pages/11_AI_Mock_Interview.py",
        "Practice your interview skills"
    ),

    (
        "🧠 Technical Skill Assessment",
        "pages/17_Technical_Skill_Assessment.py",
        "Test your technical knowledge with MCQs"
    ),

    (
        "📚 Learning Roadmap",
        "pages/13_Learning_Roadmap.py",
        "Build your personalized learning plan"
    ),

    (
        "📋 Job Application Tracker",
        "pages/14_Job_Tracker.py",
        "Manage your job applications"
    ),

    (
        "📑 Final Career Report",
        "pages/15_Final_Career_Report.py",
        "View and download your career report"
    ),

    (
        "👤 Profile & Settings",
        "pages/16_Profile_Settings.py",
        "Manage your account"
    )

]


for start in range(0, len(pages), 3):

    columns = st.columns(3, gap="medium")

    for index, column in enumerate(columns):

        page_index = start + index

        if page_index >= len(pages):
            break

        label, page_path, description = pages[page_index]

        with column:

            with st.container(border=True):

                st.markdown(
                    f'<div class="dashboard-card-title">'
                    f'{escape(label)}</div>',
                    unsafe_allow_html=True
                )

                st.markdown(
                    f'<div class="dashboard-card-description">'
                    f'{escape(description)}</div>',
                    unsafe_allow_html=True
                )

                if st.button(
                    "Open Section →",
                    use_container_width=True,
                    key=f"dashboard_page_{page_index}"
                ):

                    st.switch_page(page_path)


# =====================================================
# FOOTER
# =====================================================

st.divider()

st.caption(
    "🎯 CareerLens AI | AI-Powered Resume, "
    "Job Matching & Interview Preparation System"
)

st.caption(
    "Your journey. Your skills. Your future."
)
