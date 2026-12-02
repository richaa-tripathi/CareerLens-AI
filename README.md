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
git clone https://github.com/richaa-tripathi/CareerLens-AI.git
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

## 📸 Application Screenshots


## 📸 Application Screenshots

### 1. Login and Account Creation

![Login](assets/Screenshots/Login.png)

![Create Account](assets/Screenshots/Create%20Account.png)

### 2. Dashboard

![Dashboard 1](assets/Screenshots/Dashboard%281%29.png)

![Dashboard 2](assets/Screenshots/Dashboard%282%29.png)

![Dashboard 3](assets/Screenshots/Dashboard%283%29.png)

![Dashboard 4](assets/Screenshots/Dashboard%284%29.png)

### 3. Resume Management and Analysis

![Resume Upload](assets/Screenshots/Ressume%20upload.png)

![Resume Analysis 1](assets/Screenshots/Resume%20analysis%281%29.png)

![Resume Analysis 2](assets/Screenshots/Resume%20analysis%282%29.png)

![Resume Analysis 3](assets/Screenshots/Resume%20analysis%283%29.png)

### 4. Career Recommendations and Skill Gap Analysis

![Career Recommendations](assets/Screenshots/Career%20recommendations%281%29.png)

![Career Recommendation](assets/Screenshots/career%20recommendation%282%29.png)

![Skill Gap Analyzer 1](assets/Screenshots/skill%20gap%20analyser%281%29.png)

![Skill Gap Analyzer 2](assets/Screenshots/skill%20gap%20analyser%282%29.png)

### 5. Interview and Learning

![Mock Interview](assets/Screenshots/Mock%20interveiw.png)

![Learning Roadmap](assets/Screenshots/Learning%20Roadmap.png)

![Technical Skill Assessment 1](assets/Screenshots/Technical%20skill%20assesment%281%29.png)

![Technical Skill Assessment 2](assets/Screenshots/Technical%20skill%20assesment%282%29.png)

### 6. Job Tracking and Reports

![Job Description](assets/Screenshots/job%20Description.png)

![Job Application Tracker](assets/Screenshots/Job%20application%20tracker.png)

![Final Career Report](assets/Screenshots/Final%20career%20report.png)

![Profile Settings](assets/Screenshots/profile%20setting.png)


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