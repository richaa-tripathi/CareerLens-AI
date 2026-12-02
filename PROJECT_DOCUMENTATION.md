# CareerLens AI
## AI-Powered Resume Analysis, Job Matching and Interview Preparation System

---

## 1. Project Overview

CareerLens AI is an AI-powered career assistance platform developed using Python and Streamlit.

It helps candidates analyze their resumes, understand job requirements, identify skill gaps, evaluate job compatibility, and prepare for interviews.

The system accepts a Resume PDF and a target Job Description (JD), processes the information, performs resume-job matching, and generates AI-powered career insights.

The platform also provides resume improvement suggestions, interview preparation, learning guidance, and job application management.

---

## 2. Problem Statement

Job seekers often face difficulties in understanding whether their resumes meet the requirements of a particular job.

Common problems include:

- Difficulty identifying relevant skills from job descriptions.
- Lack of awareness about missing technical skills.
- Difficulty understanding resume quality and ATS structure.
- Limited access to personalized interview preparation.
- Difficulty tracking job applications and career progress.

CareerLens AI aims to address these problems through an integrated AI-based career assistance platform.

---

## 3. Project Objectives

The main objectives are:

1. Analyze resumes uploaded in PDF format.
2. Extract relevant information and technical skills.
3. Process job descriptions and identify required skills.
4. Calculate resume-job compatibility scores.
5. Identify matching and missing skills.
6. Provide ATS structure analysis and resume improvement suggestions.
7. Generate AI-powered career insights.
8. Support mock interview preparation.
9. Provide personalized learning roadmaps.
10. Help users manage job applications.
11. Generate downloadable career analysis reports.

---

## 4. Main Features

### 4.1 User Authentication
- User registration and login.
- Password hashing.
- Session management.

### 4.2 Resume Upload and Analysis
- PDF resume upload.
- Resume text extraction.
- Technical skill extraction.
- Contact information detection.
- Resume section detection.
- Action verb analysis.
- Achievement analysis.
- ATS structure score.

### 4.3 Job Description Processing
- Job description input and processing.
- Required skill extraction.
- Text cleaning and normalization.

### 4.4 Resume-Job Matching
- Exact skill matching.
- Semantic skill matching.
- Matching skill identification.
- Missing skill identification.
- Overall match score.
- Match score explanation.

### 4.5 Skill Analysis
- Technical skill identification.
- Skill comparison.
- Skill gap analysis.
- Recommendations for missing skills.

### 4.6 AI Career Insights
- AI-generated resume analysis.
- Professional summary suggestions.
- Personalized improvement recommendations.
- Career action plan.

### 4.7 Career Recommendations
- Career-related guidance.
- Recommendations based on resume and skill analysis.

### 4.8 AI Mock Interview
- Interview question generation.
- Answer evaluation.
- Feedback and improvement suggestions.

### 4.9 Learning Roadmap
- Learning recommendations.
- Skill improvement guidance.
- Structured learning steps.

### 4.10 Job Application Tracker
- Job application management.
- Application status tracking.

### 4.11 Final Career Report
- Consolidated career analysis.
- Downloadable PDF and TXT reports.

### 4.12 Profile Settings
- User profile management.
- Account-related settings.

### 4.13 Technical Skill Assessment
- Technical MCQ assessments.
- Multiple difficulty levels.
- Subject-wise questions.
- Score calculation.
- Correct answers and explanations.
- Performance feedback.

---

## 5. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Web application interface |
| SQLite | Database management |
| pypdf | PDF text extraction |
| Regex | Text and skill pattern detection |
| Sentence Transformers | Semantic skill matching |
| all-MiniLM-L6-v2 | Text embedding model |
| Groq API | AI-powered analysis |
| LLM (openai/gpt-oss-20b) | Career guidance and interview assistance |
| Pandas | Data processing |
| ReportLab | PDF report generation |
| python-dotenv | Environment variable management |
| extra-streamlit-components | Cookie-based session support |
| Git and GitHub | Version control |
| VS Code | Development environment |

---

## 6. System Architecture

CareerLens AI follows a modular architecture.

### Main Components

1. Presentation Layer
   - Streamlit pages.
   - User interface.
   - Dashboard and reports.

2. Processing Layer
   - Resume parser.
   - Job description processor.
   - Skill extraction.
   - Text cleaning.

3. Matching Layer
   - Exact skill matching.
   - Semantic similarity.
   - Match score calculation.
   - Skill gap identification.

4. AI Layer
   - Groq API integration.
   - Resume analysis.
   - Interview question generation.
   - Answer evaluation.
   - Career recommendations.

5. Database Layer
   - SQLite database.
   - User information.
   - Resume records.
   - Job descriptions.
   - Analysis history.
   - User sessions.

---

## 7. System Workflow

The main workflow is:

1. User creates an account or logs in.
2. User uploads a resume PDF.
3. Resume text is extracted using pypdf.
4. Resume skills and sections are identified.
5. User enters a target job description.
6. Job description is processed.
7. Required skills are extracted.
8. Resume skills are compared with required skills.
9. Exact and semantic matching are performed.
10. Match score and missing skills are calculated.
11. AI analysis generates career-related insights.
12. Results are displayed through the Streamlit interface.
13. User can access interview preparation, learning guidance, and reports.

### Workflow Diagram

Resume PDF + Job Description
             |
             v
      Text Processing
             |
             v
      Skill Extraction
             |
             v
     Resume-JD Matching
             |
             v
       Match Score
             |
             v
        AI Analysis
             |
             v
    Career Recommendations
             |
             v
       Final Report

---

## 8. AI and Machine Learning Implementation

### 8.1 Exact Skill Matching

The system identifies skills that appear in both the resume and job description.

### 8.2 Semantic Skill Matching

Sentence Transformers are used to generate text embeddings.

The all-MiniLM-L6-v2 model calculates semantic similarity between resume skills and job requirements.

Cosine similarity is used to identify related skills, with a configured similarity threshold of 0.70.

This helps identify related skills even when their wording differs.

### 8.3 AI-Based Career Analysis

The Groq API is used to connect the application with an LLM.

The AI module generates:
- Resume analysis.
- Professional summary.
- Improvement suggestions.
- Interview questions.
- Career action plans.

### 8.4 Interview Answer Evaluation

The AI module evaluates interview answers and provides feedback to help users improve their responses.

---

## 9. Database Management

CareerLens AI uses SQLite for data storage.

The database is managed through Python's sqlite3 module.

The main database entities include:

- Users
- Resumes
- Job Descriptions
- Analysis History
- User Sessions

The database supports user authentication, resume records, job description records, and analysis history.

---

## 10. Security Implementation

Security-related mechanisms include:

- Password hashing using PBKDF2-SHA256.
- Random salt generation.
- Environment variables for API key storage.
- Cookie-based session management.
- Separation of secret configuration from application source code.

The actual API key must remain inside the local `.env` file and must never be committed to a public repository.

---

## 11. Advantages

- Combines multiple career assistance tools in one platform.
- Saves time in resume-job comparison.
- Identifies missing skills.
- Provides explainable skill matching.
- Helps improve resume structure.
- Supports AI-based interview preparation.
- Provides personalized learning guidance.
- Helps organize job applications.
- Generates downloadable reports.

---

## 12. Limitations

- Resume analysis depends on the quality and format of the uploaded PDF.
- AI-generated recommendations may require human verification.
- Semantic matching depends on the embedding model and configured threshold.
- ATS structure score is an internal heuristic, not an official score from a commercial ATS provider.
- Career recommendations depend on the available resume and job description information.
- The system does not guarantee job selection or placement.

---

## 13. Future Scope

Possible future improvements include:

- Integration with external job portals.
- Support for additional resume formats.
- Advanced multilingual resume analysis.
- More extensive AI-based career recommendations.
- Cloud deployment and scalable database infrastructure.
- Advanced analytics and performance tracking.

These are proposed improvements and are not claimed as currently implemented.

---

## 14. Conclusion

CareerLens AI provides an integrated platform for resume analysis, job matching, skill gap identification, and interview preparation.

By combining Python, Streamlit, SQLite, semantic similarity techniques, and Large Language Model integration, the system helps candidates understand their job readiness and identify areas for improvement.

The project demonstrates the practical application of software development, database management, Natural Language Processing, and AI integration in a real-world career assistance system.

---

## 15. Project Execution

### Prerequisites
- Python installed.
- Required project dependencies.
- Groq API key.

### Installation

Install project dependencies:

    pip install -r requirements.txt

Configure the API key in the local `.env` file:

    GROQ_API_KEY=YOUR_SECRET_KEY

Run the application:

    streamlit run app.py

The application opens in the browser through the Streamlit local server.