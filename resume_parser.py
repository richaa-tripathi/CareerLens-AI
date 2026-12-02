import re
import logging

from pypdf import PdfReader
from utils import clean_text


logger = logging.getLogger(__name__)


# --------------------------------------------------
# SKILL DATABASE
# --------------------------------------------------

SKILL_LIST = [
    "python",
    "java",
    "c++",
    "javascript",
    "html",
    "css",
    "sql",
    "mysql",
    "mongodb",
    "git",
    "github",
    "docker",
    "aws",
    "react",
    "node.js",
    "express",
    "machine learning",
    "deep learning",
    "data analysis",
    "pandas",
    "numpy",
    "streamlit"
]


# --------------------------------------------------
# ATS SECTION KEYWORDS
# --------------------------------------------------

SECTION_KEYWORDS = {
    "contact": [
        "contact",
        "email",
        "phone",
        "mobile"
    ],

    "education": [
        "education",
        "academic qualification",
        "academic background",
        "academic details",
        "educational background"
    ],

    "experience": [
        "experience",
        "work experience",
        "professional experience",
        "internship",
        "work history",
        "employment history"
    ],

    "skills": [
        "skills",
        "technical skills",
        "key skills",
        "core competencies",
        "technical expertise"
    ],

    "projects": [
        "projects",
        "personal projects",
        "academic projects",
        "project experience"
    ],

    "certifications": [
        "certifications",
        "certificates",
        "licenses",
        "professional certifications"
    ]
}


# --------------------------------------------------
# ACTION VERBS
# --------------------------------------------------

WEAK_ACTION_VERBS = [
    "worked on",
    "helped",
    "assisted",
    "responsible for",
    "did",
    "made",
    "handled",
    "participated in"
]


STRONG_ACTION_VERBS = [
    "developed",
    "designed",
    "implemented",
    "created",
    "managed",
    "analyzed",
    "built",
    "optimized",
    "automated",
    "improved",
    "achieved",
    "led",
    "engineered",
    "launched"
]


# --------------------------------------------------
# ACHIEVEMENT KEYWORDS
# --------------------------------------------------

ACHIEVEMENT_KEYWORDS = [
    "%",
    "percent",
    "users",
    "customers",
    "clients",
    "revenue",
    "sales",
    "profit",
    "performance",
    "efficiency",
    "accuracy",
    "reduced",
    "increased",
    "improved",
    "saved",
    "completed",
    "projects",
    "records",
    "data points",
    "hours",
    "days",
    "months",
    "years",
    "team members"
]


# --------------------------------------------------
# 1. EXTRACT RESUME TEXT
# --------------------------------------------------

def extract_resume_text(uploaded_file):

    if uploaded_file is None:
        return ""

    try:
        uploaded_file.seek(0)

        reader = PdfReader(uploaded_file)

        if reader.is_encrypted:
            logger.warning("Encrypted resume PDF detected.")
            return ""

        extracted_pages = []

        for page in reader.pages:

            page_text = page.extract_text()

            if page_text:
                extracted_pages.append(page_text)

        return "\n".join(extracted_pages).strip()

    except Exception:
        logger.exception("Resume PDF extraction failed.")
        return ""

    finally:
        try:
            uploaded_file.seek(0)
        except Exception:
            pass


# --------------------------------------------------
# 2. EXTRACT SKILLS
# --------------------------------------------------

def extract_skills(text):

    if not text:
        return []

    text = text.lower()

    found_skills = []

    for skill in SKILL_LIST:

        pattern = (
            r"(?<!\w)"
            + re.escape(skill)
            + r"(?!\w)"
        )

        if re.search(pattern, text):
            found_skills.append(skill)

    return found_skills


# --------------------------------------------------
# 3. EXTRACT CONTACT INFORMATION
# --------------------------------------------------

def extract_contact_information(text):

    if not text:
        return {
            "emails": [],
            "phone_numbers": []
        }

    # Email extraction
    emails = list(dict.fromkeys(
        re.findall(
            r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
            text
        )
    ))

    # Phone number extraction
    phone_pattern = (
        r"(?<!\w)"
        r"(?:\+\d{1,3}[\s.-]?)?"
        r"(?:\(?\d{2,5}\)?[\s.-]?)?"
        r"\d{3,5}[\s.-]?\d{4}"
        r"(?!\w)"
    )

    candidates = re.findall(
        phone_pattern,
        text
    )

    phone_numbers = []

    for candidate in candidates:

        digits = re.sub(
            r"\D",
            "",
            candidate
        )

        # Accept common 10-digit and international numbers
        if not 10 <= len(digits) <= 15:
            continue

        # Reject date-like numeric values
        if re.fullmatch(
            r"\d{1,2}[/.-]\d{1,2}[/.-]\d{2,4}",
            candidate.strip()
        ):
            continue

        if digits not in phone_numbers:
            phone_numbers.append(digits)

    return {
        "emails": emails,
        "phone_numbers": phone_numbers
    }


# --------------------------------------------------
# 4. DETECT RESUME SECTIONS
# --------------------------------------------------

def detect_resume_sections(text):

    if not text:
        return {}

    detected_sections = {}

    lines = [
        line.strip().lower()
        for line in text.splitlines()
        if line.strip()
    ]

    for section, keywords in SECTION_KEYWORDS.items():

        detected = False

        for line in lines:

            # Remove common heading decorations
            normalized_line = re.sub(
                r"^[#\-\s]+|[:\-\s]+$",
                "",
                line
            ).strip()

            for keyword in keywords:

                # Match headings at the beginning of a line
                pattern = (
                    r"^"
                    + re.escape(keyword)
                    + r"(?:\s*[:\-]?\s*)$"
                )

                if re.fullmatch(pattern, normalized_line):
                    detected = True
                    break

            if detected:
                break

        detected_sections[section] = detected

    return detected_sections


# --------------------------------------------------
# 5. ANALYZE ACTION VERBS
# --------------------------------------------------

def analyze_action_verbs(text):

    if not text:
        return {
            "weak_verbs": [],
            "strong_verbs": []
        }

    lower_text = text.lower()

    weak_found = [
        verb
        for verb in WEAK_ACTION_VERBS
        if re.search(
            r"(?<!\w)"
            + re.escape(verb)
            + r"(?!\w)",
            lower_text
        )
    ]

    strong_found = [
        verb
        for verb in STRONG_ACTION_VERBS
        if re.search(
            r"(?<!\w)"
            + re.escape(verb)
            + r"(?!\w)",
            lower_text
        )
    ]

    return {
        "weak_verbs": weak_found,
        "strong_verbs": strong_found
    }


# --------------------------------------------------
# 6. ANALYZE MEASURABLE ACHIEVEMENTS
# --------------------------------------------------

def analyze_achievements(text):

    if not text:
        return {
            "has_numbers": False,
            "number_count": 0
        }

    lines = text.lower().splitlines()

    achievement_count = 0

    for line in lines:

        # Find numeric values
        numbers = re.findall(
            r"\b\d+(?:,\d{3})*(?:\.\d+)?%?\b",
            line
        )

        if not numbers:
            continue

        # Count only numbers appearing with achievement context
        has_achievement_context = any(
            keyword in line
            for keyword in ACHIEVEMENT_KEYWORDS
        )

        if has_achievement_context:
            achievement_count += len(numbers)

    return {
        "has_numbers": achievement_count > 0,
        "number_count": achievement_count
    }


# --------------------------------------------------
# 7. CALCULATE ATS STRUCTURE SCORE
# --------------------------------------------------

def calculate_ats_structure_score(
    contact,
    sections,
    action_verbs
):

    score = 0

    # Contact information: 20 points
    if contact["emails"]:
        score += 10

    if contact["phone_numbers"]:
        score += 10

    # Resume sections: 60 points
    section_weights = {
        "education": 15,
        "experience": 15,
        "skills": 10,
        "projects": 10,
        "certifications": 5,
        "contact": 5
    }

    for section, weight in section_weights.items():

        if sections.get(section, False):
            score += weight

    # Strong action verbs: 20 points
    if action_verbs["strong_verbs"]:
        score += 20

    return min(score, 100)


# --------------------------------------------------
# 8. COMPLETE RESUME PROCESSING
# --------------------------------------------------

def process_resume(uploaded_file):

    raw_text = extract_resume_text(
        uploaded_file
    )

    if not raw_text:

        return {
            "resume_text": "",
            "resume_skills": [],

            "contact_information": {
                "emails": [],
                "phone_numbers": []
            },

            "detected_sections": {},

            "action_verb_analysis": {
                "weak_verbs": [],
                "strong_verbs": []
            },

            "achievement_analysis": {
                "has_numbers": False,
                "number_count": 0
            },

            "ats_structure_score": 0,
            "word_count": 0
        }

    cleaned_text = clean_text(
        raw_text
    )

    skills = extract_skills(
        cleaned_text
    )

    contact = extract_contact_information(
        cleaned_text
    )

    sections = detect_resume_sections(
        cleaned_text
    )

    action_verbs = analyze_action_verbs(
        cleaned_text
    )

    achievements = analyze_achievements(
        cleaned_text
    )

    ats_score = calculate_ats_structure_score(
        contact,
        sections,
        action_verbs
    )

    return {
        "resume_text": cleaned_text,
        "resume_skills": skills,
        "contact_information": contact,
        "detected_sections": sections,
        "action_verb_analysis": action_verbs,
        "achievement_analysis": achievements,
        "ats_structure_score": ats_score,
        "word_count": len(cleaned_text.split())
    }