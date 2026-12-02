import streamlit as st
import sys
import sqlite3
import logging
import pandas as pd

from pathlib import Path
from datetime import date
from html import escape
from contextlib import contextmanager

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from auth import get_cookie_manager, restore_login
from navigation import show_dashboard_button

logger = logging.getLogger(__name__)

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Job Application Tracker",
    page_icon="💼",
    layout="wide"
)

# =====================================================
# DREAMY INDIGO THEME
# =====================================================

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
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1250px;
}

.tracker-hero {
    background: linear-gradient(
        120deg,
        #686FC5 0%,
        #8588D9 52%,
        #B99AD8 100%
    );
    padding: 34px;
    border-radius: 24px;
    margin-bottom: 28px;
    box-shadow: 0 10px 28px rgba(75,70,145,0.19);
    position: relative;
    overflow: hidden;
}

.tracker-hero h1 {
    color: #FFFFFF !important;
    font-size: 34px !important;
    font-weight: 800 !important;
    margin: 0 0 10px 0 !important;
}

.tracker-hero p {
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

/* APPLICATION OVERVIEW BOX SPACING FIX */

div[data-testid="stHorizontalBlock"]:has(.metric-box) {
    gap: 28px !important;
    align-items: stretch;
}

.metric-box {
    box-sizing: border-box;
    width: 100%;
    min-width: 0;
    background: rgba(255,255,255,0.86);
    border: 1px solid rgba(255,255,255,0.95);
    border-radius: 18px;
    padding: 17px 10px;
    min-height: 145px;
    height: 100%;
    margin-bottom: 18px;
    box-shadow: 0 6px 20px rgba(85,75,145,0.08);
    text-align: center;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    overflow-wrap: anywhere;
}

.metric-icon {
    font-size: 24px;
    margin-bottom: 9px;
}

.metric-label {
    color: #7776BD;
    font-size: 12px;
    font-weight: 750;
    min-height: 32px;
    display: flex;
    align-items: center;
    justify-content: center;
}

.metric-value {
    color: #41436F;
    font-size: 27px;
    font-weight: 800;
    margin-top: 5px;
}

.tracker-note {
    background: rgba(255,255,255,0.78);
    border: 1px solid rgba(255,255,255,0.95);
    border-left: 5px solid #8588D9;
    border-radius: 14px;
    padding: 17px 20px;
    color: #555779;
    margin: 20px 0;
    line-height: 1.7;
    box-shadow: 0 5px 16px rgba(80,75,140,0.05);
}

div[data-testid="stForm"] {
    background: rgba(255,255,255,0.75);
    border: 1px solid rgba(255,255,255,0.95);
    border-radius: 19px;
    padding: 22px;
    box-shadow: 0 6px 20px rgba(85,75,145,0.06);
}

div[data-testid="stExpander"] {
    background: rgba(255,255,255,0.78);
    border: 1px solid rgba(255,255,255,0.95);
    border-radius: 15px;
    margin-bottom: 12px;
}

[data-testid="stSelectbox"] div[data-baseweb="select"],
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea {
    border-radius: 11px;
}

.stButton > button,
.stDownloadButton > button,
div[data-testid="stFormSubmitButton"] > button {
    border-radius: 12px;
    min-height: 44px;
    font-weight: 700;
    transition: all 0.2s ease;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    border-color: #8588D9;
    color: #55558F;
}

.stAlert {
    border-radius: 14px;
}

div[data-testid="stMetric"] {
    background: rgba(255,255,255,0.78);
    border: 1px solid rgba(255,255,255,0.95);
    border-radius: 15px;
    padding: 14px;
}

.tracker-footer {
    text-align: center;
    color: #8586A6;
    font-size: 12px;
    padding: 12px;
}

@media (max-width: 768px) {
    .tracker-hero {
        padding: 22px;
    }

    .tracker-hero h1 {
        font-size: 25px !important;
    }

    .section-heading {
        font-size: 19px;
    }

    div[data-testid="stHorizontalBlock"]:has(.metric-box) {
        gap: 12px !important;
    }

    .metric-box {
        min-height: 120px;
        padding: 12px 6px;
        margin-bottom: 12px;
    }

    .metric-value {
        font-size: 23px;
    }

    .metric-label {
        font-size: 11px;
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
# DATABASE CONNECTION
# =====================================================

def get_connection():
    conn = sqlite3.connect("careerlens.db", timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout = 10000")
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def database_connection():
    conn = get_connection()

    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


# =====================================================
# DATABASE TABLE
# =====================================================

def create_tracker_table():

    with database_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS job_applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                company_name TEXT NOT NULL,
                job_role TEXT NOT NULL,
                application_date TEXT,
                job_location TEXT,
                job_type TEXT,
                status TEXT,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_job_applications_user_id
            ON job_applications(user_id)
        """)


# =====================================================
# APPLICATION FUNCTIONS
# =====================================================

def add_application(
    user_id,
    company,
    role,
    application_date,
    location,
    job_type,
    status,
    notes
):

    with database_connection() as conn:

        conn.execute("""
            INSERT INTO job_applications (
                user_id,
                company_name,
                job_role,
                application_date,
                job_location,
                job_type,
                status,
                notes
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            user_id,
            company,
            role,
            str(application_date),
            location,
            job_type,
            status,
            notes
        ))


def get_applications(user_id):

    with database_connection() as conn:

        return conn.execute("""
            SELECT *
            FROM job_applications
            WHERE user_id = ?
            ORDER BY id DESC
        """, (user_id,)).fetchall()


def update_status(application_id, user_id, status):

    with database_connection() as conn:

        cursor = conn.execute("""
            UPDATE job_applications
            SET status = ?
            WHERE id = ? AND user_id = ?
        """, (
            status,
            application_id,
            user_id
        ))

        return cursor.rowcount > 0


def delete_application(application_id, user_id):

    with database_connection() as conn:

        cursor = conn.execute("""
            DELETE FROM job_applications
            WHERE id = ? AND user_id = ?
        """, (
            application_id,
            user_id
        ))

        return cursor.rowcount > 0


# =====================================================
# CSV REPORT
# =====================================================

def create_csv_report(applications):

    report_data = []

    for item in applications:

        report_data.append({
            "Company": item["company_name"],
            "Job Role": item["job_role"],
            "Application Date": item["application_date"],
            "Location": item["job_location"],
            "Job Type": item["job_type"],
            "Status": item["status"],
            "Notes": item["notes"]
        })

    df = pd.DataFrame(report_data)

    for column in df.columns:

        df[column] = df[column].apply(
            lambda value: (
                "'" + str(value)
                if isinstance(value, str)
                and value.lstrip().startswith(("=", "+", "-", "@"))
                else value
            )
        )

    return df.to_csv(index=False).encode("utf-8-sig")


# =====================================================
# INITIALIZE DATABASE
# =====================================================

try:
    create_tracker_table()

except Exception:
    logger.exception("Unable to initialize job application tracker.")
    st.error("Unable to initialize the Job Application Tracker.")
    show_dashboard_button()
    st.stop()


# =====================================================
# PAGE HEADER
# =====================================================

st.html("""
<div class="tracker-hero">
    <h1>💼 Job Application Tracker</h1>
    <p>
        Keep track of your applications, follow your interview journey
        and stay organized throughout your career search.
    </p>
</div>
""")


# =====================================================
# ADD NEW APPLICATION
# =====================================================

st.markdown(
    '<div class="section-heading">➕ Add New Job Application</div>',
    unsafe_allow_html=True
)

with st.form("application_form"):

    col1, col2 = st.columns(2)

    with col1:

        company = st.text_input(
            "Company Name *",
            placeholder="Example: ABC Technologies",
            max_chars=150
        )

        role = st.text_input(
            "Job Role *",
            placeholder="Example: Python Developer",
            max_chars=150
        )

        application_date = st.date_input(
            "Application Date",
            value=date.today(),
            max_value=date.today()
        )

        location = st.text_input(
            "Job Location",
            placeholder="Example: Bhopal",
            max_chars=150
        )

    with col2:

        job_type = st.selectbox(
            "Job Type",
            ["Full-time", "Part-time", "Internship", "Remote"]
        )

        status = st.selectbox(
            "Application Status",
            [
                "Applied",
                "Under Review",
                "Interview",
                "Selected",
                "Rejected",
                "Withdrawn"
            ]
        )

        notes = st.text_area(
            "Additional Notes",
            placeholder="Interview date, recruiter details or other notes...",
            height=130,
            max_chars=2000
        )

    submitted = st.form_submit_button(
        "💾 Save Application",
        use_container_width=True
    )

    if submitted:

        if not company.strip() or not role.strip():

            st.error(
                "Please enter both Company Name and Job Role."
            )

        else:

            try:

                add_application(
                    user_id,
                    company.strip(),
                    role.strip(),
                    application_date,
                    location.strip(),
                    job_type,
                    status,
                    notes.strip()
                )

                st.success("Job application saved successfully!")
                st.rerun()

            except Exception:

                logger.exception("Unable to save job application.")
                st.error(
                    "Unable to save your application. Please try again."
                )


st.divider()

# =====================================================
# LOAD APPLICATIONS
# =====================================================

try:
    applications = get_applications(user_id)

except Exception:
    logger.exception("Unable to load job applications.")
    st.error("Unable to load your job applications.")
    applications = []


# =====================================================
# APPLICATION OVERVIEW
# =====================================================

st.markdown(
    '<div class="section-heading">📊 Application Overview</div>',
    unsafe_allow_html=True
)

if applications:

    total = len(applications)

    status_counts = {
        "Applied": 0,
        "Under Review": 0,
        "Interview": 0,
        "Selected": 0,
        "Rejected": 0,
        "Withdrawn": 0
    }

    for item in applications:
        current = item["status"] or "Applied"

        if current in status_counts:
            status_counts[current] += 1

    metrics = [
        ("📁", "Total Applications", total),
        ("📨", "Applied", status_counts["Applied"]),
        ("🔍", "Under Review", status_counts["Under Review"]),
        ("🎯", "Interviews", status_counts["Interview"]),
        ("🏆", "Selected", status_counts["Selected"]),
        ("❌", "Rejected", status_counts["Rejected"])
    ]

    metric_cols = st.columns(3, gap="large")

    for index, (icon, label, value) in enumerate(metrics):

        with metric_cols[index % 3]:

            st.markdown(f"""
            <div class="metric-box">
                <div class="metric-icon">{icon}</div>
                <div class="metric-label">{label}</div>
                <div class="metric-value">{value}</div>
            </div>
            """, unsafe_allow_html=True)

    # CAREER INSIGHT

    success_rate = (status_counts["Selected"] / total) * 100

    st.markdown(f"""
    <div class="tracker-note">
        <b>Career Progress Insight</b><br>
        You have received {status_counts["Selected"]} selection(s)
        from {total} application(s). Your current selection rate is
        <b>{success_rate:.1f}%</b>.
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    # =================================================
    # FILTER APPLICATIONS
    # =================================================

    st.markdown(
        '<div class="section-heading">🔎 Filter Applications</div>',
        unsafe_allow_html=True
    )

    status_options = [
        "All",
        "Applied",
        "Under Review",
        "Interview",
        "Selected",
        "Rejected",
        "Withdrawn"
    ]

    selected_filter = st.selectbox(
        "Filter by Status",
        status_options,
        key="application_status_filter"
    )

    filtered = [
        dict(item)
        for item in applications
        if selected_filter == "All"
        or item["status"] == selected_filter
    ]

    # =================================================
    # APPLICATION LIST
    # =================================================

    st.markdown(
        '<div class="section-heading">📂 Your Job Applications</div>',
        unsafe_allow_html=True
    )

    if filtered:

        for item in filtered:

            company_name = escape(
                str(item["company_name"] or "")
            )

            job_role = escape(
                str(item["job_role"] or "")
            )

            current_status = item["status"] or "Applied"

            with st.expander(
                f"🏢 {company_name} — {job_role} | {current_status}"
            ):

                col1, col2 = st.columns(2)

                with col1:

                    st.write("**Company:**", item["company_name"])
                    st.write("**Job Role:**", item["job_role"])
                    st.write(
                        "**Application Date:**",
                        item["application_date"] or "Not specified"
                    )
                    st.write(
                        "**Location:**",
                        item["job_location"] or "Not specified"
                    )

                with col2:

                    st.write(
                        "**Job Type:**",
                        item["job_type"] or "Not specified"
                    )
                    st.write("**Current Status:**", current_status)
                    st.write(
                        "**Notes:**",
                        item["notes"] or "No notes added"
                    )

                st.divider()

                status_list = [
                    "Applied",
                    "Under Review",
                    "Interview",
                    "Selected",
                    "Rejected",
                    "Withdrawn"
                ]

                new_status = st.selectbox(
                    "Update Application Status",
                    status_list,
                    index=(
                        status_list.index(current_status)
                        if current_status in status_list
                        else 0
                    ),
                    key=f"status_{item['id']}"
                )

                col1, col2 = st.columns(2)

                with col1:

                    if st.button(
                        "🔄 Update Status",
                        key=f"update_{item['id']}",
                        use_container_width=True
                    ):

                        try:

                            updated = update_status(
                                item["id"],
                                user_id,
                                new_status
                            )

                            if updated:
                                st.success("Status updated successfully!")
                                st.rerun()
                            else:
                                st.error(
                                    "Application could not be updated."
                                )

                        except Exception:

                            logger.exception(
                                "Unable to update application status."
                            )

                            st.error(
                                "Unable to update status. Please try again."
                            )

                with col2:

                    if st.button(
                        "🗑️ Delete Application",
                        key=f"delete_{item['id']}",
                        use_container_width=True
                    ):

                        try:

                            deleted = delete_application(
                                item["id"],
                                user_id
                            )

                            if deleted:
                                st.success("Application deleted.")
                                st.rerun()
                            else:
                                st.error(
                                    "Application could not be deleted."
                                )

                        except Exception:

                            logger.exception(
                                "Unable to delete job application."
                            )

                            st.error(
                                "Unable to delete application. Please try again."
                            )

    else:
        st.info("No applications found for this status.")

    st.divider()

    # =================================================
    # DOWNLOAD REPORT
    # =================================================

    st.markdown(
        '<div class="section-heading">📥 Download Application Report</div>',
        unsafe_allow_html=True
    )

    try:

        csv_data = create_csv_report(applications)

        st.download_button(
            "📥 Download Job Application Report (CSV)",
            data=csv_data,
            file_name="CareerLens_Job_Applications.csv",
            mime="text/csv",
            use_container_width=True
        )

    except Exception:

        logger.exception("Unable to generate application report.")
        st.error("Unable to generate the application report.")

else:

    st.info(
        "📭 No Applications Yet. Add your first job application "
        "using the form above. Your application journey will appear here."
    )


# =====================================================
# FOOTER
# =====================================================

st.divider()

st.markdown("""
<div class="tracker-footer">
    CareerLens AI | Job Application Management
</div>
""", unsafe_allow_html=True)

st.divider()

show_dashboard_button()