import re
from utils import clean_text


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
# 1. INPUT VALIDATION
# --------------------------------------------------

def validate_job_description(text):
    """
    Validate job description input.
    """

    if text is None:
        return ""

    if not isinstance(text, str):
        return ""

    return text.strip()


# --------------------------------------------------
# 2. SKILL EXTRACTION
# --------------------------------------------------

def extract_skills(text):
    """
    Extract predefined technical skills
    from a job description.

    Matching is case-insensitive.
    Duplicate skills are avoided.
    """

    if not text or not isinstance(text, str):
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
# 3. JOB DESCRIPTION PROCESSING
# --------------------------------------------------

def process_job_description(job_description):
    """
    Complete Job Description processing.

    Returns:
        jd_text: Cleaned job description.
        jd_skills: Extracted technical skills.
    """

    original_text = validate_job_description(
        job_description
    )

    if not original_text:
        return {
            "jd_text": "",
            "jd_skills": []
        }

    try:

        cleaned_text = clean_text(
            original_text
        )

        if not cleaned_text:
            return {
                "jd_text": "",
                "jd_skills": []
            }

        skills = extract_skills(
            cleaned_text
        )

        return {
            "jd_text": cleaned_text,
            "jd_skills": skills
        }

    except Exception:
        return {
            "jd_text": "",
            "jd_skills": []
        }
