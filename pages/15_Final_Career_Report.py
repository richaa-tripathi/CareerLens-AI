import streamlit as st
import sys
import json
import logging
import sqlite3

from pathlib import Path
from io import BytesIO
from html import escape as html_escape
from xml.sax.saxutils import escape as xml_escape

import pandas as pd

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable
)

# ==================================================
# CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Final Career Report - CareerLens AI",
    page_icon="📄",
    layout="wide"
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from auth import get_cookie_manager, restore_login
from database import get_connection
from navigation import show_dashboard_button


# ==================================================
# AUTHENTICATION
# ==================================================

cookie_manager = get_cookie_manager()

if not restore_login(cookie_manager):
    st.warning("Please login to continue.")
    st.switch_page("pages/0_Login.py")
    st.stop()

user_id = st.session_state.get("user_id")

if not user_id:
    st.switch_page("pages/0_Login.py")
    st.stop()


# ==================================================
# DREAMY INDIGO UI
# ==================================================

st.markdown("""
<style>

.stApp {
    background: linear-gradient(
        135deg,
        #E0DEF2 0%,
        #EAE8F8 55%,
        #F4E9F7 100%
    );
}

.block-container {
    max-width: 1250px;
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* MAIN HERO */

.report-hero {
    background: linear-gradient(
        120deg,
        #626BC0 0%,
        #8588D9 52%,
        #B99AD8 100%
    );
    padding: 38px 35px;
    border-radius: 25px;
    margin-bottom: 25px;
    box-shadow: 0 12px 30px rgba(75,70,145,0.19);
    position: relative;
    overflow: hidden;
}

.report-hero h1 {
    color: #FFFFFF !important;
    font-size: 35px !important;
    font-weight: 800 !important;
    margin: 0 0 10px 0 !important;
}

.report-hero p {
    color: #F4F2FF !important;
    font-size: 15px !important;
    margin: 0 !important;
    line-height: 1.7;
}

.hero-tag {
    display: inline-block;
    background: rgba(255,255,255,0.19);
    border: 1px solid rgba(255,255,255,0.30);
    color: white;
    border-radius: 30px;
    padding: 6px 14px;
    font-size: 12px;
    font-weight: 700;
    margin-bottom: 14px;
}

/* INTRO CARD */

.info-card {
    background: rgba(255,255,255,0.80);
    border: 1px solid rgba(255,255,255,0.95);
    padding: 22px 24px;
    border-radius: 19px;
    margin: 15px 0 25px 0;
    box-shadow: 0 6px 18px rgba(85,75,145,0.06);
}

.info-card h3 {
    color: #494B83 !important;
    font-size: 19px !important;
    margin: 0 0 9px 0 !important;
}

.info-card p {
    color: #666789;
    line-height: 1.8;
    margin: 0;
}

/* SECTION HEADINGS */

.section-title {
    color: #494B83 !important;
    font-size: 22px !important;
    font-weight: 800 !important;
    margin-top: 28px !important;
    margin-bottom: 15px !important;
}

/* OVERVIEW METRICS */

div[data-testid="stHorizontalBlock"]:has(
    div[data-testid="stMetric"]
) {
    gap: 20px !important;
}

div[data-testid="stMetric"] {
    background: rgba(255,255,255,0.88);
    border: 1px solid rgba(255,255,255,0.98);
    border-radius: 18px;
    padding: 20px 16px;
    min-width: 0;
    box-shadow: 0 6px 20px rgba(85,75,145,0.08);
}

div[data-testid="stMetricLabel"] {
    color: #7776BD !important;
    font-weight: 700 !important;
}

div[data-testid="stMetricValue"] {
    color: #41436F !important;
    font-weight: 800 !important;
}

/* CONTENT CONTAINERS */

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255,255,255,0.77);
    border: 1px solid rgba(255,255,255,0.96);
    border-radius: 19px;
    padding: 12px;
    box-shadow: 0 6px 20px rgba(85,75,145,0.05);
}

/* EXPANDERS */

div[data-testid="stExpander"] {
    background: rgba(255,255,255,0.78);
    border: 1px solid rgba(255,255,255,0.95);
    border-radius: 15px;
    margin: 10px 0;
}

div[data-testid="stExpander"] summary {
    color: #494B83;
    font-weight: 700;
}

/* TEXT */

.stMarkdown p,
.stMarkdown li {
    color: #555779;
    line-height: 1.7;
}

.stMarkdown strong {
    color: #41436F;
}

/* PROGRESS */

div[data-testid="stProgressBar"] {
    background: rgba(255,255,255,0.65);
    border-radius: 20px;
}

div[data-testid="stProgressBar"] > div > div {
    background: linear-gradient(
        90deg,
        #686FC5,
        #B99AD8
    );
    border-radius: 20px;
}

/* DATAFRAME */

div[data-testid="stDataFrame"] {
    border: 1px solid rgba(255,255,255,0.95);
    border-radius: 14px;
    overflow: hidden;
}

/* BUTTONS */

.stButton > button,
.stDownloadButton > button {
    background: linear-gradient(
        100deg,
        #777BD0,
        #9692DF
    );
    color: white;
    border: none;
    border-radius: 12px;
    min-height: 45px;
    font-weight: 700;
    transition: all 0.2s ease;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background: linear-gradient(
        100deg,
        #626BC0,
        #8588D9
    );
    color: white;
    border: 1px solid #777BD0;
    box-shadow: 0 5px 14px rgba(85,75,145,0.16);
}

/* ALERTS */

.stAlert {
    border-radius: 14px;
}

/* DIVIDERS */

hr {
    border-color: rgba(120,115,180,0.20) !important;
}

/* FOOTER */

.report-footer {
    text-align: center;
    color: #8586A6;
    font-size: 12px;
    padding: 15px;
    margin-top: 15px;
}

/* MOBILE */

@media (max-width: 768px) {

    .report-hero {
        padding: 25px 20px;
    }

    .report-hero h1 {
        font-size: 26px !important;
    }

    .report-hero p {
        font-size: 13px;
    }

    .section-title {
        font-size: 19px !important;
    }

    div[data-testid="stMetric"] {
        padding: 13px 9px;
    }

    div[data-testid="stHorizontalBlock"]:has(
        div[data-testid="stMetric"]
    ) {
        gap: 10px !important;
    }

    .info-card {
        padding: 17px;
    }
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# GENERAL HELPERS
# ==================================================

def normalize_record(record):

    if record is None:
        return {}

    try:
        return dict(record)
    except (TypeError, ValueError):
        return {}


def safe_text(value, default="Not available"):

    if value is None:
        return default

    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False)

    value = str(value).strip()

    return value if value else default


def parse_value(value):

    if value is None:
        return None

    if isinstance(value, (dict, list, int, float)):
        return value

    if isinstance(value, str):
        try:
            return json.loads(value)
        except (json.JSONDecodeError, TypeError):
            return value

    return value


def format_value(value):

    value = parse_value(value)

    if value is None:
        return "Not available"

    if isinstance(value, list):
        return ", ".join(str(item) for item in value) if value else "None"

    if isinstance(value, dict):
        return json.dumps(value, ensure_ascii=False) if value else "Not available"

    return str(value)


def get_field(record, possible_names, default=None):

    for name in possible_names:
        if name in record and record[name] is not None:
            return record[name]

    return default


def get_skills(value):

    value = parse_value(value)

    if value is None:
        return []

    if isinstance(value, str):
        return [
            item.strip()
            for item in value.split(",")
            if item.strip()
        ]

    if isinstance(value, (list, tuple, set)):
        return [
            str(item).strip()
            for item in value
            if str(item).strip()
        ]

    return []


def get_latest_record(table_name):

    allowed_tables = {
        "resumes",
        "job_descriptions",
        "analysis_history",
        "learning_roadmaps"
    }

    if table_name not in allowed_tables:
        return {}

    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type='table' AND name=?",
            (table_name,)
        )

        if not cursor.fetchone():
            return {}

        cursor.execute(f"PRAGMA table_info({table_name})")

        columns = [row[1] for row in cursor.fetchall()]

        if "user_id" not in columns:
            return {}

        order_column = None

        for candidate in (
            "id",
            "created_at",
            "uploaded_at",
            "application_date"
        ):
            if candidate in columns:
                order_column = candidate
                break

        query = f"SELECT * FROM {table_name} WHERE user_id = ?"

        if order_column:
            query += f" ORDER BY {order_column} DESC"

        query += " LIMIT 1"

        cursor.execute(query, (user_id,))

        return normalize_record(cursor.fetchone())

    except Exception:
        logger.exception(
            "Unable to retrieve latest record from %s",
            table_name
        )
        return {}

    finally:
        if conn:
            conn.close()


# ==================================================
# JOB APPLICATIONS
# ==================================================

def get_applications():

    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type='table' AND name='job_applications'"
        )

        if not cursor.fetchone():
            return pd.DataFrame()

        cursor.execute(
            """
            SELECT *
            FROM job_applications
            WHERE user_id = ?
            ORDER BY id DESC
            """,
            (user_id,)
        )

        rows = cursor.fetchall()

        return pd.DataFrame([
            normalize_record(row)
            for row in rows
        ])

    except Exception:
        logger.exception("Unable to retrieve job applications")
        return pd.DataFrame()

    finally:
        if conn:
            conn.close()


# ==================================================
# ROADMAP HELPERS
# ==================================================

def get_roadmap_days(roadmap):

    for key in ("roadmap_data", "roadmap_json", "roadmap", "days"):

        if key not in roadmap:
            continue

        value = parse_value(roadmap[key])

        if isinstance(value, dict):
            days = value.get("days")

            if isinstance(days, list):
                return days

        if isinstance(value, list):
            return value

    return []


def get_completed_days(roadmap):

    value = get_field(roadmap, ["completed_days"], [])
    value = parse_value(value)

    if isinstance(value, list):
        return len(value)

    if isinstance(value, (int, float)):
        return max(0, int(value))

    return 0


# ==================================================
# AI INSIGHTS
# ==================================================

def get_ai_insights():

    insights = st.session_state.get(
        "ai_career_insights",
        {}
    )

    if not isinstance(insights, dict):
        return {}

    return insights


# ==================================================
# FETCH PROJECT DATA
# ==================================================

with st.spinner("Preparing your career report..."):

    resume = get_latest_record("resumes")
    job = get_latest_record("job_descriptions")
    analysis = get_latest_record("analysis_history")
    roadmap = get_latest_record("learning_roadmaps")
    applications = get_applications()
    ai_insights = get_ai_insights()


# ==================================================
# EXTRACT REPORT DATA
# ==================================================

resume_name = safe_text(
    get_field(resume, ["file_name", "filename", "resume_name"])
)

resume_uploaded = safe_text(
    get_field(resume, ["uploaded_at", "created_at", "upload_date"])
)

job_title = safe_text(
    get_field(job, ["job_title", "title", "role"])
)

company_name = safe_text(
    get_field(job, ["company_name", "company"])
)

job_description = safe_text(
    get_field(job, ["description", "job_description", "jd_text"])
)

match_score_raw = get_field(
    analysis,
    ["match_score", "score"],
    0
)

try:
    match_score = float(match_score_raw or 0)
except (ValueError, TypeError):
    match_score = 0.0

match_score = max(0.0, min(100.0, match_score))

matching_skills = get_skills(
    get_field(analysis, ["matching_skills"], [])
)

missing_skills = get_skills(
    get_field(analysis, ["missing_skills"], [])
)

semantic_matches = parse_value(
    get_field(analysis, ["semantic_matches"], [])
)

if not isinstance(semantic_matches, list):
    semantic_matches = []

roadmap_title = safe_text(
    get_field(roadmap, ["roadmap_title", "title"])
)

roadmap_days = get_roadmap_days(roadmap)
completed_days = get_completed_days(roadmap)

total_roadmap_days = len(roadmap_days)

completed_days = min(
    completed_days,
    total_roadmap_days
)

roadmap_percentage = (
    completed_days / total_roadmap_days * 100
    if total_roadmap_days > 0
    else 0
)


# ==================================================
# REPORT HEADER
# ==================================================

st.html("""
<div class="report-hero">
    <div class="hero-tag">✨ CAREERLENS AI • PERSONAL REPORT</div>
    <h1>📄 Final Career Report</h1>
    <p>
        Your personalized career journey, resume analysis,
        skill insights and application progress — all in one place.
    </p>
</div>
""")

st.markdown("""
<div class="info-card">
    <h3>🎯 Your Career Journey at a Glance</h3>
    <p>
        This report brings together your resume information,
        job matching results, skill gaps, career insights,
        learning roadmap and job application summary.
        Use these insights to understand your progress and plan your next step.
    </p>
</div>
""", unsafe_allow_html=True)


# ==================================================
# CAREER OVERVIEW
# ==================================================

st.markdown(
    '<div class="section-title">📊 Career Overview</div>',
    unsafe_allow_html=True
)

col1, col2, col3, col4 = st.columns(4, gap="medium")

col1.metric(
    "📄 Resume",
    "Uploaded" if resume else "Not Uploaded"
)

col2.metric(
    "💼 Job Description",
    "Available" if job else "Not Available"
)

col3.metric(
    "🎯 Match Score",
    f"{match_score:.1f}%"
)

col4.metric(
    "📨 Applications",
    len(applications)
)

st.progress(match_score / 100)

st.divider()


# ==================================================
# RESUME DETAILS
# ==================================================

st.markdown(
    '<div class="section-title">📄 Resume Details</div>',
    unsafe_allow_html=True
)

with st.container(border=True):

    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.write("**Resume File**")
        st.write(resume_name)

    with col2:
        st.write("**Upload Date**")
        st.write(resume_uploaded)

    if not resume:
        st.info("No resume has been uploaded yet.")


# ==================================================
# TARGET JOB DETAILS
# ==================================================

st.markdown(
    '<div class="section-title">💼 Target Job Details</div>',
    unsafe_allow_html=True
)

with st.container(border=True):

    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.write("**Job Title**")
        st.write(job_title)

    with col2:
        st.write("**Company**")
        st.write(company_name)

    with st.expander("📋 View Job Description"):
        st.write(job_description)

    if not job:
        st.info("No job description has been saved yet.")


# ==================================================
# MATCH ANALYSIS
# ==================================================

st.markdown(
    '<div class="section-title">🎯 Resume–Job Match Analysis</div>',
    unsafe_allow_html=True
)

with st.container(border=True):

    st.metric(
        "Resume Match Score",
        f"{match_score:.1f}%"
    )

    st.progress(match_score / 100)

    if not analysis:
        st.info("Complete Resume Analysis to view matching results.")

    col1, col2 = st.columns(2, gap="large")

    with col1:

        st.markdown("**✅ Matching Skills**")

        if matching_skills:
            for skill in matching_skills:
                st.write(f"• {skill}")
        else:
            st.write("No matching skills available.")

    with col2:

        st.markdown("**📌 Missing Skills**")

        if missing_skills:
            for skill in missing_skills:
                st.write(f"• {skill}")
        else:
            st.write("No missing skills available.")

    if semantic_matches:

        st.markdown("**🔗 Semantic Skill Matches**")

        for item in semantic_matches:

            if isinstance(item, dict):

                resume_skill = safe_text(
                    get_field(
                        item,
                        ["resume_skill", "resume"],
                        ""
                    )
                )

                jd_skill = safe_text(
                    get_field(
                        item,
                        ["jd_skill", "job_skill", "required_skill"],
                        ""
                    )
                )

                similarity = get_field(
                    item,
                    ["similarity", "score"],
                    None
                )

                if similarity is not None:
                    st.write(
                        f"• {resume_skill} → {jd_skill} "
                        f"(Similarity: {similarity})"
                    )
                else:
                    st.write(f"• {resume_skill} → {jd_skill}")

            else:
                st.write(f"• {safe_text(item)}")


# ==================================================
# AI CAREER INSIGHTS
# ==================================================

st.divider()

st.markdown(
    '<div class="section-title">🤖 AI Career Insights</div>',
    unsafe_allow_html=True
)

with st.container(border=True):

    if ai_insights:

        summary = safe_text(
            ai_insights.get("summary")
        )

        st.markdown("**✨ Career Summary**")
        st.write(summary)

        sections = [
            ("strengths", "💪 Strengths"),
            ("weaknesses", "⚠️ Areas to Improve"),
            ("suggestions", "💡 Suggestions"),
            ("interview_questions", "🎤 Interview Questions"),
            ("action_plan", "📅 Action Plan")
        ]

        for key, heading in sections:

            value = ai_insights.get(key, [])

            st.markdown(f"**{heading}**")

            if isinstance(value, str):
                st.write(value)

            elif isinstance(value, list):

                if value:
                    for item in value:
                        st.write(f"• {safe_text(item)}")
                else:
                    st.write("Not available.")

            elif isinstance(value, dict):

                for item_key, item_value in value.items():
                    st.write(
                        f"**{safe_text(item_key)}:** "
                        f"{safe_text(item_value)}"
                    )

            else:
                st.write("Not available.")

    else:
        st.info(
            "AI Career Insights are not available in the current session. "
            "Generate them from the AI Career Insights page to include them here."
        )


# ==================================================
# LEARNING ROADMAP
# ==================================================

st.divider()

st.markdown(
    '<div class="section-title">📚 Learning Roadmap Progress</div>',
    unsafe_allow_html=True
)

with st.container(border=True):

    st.write(f"**Roadmap:** {roadmap_title}")

    col1, col2, col3 = st.columns(3, gap="medium")

    col1.metric("Total Days", total_roadmap_days)
    col2.metric("Completed Days", completed_days)
    col3.metric("Progress", f"{roadmap_percentage:.1f}%")

    st.progress(roadmap_percentage / 100)

    if not roadmap:
        st.info("No learning roadmap has been generated yet.")

    elif roadmap_days:

        with st.expander("📖 View Roadmap Tasks"):

            for index, day in enumerate(roadmap_days, start=1):

                if not isinstance(day, dict):
                    continue

                day_number = day.get("day", index)
                topic = safe_text(day.get("topic"))
                tasks = day.get("tasks", [])

                st.markdown(
                    f"**Day {day_number}: {topic}**"
                )

                if isinstance(tasks, list):
                    for task in tasks:
                        st.write(f"• {safe_text(task)}")

                elif tasks:
                    st.write(safe_text(tasks))


# ==================================================
# JOB APPLICATION SUMMARY
# ==================================================

st.divider()

st.markdown(
    '<div class="section-title">📨 Job Application Summary</div>',
    unsafe_allow_html=True
)

with st.container(border=True):

    if not applications.empty:

        status_column = (
            "status"
            if "status" in applications.columns
            else None
        )

        st.metric(
            "Total Applications",
            len(applications)
        )

        if status_column:

            status_counts = (
                applications[status_column]
                .fillna("Unknown")
                .astype(str)
                .value_counts()
            )

            st.markdown("**Application Status**")

            for status, count in status_counts.items():
                st.write(f"• {status}: {count}")

        display_columns = [
            column
            for column in [
                "company_name",
                "job_role",
                "application_date",
                "status"
            ]
            if column in applications.columns
        ]

        if display_columns:

            st.dataframe(
                applications[display_columns],
                use_container_width=True,
                hide_index=True
            )

    else:
        st.info("No job applications have been recorded yet.")


# ==================================================
# REPORT TEXT GENERATION
# ==================================================

def build_report_text():

    lines = [
        "CAREERLENS AI - FINAL CAREER REPORT",
        "=" * 55,
        "",
        "1. RESUME DETAILS",
        f"Resume File: {resume_name}",
        f"Upload Date: {resume_uploaded}",
        "",
        "2. TARGET JOB DETAILS",
        f"Job Title: {job_title}",
        f"Company: {company_name}",
        "",
        "3. RESUME-JOB MATCH ANALYSIS",
        f"Match Score: {match_score:.1f}%",
        "",
        "Matching Skills:"
    ]

    if matching_skills:
        lines.extend(f"- {skill}" for skill in matching_skills)
    else:
        lines.append("No matching skills available.")

    lines.extend(["", "Missing Skills:"])

    if missing_skills:
        lines.extend(f"- {skill}" for skill in missing_skills)
    else:
        lines.append("No missing skills available.")

    lines.extend(["", "4. AI CAREER INSIGHTS"])

    if ai_insights:

        lines.append(
            safe_text(ai_insights.get("summary"))
        )

        for key, heading in [
            ("strengths", "Strengths"),
            ("weaknesses", "Areas to Improve"),
            ("suggestions", "Suggestions"),
            ("interview_questions", "Interview Questions"),
            ("action_plan", "Action Plan")
        ]:

            lines.extend(["", heading + ":"])

            value = ai_insights.get(key, [])

            if isinstance(value, list):
                lines.extend(
                    f"- {safe_text(item)}"
                    for item in value
                )

            elif isinstance(value, dict):
                lines.extend(
                    f"- {safe_text(k)}: {safe_text(v)}"
                    for k, v in value.items()
                )

            elif value:
                lines.append(str(value))

            else:
                lines.append("Not available.")

    else:
        lines.append(
            "AI insights were not available in the current session."
        )

    lines.extend([
        "",
        "5. LEARNING ROADMAP",
        f"Roadmap: {roadmap_title}",
        f"Total Days: {total_roadmap_days}",
        f"Completed Days: {completed_days}",
        f"Progress: {roadmap_percentage:.1f}%",
        "",
        "6. JOB APPLICATION SUMMARY",
        f"Total Applications: {len(applications)}"
    ])

    if not applications.empty:

        for _, row in applications.iterrows():

            lines.append(
                "- "
                + safe_text(row.get("company_name"))
                + " | "
                + safe_text(row.get("job_role"))
                + " | "
                + safe_text(row.get("status"))
            )

    lines.extend([
        "",
        "=" * 55,
        "Generated by CareerLens AI"
    ])

    return "\n".join(lines)


# ==================================================
# PDF GENERATION
# ==================================================

def create_pdf_report():

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=45,
        leftMargin=45,
        topMargin=45,
        bottomMargin=45
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "CareerLensTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=19,
        leading=24,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#6868B8"),
        spaceAfter=12
    )

    heading_style = ParagraphStyle(
        "CareerLensHeading",
        parent=styles["Heading2"],
        fontSize=13,
        leading=17,
        textColor=colors.HexColor("#6868B8"),
        spaceBefore=12,
        spaceAfter=7
    )

    body_style = ParagraphStyle(
        "CareerLensBody",
        parent=styles["BodyText"],
        fontSize=9,
        leading=14,
        spaceAfter=5
    )

    story = []

    def add_paragraph(value, style=body_style):

        text = xml_escape(safe_text(value))
        text = text.replace("\n", "<br/>")

        story.append(
            Paragraph(text, style)
        )

    def add_section(title):

        story.append(
            Paragraph(
                xml_escape(title),
                heading_style
            )
        )

    story.append(
        Paragraph("CAREERLENS AI", title_style)
    )

    story.append(
        Paragraph("FINAL CAREER REPORT", heading_style)
    )

    story.append(Spacer(1, 8))

    # Resume section

    add_section("1. Resume Details")

    add_paragraph(f"Resume File: {resume_name}")
    add_paragraph(f"Upload Date: {resume_uploaded}")

    # Job section

    add_section("2. Target Job Details")

    add_paragraph(f"Job Title: {job_title}")
    add_paragraph(f"Company: {company_name}")

    # Match section

    add_section("3. Resume-Job Match Analysis")

    add_paragraph(
        f"Resume Match Score: {match_score:.1f}%"
    )

    add_paragraph(
        "Matching Skills: "
        + format_value(matching_skills)
    )

    add_paragraph(
        "Missing Skills: "
        + format_value(missing_skills)
    )

    if semantic_matches:
        add_paragraph(
            "Semantic Matches: "
            + format_value(semantic_matches)
        )

    # AI section

    add_section("4. AI Career Insights")

    if ai_insights:

        add_paragraph(
            "Career Summary: "
            + safe_text(ai_insights.get("summary"))
        )

        for key, heading in [
            ("strengths", "Strengths"),
            ("weaknesses", "Areas to Improve"),
            ("suggestions", "Suggestions"),
            ("interview_questions", "Interview Questions"),
            ("action_plan", "Action Plan")
        ]:

            add_paragraph(
                heading + ": "
                + format_value(ai_insights.get(key))
            )

    else:

        add_paragraph(
            "AI insights were not available in the current session."
        )

    # Roadmap section

    add_section("5. Learning Roadmap")

    add_paragraph(f"Roadmap: {roadmap_title}")

    add_paragraph(
        f"Completed Days: {completed_days} / {total_roadmap_days}"
    )

    add_paragraph(
        f"Progress: {roadmap_percentage:.1f}%"
    )

    # Applications section

    add_section("6. Job Application Summary")

    add_paragraph(
        f"Total Applications: {len(applications)}"
    )

    if not applications.empty:

        application_rows = [
            [
                Paragraph("<b>Company</b>", body_style),
                Paragraph("<b>Role</b>", body_style),
                Paragraph("<b>Status</b>", body_style)
            ]
        ]

        for _, row in applications.iterrows():

            application_rows.append([
                Paragraph(
                    xml_escape(safe_text(row.get("company_name"))),
                    body_style
                ),
                Paragraph(
                    xml_escape(safe_text(row.get("job_role"))),
                    body_style
                ),
                Paragraph(
                    xml_escape(safe_text(row.get("status"))),
                    body_style
                )
            ])

        table = Table(
            application_rows,
            colWidths=[
                2.1 * inch,
                2.1 * inch,
                1.3 * inch
            ],
            repeatRows=1
        )

        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#777BD0")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.white, colors.HexColor("#F0EFFA")]),
            ("LEFTPADDING", (0, 0), (-1, -1), 7),
            ("RIGHTPADDING", (0, 0), (-1, -1), 7),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7)
        ]))

        story.append(Spacer(1, 8))
        story.append(table)

    story.append(Spacer(1, 20))

    story.append(
        HRFlowable(
            width="100%",
            thickness=1,
            color=colors.HexColor("#777BD0")
        )
    )

    story.append(Spacer(1, 8))

    add_paragraph("Generated by CareerLens AI.")

    document.build(story)

    buffer.seek(0)

    return buffer.getvalue()


# ==================================================
# DOWNLOAD REPORTS
# ==================================================

st.divider()

st.markdown(
    '<div class="section-title">📥 Download Your Career Report</div>',
    unsafe_allow_html=True
)

st.markdown("""
<div class="info-card">
    <h3>📄 Take Your Career Report With You</h3>
    <p>
        Download your personalized career report in PDF format
        for sharing or printing, or choose TXT for a simple text copy.
    </p>
</div>
""", unsafe_allow_html=True)

col1, col2 = st.columns(2, gap="large")

with col1:

    if st.button(
        "📄 Generate PDF Report",
        use_container_width=True
    ):

        try:

            pdf_data = create_pdf_report()

            st.download_button(
                label="⬇️ Download PDF",
                data=pdf_data,
                file_name="CareerLens_Final_Career_Report.pdf",
                mime="application/pdf",
                use_container_width=True
            )

        except Exception:

            logger.exception("PDF report generation failed")

            st.error(
                "Unable to generate PDF report. Please try again."
            )

with col2:

    try:

        text_report = build_report_text()

        st.download_button(
            label="⬇️ Download TXT Report",
            data=text_report.encode("utf-8"),
            file_name="CareerLens_Final_Career_Report.txt",
            mime="text/plain",
            use_container_width=True
        )

    except Exception:

        logger.exception("Text report generation failed")

        st.error(
            "Unable to prepare the text report."
        )


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.markdown("""
<div class="report-footer">
    🎯 CareerLens AI | Final Career Report
    <br>
    Your journey. Your progress. Your next opportunity.
</div>
""", unsafe_allow_html=True)

st.divider()

show_dashboard_button()
