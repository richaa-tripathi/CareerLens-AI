import streamlit as st


def apply_theme():

    st.markdown("""
    <style>

    /* =========================================
       1. GLOBAL THEME
    ========================================= */

    :root {
        --primary: #7778c9;
        --primary-dark: #5558a5;
        --secondary: #6899d1;
        --accent: #a18bd9;
        --text-main: #303451;
        --text-muted: #686987;
        --glass: rgba(255, 255, 255, 0.64);
        --glass-border: rgba(255, 255, 255, 0.85);
        --shadow: 0 8px 26px rgba(75, 75, 130, 0.11);
        --radius: 17px;
    }

    .stApp {
        background:
            radial-gradient(circle at 8% 8%, #d7caff 0%, transparent 34%),
            radial-gradient(circle at 92% 18%, #b9dafa 0%, transparent 34%),
            radial-gradient(circle at 75% 90%, #f0c9e8 0%, transparent 40%),
            linear-gradient(135deg, #ece8fa, #dce9f8, #f0e5f5);

        color: var(--text-main);
    }

    /* =========================================
       2. PAGE LAYOUT
    ========================================= */

    .block-container {
        width: 100%;
        max-width: 1450px;
        padding: 1.7rem 2rem 3rem 2rem;
    }

    [data-testid="stMainBlockContainer"],
    [data-testid="stVerticalBlock"] {
        min-width: 0;
    }

    [data-testid="stMarkdownContainer"] {
        min-width: 0;
        overflow-wrap: anywhere;
    }

    /* =========================================
       3. SIDEBAR - MINIMAL LAVENDER
    ========================================= */

    [data-testid="stSidebar"] {
        background: rgba(229, 225, 244, 0.88) !important;
        border-right: 1px solid rgba(255,255,255,0.75);
        backdrop-filter: blur(18px);
        -webkit-backdrop-filter: blur(18px);
    }

    [data-testid="stSidebar"] * {
        color: #49466F;
    }

    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        color: #454477 !important;
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #625E86 !important;
    }

    [data-testid="stSidebar"] button {
        border-radius: 10px;
    }

    [data-testid="stSidebar"] hr {
        border-color: rgba(110, 100, 160, 0.15);
    }

    /* Replace default App heading */

    [data-testid="stSidebarNav"] > div:first-child {
        display: none !important;
    }

    [data-testid="stSidebarNav"]::before {
        content: "🎯 CareerLens AI";
        display: block;
        color: #454477 !important;
        font-size: 19px;
        font-weight: 800;
        padding: 18px 16px 16px;
        margin-bottom: 8px;
        border-bottom: 1px solid rgba(110, 100, 160, 0.15);
    }

    /* Sidebar navigation active item */

    [data-testid="stSidebar"] [aria-current="page"] {
        background: rgba(255, 255, 255, 0.75);
        border-radius: 10px;
        color: #5558A5 !important;
    }

    /* =========================================
       4. HEADINGS AND TYPOGRAPHY
    ========================================= */

    h1 {
        color: #303451;
        font-size: clamp(1.7rem, 2.5vw, 2.3rem);
        font-weight: 800;
        line-height: 1.25;
        letter-spacing: -0.6px;
        overflow-wrap: anywhere;
    }

    h2 {
        color: #383b65;
        font-size: clamp(1.3rem, 2vw, 1.65rem);
        font-weight: 750;
        line-height: 1.3;
    }

    h3 {
        color: #454779;
        font-size: clamp(1.08rem, 1.5vw, 1.3rem);
        font-weight: 700;
        line-height: 1.35;
    }

    p, li, label {
        line-height: 1.6;
        overflow-wrap: anywhere;
    }

    [data-testid="stMarkdownContainer"] p {
        color: #454763;
    }

    /* =========================================
       5. GLASSMORPHISM CONTAINERS
    ========================================= */

    [data-testid="stVerticalBlockBorderWrapper"] {
        background: var(--glass);
        border: 1px solid var(--glass-border);
        border-radius: var(--radius);
        box-shadow: var(--shadow);
        backdrop-filter: blur(14px);
        -webkit-backdrop-filter: blur(14px);
        min-width: 0;
        overflow: hidden;
        transition: box-shadow 0.2s ease;
    }

    [data-testid="stVerticalBlockBorderWrapper"] > div {
        min-width: 0;
    }

    [data-testid="stVerticalBlockBorderWrapper"]:hover {
        box-shadow: 0 10px 30px rgba(75, 75, 130, 0.15);
    }

    /* =========================================
       6. METRIC CARDS
    ========================================= */

    [data-testid="stMetric"] {
        background: linear-gradient(
            145deg,
            rgba(255,255,255,0.82),
            rgba(239,239,255,0.58)
        );

        border: 1px solid rgba(255,255,255,0.9);
        border-radius: 15px;
        padding: 15px;
        min-width: 0;
        height: 100%;
        box-shadow: 0 5px 17px rgba(75,75,130,0.08);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }

    [data-testid="stMetric"]:hover {
        transform: translateY(-3px);
        box-shadow: 0 9px 23px rgba(75,75,130,0.14);
    }

    [data-testid="stMetricLabel"] {
        color: #606184;
        font-size: 0.85rem;
        font-weight: 650;
        line-height: 1.4;
        overflow-wrap: anywhere;
    }

    [data-testid="stMetricValue"] {
        color: #50539c;
        font-size: clamp(1.25rem, 2vw, 1.8rem);
        font-weight: 800;
        line-height: 1.3;
        overflow-wrap: anywhere;
    }

    [data-testid="stMetricDelta"] {
        font-size: 0.78rem;
    }

    /* =========================================
       7. BUTTONS
    ========================================= */

    .stButton > button,
    .stDownloadButton > button,
    [data-testid="stFormSubmitButton"] > button {

        background: linear-gradient(
            120deg,
            #7778c9,
            #648fce
        );

        color: white;
        border: 1px solid rgba(255,255,255,0.7);
        border-radius: 11px;
        min-height: 40px;
        height: auto;
        padding: 0.55rem 1rem;
        font-size: 0.9rem;
        font-weight: 700;
        line-height: 1.4;
        white-space: normal;
        overflow-wrap: anywhere;
        box-shadow: 0 5px 14px rgba(92,100,170,0.17);
        transition: all 0.2s ease;
    }

    .stButton > button:hover,
    .stDownloadButton > button:hover,
    [data-testid="stFormSubmitButton"] > button:hover {

        background: linear-gradient(
            120deg,
            #5e62b2,
            #527dbd
        );

        color: white;
        border-color: white;
        transform: translateY(-2px);
        box-shadow: 0 8px 18px rgba(92,100,170,0.23);
    }

    /* =========================================
       8. INPUT FIELDS
    ========================================= */

    [data-testid="stTextInput"] input,
    [data-testid="stTextArea"] textarea,
    [data-testid="stNumberInput"] input,
    [data-testid="stDateInput"] input {

        border-radius: 10px;
        background: rgba(255,255,255,0.85);
        border: 1px solid rgba(130,130,190,0.2);
        font-size: 0.92rem;
        min-width: 0;
    }

    [data-testid="stTextInput"] input:focus,
    [data-testid="stTextArea"] textarea:focus {
        border-color: var(--primary);
        box-shadow: 0 0 0 2px rgba(119,120,201,0.12);
    }

    [data-testid="stSelectbox"] div[data-baseweb="select"],
    [data-testid="stMultiSelect"] div[data-baseweb="select"] {
        border-radius: 10px;
    }

    /* =========================================
       9. TABS
    ========================================= */

    [data-testid="stTabs"] [data-baseweb="tab-list"] {
        gap: 8px;
        border-bottom: 1px solid rgba(100,100,160,0.16);
    }

    [data-testid="stTabs"] button {
        color: #55577f;
        font-weight: 650;
        border-radius: 9px 9px 0 0;
        padding: 9px 15px;
    }

    [data-testid="stTabs"] button[aria-selected="true"] {
        color: #5558a5;
        border-bottom: 3px solid #7778c9;
    }

    /* =========================================
       10. EXPANDERS
    ========================================= */

    [data-testid="stExpander"] {
        background: rgba(255,255,255,0.55);
        border: 1px solid rgba(255,255,255,0.8);
        border-radius: 13px;
        box-shadow: 0 4px 13px rgba(75,75,130,0.06);
        overflow: hidden;
    }

    [data-testid="stExpander"] summary {
        color: #454779;
        font-weight: 650;
    }

    /* =========================================
       11. PROGRESS BARS
    ========================================= */

    [data-testid="stProgress"] > div {
        background: rgba(130,130,190,0.15);
        border-radius: 20px;
        overflow: hidden;
    }

    [data-testid="stProgress"] > div > div {
        background: linear-gradient(
            90deg,
            #7778c9,
            #68a6d5,
            #a18bd9
        );
        border-radius: 20px;
    }

    /* =========================================
       12. DATA TABLES
    ========================================= */

    [data-testid="stDataFrame"],
    [data-testid="stTable"] {
        max-width: 100%;
        min-width: 0;
        border-radius: 12px;
        overflow: hidden;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid rgba(120,120,180,0.16);
    }

    /* =========================================
       13. CHART CONTAINERS
    ========================================= */

    [data-testid="stPlotlyChart"],
    [data-testid="stVegaLiteChart"],
    [data-testid="stArrowVegaLiteChart"],
    [data-testid="stImage"] {
        max-width: 100%;
        min-width: 0;
        border-radius: 13px;
    }

    [data-testid="stPlotlyChart"] {
        background: rgba(255,255,255,0.38);
        padding: 5px;
    }

    /* =========================================
       14. ALERTS AND CAPTIONS
    ========================================= */

    [data-testid="stAlert"] {
        border-radius: 12px;
        font-size: 0.9rem;
        overflow-wrap: anywhere;
    }

    .stCaption {
        color: var(--text-muted);
        font-size: 0.8rem;
        line-height: 1.5;
    }

    /* =========================================
       15. CHECKBOXES AND RADIO BUTTONS
    ========================================= */

    [data-testid="stCheckbox"] label,
    [data-testid="stRadio"] label {
        color: #454763;
        font-weight: 550;
    }

    /* =========================================
       16. DIVIDERS
    ========================================= */

    hr {
        border-color: rgba(90,90,145,0.17);
        margin-top: 1rem;
        margin-bottom: 1rem;
    }

    /* =========================================
       17. RESPONSIVE DESIGN
    ========================================= */

    @media (max-width: 768px) {

        .block-container {
            padding: 1rem 0.8rem 2rem 0.8rem;
        }

        h1 {
            font-size: 1.5rem;
        }

        h2 {
            font-size: 1.2rem;
        }

        h3 {
            font-size: 1.02rem;
        }

        [data-testid="stMetric"] {
            padding: 10px;
        }

        [data-testid="stMetricLabel"] {
            font-size: 0.74rem;
        }

        [data-testid="stMetricValue"] {
            font-size: 1.15rem;
        }

        .stButton > button,
        .stDownloadButton > button {
            font-size: 0.82rem;
            padding: 0.45rem 0.7rem;
        }

        [data-testid="stTabs"] [data-baseweb="tab-list"] {
            gap: 3px;
        }

        [data-testid="stTabs"] button {
            padding: 7px 9px;
            font-size: 0.8rem;
        }
    }

    /* =========================================
       18. ACCESSIBILITY
    ========================================= */

    button:focus-visible,
    input:focus-visible,
    textarea:focus-visible {
        outline: 2px solid #7778c9;
        outline-offset: 2px;
    }

    </style>
    """, unsafe_allow_html=True)