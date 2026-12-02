# 🎯 CareerLens AI
### AI-Powered Resume Analysis, Job Matching & Interview Preparation System

CareerLens AI is an AI-powered career assistance platform designed to help job seekers analyze their resumes, identify skill gaps, evaluate job compatibility, and prepare for interviews.

## 🚀 Key Features

- User Registration and Login
- Resume PDF Upload and Analysis
- ATS Resume Structure Checker
- Job Description Processing
- Exact and Semantic Skill Matching
- Resume-Job Match Score
- Skill Gap Analysis
- AI-Powered Career Insights
- Career Recommendations
- AI Mock Interview
- Personalized Learning Roadmap
- Job Application Tracker
- Downloadable Career Reports (PDF/TXT)
- Profile Settings
- Technical Skill Assessment

## 🛠️ Technology Stack

- Python
- Streamlit
- SQLite
- Sentence Transformers
- Groq API
- Large Language Model (LLM)
- pypdf
- Pandas
- ReportLab
- python-dotenv

## 🧠 AI and ML Components

**Semantic Matching:** Uses the all-MiniLM-L6-v2 Sentence Transformer model to identify semantically related skills.

**AI Career Analysis:** Uses Groq API and an LLM to generate resume insights, interview questions, and career guidance.

**ATS Structure Analysis:** Evaluates resume structure using predefined rules and heuristics.

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Open the project directory

```bash
cd CareerLens-AI
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

Windows:

```bash
venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure environment variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=YOUR_SECRET_KEY
```

Never upload your actual API key to GitHub.

### 7. Run the application

```bash
streamlit run app.py
```

## 📂 Project Structure

```text
CareerLens-AI/
│
├── app.py
├── auth.py
├── database.py
├── resume_parser.py
├── jd_processor.py
├── matcher.py
├── ai_analyzer.py
├── navigation.py
├── utils.py
│
├── pages/
├── sample_data/
├── .streamlit/
│
├── requirements.txt
├── README.md
├── PROJECT_DOCUMENTATION.md
├── .env.example
└── .gitignore
```

## 🔄 Application Workflow

Resume PDF + Job Description  
↓  
Text Extraction and Processing  
↓  
Skill Extraction  
↓  
Exact and Semantic Matching  
↓  
Match Score and Skill Gap Analysis  
↓  
AI-Powered Career Insights  
↓  
Interview Preparation and Career Guidance  
↓  
Final Career Report

## 🔐 Security

- Password hashing using PBKDF2-SHA256.
- Environment variables for API key protection.
- Cookie-based session management.
- Local database storage using SQLite.

## ⚠️ Limitations

- ATS score is based on internal structural analysis, not an official commercial ATS evaluation.
- AI-generated suggestions should be reviewed by users.
- Results depend on the quality of the uploaded resume and job description.

## 🔮 Future Scope

- External job portal integration.
- Cloud deployment.
- Multilingual resume processing.
- Advanced career analytics.

## 👩‍💻 Developed As

B.Tech Computer Science and Engineering Major Project.

**Project Name:** CareerLens AI  
**Category:** Artificial Intelligence / Machine Learning / Web Application

---

*CareerLens AI – Making Career Preparation Smarter.*