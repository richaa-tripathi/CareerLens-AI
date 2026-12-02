import streamlit as st
import sys
import json
import sqlite3
import logging
import re
from pathlib import Path
from io import BytesIO
from html import escape
from contextlib import contextmanager

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from navigation import show_dashboard_button
from auth import get_cookie_manager, restore_login
from database import get_latest_resume, get_latest_job_description
from resume_parser import process_resume
from jd_processor import process_job_description
from matcher import analyze_match
from ai_analyzer import generate_ai_response

logger = logging.getLogger(__name__)

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Personalized Learning Roadmap",
    page_icon="📚",
    layout="wide"
)

# =====================================================
# DREAMY INDIGO THEME
# =====================================================

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #E0DEF2 0%, #EAE8F8 55%, #F4E9F7 100%);
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1250px;
}

.roadmap-hero {
    background: linear-gradient(120deg, #686FC5 0%, #8588D9 52%, #B99AD8 100%);
    padding: 34px;
    border-radius: 24px;
    margin-bottom: 28px;
    box-shadow: 0 10px 28px rgba(75,70,145,0.19);
    position: relative;
    overflow: hidden;
}

.roadmap-hero h1 {
    color: #FFFFFF !important;
    font-size: 34px !important;
    font-weight: 800 !important;
    margin: 0 0 10px 0 !important;
}

.roadmap-hero p {
    color: #F4F2FF !important;
    font-size: 15px !important;
    margin: 0 !important;
}

.section-heading {
    color: #41436F;
    font-size: 23px;
    font-weight: 800;
    margin-top: 28px;
    margin-bottom: 15px;
}

.roadmap-info-card {
    background: rgba(255,255,255,0.82);
    border: 1px solid rgba(255,255,255,0.95);
    border-radius: 18px;
    padding: 22px;
    min-height: 112px;
    height: 100%;
    box-shadow: 0 6px 20px rgba(85,75,145,0.07);
}

.roadmap-info-label {
    color: #7776BD;
    font-size: 12px;
    font-weight: 750;
    margin-bottom: 10px;
    text-transform: uppercase;
    letter-spacing: 0.6px;
}

.roadmap-info-value {
    color: #41436F;
    font-size: 17px;
    font-weight: 750;
    overflow-wrap: anywhere;
}

.roadmap-title-card {
    background: linear-gradient(120deg, rgba(255,255,255,0.88), rgba(225,220,248,0.75));
    border: 1px solid rgba(255,255,255,0.95);
    border-radius: 19px;
    padding: 23px;
    margin-bottom: 18px;
    box-shadow: 0 6px 20px rgba(76,75,130,0.07);
}

.roadmap-title-card h3 {
    color: #41436F;
    margin-bottom: 7px;
}

.roadmap-title-card p {
    color: #77789B;
    font-size: 13px;
    margin-bottom: 0;
}

.daily-card {
    background: rgba(255,255,255,0.82);
    border: 1px solid rgba(255,255,255,0.95);
    border-radius: 15px;
    padding: 17px 19px;
    margin-bottom: 12px;
    box-shadow: 0 4px 15px rgba(76,75,130,0.06);
    overflow-wrap: anywhere;
}

.daily-card-text {
    color: #555779;
    font-size: 14px;
    line-height: 1.7;
}

.resource-card {
    background: linear-gradient(120deg, rgba(133,136,217,0.16), rgba(210,190,231,0.25));
    border: 1px solid rgba(255,255,255,0.95);
    border-radius: 15px;
    padding: 18px;
    color: #494B72;
    line-height: 1.7;
    overflow-wrap: anywhere;
}

div[data-testid="stExpander"] {
    background: rgba(255,255,255,0.68);
    border: 1px solid rgba(255,255,255,0.9);
    border-radius: 15px;
    margin-bottom: 11px;
}

[data-testid="stSelectbox"] div[data-baseweb="select"],
[data-testid="stNumberInput"] input,
[data-testid="stTextInput"] input {
    border-radius: 11px;
}

.stButton > button {
    border-radius: 12px;
    min-height: 45px;
    font-weight: 700;
    transition: all 0.2s ease;
}

.stButton > button:hover {
    border-color: #8588D9;
    color: #55558F;
}

div[data-testid="stProgressBar"] > div > div {
    background: linear-gradient(90deg, #8588D9, #B99AD8);
}

.stAlert {
    border-radius: 14px;
}

@media (max-width: 768px) {
    .roadmap-hero {
        padding: 22px;
    }

    .roadmap-hero h1 {
        font-size: 25px !important;
    }

    .section-heading {
        font-size: 19px;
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
# DATABASE FUNCTIONS
# =====================================================

def get_roadmap_connection():
    conn = sqlite3.connect("careerlens.db", timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout = 10000")
    return conn


@contextmanager
def roadmap_connection():
    conn = get_roadmap_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def create_roadmap_table():
    with roadmap_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS learning_roadmaps (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                duration INTEGER,
                settings TEXT,
                roadmap_json TEXT,
                completed_days TEXT DEFAULT '[]',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_learning_roadmaps_user_id
            ON learning_roadmaps(user_id)
        """)


def save_roadmap(user_id, duration, settings, roadmap):
    with roadmap_connection() as conn:
        conn.execute("""
            INSERT INTO learning_roadmaps
            (user_id, duration, settings, roadmap_json, completed_days)
            VALUES (?, ?, ?, ?, ?)
        """, (
            user_id,
            duration,
            json.dumps(settings, ensure_ascii=False),
            json.dumps(roadmap, ensure_ascii=False),
            json.dumps([])
        ))


def get_latest_roadmap(user_id):
    with roadmap_connection() as conn:
        return conn.execute("""
            SELECT *
            FROM learning_roadmaps
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT 1
        """, (user_id,)).fetchone()


def update_roadmap_progress(roadmap_id, user_id, completed_days):
    with roadmap_connection() as conn:
        cursor = conn.execute("""
            UPDATE learning_roadmaps
            SET completed_days = ?
            WHERE id = ? AND user_id = ?
        """, (
            json.dumps(completed_days),
            roadmap_id,
            user_id
        ))
        return cursor.rowcount > 0

# =====================================================
# ROADMAP NORMALIZATION
# =====================================================

def normalize_roadmap(roadmap, duration):

    if not isinstance(roadmap, dict):
        raise ValueError("Invalid roadmap format returned by AI.")

    title = roadmap.get("roadmap_title")

    if not isinstance(title, str) or not title.strip():
        title = "Your Personalized Learning Roadmap"

    days = roadmap.get("days")

    if not isinstance(days, list):
        raise ValueError("AI did not return a valid daily roadmap.")

    if len(days) != duration:
        raise ValueError(
            f"Roadmap contains {len(days)} days, but {duration} are required."
        )

    normalized_days = []

    for index, day in enumerate(days, start=1):

        if not isinstance(day, dict):
            raise ValueError(f"Invalid roadmap information for Day {index}.")

        topic = day.get("topic", "")

        if not isinstance(topic, str):
            topic = str(topic)

        topic = re.sub(
            r"^\s*day\s*\d+\s*[:\-–.]?\s*",
            "",
            topic,
            flags=re.IGNORECASE
        ).strip()

        if not topic:
            topic = f"Learning Topic {index}"

        tasks = day.get("tasks", [])

        if isinstance(tasks, str):
            tasks = [tasks]

        if not isinstance(tasks, list):
            tasks = []

        cleaned_tasks = [
            str(task).strip()
            for task in tasks
            if task is not None and str(task).strip()
        ]

        if not cleaned_tasks:
            cleaned_tasks = [
                f"Study the main concepts of {topic}.",
                f"Practice what you learned about {topic}.",
                "Revise the important points covered today."
            ]

        resource = day.get("resource_suggestion", "")

        if resource is None:
            resource = ""

        resource = str(resource).strip()

        if not resource:
            resource = "Use trusted online tutorials and learning resources."

        normalized_days.append({
            "day": index,
            "topic": topic,
            "tasks": cleaned_tasks,
            "resource_suggestion": resource
        })

    return {
        "roadmap_title": title.strip(),
        "days": normalized_days
    }


def validate_roadmap(roadmap, duration):

    if not isinstance(roadmap, dict):
        raise ValueError("Invalid roadmap format.")

    days = roadmap.get("days")

    if not isinstance(days, list) or len(days) != duration:
        raise ValueError(
            f"The roadmap must contain exactly {duration} days."
        )

    for index, day in enumerate(days, start=1):

        if not isinstance(day, dict):
            raise ValueError(f"Invalid information for Day {index}.")

        if day.get("day") != index:
            raise ValueError(f"Numbering issue at Day {index}.")

        if not day.get("topic"):
            raise ValueError(f"Topic is missing for Day {index}.")

        if not day.get("tasks"):
            raise ValueError(f"Tasks are missing for Day {index}.")

        if not day.get("resource_suggestion"):
            raise ValueError(
                f"Resource suggestion is missing for Day {index}."
            )

    return roadmap


def safe_completed_days(value, total_days):

    try:
        days = json.loads(value or "[]")

        if not isinstance(days, list):
            return []

        valid_days = []

        for day in days:
            if (
                isinstance(day, int)
                and not isinstance(day, bool)
                and 1 <= day <= total_days
                and day not in valid_days
            ):
                valid_days.append(day)

        return valid_days

    except (json.JSONDecodeError, TypeError):
        return []


def safe_text(value, fallback="Not specified"):

    if value is None:
        return fallback

    text_value = str(value).strip()
    return text_value if text_value else fallback

# =====================================================
# AI ROADMAP GENERATION WITH AUTOMATIC RETRIES
# =====================================================

def generate_roadmap_in_batches(
    resume_text,
    job_title,
    job_description,
    resume_skills,
    missing_skills,
    extra_skills,
    duration,
    study_hours,
    learning_level,
    learning_pace
):
    """
    Generates roadmap in batches.
    If AI returns fewer days than requested, only missing days
    are requested again. Day numbers are assigned by this function.
    """

    all_days = []
    roadmap_title = "Your Personalized Learning Roadmap"

    batch_size = 10
    max_retries_per_batch = 4

    for batch_start in range(1, duration + 1, batch_size):

        batch_end = min(batch_start + batch_size - 1, duration)

        pending_start = batch_start
        pending_end = batch_end
        retry_count = 0

        while pending_start <= batch_end:

            expected_count = pending_end - pending_start + 1

            prompt = f"""
You are an expert career learning planner.

Create a practical learning roadmap for a college student.

CANDIDATE RESUME:
{resume_text[:5000]}

TARGET JOB:
{job_title}

JOB DESCRIPTION:
{job_description[:3000]}

SKILLS ALREADY IN RESUME:
{resume_skills}

MISSING JOB SKILLS:
{missing_skills}

ADDITIONAL SKILLS REQUESTED:
{extra_skills if extra_skills else "None"}

LEARNING SETTINGS:
Total plan duration: {duration} days
Daily study time: {study_hours} hours
Learning level: {learning_level}
Learning pace: {learning_pace}

IMPORTANT CURRENT REQUEST:
Generate entries ONLY for Day {pending_start} to Day {pending_end}.
The required number of entries is exactly {expected_count}.

STRICT RULES:
1. Return one valid JSON object only.
2. Do not use Markdown code fences.
3. Do not write explanations outside JSON.
4. The days array must contain exactly {expected_count} entries.
5. Every entry must have topic, tasks and resource_suggestion.
6. Use day numbers from {pending_start} to {pending_end}.
7. Make tasks achievable within {study_hours} study hour(s) daily.
8. Prioritize missing skills relevant to the target job.
9. Include practical exercises and revision.
10. Use simple English.
11. Do not include programming code in learning instructions.
12. Avoid repeating topics from earlier days.
13. Keep each day's tasks concise and actionable.
14. Do not skip any requested day.

Return this JSON structure:

{{
    "roadmap_title": "Personalized Learning Roadmap",
    "days": [
        {{
            "day": {pending_start},
            "topic": "Example learning topic",
            "tasks": [
                "Learn the main concepts",
                "Complete a practical exercise",
                "Revise the topic"
            ],
            "resource_suggestion": "Suggested learning resource"
        }}
    ]
}}
"""

            try:
                batch_result = generate_ai_response(prompt)

            except Exception as ai_error:
                logger.exception(
                    "AI request failed for days %s to %s",
                    pending_start,
                    pending_end
                )
                raise ValueError(
                    f"AI request failed for Day {pending_start} "
                    f"to Day {pending_end}: {str(ai_error)}"
                ) from ai_error

            if not isinstance(batch_result, dict):
                raise ValueError(
                    f"AI returned an invalid response for Day "
                    f"{pending_start} to Day {pending_end}."
                )

            batch_days = batch_result.get("days", [])

            if not isinstance(batch_days, list):
                raise ValueError(
                    "AI response did not contain a valid days list."
                )

            if pending_start == 1 and not all_days:
                returned_title = batch_result.get("roadmap_title")

                if isinstance(returned_title, str) and returned_title.strip():
                    roadmap_title = returned_title.strip()

            # Keep only valid day objects.
            valid_days = [
                day for day in batch_days
                if isinstance(day, dict)
            ]

            # Do not accept more entries than requested.
            valid_days = valid_days[:expected_count]

            if not valid_days:
                retry_count += 1

                if retry_count >= max_retries_per_batch:
                    raise ValueError(
                        f"AI could not generate the missing entries "
                        f"for Day {pending_start} to Day {pending_end} "
                        f"after {max_retries_per_batch} attempts."
                    )

                continue

            # Add returned entries and assign correct numbering.
            for day_data in valid_days:

                day_index = pending_start + len(all_days) % batch_size

                topic = day_data.get("topic", "")
                if not isinstance(topic, str):
                    topic = str(topic)

                topic = topic.strip()

                tasks = day_data.get("tasks", [])

                if isinstance(tasks, str):
                    tasks = [tasks]

                if not isinstance(tasks, list):
                    tasks = []

                cleaned_tasks = [
                    str(task).strip()
                    for task in tasks
                    if task is not None and str(task).strip()
                ]

                resource = day_data.get("resource_suggestion", "")
                resource = str(resource).strip() if resource is not None else ""

                all_days.append({
                    "day": day_index,
                    "topic": topic,
                    "tasks": cleaned_tasks,
                    "resource_suggestion": resource
                })

            # Calculate which days are still missing.
            generated_in_batch = len(all_days) - (batch_start - 1)
            pending_start = batch_start + generated_in_batch

            if pending_start <= batch_end:
                retry_count += 1

                if retry_count >= max_retries_per_batch:
                    raise ValueError(
                        f"AI generated only {generated_in_batch} of "
                        f"{batch_end - batch_start + 1} entries for "
                        f"Day {batch_start} to Day {batch_end}. "
                        "Please try generating the roadmap again."
                    )

                pending_end = batch_end

    if len(all_days) != duration:
        raise ValueError(
            f"Roadmap generation incomplete: {len(all_days)} "
            f"of {duration} days were generated."
        )

    # Final numbering correction.
    for index, day in enumerate(all_days, start=1):
        day["day"] = index

    return {
        "roadmap_title": roadmap_title,
        "days": all_days
    }

# =====================================================
# INITIALIZE DATABASE
# =====================================================

try:
    create_roadmap_table()
except Exception:
    logger.exception("Unable to initialize roadmap table.")
    st.error("Unable to initialize the learning roadmap database.")
    st.stop()

# =====================================================
# PAGE HEADER
# =====================================================

st.html("""
<div class="roadmap-hero">
    <h1>📚 AI Personalized Learning Roadmap</h1>
    <p>
        Build your skills with a personalized learning journey
        based on your resume, target job and learning preferences.
    </p>
</div>
""")

# =====================================================
# LOAD USER DATA
# =====================================================

try:
    resume = get_latest_resume(user_id)
    job = get_latest_job_description(user_id)

except Exception:
    logger.exception("Unable to load resume or job description.")
    st.error("Unable to load your saved information.")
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
# JOB OVERVIEW
# =====================================================

st.markdown(
    '<div class="section-heading">📌 Your Career Goal</div>',
    unsafe_allow_html=True
)

col1, col2 = st.columns(2)

with col1:
    st.markdown(f"""
    <div class="roadmap-info-card">
        <div class="roadmap-info-label">💼 Target Job</div>
        <div class="roadmap-info-value">
            {escape(safe_text(job["job_title"]))}
        </div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="roadmap-info-card">
        <div class="roadmap-info-label">🏢 Company</div>
        <div class="roadmap-info-value">
            {escape(safe_text(job["company_name"]))}
        </div>
    </div>
    """, unsafe_allow_html=True)

# =====================================================
# PERSONALIZATION SETTINGS
# =====================================================

st.markdown(
    '<div class="section-heading">⚙️ Customize Your Learning Plan</div>',
    unsafe_allow_html=True
)

st.write(
    "Choose your preferred duration, daily study time and learning pace."
)

col1, col2 = st.columns(2)

with col1:

    duration_option = st.selectbox(
        "📅 How many days do you need?",
        ["10 Days", "15 Days", "30 Days", "Custom"],
        key="roadmap_duration_option"
    )

    if duration_option == "Custom":
        duration = int(st.number_input(
            "Enter number of days",
            min_value=1,
            max_value=90,
            value=20,
            key="roadmap_custom_duration"
        ))
    else:
        duration = int(duration_option.split()[0])

    study_hours = st.selectbox(
        "⏰ Daily Study Time",
        [1, 2, 3, 4, 5, 6],
        index=1,
        format_func=lambda x: f"{x} Hour(s)",
        key="roadmap_study_hours"
    )

with col2:

    learning_level = st.selectbox(
        "🎯 Your Learning Level",
        ["Beginner", "Intermediate"],
        key="roadmap_learning_level"
    )

    learning_pace = st.selectbox(
        "⚡ Learning Pace",
        ["Easy", "Balanced", "Intensive"],
        key="roadmap_learning_pace"
    )


extra_skills = st.text_input(
    "➕ Additional Skills You Want to Learn (Optional)",
    placeholder="Example: Excel, Power BI, AWS",
    max_chars=300,
    key="roadmap_extra_skills"
)

st.info(
    f"📅 Your plan: {duration} days  |  "
    f"⏰ {study_hours} study hour(s) daily  |  "
    f"🎯 {learning_level} level  |  "
    f"⚡ {learning_pace} pace"
)

# =====================================================
# GENERATE ROADMAP
# =====================================================

st.divider()

st.markdown(
    '<div class="section-heading">🚀 Generate Your Learning Roadmap</div>',
    unsafe_allow_html=True
)

if st.button(
    "🚀 Generate My Learning Roadmap",
    type="primary",
    use_container_width=True
):

    with st.spinner(
        "🤖 AI is preparing your personalized roadmap. "
        "Missing days will be generated automatically..."
    ):

        try:

            # PROCESS RESUME
            resume_result = process_resume(
                BytesIO(resume["file_data"])
            )

            jd_result = process_job_description(
                job["description"]
            )

            if not isinstance(resume_result, dict):
                raise ValueError("Invalid resume processing result.")

            if not isinstance(jd_result, dict):
                raise ValueError("Invalid job description processing result.")

            resume_text = resume_result.get("resume_text", "")
            resume_skills = resume_result.get("resume_skills", [])
            jd_skills = jd_result.get("jd_skills", [])

            if not resume_text:
                raise ValueError(
                    "Could not extract readable text from your resume PDF."
                )

            if not isinstance(resume_skills, list):
                resume_skills = []

            if not isinstance(jd_skills, list):
                jd_skills = []

            # FIND MISSING SKILLS
            if jd_skills:

                match_result = analyze_match(
                    resume_skills,
                    jd_skills
                )

                if not isinstance(match_result, dict):
                    raise ValueError("Invalid skill matching result.")

                missing_skills = match_result.get(
                    "missing_skills", []
                )

                if not isinstance(missing_skills, list):
                    missing_skills = []

            else:
                missing_skills = []

            # SAVE SETTINGS
            settings = {
                "duration": duration,
                "study_hours": study_hours,
                "level": learning_level,
                "pace": learning_pace,
                "extra_skills": extra_skills.strip()
            }

            # GENERATE ROADMAP
            parsed_roadmap = generate_roadmap_in_batches(
                resume_text=resume_text,
                job_title=safe_text(job["job_title"]),
                job_description=safe_text(job["description"]),
                resume_skills=resume_skills,
                missing_skills=missing_skills,
                extra_skills=extra_skills.strip(),
                duration=duration,
                study_hours=study_hours,
                learning_level=learning_level,
                learning_pace=learning_pace
            )

            # NORMALIZE AND VALIDATE
            normalized_roadmap = normalize_roadmap(
                parsed_roadmap,
                duration
            )

            roadmap = validate_roadmap(
                normalized_roadmap,
                duration
            )

            # SAVE TO SQLITE
            save_roadmap(
                user_id,
                duration,
                settings,
                roadmap
            )

            st.success("Your personalized roadmap has been saved!")
            st.rerun()

        except Exception as e:

            logger.exception("Roadmap generation failed.")

            error_message = str(e).strip()

            st.error(
                "Unable to generate your learning roadmap."
            )

            st.warning(
                error_message if error_message else
                "An unexpected error occurred. Please try again."
            )

# =====================================================
# DISPLAY SAVED ROADMAP
# =====================================================

st.divider()

st.markdown(
    '<div class="section-heading">🗓️ Your Learning Roadmap</div>',
    unsafe_allow_html=True
)

try:
    saved_roadmap = get_latest_roadmap(user_id)

except Exception:
    logger.exception("Unable to retrieve saved roadmap.")
    saved_roadmap = None
    st.error("Unable to load your saved learning roadmap.")


if saved_roadmap:

    try:

        roadmap = json.loads(saved_roadmap["roadmap_json"])
        total_days = int(saved_roadmap["duration"] or 0)

        if (
            not isinstance(roadmap, dict)
            or not isinstance(roadmap.get("days"), list)
            or total_days <= 0
        ):
            raise ValueError("Saved roadmap has an invalid structure.")

        if len(roadmap["days"]) != total_days:
            raise ValueError("Saved roadmap day count is inconsistent.")

        roadmap = normalize_roadmap(roadmap, total_days)

        completed_days = safe_completed_days(
            saved_roadmap["completed_days"],
            total_days
        )

        roadmap_id = saved_roadmap["id"]

    except (ValueError, TypeError, json.JSONDecodeError, KeyError):
        logger.exception("Saved roadmap data is invalid.")
        st.error(
            "The saved roadmap could not be displayed because "
            "its stored data is invalid."
        )
        roadmap = None

    if roadmap:

        roadmap_title = escape(
            safe_text(
                roadmap.get("roadmap_title"),
                "Personalized Learning Roadmap"
            )
        )

        st.markdown(f"""
        <div class="roadmap-title-card">
            <h3>🎯 {roadmap_title}</h3>
            <p>Your personalized day-by-day learning journey</p>
        </div>
        """, unsafe_allow_html=True)

        completed_count = len(completed_days)
        remaining_count = total_days - completed_count
        progress = completed_count / total_days

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("📅 Total Days", total_days)

        with col2:
            st.metric("✅ Completed Days", completed_count)

        with col3:
            st.metric("⏳ Remaining Days", remaining_count)

        st.progress(
            progress,
            text=f"Overall Learning Progress: {progress * 100:.1f}%"
        )

        st.divider()

        st.markdown(
            '<div class="section-heading">📖 Daily Learning Tasks</div>',
            unsafe_allow_html=True
        )

        st.write(
            "Open each day to view your learning topic, "
            "practice tasks and suggested resources."
        )

        for day_data in roadmap["days"]:

            day_number = day_data["day"]
            topic = str(day_data["topic"])
            tasks = day_data["tasks"]
            resource = str(day_data["resource_suggestion"])

            is_completed = day_number in completed_days

            with st.expander(
                f"{'✅' if is_completed else '📘'} Day {day_number}: {topic}",
                expanded=False
            ):

                st.markdown("**📌 Learning Objective**")

                st.markdown(f"""
                <div class="daily-card">
                    <div class="daily-card-text">
                        {escape(topic)}
                    </div>
                </div>
                """, unsafe_allow_html=True)

                st.markdown("**📝 Tasks to Complete**")

                for task_index, task in enumerate(tasks, start=1):

                    st.markdown(f"""
                    <div class="daily-card">
                        <div class="daily-card-text">
                            <strong>{task_index}.</strong>
                            {escape(str(task))}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

                st.markdown("**🌐 Suggested Learning Resource**")

                st.markdown(f"""
                <div class="resource-card">
                    {escape(resource)}
                </div>
                """, unsafe_allow_html=True)

                st.checkbox(
                    "Mark this day as completed",
                    value=is_completed,
                    key=f"roadmap_{roadmap_id}_day_{day_number}"
                )

        st.divider()

        if st.button(
            "💾 Save My Learning Progress",
            type="primary",
            use_container_width=True
        ):

            updated_completed_days = []

            for day_data in roadmap["days"]:

                day_number = day_data["day"]

                if st.session_state.get(
                    f"roadmap_{roadmap_id}_day_{day_number}",
                    day_number in completed_days
                ):
                    updated_completed_days.append(day_number)

            try:

                updated = update_roadmap_progress(
                    roadmap_id,
                    user_id,
                    updated_completed_days
                )

                if updated:
                    st.success("Your learning progress has been saved!")
                    st.rerun()
                else:
                    st.error("Unable to update your learning progress.")

            except Exception:
                logger.exception("Unable to save roadmap progress.")
                st.error("Unable to save your progress. Please try again.")

        if completed_count == total_days:
            st.balloons()
            st.success(
                "🎉 Congratulations! You completed your learning roadmap!"
            )

else:

    st.info(
        "You have not created a learning roadmap yet. "
        "Customize your preferences and generate your first plan."
    )

# =====================================================
# FOOTER
# =====================================================

st.divider()

st.caption(
    "CareerLens AI | Personalized Learning and Progress Tracking"
)

st.divider()

show_dashboard_button()