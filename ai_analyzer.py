"""
CareerLens AI - AI Analysis Module

Features:
1. AI Resume Analysis
2. Mock Interview Question Generation
3. Interview Answer Evaluation
4. Secure API Configuration
5. JSON Response Parsing and Validation
6. Consistent Error Handling
"""

import os
import json
import logging
import re

from dotenv import load_dotenv
from openai import OpenAI


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

load_dotenv()

MODEL_NAME = "openai/gpt-oss-20b"

BASE_URL = "https://api.groq.com/openai/v1"

logger = logging.getLogger(__name__)


# --------------------------------------------------
# API CLIENT
# --------------------------------------------------

def get_client():
    """
    Create Groq API client using environment variables.
    """

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError(
            "Groq API key is missing. Please configure GROQ_API_KEY."
        )

    return OpenAI(
        api_key=api_key,
        base_url=BASE_URL,
        timeout=60.0,
        max_retries=2
    )


# --------------------------------------------------
# JSON RESPONSE HANDLER
# --------------------------------------------------

def parse_ai_json(ai_text):
    """
    Extract and parse JSON returned by the AI model.
    Handles JSON wrapped inside Markdown code blocks.
    """

    if not ai_text or not ai_text.strip():
        raise ValueError("AI returned an empty response.")

    ai_text = ai_text.strip()

    # Remove Markdown code fences
    ai_text = re.sub(
        r"^```(?:json)?\s*",
        "",
        ai_text,
        flags=re.IGNORECASE
    )

    ai_text = re.sub(
        r"\s*```$",
        "",
        ai_text
    )

    ai_text = ai_text.strip()

    # Extract JSON object if extra text is present
    start = ai_text.find("{")

    if start == -1:
        raise ValueError("No JSON object found.")

    parsed, _ = json.JSONDecoder().raw_decode(
        ai_text[start:]
    )

    if not isinstance(parsed, dict):
        raise ValueError("AI response must be a JSON object.")

    return parsed


# --------------------------------------------------
# RESPONSE VALIDATION
# --------------------------------------------------

def validate_string_array(data, key):
    """
    Validate that a response field contains an array of strings.
    """

    value = data.get(key)

    if not isinstance(value, list):
        raise ValueError(f"Invalid AI response field: {key}")

    if not all(isinstance(item, str) for item in value):
        raise ValueError(f"Invalid values in AI response field: {key}")

    return value


def validate_string(data, key):
    """
    Validate that a response field contains a string.
    """

    value = data.get(key)

    if not isinstance(value, str):
        raise ValueError(f"Invalid AI response field: {key}")

    return value


# --------------------------------------------------
# COMMON AI REQUEST
# --------------------------------------------------

def generate_ai_response(prompt):
    """
    Send a prompt to the Groq API and return parsed JSON.
    """

    client = get_client()

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        response_format={
            "type": "json_object"
        }
    )

    ai_text = response.choices[0].message.content

    return parse_ai_json(ai_text)


# --------------------------------------------------
# 1. RESUME ANALYSIS
# --------------------------------------------------

def analyze_resume(resume_text, job_description):

    prompt = f"""
You are a helpful career assistant for college students.

Analyze the resume only in relation to the given job description.

RESUME:
{resume_text}

JOB DESCRIPTION:
{job_description}

IMPORTANT RULES:
- Use only information present in the resume and job description.
- Never invent projects, experience, skills, qualifications, achievements, or tools.
- If something is not mentioned in the resume, do not say that the candidate has it.
- Use simple, clear and natural English.
- Avoid difficult vocabulary and corporate jargon.
- Keep advice practical and easy for a college student.
- Suggestions should be specific and useful for the target job.
- Keep each point short and easy to read.

Return valid JSON with exactly these keys:

{{
    "strengths": [],
    "weaknesses": [],
    "summary": "",
    "suggestions": [],
    "interview_questions": [],
    "action_plan": []
}}

Use arrays of strings for all fields except summary.
Use a string for summary.
Do not add text outside JSON.
"""

    try:
        result = generate_ai_response(prompt)

        return {
            "strengths": validate_string_array(result, "strengths"),
            "weaknesses": validate_string_array(result, "weaknesses"),
            "summary": validate_string(result, "summary"),
            "suggestions": validate_string_array(result, "suggestions"),
            "interview_questions": validate_string_array(
                result, "interview_questions"
            ),
            "action_plan": validate_string_array(result, "action_plan")
        }

    except Exception as e:
        logger.exception("Resume analysis failed: %s", e)

        return {
            "error": "Unable to complete resume analysis. Please check your API configuration and try again."
        }


# --------------------------------------------------
# 2. GENERATE MOCK INTERVIEW QUESTIONS
# --------------------------------------------------

def generate_mock_interview(resume_text, job_description):

    prompt = f"""
You are an experienced technical interviewer.

Create 5 interview questions for a college student
based on the candidate's resume and job description.

RESUME:
{resume_text}

JOB DESCRIPTION:
{job_description}

Rules:
- Create relevant beginner-friendly questions.
- Include technical and basic HR questions.
- Do not assume skills or experience not mentioned.
- Keep questions clear and practical.
- Generate exactly 5 questions.

Return valid JSON:

{{
    "questions": []
}}

The questions value must be an array of strings.
Do not add markdown or extra text.
"""

    try:
        result = generate_ai_response(prompt)

        questions = validate_string_array(
            result, "questions"
        )

        if len(questions) != 5:
            raise ValueError("AI must generate exactly 5 questions.")

        return {
            "questions": questions
        }

    except Exception as e:
        logger.exception("Mock interview generation failed: %s", e)

        return {
            "error": "Unable to generate interview questions. Please try again."
        }


# --------------------------------------------------
# 3. EVALUATE INTERVIEW ANSWERS
# --------------------------------------------------

def evaluate_interview_answer(
    question,
    answer,
    job_description
):

    prompt = f"""
You are a friendly interview coach.

Evaluate the student's interview answer.

JOB DESCRIPTION:
{job_description}

INTERVIEW QUESTION:
{question}

STUDENT ANSWER:
{answer}

Rules:
- Evaluate only the answer provided.
- Give honest and constructive feedback.
- Use simple English.
- Do not invent information.
- Give a score from 0 to 10.
- Score must be a number, not a string.

Return valid JSON with exactly these keys:

{{
    "score": 0,
    "strengths": [],
    "improvements": [],
    "feedback": "",
    "sample_answer": ""
}}

Use arrays for strengths and improvements.
Use strings for feedback and sample_answer.
Do not add markdown or extra text.
"""

    try:
        result = generate_ai_response(prompt)

        score = result.get("score")

        if (
            isinstance(score, bool)
            or not isinstance(score, (int, float))
            or not 0 <= score <= 10
        ):
            raise ValueError("Invalid interview evaluation score.")

        return {
            "score": score,
            "strengths": validate_string_array(result, "strengths"),
            "improvements": validate_string_array(result, "improvements"),
            "feedback": validate_string(result, "feedback"),
            "sample_answer": validate_string(result, "sample_answer")
        }

    except Exception as e:
        logger.exception("Interview evaluation failed: %s", e)

        return {
            "error": "Unable to evaluate your answer. Please try again."
        }


# --------------------------------------------------
# 4. DIRECT EXECUTION
# --------------------------------------------------

if __name__ == "__main__":

    resume = """
    Python developer with experience in Python, SQL and Git.
    Built a small web application using Streamlit.
    """

    job_description = """
    We are looking for a Python developer with Python, SQL, Git and AWS skills.
    """

    result = analyze_resume(
        resume,
        job_description
    )

    print(json.dumps(result, indent=4))