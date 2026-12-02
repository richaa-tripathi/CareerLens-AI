import streamlit as st
import sys
import logging
from pathlib import Path
from html import escape
from io import BytesIO

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from database import save_resume, get_latest_resume
from navigation import show_dashboard_button
from auth import get_cookie_manager, restore_login
from resume_parser import process_resume

logger = logging.getLogger(__name__)


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Resume Upload - CareerLens AI",
    page_icon="📄",
    layout="wide"
)


# =====================================================
# LOGIN CHECK
# =====================================================

cookie_manager = get_cookie_manager()

if not restore_login(cookie_manager):
    st.warning("Please login first.")
    st.switch_page("pages/0_Login.py")
    st.stop()

if not st.session_state.get("logged_in", False):
    st.warning("Please login first.")
    st.switch_page("pages/0_Login.py")
    st.stop()

user_id = st.session_state.get("user_id")

if not user_id:
    st.error("User session not found. Please login again.")
    st.switch_page("pages/0_Login.py")
    st.stop()


# =====================================================
# DREAMY INDIGO PROFESSIONAL THEME
# =====================================================

st.markdown("""
<style>

/* MAIN BACKGROUND */

.stApp {
    background:
        radial-gradient(
            circle at 5% 5%,
            rgba(169, 154, 224, 0.17),
            transparent 32%
        ),
        radial-gradient(
            circle at 95% 90%,
            rgba(126, 159, 218, 0.16),
            transparent 35%
        ),
        linear-gradient(
            135deg,
            #E0DEF2,
            #ECEAF8,
            #DCD9F0
        );
}

/* PAGE CONTAINER */

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* HERO SECTION */

.resume-hero {
    background: linear-gradient(
        120deg,
        #777BD0 0%,
        #9692DF 52%,
        #B18BCF 100%
    );
    padding: 34px;
    border-radius: 23px;
    margin: 5px 0 27px 0;
    color: white;
    box-shadow: 0 10px 28px rgba(105, 100, 180, 0.18);
    position: relative;
    overflow: hidden;
}

.resume-hero h1 {
    color: white !important;
    font-size: 34px !important;
    font-weight: 850 !important;
    margin: 0 0 10px 0 !important;
}

.resume-hero p {
    color: rgba(255,255,255,0.95) !important;
    font-size: 15px;
    line-height: 1.7;
    margin: 0;
}

.hero-tag {
    display: inline-block;
    background: rgba(255,255,255,0.18);
    border: 1px solid rgba(255,255,255,0.30);
    border-radius: 20px;
    padding: 6px 12px;
    margin-top: 15px;
    font-size: 12px;
    font-weight: 650;
}

/* SECTION HEADINGS */

.resume-section-title {
    color: #454675;
    font-size: 22px;
    font-weight: 800;
    margin: 10px 0 5px 0;
}

.resume-section-subtitle {
    color: #777995;
    font-size: 13px;
    line-height: 1.7;
    margin-bottom: 16px;
}

/* INFORMATION CARDS */

.resume-info-card {
    background: rgba(255,255,255,0.76);
    border: 1px solid rgba(255,255,255,0.95);
    border-radius: 18px;
    padding: 21px;
    min-height: 145px;
    margin-bottom: 12px;
    box-shadow: 0 6px 19px rgba(85,75,145,0.07);
    transition: transform 0.2s ease;
}

.resume-info-card h4 {
    color: #55558C;
    font-size: 16px;
    font-weight: 800;
    margin: 0 0 10px 0;
}

.resume-info-card p {
    color: #777995;
    font-size: 13px;
    margin: 0;
    line-height: 1.7;
}

/* SAVED RESUME CARD */

.resume-saved-card {
    background: linear-gradient(
        120deg,
        #F0F5FF,
        #F5F0FF
    );
    border: 1px solid #D8D8F1;
    border-radius: 18px;
    padding: 22px;
    margin: 12px 0;
    box-shadow: 0 6px 18px rgba(85,75,145,0.07);
}

.resume-saved-card h4 {
    color: #4E528F;
    font-size: 17px;
    font-weight: 800;
    margin: 0 0 10px 0;
}

.resume-saved-card p {
    color: #777995;
    margin: 5px 0;
    font-size: 13px;
    line-height: 1.6;
}

/* ATS REPORT CARD */

.ats-card {
    background: rgba(255,255,255,0.78);
    border: 1px solid #E0DDF5;
    border-radius: 19px;
    padding: 22px;
    margin: 12px 0;
    box-shadow: 0 6px 18px rgba(85,75,145,0.06);
}

/* ATS SKILL CHIPS */

.ats-chip {
    display: inline-block;
    background: #E8E6FA;
    color: #55558F;
    border: 1px solid #D4D1EF;
    border-radius: 20px;
    padding: 7px 13px;
    margin: 5px 5px 5px 0;
    font-size: 12px;
    font-weight: 650;
}

/* SECTION STATUS */

.section-status {
    background: rgba(255,255,255,0.70);
    border: 1px solid #E3E0F3;
    border-radius: 11px;
    padding: 11px 14px;
    margin-bottom: 9px;
    color: #55558C;
    font-size: 13px;
    font-weight: 600;
}

/* UPLOADER */

div[data-testid="stFileUploader"] {
    background: rgba(255,255,255,0.75);
    border: 1.5px dashed #AAA6DF;
    border-radius: 17px;
    padding: 17px;
}

/* INPUT BUTTONS */

div.stButton > button {
    border-radius: 12px;
    font-weight: 700;
    min-height: 45px;
    transition: all 0.2s ease;
    border: 1px solid #D9D5EF;
}

div.stButton > button[kind="primary"] {
    background: linear-gradient(
        110deg,
        #777BD0,
        #A99BE6
    );
    border: none;
    color: white;
}

div.stButton > button[kind="primary"]:hover {
    background: linear-gradient(
        110deg,
        #686CC2,
        #9689D9
    );
    border: none;
    color: white;
    box-shadow: 0 6px 15px rgba(105,100,190,0.19);
}

/* METRICS */

div[data-testid="stMetric"] {
    background: rgba(255,255,255,0.78);
    border: 1px solid #E0DDF5;
    border-radius: 15px;
    padding: 15px;
    box-shadow: 0 5px 15px rgba(85,75,145,0.05);
}

div[data-testid="stMetricLabel"] {
    color: #777995;
}

div[data-testid="stMetricValue"] {
    color: #55558F;
    font-weight: 800;
}

/* PROGRESS BAR */

div[data-testid="stProgressBar"] > div > div {
    background: linear-gradient(
        90deg,
        #777BD0,
        #B18BCF
    );
    border-radius: 10px;
}

/* ALERTS */

div[data-testid="stAlert"] {
    border-radius: 13px;
}

/* FOOTER */

.resume-footer {
    text-align: center;
    color: #8989A5;
    font-size: 12px;
    line-height: 1.8;
    padding: 15px;
}

/* DIVIDER */

hr {
    border-color: rgba(145,140,190,0.20);
}

/* MOBILE RESPONSIVE */

@media (max-width: 600px) {

    .block-container {
        padding: 1.1rem 1rem 2rem 1rem;
    }

    .resume-hero {
        padding: 23px;
        border-radius: 19px;
    }

    .resume-hero h1 {
        font-size: 27px !important;
    }

    .resume-hero p {
        font-size: 13px;
    }

    .resume-section-title {
        font-size: 19px;
    }

    .resume-info-card {
        min-height: auto;
        padding: 17px;
    }

    .resume-saved-card {
        padding: 17px;
    }

    .ats-card {
        padding: 16px;
    }
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# PDF VALIDATION
# =====================================================

def validate_pdf(file_bytes):

    if not file_bytes:
        return False, "The selected file is empty."

    if not file_bytes.startswith(b"%PDF-"):
        return False, "The selected file does not appear to be a valid PDF."

    return True, ""


# =====================================================
# ATS REPORT FUNCTION
# =====================================================

def show_ats_report(file_bytes):

    try:

        is_valid, error_message = validate_pdf(file_bytes)

        if not is_valid:
            st.error(error_message)
            return

        resume_file = BytesIO(file_bytes)

        result = process_resume(resume_file)

        if not isinstance(result, dict):
            st.error("Unable to process this resume.")
            return

        resume_text = result.get("resume_text", "")

        if not resume_text:
            st.error(
                "Could not extract text from this PDF. "
                "It may be scanned or image-based."
            )
            return

        st.divider()

        st.html("""
        <div class="resume-section-title">
            🤖 ATS Resume Check
        </div>
        <div class="resume-section-subtitle">
            Review your resume structure, detected skills
            and improvement opportunities.
        </div>
        """)

        st.caption(
            "This is an initial structure-based indicator, "
            "not a certified ATS score."
        )

        # SCORE AND BASIC METRICS

        try:
            score = int(
                result.get("ats_structure_score", 0) or 0
            )
            score = max(0, min(score, 100))

        except (ValueError, TypeError):
            score = 0

        try:
            word_count = int(result.get("word_count", 0) or 0)
        except (ValueError, TypeError):
            word_count = 0

        resume_skills = result.get("resume_skills", []) or []

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "ATS Structure Score",
                f"{score}/100"
            )

        with col2:
            st.metric(
                "Resume Word Count",
                word_count
            )

        with col3:
            st.metric(
                "Detected Skills",
                len(resume_skills)
            )

        st.progress(score / 100)

        if score >= 80:
            st.success("Good resume structure detected!")

        elif score >= 50:
            st.info("Your resume has room for improvement.")

        else:
            st.warning(
                "Several important resume elements may be missing."
            )

        # RESUME SECTION CHECK

        st.markdown("#### 📑 Resume Section Check")

        sections = result.get("detected_sections", {}) or {}

        section_labels = {
            "contact": "Contact",
            "education": "Education",
            "experience": "Experience",
            "skills": "Skills",
            "projects": "Projects",
            "certifications": "Certifications"
        }

        section_col1, section_col2 = st.columns(2)

        for index, (key, label) in enumerate(section_labels.items()):

            found = sections.get(key, False)

            target_col = (
                section_col1 if index % 2 == 0
                else section_col2
            )

            with target_col:

                if found:
                    st.success(f"✓ {label} section detected")

                else:
                    st.warning(f"⚠ {label} section not detected")

        # CONTACT INFORMATION

        st.markdown("#### 📞 Contact Information")

        contact = result.get("contact_information", {}) or {}

        emails = contact.get("emails", []) or []
        phone_numbers = contact.get("phone_numbers", []) or []

        contact_col1, contact_col2 = st.columns(2)

        with contact_col1:

            if emails:
                st.success("Email detected")
            else:
                st.warning("Email not detected")

        with contact_col2:

            if phone_numbers:
                st.success("Phone number detected")
            else:
                st.warning("Phone number not detected")

        # ACTION VERBS

        st.markdown("#### ✍️ Action Verb Analysis")

        verbs = result.get("action_verb_analysis", {}) or {}

        strong_verbs = verbs.get("strong_verbs", []) or []
        weak_verbs = verbs.get("weak_verbs", []) or []

        if strong_verbs:

            safe_verbs = ", ".join(
                escape(str(verb))
                for verb in strong_verbs
            )

            st.html(
                f"""
                <div class="ats-card">
                    <b style="color:#477C68;">
                        ✓ Strong Action Verbs
                    </b>
                    <p style="color:#777995;line-height:1.8;">
                        {safe_verbs}
                    </p>
                </div>
                """
            )

        else:
            st.info("No strong action verbs detected.")

        if weak_verbs:

            safe_weak_verbs = ", ".join(
                escape(str(verb))
                for verb in weak_verbs
            )

            st.html(
                f"""
                <div class="ats-card">
                    <b style="color:#A36B55;">
                        ⚠ Phrases to Review
                    </b>
                    <p style="color:#777995;line-height:1.8;">
                        {safe_weak_verbs}
                    </p>
                </div>
                """
            )

        else:
            st.success("No predefined weak phrases detected.")

        # ACHIEVEMENT INDICATORS

        st.markdown("#### 🏆 Achievement Indicators")

        achievements = (
            result.get("achievement_analysis", {}) or {}
        )

        if achievements.get("has_numbers", False):

            number_count = achievements.get(
                "number_count",
                0
            )

            st.info(
                f"{number_count} numeric values detected. "
                "Review whether these represent measurable achievements."
            )

        else:

            st.warning(
                "No numeric values detected. "
                "Consider adding measurable achievements where relevant."
            )

        # DETECTED SKILLS

        st.markdown("#### 🧩 Detected Technical Skills")

        if resume_skills:

            skill_html = "".join(
                f'<span class="ats-chip">{escape(str(skill))}</span>'
                for skill in resume_skills
            )

            st.html(
                f"""
                <div style="line-height:2.5;">
                    {skill_html}
                </div>
                """
            )

        else:

            st.info(
                "No predefined technical skills detected."
            )

        # IMPROVEMENT SUGGESTIONS

        suggestions = []

        if not emails:
            suggestions.append(
                "Add a clearly visible professional email address."
            )

        if not phone_numbers:
            suggestions.append(
                "Add a contact phone number."
            )

        for key, label in section_labels.items():

            if key != "contact" and not sections.get(key, False):

                suggestions.append(
                    f"Consider adding a clearly labelled "
                    f"{label} section if relevant."
                )

        if weak_verbs:

            suggestions.append(
                "Replace vague phrases with specific "
                "action verbs where accurate."
            )

        if not achievements.get("has_numbers", False):

            suggestions.append(
                "Add measurable results to relevant "
                "achievements where possible."
            )

        st.markdown("#### 💡 Improvement Suggestions")

        if suggestions:

            for index, suggestion in enumerate(suggestions, 1):
                st.write(f"{index}. {suggestion}")

        else:

            st.success(
                "No basic structure suggestions identified."
            )

        st.caption(
            "Note: ATS results are based on predefined structure "
            "and skill checks. They do not guarantee an employer's ATS result."
        )

    except Exception:

        logger.exception("ATS resume analysis failed.")

        st.error(
            "ATS analysis could not be completed. "
            "Please check the PDF and try again."
        )


# =====================================================
# PAGE HEADER
# =====================================================

st.html("""
<div class="resume-hero">

    <h1>📄 Resume Upload</h1>

    <p>
        Your career journey starts here.
        Upload your resume and let CareerLens AI
        understand your professional profile.
    </p>

    <div class="hero-tag">
        ✨ Upload • Analyze • Improve
    </div>

</div>
""")


# =====================================================
# INTRODUCTION CARDS
# =====================================================

col1, col2, col3 = st.columns(3)

with col1:

    st.html("""
    <div class="resume-info-card">
        <h4>📑 PDF Format</h4>
        <p>
            Upload your resume in PDF format
            for resume text extraction and analysis.
        </p>
    </div>
    """)

with col2:

    st.html("""
    <div class="resume-info-card">
        <h4>🔒 Account Storage</h4>
        <p>
            Save your uploaded resume to your account
            and access it later.
        </p>
    </div>
    """)

with col3:

    st.html("""
    <div class="resume-info-card">
        <h4>✨ ATS Analysis</h4>
        <p>
            Review resume structure, detected skills
            and possible improvement areas.
        </p>
    </div>
    """)


# =====================================================
# PREVIOUSLY SAVED RESUME
# =====================================================

st.html("""
<div class="resume-section-title">
    📂 Your Saved Resume
</div>

<div class="resume-section-subtitle">
    Continue with your previously uploaded resume.
</div>
""")


saved_resume = None

try:

    saved_resume = get_latest_resume(user_id)

except Exception:

    logger.exception("Unable to retrieve saved resume.")

    st.error(
        "Unable to retrieve your saved resume right now."
    )


if saved_resume:

    saved_filename = str(
        saved_resume["file_name"]
    )

    safe_filename = escape(saved_filename)

    st.html(f"""
    <div class="resume-saved-card">

        <h4>✅ Resume Available</h4>

        <p>
            <b>File name:</b> {safe_filename}
        </p>

        <p>
            You can continue using this saved resume
            without uploading it again.
        </p>

    </div>
    """)

    if st.button(
        "📂 Use Saved Resume",
        type="secondary",
        use_container_width=True
    ):

        try:

            saved_bytes = bytes(
                saved_resume["file_data"]
            )

            is_valid, error_message = validate_pdf(
                saved_bytes
            )

            if not is_valid:

                st.error(error_message)

            else:

                st.session_state["resume_file_bytes"] = saved_bytes

                st.session_state["resume_file_name"] = (
                    saved_filename
                )

                st.success(
                    "Saved resume loaded successfully!"
                )

        except Exception:

            logger.exception(
                "Unable to load saved resume."
            )

            st.error(
                "Unable to load the saved resume."
            )

else:

    st.info(
        "No saved resume found. Upload your resume below to get started."
    )


# =====================================================
# ANALYZE LOADED RESUME
# =====================================================

saved_resume_bytes = st.session_state.get(
    "resume_file_bytes"
)

if saved_resume_bytes:

    saved_resume_name = st.session_state.get(
        "resume_file_name",
        "Saved Resume"
    )

    st.caption(
        f"Currently loaded resume: {escape(str(saved_resume_name))}"
    )

    if st.button(
        "🔍 Analyze Loaded Resume with ATS",
        use_container_width=True,
        key="analyze_loaded_resume"
    ):

        show_ats_report(saved_resume_bytes)


st.write("")


# =====================================================
# UPLOAD NEW RESUME
# =====================================================

st.html("""
<div class="resume-section-title">
    📤 Upload a New Resume
</div>

<div class="resume-section-subtitle">
    Choose a PDF file from your device.
</div>
""")


uploaded_file = st.file_uploader(
    "Choose your Resume (PDF)",
    type=["pdf"],
    help="Only PDF files are accepted.",
    key="resume_upload_file"
)


if uploaded_file is not None:

    file_bytes = uploaded_file.getvalue()

    safe_uploaded_filename = escape(
        uploaded_file.name
    )

    st.success(
        f"Selected file: {uploaded_file.name}"
    )

    st.caption(
        f"File size: {len(file_bytes) / 1024:.2f} KB"
    )

    is_valid, error_message = validate_pdf(file_bytes)

    if not is_valid:

        st.error(error_message)

    else:

        st.html("""
        <div class="resume-saved-card">

            <h4>📄 PDF Ready for Processing</h4>

            <p>
                Your PDF file has passed the basic file signature check.
                You can now save it or run the ATS structure analysis.
            </p>

        </div>
        """)

        # SAVE RESUME

        if st.button(
            "💾 Save Resume to My Account",
            type="primary",
            use_container_width=True
        ):

            try:

                save_resume(
                    user_id,
                    uploaded_file.name,
                    file_bytes
                )

                st.session_state["resume_file_bytes"] = (
                    file_bytes
                )

                st.session_state["resume_file_name"] = (
                    uploaded_file.name
                )

                st.success(
                    "🎉 Resume saved successfully to your account!"
                )

            except Exception:

                logger.exception(
                    "Unable to save uploaded resume."
                )

                st.error(
                    "Could not save your resume. "
                    "Please try again."
                )

        # DIRECT ATS ANALYSIS

        if st.button(
            "🤖 Check ATS Resume Score",
            use_container_width=True
        ):

            show_ats_report(file_bytes)


# =====================================================
# FOOTER
# =====================================================

st.divider()

st.html("""
<div class="resume-footer">

    CareerLens AI | Resume Analysis System

    <br>

    Upload • Analyze • Improve • Grow

</div>
""")


# =====================================================
# BACK TO DASHBOARD
# =====================================================

st.divider()

show_dashboard_button()