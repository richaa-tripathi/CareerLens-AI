import streamlit as st
import random
import sys
import logging

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from auth import get_cookie_manager, restore_login
from navigation import show_dashboard_button


# ==================================================
# CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Technical Skill Assessment - CareerLens AI",
    page_icon="🧠",
    layout="wide"
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# ==================================================
# AUTHENTICATION
# ==================================================

cookie_manager = get_cookie_manager()

if not restore_login(cookie_manager):
    st.warning("Please login to continue.")
    st.switch_page("pages/0_Login.py")
    st.stop()

user_id = st.session_state.get("user_id")

if not user_id:
    st.switch_page("pages/0_Login.py")
    st.stop()


STATE_PREFIX = f"skill_test_{user_id}_"


def state_key(key):
    return STATE_PREFIX + key


# ==================================================
# DREAMY INDIGO UI
# ==================================================

st.markdown("""
<style>

/* PAGE BACKGROUND */

.stApp {
    background: linear-gradient(
        135deg,
        #E0DEF2 0%,
        #EAE8F7 52%,
        #F2E9F8 100%
    );
}

.block-container {
    max-width: 1150px;
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* HERO HEADER */

.assessment-hero {
    background: linear-gradient(
        115deg,
        #626BC0 0%,
        #8588D9 52%,
        #B99AD8 100%
    );
    padding: 38px 34px;
    border-radius: 25px;
    margin-bottom: 25px;
    box-shadow: 0 12px 30px rgba(75,70,145,0.19);
    position: relative;
    overflow: hidden;
}

.hero-tag {
    display: inline-block;
    background: rgba(255,255,255,0.18);
    border: 1px solid rgba(255,255,255,0.30);
    color: #FFFFFF;
    padding: 6px 14px;
    border-radius: 30px;
    font-size: 12px;
    font-weight: 700;
    margin-bottom: 14px;
}

.assessment-hero h1 {
    color: #FFFFFF !important;
    font-size: 34px !important;
    font-weight: 800 !important;
    margin: 0 0 10px 0 !important;
}

.assessment-hero p {
    color: #F4F2FF !important;
    font-size: 15px !important;
    line-height: 1.7;
    margin: 0 !important;
}

/* INTRO CARD */

.info-card {
    background: rgba(255,255,255,0.82);
    border: 1px solid rgba(255,255,255,0.96);
    padding: 23px 25px;
    border-radius: 19px;
    margin-bottom: 25px;
    box-shadow: 0 6px 20px rgba(85,75,145,0.06);
}

.info-card h3 {
    color: #494B83 !important;
    font-size: 19px !important;
    margin: 0 0 9px 0 !important;
}

.info-card p {
    color: #68688C !important;
    line-height: 1.8;
    margin: 0 !important;
}

.info-card strong {
    color: #5556A0;
}

/* SECTION HEADINGS */

.section-heading {
    color: #494B83;
    font-size: 22px;
    font-weight: 800;
    margin-top: 28px;
    margin-bottom: 16px;
}

/* CONFIGURATION PANEL */

.config-panel {
    background: rgba(255,255,255,0.82);
    border: 1px solid rgba(255,255,255,0.96);
    padding: 22px;
    border-radius: 19px;
    margin-bottom: 20px;
    box-shadow: 0 6px 20px rgba(85,75,145,0.06);
}

/* SELECT BOX */

div[data-testid="stSelectbox"] label {
    color: #494B83 !important;
    font-weight: 700 !important;
}

div[data-testid="stSelectbox"] > div > div {
    border-radius: 11px;
    border-color: #D8D5EC;
    background: rgba(255,255,255,0.95);
}

/* BUTTONS */

.stButton > button,
.stFormSubmitButton > button {
    background: linear-gradient(
        110deg,
        #777BD0,
        #A18BD7
    );
    color: white;
    border: none;
    border-radius: 12px;
    min-height: 46px;
    font-weight: 700;
    transition: all 0.2s ease;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: linear-gradient(
        110deg,
        #626BC0,
        #8B7BCB
    );
    color: white;
    border: none;
    box-shadow: 0 5px 14px rgba(85,75,145,0.18);
}

/* QUESTION AREA */

.question-panel {
    background: rgba(255,255,255,0.84);
    border: 1px solid rgba(255,255,255,0.96);
    border-radius: 18px;
    padding: 20px 22px;
    margin: 12px 0;
    box-shadow: 0 5px 18px rgba(85,75,145,0.05);
}

.question-number {
    display: inline-block;
    color: #686BC0;
    background: #EEEDFA;
    border-radius: 9px;
    padding: 5px 11px;
    font-size: 12px;
    font-weight: 800;
    margin-bottom: 10px;
}

.question-text {
    color: #41436F;
    font-size: 17px;
    font-weight: 750;
    line-height: 1.6;
    margin-bottom: 8px;
}

.difficulty-tag {
    display: inline-block;
    background: #F0EFFA;
    color: #7774AE;
    border-radius: 20px;
    padding: 4px 10px;
    font-size: 11px;
    font-weight: 700;
}

/* RADIO OPTIONS */

div[data-testid="stRadio"] > label {
    color: #494B83 !important;
    font-weight: 650 !important;
}

div[data-testid="stRadio"] div[role="radiogroup"] {
    gap: 9px;
}

div[data-testid="stRadio"] div[role="radiogroup"] label {
    background: rgba(255,255,255,0.83);
    border: 1px solid #E1DFF0;
    border-radius: 11px;
    padding: 10px 13px;
    transition: all 0.18s ease;
}

div[data-testid="stRadio"] div[role="radiogroup"] label:hover {
    background: #F0EFFB;
    border-color: #9996D8;
}

/* TEST INFORMATION */

.test-meta {
    background: rgba(255,255,255,0.82);
    border: 1px solid rgba(255,255,255,0.95);
    padding: 15px 18px;
    border-radius: 14px;
    color: #55568E;
    font-weight: 650;
    margin-bottom: 18px;
}

/* RESULT CARDS */

.result-card {
    background: rgba(255,255,255,0.87);
    border: 1px solid rgba(255,255,255,0.97);
    border-radius: 18px;
    padding: 20px;
    min-height: 115px;
    box-shadow: 0 6px 20px rgba(85,75,145,0.07);
}

.result-label {
    color: #7776A0;
    font-size: 13px;
    font-weight: 650;
    margin-bottom: 9px;
}

.result-value {
    color: #454276;
    font-size: 29px;
    font-weight: 800;
}

/* RESULT REVIEW */

.review-panel {
    background: rgba(255,255,255,0.83);
    border: 1px solid rgba(255,255,255,0.95);
    border-radius: 17px;
    padding: 19px;
    margin: 12px 0;
    box-shadow: 0 5px 16px rgba(85,75,145,0.05);
}

/* PROGRESS BAR */

div[data-testid="stProgressBar"] {
    background: rgba(255,255,255,0.70);
    border-radius: 20px;
}

div[data-testid="stProgressBar"] > div > div {
    background: linear-gradient(
        90deg,
        #686FC5,
        #B99AD8
    );
    border-radius: 20px;
}

/* CAPTIONS AND TEXT */

.stMarkdown p,
.stMarkdown li {
    color: #626285;
    line-height: 1.7;
}

.stCaption {
    color: #8581A5 !important;
}

/* ALERTS */

.stAlert {
    border-radius: 13px;
}

/* DIVIDER */

hr {
    border-color: rgba(120,115,180,0.20) !important;
}

/* FOOTER */

.assessment-footer {
    text-align: center;
    color: #8581A5;
    font-size: 13px;
    padding: 20px 10px;
    line-height: 1.8;
}

/* MOBILE */

@media (max-width: 768px) {

    .assessment-hero {
        padding: 25px 20px;
    }

    .assessment-hero h1 {
        font-size: 26px !important;
    }

    .assessment-hero p {
        font-size: 13px !important;
    }

    .section-heading {
        font-size: 19px;
    }

    .info-card,
    .config-panel {
        padding: 17px;
    }

    .question-panel {
        padding: 15px;
    }

    .question-text {
        font-size: 15px;
    }

    .result-card {
        padding: 14px;
        min-height: 95px;
    }

    .result-value {
        font-size: 23px;
    }
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# QUESTION BANK
# ==================================================

QUESTION_BANK = {

    "Python": [
        {
            "difficulty": "Easy",
            "question": "Which keyword is used to define a function in Python?",
            "options": ["function", "def", "fun", "define"],
            "answer": "def",
            "explanation": "The def keyword is used to define a function in Python."
        },
        {
            "difficulty": "Easy",
            "question": "Which data type stores True or False?",
            "options": ["int", "str", "bool", "float"],
            "answer": "bool",
            "explanation": "Boolean data type stores True or False values."
        },
        {
            "difficulty": "Medium",
            "question": "What does len([10, 20, 30]) return?",
            "options": ["2", "3", "10", "30"],
            "answer": "3",
            "explanation": "The len() function returns the number of elements."
        },
        {
            "difficulty": "Medium",
            "question": "Which keyword handles exceptions?",
            "options": ["catch", "error", "try", "check"],
            "answer": "try",
            "explanation": "Python uses try and except to handle exceptions."
        },
        {
            "difficulty": "Hard",
            "question": "What is the output of bool([])?",
            "options": ["True", "False", "None", "Error"],
            "answer": "False",
            "explanation": "An empty list is considered falsy in Python."
        },
        {
            "difficulty": "Hard",
            "question": "Which collection does not allow duplicate elements?",
            "options": ["List", "Tuple", "Set", "Dictionary"],
            "answer": "Set",
            "explanation": "A set stores unique elements only."
        }
    ],

    "Java": [
        {
            "difficulty": "Easy",
            "question": "Which keyword creates an object in Java?",
            "options": ["class", "new", "this", "object"],
            "answer": "new",
            "explanation": "The new keyword creates an object."
        },
        {
            "difficulty": "Easy",
            "question": "Which method is the entry point of a Java program?",
            "options": ["start()", "run()", "main()", "execute()"],
            "answer": "main()",
            "explanation": "Execution normally begins from the main() method."
        },
        {
            "difficulty": "Medium",
            "question": "Which concept allows the same method name with different parameters?",
            "options": ["Overloading", "Overriding", "Inheritance", "Abstraction"],
            "answer": "Overloading",
            "explanation": "Method overloading uses the same name with different parameter lists."
        },
        {
            "difficulty": "Medium",
            "question": "Which keyword prevents a class from being inherited?",
            "options": ["static", "final", "private", "void"],
            "answer": "final",
            "explanation": "A final class cannot be extended."
        },
        {
            "difficulty": "Hard",
            "question": "Which interface is the parent of all Java interfaces?",
            "options": [
                "Runnable",
                "Serializable",
                "Comparable",
                "No common parent interface"
            ],
            "answer": "No common parent interface",
            "explanation": "Java interfaces do not inherit from one universal parent interface."
        },
        {
            "difficulty": "Hard",
            "question": "What happens when an unchecked exception is not handled?",
            "options": [
                "Program always continues",
                "Thread may terminate",
                "Compiler fixes it",
                "Nothing happens"
            ],
            "answer": "Thread may terminate",
            "explanation": "An uncaught exception can terminate the executing thread."
        }
    ],

    "C++": [
        {
            "difficulty": "Easy",
            "question": "Which symbol ends a statement in C++?",
            "options": [".", ",", ";", ":"],
            "answer": ";",
            "explanation": "Most C++ statements end with a semicolon."
        },
        {
            "difficulty": "Easy",
            "question": "Which header is commonly used for cout and cin?",
            "options": ["<stdio.h>", "<iostream>", "<string>", "<math.h>"],
            "answer": "<iostream>",
            "explanation": "The iostream header provides standard input and output streams."
        },
        {
            "difficulty": "Medium",
            "question": "Which operator is used to access a member through a pointer?",
            "options": [".", "->", "::", "&"],
            "answer": "->",
            "explanation": "The arrow operator accesses members through a pointer."
        },
        {
            "difficulty": "Medium",
            "question": "Which feature allows multiple functions with the same name?",
            "options": [
                "Inheritance",
                "Function overloading",
                "Encapsulation",
                "Recursion"
            ],
            "answer": "Function overloading",
            "explanation": "Overloaded functions have the same name but different parameters."
        },
        {
            "difficulty": "Hard",
            "question": "What is a virtual function mainly used for?",
            "options": [
                "File handling",
                "Runtime polymorphism",
                "Memory allocation",
                "Looping"
            ],
            "answer": "Runtime polymorphism",
            "explanation": "Virtual functions enable dynamic dispatch through base-class pointers or references."
        },
        {
            "difficulty": "Hard",
            "question": "Which smart pointer provides exclusive ownership?",
            "options": ["shared_ptr", "weak_ptr", "unique_ptr", "raw_ptr"],
            "answer": "unique_ptr",
            "explanation": "unique_ptr represents exclusive ownership of a resource."
        }
    ],

    "SQL": [
        {
            "difficulty": "Easy",
            "question": "Which SQL command retrieves data?",
            "options": ["GET", "SELECT", "FETCH ALL", "OPEN"],
            "answer": "SELECT",
            "explanation": "SELECT retrieves data from database tables."
        },
        {
            "difficulty": "Easy",
            "question": "Which clause filters rows?",
            "options": ["ORDER BY", "GROUP BY", "WHERE", "JOIN"],
            "answer": "WHERE",
            "explanation": "WHERE filters rows according to a condition."
        },
        {
            "difficulty": "Medium",
            "question": "Which function counts rows?",
            "options": ["SUM()", "COUNT()", "TOTAL()", "NUMBER()"],
            "answer": "COUNT()",
            "explanation": "COUNT() returns the number of rows or non-NULL values, depending on its argument."
        },
        {
            "difficulty": "Medium",
            "question": "Which JOIN returns matching rows from both tables?",
            "options": ["LEFT JOIN", "RIGHT JOIN", "INNER JOIN", "CROSS JOIN"],
            "answer": "INNER JOIN",
            "explanation": "INNER JOIN returns rows that satisfy the join condition in both tables."
        },
        {
            "difficulty": "Hard",
            "question": "Which clause filters grouped results?",
            "options": ["WHERE", "HAVING", "ORDER BY", "DISTINCT"],
            "answer": "HAVING",
            "explanation": "HAVING filters groups after GROUP BY."
        },
        {
            "difficulty": "Hard",
            "question": "What does a PRIMARY KEY guarantee?",
            "options": [
                "Duplicate values",
                "Unique and non-NULL values",
                "Only text values",
                "Sorted records"
            ],
            "answer": "Unique and non-NULL values",
            "explanation": "A primary key uniquely identifies each row and cannot contain NULL."
        }
    ],

    "DBMS": [
        {
            "difficulty": "Easy",
            "question": "What does DBMS stand for?",
            "options": [
                "Data Backup Management System",
                "Database Management System",
                "Digital Base Management Software",
                "Data Binary Management System"
            ],
            "answer": "Database Management System",
            "explanation": "DBMS stands for Database Management System."
        },
        {
            "difficulty": "Easy",
            "question": "Which key uniquely identifies a record?",
            "options": [
                "Foreign Key",
                "Primary Key",
                "Candidate Attribute",
                "Duplicate Key"
            ],
            "answer": "Primary Key",
            "explanation": "A primary key uniquely identifies each record."
        },
        {
            "difficulty": "Medium",
            "question": "Which normal form removes partial dependency?",
            "options": ["1NF", "2NF", "3NF", "BCNF"],
            "answer": "2NF",
            "explanation": "Second Normal Form removes partial dependency on a candidate key."
        },
        {
            "difficulty": "Medium",
            "question": "What does ACID stand for in database transactions?",
            "options": [
                "Atomicity, Consistency, Isolation, Durability",
                "Access, Control, Index, Data",
                "Atomicity, Control, Integrity, Design",
                "Access, Consistency, Isolation, Data"
            ],
            "answer": "Atomicity, Consistency, Isolation, Durability",
            "explanation": "ACID describes four important transaction properties."
        },
        {
            "difficulty": "Hard",
            "question": "Which property ensures committed data survives a system failure?",
            "options": ["Atomicity", "Consistency", "Isolation", "Durability"],
            "answer": "Durability",
            "explanation": "Durability ensures committed changes persist."
        },
        {
            "difficulty": "Hard",
            "question": "What is a deadlock?",
            "options": [
                "A database backup",
                "Transactions waiting indefinitely for each other",
                "A deleted table",
                "A SQL syntax error"
            ],
            "answer": "Transactions waiting indefinitely for each other",
            "explanation": "A deadlock occurs when transactions wait on resources held by one another."
        }
    ],

    "OOPs": [
        {
            "difficulty": "Easy",
            "question": "How many main pillars of OOP are commonly taught?",
            "options": ["2", "3", "4", "5"],
            "answer": "4",
            "explanation": "The four pillars are encapsulation, abstraction, inheritance and polymorphism."
        },
        {
            "difficulty": "Easy",
            "question": "Which concept bundles data and methods together?",
            "options": [
                "Inheritance",
                "Encapsulation",
                "Polymorphism",
                "Compilation"
            ],
            "answer": "Encapsulation",
            "explanation": "Encapsulation combines data and related methods within a class."
        },
        {
            "difficulty": "Medium",
            "question": "Which concept allows a class to acquire properties of another class?",
            "options": [
                "Abstraction",
                "Inheritance",
                "Overloading",
                "Compilation"
            ],
            "answer": "Inheritance",
            "explanation": "Inheritance allows a class to derive features from another class."
        },
        {
            "difficulty": "Medium",
            "question": "Which concept hides implementation details?",
            "options": [
                "Abstraction",
                "Inheritance",
                "Looping",
                "Iteration"
            ],
            "answer": "Abstraction",
            "explanation": "Abstraction exposes essential behavior while hiding implementation details."
        },
        {
            "difficulty": "Hard",
            "question": "Runtime polymorphism is commonly achieved using:",
            "options": [
                "Method overriding",
                "Method overloading only",
                "Constructors",
                "Variables"
            ],
            "answer": "Method overriding",
            "explanation": "Overriding supports runtime method dispatch in object-oriented languages."
        },
        {
            "difficulty": "Hard",
            "question": "What is an abstract class?",
            "options": [
                "A class that cannot be instantiated directly",
                "A class with only static variables",
                "A class without methods",
                "A class that cannot be inherited"
            ],
            "answer": "A class that cannot be instantiated directly",
            "explanation": "An abstract class is designed to be extended rather than instantiated directly."
        }
    ]
}


# ==================================================
# SESSION STATE INITIALIZATION
# ==================================================

DEFAULT_STATE = {
    "questions": [],
    "answers": {},
    "submitted": False,
    "subject": "Python",
    "difficulty": "All Levels"
}

for key, default_value in DEFAULT_STATE.items():

    full_key = state_key(key)

    if full_key not in st.session_state:
        st.session_state[full_key] = default_value


questions = st.session_state[state_key("questions")]
submitted = st.session_state[state_key("submitted")]


# ==================================================
# PAGE HEADER
# ==================================================

st.markdown("""
<div class="assessment-hero">
    <div class="hero-tag">✨ CAREERLENS AI • KNOWLEDGE CHECK</div>
    <h1>🧠 Technical Skill Assessment</h1>
    <p>
        Challenge your technical knowledge, evaluate your understanding
        and discover areas where you can improve.
    </p>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div class="info-card">
    <h3>🎯 Your Skills, Your Progress</h3>
    <p>
        Select a technical subject, choose your difficulty level
        and attempt the MCQs. After submission, review your score,
        correct answers and explanations.
        <br><br>
        <strong>Each assessment contains up to 6 questions.</strong>
    </p>
</div>
""", unsafe_allow_html=True)


# ==================================================
# TEST CONFIGURATION
# ==================================================

st.markdown(
    '<div class="section-heading">⚙️ Configure Your Assessment</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="config-panel">',
    unsafe_allow_html=True
)

col1, col2 = st.columns(2, gap="large")

with col1:

    subject = st.selectbox(
        "📚 Select Subject",
        list(QUESTION_BANK.keys()),
        key=state_key("subject_selector"),
        disabled=bool(questions) and not submitted
    )

with col2:

    difficulty = st.selectbox(
        "🎯 Select Difficulty",
        ["All Levels", "Easy", "Medium", "Hard"],
        key=state_key("difficulty_selector"),
        disabled=bool(questions) and not submitted
    )

st.markdown("</div>", unsafe_allow_html=True)


# ==================================================
# START NEW ASSESSMENT
# ==================================================

if st.button(
    "🚀 Start New Assessment",
    use_container_width=True
):

    try:

        available_questions = QUESTION_BANK.get(subject, [])

        if difficulty != "All Levels":

            available_questions = [
                question
                for question in available_questions
                if question["difficulty"] == difficulty
            ]

        if not available_questions:

            st.error(
                "No questions available for this selection."
            )

        else:

            selected_questions = random.sample(
                available_questions,
                min(6, len(available_questions))
            )

            st.session_state[state_key("questions")] = selected_questions
            st.session_state[state_key("answers")] = {}
            st.session_state[state_key("submitted")] = False
            st.session_state[state_key("subject")] = subject
            st.session_state[state_key("difficulty")] = difficulty

            st.rerun()

    except Exception:

        logger.exception(
            "Unable to start technical assessment"
        )

        st.error(
            "Unable to start assessment. Please try again."
        )


# ==================================================
# DISPLAY QUESTIONS
# ==================================================

questions = st.session_state[state_key("questions")]
submitted = st.session_state[state_key("submitted")]

if questions and not submitted:

    test_subject = st.session_state[state_key("subject")]
    test_difficulty = st.session_state[state_key("difficulty")]

    st.markdown(
        f'<div class="section-heading">📝 {test_subject} Assessment</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        f"""
        <div class="test-meta">
            📋 {len(questions)} Questions
            &nbsp;&nbsp; • &nbsp;&nbsp;
            🎯 Difficulty: {test_difficulty}
            &nbsp;&nbsp; • &nbsp;&nbsp;
            🧠 Select one answer for each question
        </div>
        """,
        unsafe_allow_html=True
    )

    with st.form(state_key("assessment_form")):

        selected_answers = {}

        for index, question in enumerate(questions):

            st.markdown(
                f"""
                <div class="question-panel">
                    <div class="question-number">
                        QUESTION {index + 1}
                    </div>
                    <div class="question-text">
                        {question['question']}
                    </div>
                    <div class="difficulty-tag">
                        {question['difficulty']} Level
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            selected_answers[index] = st.radio(
                "Choose your answer:",
                question["options"],
                index=None,
                key=state_key(f"question_{index}"),
                label_visibility="collapsed"
            )

            st.markdown("")

        submitted_form = st.form_submit_button(
            "✅ Submit Assessment",
            use_container_width=True
        )

        if submitted_form:

            unanswered = [
                index
                for index, answer in selected_answers.items()
                if answer is None
            ]

            invalid_answers = [
                index
                for index, answer in selected_answers.items()
                if answer is not None
                and answer not in questions[index]["options"]
            ]

            if unanswered:

                st.warning(
                    f"Please answer all questions. "
                    f"{len(unanswered)} question(s) are unanswered."
                )

            elif invalid_answers:

                st.error(
                    "Invalid answer detected. Please try again."
                )

            else:

                st.session_state[state_key("answers")] = selected_answers
                st.session_state[state_key("submitted")] = True

                st.rerun()


# ==================================================
# RESULTS
# ==================================================

questions = st.session_state[state_key("questions")]
submitted = st.session_state[state_key("submitted")]

if questions and submitted:

    answers = st.session_state[state_key("answers")]

    total = len(questions)

    correct = sum(
        1
        for index, question in enumerate(questions)
        if answers.get(index) == question["answer"]
    )

    percentage = (
        (correct / total) * 100
        if total
        else 0
    )

    st.divider()

    st.markdown(
        '<div class="section-heading">🏆 Your Assessment Results</div>',
        unsafe_allow_html=True
    )

    # Result metrics

    col1, col2, col3 = st.columns(3, gap="large")

    with col1:
        st.markdown(
            f"""
            <div class="result-card">
                <div class="result-label">📋 Total Questions</div>
                <div class="result-value">{total}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            f"""
            <div class="result-card">
                <div class="result-label">✅ Correct Answers</div>
                <div class="result-value">{correct}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col3:
        st.markdown(
            f"""
            <div class="result-card">
                <div class="result-label">🎯 Your Score</div>
                <div class="result-value">{percentage:.1f}%</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown("")

    st.markdown("**Your Overall Performance**")

    st.progress(
        max(0.0, min(1.0, percentage / 100))
    )

    if percentage >= 80:

        st.success(
            "🌟 Excellent performance! You have demonstrated "
            "a strong understanding of these questions."
        )

    elif percentage >= 50:

        st.info(
            "👏 Good effort! Keep practising to improve your score."
        )

    else:

        st.warning(
            "📚 You need more practice. Review the explanations below."
        )

    # Answer review

    st.divider()

    st.markdown(
        '<div class="section-heading">📖 Detailed Answer Review</div>',
        unsafe_allow_html=True
    )

    for index, question in enumerate(questions):

        user_answer = answers.get(index)
        correct_answer = question["answer"]

        st.markdown(
            f"""
            <div class="review-panel">
                <div class="question-number">
                    QUESTION {index + 1}
                </div>
                <div class="question-text">
                    {question['question']}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        if user_answer == correct_answer:

            st.success(
                f"✅ Correct Answer: {correct_answer}"
            )

        else:

            st.error(
                f"❌ Your Answer: {user_answer}"
            )

            st.info(
                f"✔️ Correct Answer: {correct_answer}"
            )

        st.markdown(
            f"💡 **Explanation:** {question['explanation']}"
        )

        st.caption(
            f"Difficulty: {question['difficulty']}"
        )

        st.markdown("")

    # Improvement suggestions

    st.divider()

    st.markdown(
        '<div class="section-heading">📌 Improvement Suggestions</div>',
        unsafe_allow_html=True
    )

    with st.container(border=True):

        if percentage < 50:

            st.write(
                "• Revise the fundamentals of this subject.\n\n"
                "• Practise more beginner-level questions.\n\n"
                "• Review the explanations before attempting another test."
            )

        elif percentage < 80:

            st.write(
                "• Revise the questions you answered incorrectly.\n\n"
                "• Practise medium-level concepts.\n\n"
                "• Try another assessment to improve your score."
            )

        else:

            st.write(
                "• Continue practising advanced concepts.\n\n"
                "• Apply these concepts in practical projects.\n\n"
                "• Attempt another subject to broaden your knowledge."
            )

    # New assessment

    st.markdown("")

    if st.button(
        "🔄 Take Another Assessment",
        use_container_width=True
    ):

        st.session_state[state_key("questions")] = []
        st.session_state[state_key("answers")] = {}
        st.session_state[state_key("submitted")] = False

        for index in range(6):

            question_key = state_key(f"question_{index}")

            if question_key in st.session_state:
                del st.session_state[question_key]

        st.rerun()


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.markdown("""
<div class="assessment-footer">
    <strong>CareerLens AI</strong>
    <br>
    Learn • Practise • Improve • Succeed 🚀
</div>
""", unsafe_allow_html=True)

show_dashboard_button()
