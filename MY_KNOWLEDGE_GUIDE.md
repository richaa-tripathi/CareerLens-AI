# CareerLens AI — My Knowledge Guide

This guide explains the CareerLens AI project in simple language so that I can understand the project and explain it confidently during viva.

---

# 1. Project Story

CareerLens AI is an AI-powered system that helps a candidate understand how well their resume matches a particular job.

The user provides:

1. Resume
2. Job Description

The system processes both inputs and provides:

- Matching skills
- Missing skills
- Match score
- Resume strengths
- Weak areas
- Professional summary
- Personalized suggestions
- Interview questions
- Career action plan

Main flow:

Resume + Job Description
→ Processing
→ Skill Matching
→ AI Analysis
→ Career Insights

---

# 2. What is an API?

## Simple Explanation

API is like a messenger between two software applications.

For example:

Our Python application needs an AI response.

Instead of creating our own AI model, our application sends a request to an AI service through an API.

The AI service processes the request and sends a response back.

## In Our Project

CareerLens AI
→ API Request
→ Groq
→ LLM
→ API Response
→ CareerLens AI

## Viva Answer

"API is an interface that allows two software systems to communicate with each other. In our project, we use an API to send resume and job-related information to the LLM and receive AI-generated analysis."

---

# 3. What is Groq?

## Simple Explanation

Groq provides access to Large Language Models through an API.

Our application sends a prompt to the Groq API, and the selected LLM generates a response.

## In Our Project

We use Groq as the AI/LLM service for the AI analysis module.

## Viva Answer

"We use Groq API to connect our Python application with a Large Language Model and generate career-related insights."

---

# 4. What is an API Key?

## Simple Explanation

An API key is like a secret password/token that allows our application to access an API.

## Important

The API key must remain private.

It should not be:

- Shared publicly
- Added directly to Python code
- Uploaded to GitHub

---

# 5. Why do we use .env?

## Simple Explanation

The .env file stores secret configuration values such as API keys.

Example:

GROQ_API_KEY=your_secret_key

Python can read this value without writing the actual secret inside the source code.

## Why is this useful?

It improves security and prevents accidentally exposing the API key in the project code.

---

# 6. What is python-dotenv?

We use the python-dotenv library to load variables from the .env file.

Example:

```python
from dotenv import load_dotenv

load_dotenv()
