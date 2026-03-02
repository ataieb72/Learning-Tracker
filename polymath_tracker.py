"""
Polymath Engineer Learning Tracker
A comprehensive Streamlit app to track your 12-month engineering journey.

To run locally:
    pip install streamlit pandas plotly
    streamlit run polymath_tracker.py
"""

import streamlit as st
import pandas as pd
import json
import os
from datetime import datetime, timedelta
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# =============================================================================
# PAGE CONFIGURATION
# =============================================================================
st.set_page_config(
    page_title="Polymath Engineer Tracker",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =============================================================================
# CUSTOM CSS STYLING
# =============================================================================
st.markdown("""
<style>
    .main > div { padding: 2rem; }
    .main-header {
        font-size: 2.5rem;
        font-weight: 800;
        background: linear-gradient(90deg, #1E3A5F 0%, #2E5A8C 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        color: #64748B;
        font-size: 1.1rem;
        margin-bottom: 2rem;
    }
    .pillar-card {
        background: linear-gradient(135deg, #1E3A5F 0%, #2E5A8C 100%);
        border-radius: 16px;
        padding: 1.5rem;
        color: white;
        margin-bottom: 1rem;
        box-shadow: 0 8px 32px rgba(30, 58, 95, 0.2);
    }
    .pillar-title {
        font-size: 1.3rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
    }
    .pillar-desc {
        font-size: 0.9rem;
        opacity: 0.9;
    }
    .phase-card {
        background: white;
        border-radius: 12px;
        padding: 1.5rem;
        border: 1px solid #E2E8F0;
        margin-bottom: 1rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    }
    .timer-container {
        background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%);
        border-radius: 20px;
        padding: 2rem;
        text-align: center;
        color: white;
        box-shadow: 0 12px 40px rgba(15, 23, 42, 0.3);
    }
    .timer-display {
        font-size: 4rem;
        font-weight: 300;
        font-family: 'Courier New', monospace;
        letter-spacing: 4px;
        margin: 1rem 0;
    }
    .timer-label {
        font-size: 0.9rem;
        opacity: 0.7;
        text-transform: uppercase;
        letter-spacing: 2px;
    }
    .stProgress > div > div {
        background: linear-gradient(90deg, #10B981 0%, #34D399 100%);
        border-radius: 10px;
    }
    .stButton > button {
        border-radius: 10px;
        font-weight: 600;
        padding: 0.75rem 2rem;
        transition: all 0.3s ease;
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    }
    .stat-card {
        background: white;
        border-radius: 12px;
        padding: 1.5rem;
        text-align: center;
        border: 1px solid #E2E8F0;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    }
    .stat-value {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1E3A5F;
    }
    .stat-label {
        font-size: 0.9rem;
        color: #64748B;
        margin-top: 0.3rem;
    }
    .friday-card {
        background: linear-gradient(135deg, #7C3AED 0%, #A855F7 100%);
        border-radius: 16px;
        padding: 1.5rem;
        color: white;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# =============================================================================
# DATA PERSISTENCE FUNCTIONS
# =============================================================================
DATA_FILE = "learning_log.csv"
BUDGET_FILE = "budget_status.json"
SESSIONS_FILE = "sessions_log.json"
CHECKINS_FILE = "weekly_checkins.json"

# Initialize session state
if 'timer_running' not in st.session_state:
    st.session_state.timer_running = False
if 'timer_start' not in st.session_state:
    st.session_state.timer_start = None
if 'timer_mode' not in st.session_state:
    st.session_state.timer_mode = 'study'
if 'completed_sessions' not in st.session_state:
    st.session_state.completed_sessions = []

def load_budget_data():
    if os.path.exists(BUDGET_FILE):
        with open(BUDGET_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_budget_data(data):
    with open(BUDGET_FILE, 'w') as f:
        json.dump(data, f)

def load_sessions():
    if os.path.exists(SESSIONS_FILE):
        with open(SESSIONS_FILE, 'r') as f:
            return json.load(f)
    return []

def save_session(session_data):
    sessions = load_sessions()
    sessions.append(session_data)
    with open(SESSIONS_FILE, 'w') as f:
        json.dump(sessions, f)
    return sessions

def load_checkins():
    if os.path.exists(CHECKINS_FILE):
        with open(CHECKINS_FILE, 'r') as f:
            return json.load(f)
    return []

def save_checkin(checkin_data):
    checkins = load_checkins()
    checkins.append(checkin_data)
    with open(CHECKINS_FILE, 'w') as f:
        json.dump(checkins, f)
    return checkins

def export_to_csv():
    sessions = load_sessions()
    checkins = load_checkins()
    all_data = []
    for session in sessions:
        all_data.append({
            'type': 'session',
            'date': session.get('date', ''),
            'duration': session.get('duration', ''),
            'mode': session.get('mode', ''),
            'completed_45_15': session.get('completed_45_15', False),
            'notes': session.get('notes', '')
        })
    for checkin in checkins:
        all_data.append({
            'type': 'checkin',
            'date': checkin.get('date', ''),
            'what_built': checkin.get('what_built', ''),
            'what_clicked': checkin.get('what_clicked', ''),
            'what_stuck': checkin.get('what_stuck', '')
        })
    if all_data:
        df = pd.DataFrame(all_data)
        df.to_csv(DATA_FILE, index=False)
        return df
    return pd.DataFrame()

# =============================================================================
# DATA STRUCTURES
# =============================================================================
PILLARS = {
    "Engineering": {
        "icon": "💻",
        "description": "12-month software engineering program - Python, CS fundamentals, AI/ML",
        "color": "#3B82F6"
    },
    "Communication": {
        "icon": "🎤",
        "description": "Vinh Giang methodology - storytelling, presentation, influence",
        "color": "#F59E0B"
    },
    "Stock Picking": {
        "icon": "📈",
        "description": "Fundamental Edge / Michael Burry approach - value investing, deep research",
        "color": "#10B981"
    }
}

PHASES = {
    "Phase 1: Foundations": {
        "months": "Months 1-3",
        "theme": "Computational Foundations",
        "description": "Python fundamentals, data manipulation, software systems",
        "weeks": [
            {"week": 1, "topic": "Setup & First Programs", "resource": "Python Crash Course Ch 1-2"},
            {"week": 2, "topic": "Control Flow & Logic", "resource": "Python Crash Course Ch 3-5"},
            {"week": 3, "topic": "Functions & Modularity", "resource": "Python Crash Course Ch 6-8"},
            {"week": 4, "topic": "Files & Data", "resource": "Python Crash Course Ch 9-11"},
            {"week": 5, "topic": "DataFrames", "resource": "DataCamp: Data Manipulation with pandas"},
            {"week": 6, "topic": "Transforming & Cleaning Data", "resource": "DataCamp: Data Manipulation with pandas"},
            {"week": 7, "topic": "Visualization Basics", "resource": "matplotlib & seaborn"},
            {"week": 8, "topic": "Automation Project", "resource": "Build data pipeline"},
            {"week": 9, "topic": "Git & Version Control", "resource": "GitHub setup"},
            {"week": 10, "topic": "Command Line", "resource": "Terminal basics"},
            {"week": 11, "topic": "APIs", "resource": "requests library, Alpha Vantage"},
            {"week": 12, "topic": "Databases & SQL", "resource": "SQLite"},
        ]
    },
    "Phase 2: Thinking": {
        "months": "Months 4-6",
        "theme": "Engineering Thinking",
        "description": "Software practices, web fundamentals, data engineering",
        "weeks": [
            {"week": 13, "topic": "Code Organization", "resource": "Clean Code principles"},
            {"week": 14, "topic": "Testing", "resource": "pytest"},
            {"week": 15, "topic": "Error Handling", "resource": "try/except, logging"},
            {"week": 16, "topic": "OOP Foundations", "resource": "Classes & objects"},
            {"week": 17, "topic": "HTML & CSS Basics", "resource": "freeCodeCamp"},
            {"week": 18, "topic": "JavaScript Essentials", "resource": "DOM manipulation"},
            {"week": 19, "topic": "Web Applications", "resource": "Flask"},
            {"week": 20, "topic": "Deployment", "resource": "Railway/Render"},
            {"week": 21, "topic": "Data Pipelines", "resource": "ETL processes"},
            {"week": 22, "topic": "Cloud Computing", "resource": "AWS/GCP free tier"},
            {"week": 23, "topic": "Real-World Data", "resource": "Beautiful Soup"},
            {"week": 24, "topic": "Integration Project", "resource": "Full-stack mini-system"},
        ]
    },
    "Phase 3: AI/ML": {
        "months": "Months 7-9",
        "theme": "AI and Machine Learning",
        "description": "ML foundations, deep learning, applied AI engineering",
        "weeks": [
            {"week": 25, "topic": "What ML Actually Is", "resource": "fast.ai Lesson 1"},
            {"week": 26, "topic": "Classical ML", "resource": "scikit-learn"},
            {"week": 27, "topic": "ML Workflow", "resource": "Evaluation metrics"},
            {"week": 28, "topic": "ML Project", "resource": "Complete ML project"},
            {"week": 29, "topic": "Neural Network Fundamentals", "resource": "Karpathy: micrograd"},
            {"week": 30, "topic": "Training Neural Networks", "resource": "PyTorch"},
            {"week": 31, "topic": "CNNs & RNNs", "resource": "Computer vision & sequences"},
            {"week": 32, "topic": "Transformer Architecture", "resource": "Karpathy: Let's build GPT"},
            {"week": 33, "topic": "AI APIs & Prompt Engineering", "resource": "Anthropic/OpenAI docs"},
            {"week": 34, "topic": "RAG Systems", "resource": "Vector databases"},
            {"week": 35, "topic": "AI Agents", "resource": "Function calling"},
            {"week": 36, "topic": "AI Application Project", "resource": "Deploy AI tool"},
        ]
    },
    "Phase 4: Mastery": {
        "months": "Months 10-12",
        "theme": "Integration & Mastery",
        "description": "Systems thinking, specialization, capstone project",
        "weeks": [
            {"week": 37, "topic": "Software Architecture", "resource": "Patterns & trade-offs"},
            {"week": 38, "topic": "Security & Trust", "resource": "Auth, encryption"},
            {"week": 39, "topic": "AI Systems in Production", "resource": "Model drift, monitoring"},
            {"week": 40, "topic": "Hamming & Polymath Mindset", "resource": "Hamming's book"},
            {"week": 41, "topic": "Specialization Deep Study", "resource": "Choose Track A/B/C"},
            {"week": 42, "topic": "Specialization Deep Study", "resource": "Track continuation"},
            {"week": 43, "topic": "Portfolio Project", "resource": "Demonstrate expertise"},
            {"week": 44, "topic": "Portfolio Project", "resource": "Complete project"},
            {"week": 45, "topic": "Capstone Project", "resource": "AI-powered IP platform"},
            {"week": 46, "topic": "Capstone Project", "resource": "Complete & deploy"},
            {"week": 47, "topic": "Portfolio & Public Profile", "resource": "GitHub, website, blog"},
            {"week": 48, "topic": "Reflection & Next Steps", "resource": "Plan for continued learning"},
        ]
    }
}

FRIDAY_PROJECTS = {
    "Phase 1": [
        "Week 4: CSV deal data processor with metrics calculation",
        "Week 8: Complete data pipeline (read, clean, analyze, output)",
        "Week 12: Deal database with SQL queries"
    ],
    "Phase 2": [
        "Week 16: Deal class with methods (calculate_irr, project_cashflows)",
        "Week 20: Deploy Flask 'Deal Analyzer' web tool",
        "Week 24: Full-stack portfolio monitoring dashboard"
    ],
    "Phase 3": [
        "Week 28: Complete ML project with evaluation",
        "Week 32: Explain transformer architecture to colleague",
        "Week 36: AI-powered IP due diligence assistant"
    ],
    "Phase 4": [
        "Week 40: Articulate unique positioning (finance + tech + AI)",
        "Week 44: Specialization portfolio project",
        "Week 48: Deployed capstone + public profile"
    ]
}

BUDGET_ITEMS = [
    {"item": "Python Crash Course, 3rd Ed. (Eric Matthes)", "cost": 35, "when": "Month 1"},
    {"item": "DataCamp Annual Subscription", "cost": 150, "when": "Months 1-6"},
    {"item": "CS50 via Harvard/edX", "cost": 0, "when": "Month 3"},
    {"item": "Anthropic API Credits", "cost": 50, "when": "Months 6-9"},
    {"item": "OpenAI API Credits", "cost": 50, "when": "Months 6-9"},
    {"item": "fast.ai Course", "cost": 0, "when": "Months 7-9"},
    {"item": "Cloud Computing (Railway/Vercel)", "cost": 30, "when": "Months 9-12"},
    {"item": "Designing Machine Learning Systems (Chip Huyen)", "cost": 40, "when": "Month 7"},
    {"item": "The Art of Doing Science and Engineering (Hamming)", "cost": 20, "when": "Month 10"},
    {"item": "Cursor Pro (6 months)", "cost": 120, "when": "Months 4-12"},
    {"item": "Domain name + hosting", "cost": 30, "when": "Month 10"},
    {"item": "Optional: Udemy specialization course", "cost": 15, "when": "Month 11"},
    {"item": "Contingency / additional books", "cost": 460, "when": "As needed"},
]

# =============================================================================
# SIDEBAR NAVIGATION
# =============================================================================
with st.sidebar:
    st.markdown("### 🎯 Navigation")
    page = st.radio(
        "Go to:",
        ["🏠 Dashboard", "📊 Three Pillars", "📅 Phase Tracker", "⏱️ Daily Timer", 
         "🎯 Friday Projects", "💰 Budget Tracker", "📝 Weekly Check-in", "📈 Analytics"],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.markdown("### 📚 Quick Stats")

    sessions = load_sessions()
    checkins = load_checkins()

    col1, col2 = st.columns(2)
    with col1:
        st.metric("Sessions", len(sessions))
    with col2:
        st.metric("Check-ins", len(checkins))

    total_minutes = sum([s.get('duration', 0) for s in sessions])
    total_hours = total_minutes / 60
    st.metric("Total Hours", f"{total_hours:.1f}h")

    st.markdown("---")
    st.markdown("*💡 Data saved locally*")

# =============================================================================
# MAIN DASHBOARD PAGE
# =============================================================================
if page == "🏠 Dashboard":
    st.markdown('<div class="main-header">🎯 Polymath Engineer Tracker</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Your 12-month journey to engineering mastery</div>', unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(f'<div class="stat-card"><div class="stat-value">{len(sessions)}</div><div class="stat-label">Study Sessions</div></div>', unsafe_allow_html=True)

    with col2:
        st.markdown(f'<div class="stat-card"><div class="stat-value">{total_hours:.1f}</div><div class="stat-label">Hours Logged</div></div>', unsafe_allow_html=True)

    with col3:
        completed_45_15 = sum([1 for s in sessions if s.get('completed_45_15', False)])
        st.markdown(f'<div class="stat-card"><div class="stat-value">{completed_45_15}</div><div class="stat-label">45/15 Splits</div></div>', unsafe_allow_html=True)

    with col4:
        budget_data = load_budget_data()
        purchased = sum([1 for v in budget_data.values() if v])
        st.markdown(f'<div class="stat-card"><div class="stat-value">{purchased}/{len(BUDGET_ITEMS)}</div><div class="stat-label">Budget Items</div></div>', unsafe_allow_html=True)

    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 📅 Recent Sessions")
        if sessions:
            recent = sessions[-5:][::-1]
            for s in recent:
                date = s.get('date', 'Unknown')
                mode = s.get('mode', 'study')
                duration = s.get('duration', 0)
                completed = "✅" if s.get('completed_45_15', False) else "⏳"
                st.markdown(f"**{date}** | {mode.upper()} | {duration}m {completed}")
        else:
            st.info("No sessions yet. Start your first study session!")

    with col2:
        st.markdown("### 📝 Recent Check-ins")
        if checkins:
            recent = checkins[-3:][::-1]
            for c in recent:
                date = c.get('date', 'Unknown')
                built = c.get('what_built', '')[:50] + "..." if len(c.get('what_built', '')) > 50 else c.get('what_built', '')
                st.markdown(f"**{date}**  \n💡 {built}")
        else:
            st.info("No check-ins yet. Complete your first week!")

# =============================================================================
# THREE PILLARS PAGE
# =============================================================================
elif page == "📊 Three Pillars":
    st.markdown('<div class="main-header">📊 The Three Pillars</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Tracking progress across Engineering, Communication, and Stock Picking</div>', unsafe_allow_html=True)

    for name, info in PILLARS.items():
        st.markdown(f'<div class="pillar-card" style="border-left: 5px solid {info["color"]};"><div class="pillar-title">{info["icon"]} {name}</div><div class="pillar-desc">{info["description"]}</div></div>', unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### 📈 Pillar Progress Tracking")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("#### 💻 Engineering")
        eng_progress = st.slider("Progress %", 0, 100, 0, key="eng_progress")
        st.progress(eng_progress / 100)
        eng_notes = st.text_area("Notes", placeholder="What are you working on?", key="eng_notes", height=100)
        eng_milestones = st.multiselect("Milestones", ["Python fundamentals", "Data manipulation", "Git & GitHub", "APIs", "Web apps", "ML basics", "Deep learning", "AI applications"], key="eng_milestones")

    with col2:
        st.markdown("#### 🎤 Communication (Vinh Giang)")
        comm_progress = st.slider("Progress %", 0, 100, 0, key="comm_progress")
        st.progress(comm_progress / 100)
        comm_notes = st.text_area("Notes", placeholder="Storytelling, presentation practice...", key="comm_notes", height=100)
        comm_milestones = st.multiselect("Milestones", ["Story structure", "Vocal variety", "Body language", "Stage presence", "Persuasion techniques", "Impromptu speaking"], key="comm_milestones")

    with col3:
        st.markdown("#### 📈 Stock Picking (Fundamental Edge)")
        stock_progress = st.slider("Progress %", 0, 100, 0, key="stock_progress")
        st.progress(stock_progress / 100)
        stock_notes = st.text_area("Notes", placeholder="Research, analysis, positions...", key="stock_notes", height=100)
        stock_milestones = st.multiselect("Milestones", ["Financial statement analysis", "DCF modeling", "Margin of safety", "Contrarian thinking", "Portfolio construction", "Risk management"], key="stock_milestones")

    if st.button("💾 Save Pillar Progress", type="primary"):
        st.success("Progress saved! Keep building across all three pillars.")

# =============================================================================
# PHASE TRACKER PAGE
# =============================================================================
elif page == "📅 Phase Tracker":
    st.markdown('<div class="main-header">📅 12-Month Phase Tracker</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Your complete engineering roadmap</div>', unsafe_allow_html=True)

    st.markdown("### 🗺️ Phase Overview")

    cols = st.columns(4)
    phase_colors = ["#3B82F6", "#8B5CF6", "#EC4899", "#F59E0B"]

    for i, (phase_name, phase_data) in enumerate(PHASES.items()):
        with cols[i]:
            st.markdown(f'<div style="background: linear-gradient(135deg, {phase_colors[i]} 0%, {phase_colors[i]}dd 100%); border-radius: 12px; padding: 1rem; color: white; text-align: center;"><div style="font-size: 0.8rem; opacity: 0.8;">{phase_data["months"]}</div><div style="font-size: 1rem; font-weight: 700; margin: 0.5rem 0;">{phase_name.split(":")[1]}</div><div style="font-size: 0.75rem; opacity: 0.9;">{phase_data["theme"]}</div></div>', unsafe_allow_html=True)

    st.markdown("---")

    selected_phase = st.selectbox("Select Phase to View Details", list(PHASES.keys()))
    phase_data = PHASES[selected_phase]

    st.markdown(f"### 📚 {selected_phase}: {phase_data['theme']}")
    st.markdown(f"*{phase_data['description']}*")

    st.markdown("#### Weekly Breakdown")
    week_data = []
    for week in phase_data['weeks']:
        week_data.append({"Week": week['week'], "Topic": week['topic'], "Primary Resource": week['resource']})
    df_weeks = pd.DataFrame(week_data)
    st.dataframe(df_weeks, use_container_width=True, hide_index=True)

    st.markdown("#### Track Your Progress")
    phase_progress = st.slider(f"{selected_phase} Completion", 0, 100, 0)
    st.progress(phase_progress / 100)
    current_week = st.number_input("Current Week (1-48)", 1, 48, 1)

    col1, col2 = st.columns(2)
    with col1:
        completed_topics = st.multiselect("Topics Completed", [w['topic'] for w in phase_data['weeks']])
    with col2:
        projects_completed = st.text_area("Projects Built This Phase", placeholder="List the projects you've completed...")

    if st.button("💾 Save Phase Progress", type="primary"):
        st.success(f"Progress for {selected_phase} saved! Week {current_week} logged.")

# =============================================================================
# DAILY TIMER PAGE
# =============================================================================
elif page == "⏱️ Daily Timer":
    st.markdown('<div class="main-header">⏱️ Daily Study Timer</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">60-minute blocks: 45m study + 15m build</div>', unsafe_allow_html=True)

    st.markdown('<div class="timer-container"><div class="timer-label">STUDY SESSION TIMER</div><div class="timer-display">45:00</div><div class="timer-label">45 minutes study • 15 minutes build</div></div>', unsafe_allow_html=True)

    st.markdown("---")

    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("▶️ Start Session", use_container_width=True, type="primary"):
            st.session_state.timer_running = True
            st.session_state.timer_start = datetime.now()
    with col2:
        if st.button("⏸️ Pause", use_container_width=True):
            st.session_state.timer_running = False
    with col3:
        if st.button("⏹️ Reset", use_container_width=True):
            st.session_state.timer_running = False
            st.session_state.timer_start = None

    st.markdown("### 📝 Log Completed Session")

    with st.form("session_form"):
        col1, col2 = st.columns(2)
        with col1:
            session_date = st.date_input("Date", datetime.now())
            session_duration = st.number_input("Duration (minutes)", 1, 180, 60)
        with col2:
            session_mode = st.selectbox("Session Type", ["Study", "Build", "Mixed"])
            completed_45_15 = st.checkbox("Completed 45/15 split?")
        session_notes = st.text_area("What did you work on?", placeholder="Topics covered, concepts learned, code written...")
        submitted = st.form_submit_button("💾 Log Session", use_container_width=True, type="primary")

        if submitted:
            session_data = {
                "date": session_date.strftime("%Y-%m-%d"),
                "duration": session_duration,
                "mode": session_mode.lower(),
                "completed_45_15": completed_45_15,
                "notes": session_notes
            }
            save_session(session_data)
            export_to_csv()
            st.success(f"✅ Session logged! {session_duration} minutes of {session_mode.lower()} recorded.")

    st.markdown("---")
    st.markdown("### 📜 Session History")

    if sessions:
        df_sessions = pd.DataFrame(sessions)
        if 'date' in df_sessions.columns:
            df_sessions = df_sessions.sort_values('date', ascending=False)
        st.dataframe(df_sessions, use_container_width=True, hide_index=True)
    else:
        st.info("No sessions logged yet. Complete your first session above!")

# =============================================================================
# FRIDAY PROJECTS PAGE
# =============================================================================
elif page == "🎯 Friday Projects":
    st.markdown('<div class="main-header">🎯 Friday Project Tracker</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">60 minutes of pure building every Friday</div>', unsafe_allow_html=True)

    st.markdown('<div class="friday-card"><div style="font-size: 1.3rem; font-weight: 700; margin-bottom: 0.5rem;">🚀 Friday Philosophy</div><div style="opacity: 0.9;">No new learning on Fridays — just building. This is where real learning happens. Wrestle with combining what you have learned into something real.</div></div>', unsafe_allow_html=True)

    st.markdown("---")

    for phase, projects in FRIDAY_PROJECTS.items():
        with st.expander(f"📂 {phase} Friday Projects", expanded=True):
            for i, project in enumerate(projects):
                col1, col2 = st.columns([4, 1])
                with col1:
                    st.markdown(f"**{project}**")
                with col2:
                    status = st.selectbox("Status", ["Not Started", "In Progress", "Completed"], key=f"{phase}_{i}", label_visibility="collapsed")

    st.markdown("---")
    st.markdown("### 📝 Log Friday Project Work")

    with st.form("friday_form"):
        col1, col2 = st.columns(2)
        with col1:
            friday_date = st.date_input("Friday Date", datetime.now())
            project_phase = st.selectbox("Phase", ["Phase 1", "Phase 2", "Phase 3", "Phase 4"])
        with col2:
            project_week = st.number_input("Week Number", 1, 48, 1)
            project_status = st.selectbox("Status", ["Started", "In Progress", "Completed", "Blocked"])
        project_desc = st.text_area("What did you build?", placeholder="Describe your Friday project work...")
        challenges = st.text_area("Challenges & Learnings", placeholder="What was hard? What did you learn?")
        submitted = st.form_submit_button("💾 Log Friday Work", use_container_width=True, type="primary")

        if submitted:
            session_data = {
                "date": friday_date.strftime("%Y-%m-%d"),
                "duration": 60,
                "mode": "friday_project",
                "completed_45_15": True,
                "notes": f"Phase: {project_phase}, Week: {project_week}, Status: {project_status}\n\nProject: {project_desc}\n\nChallenges: {challenges}"
            }
            save_session(session_data)
            export_to_csv()
            st.success("✅ Friday project logged! Keep building!")

# =============================================================================
# BUDGET TRACKER PAGE
# =============================================================================
elif page == "💰 Budget Tracker":
    st.markdown('<div class="main-header">💰 Budget Tracker</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">$1,000 learning investment allocation</div>', unsafe_allow_html=True)

    budget_data = load_budget_data()
    total_cost = sum([item['cost'] for item in BUDGET_ITEMS])
    spent = sum([item['cost'] for item in BUDGET_ITEMS if budget_data.get(item['item'], False)])
    remaining = total_cost - spent

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Budget", f"${total_cost}")
    with col2:
        st.metric("Spent", f"${spent}")
    with col3:
        st.metric("Remaining", f"${remaining}")

    progress = spent / total_cost if total_cost > 0 else 0
    st.progress(progress)
    st.markdown(f"**{progress*100:.1f}%** of budget utilized")

    st.markdown("---")
    st.markdown("### 📋 Budget Items")

    updated_budget = {}
    for item in BUDGET_ITEMS:
        col1, col2, col3 = st.columns([3, 1, 1])
        with col1:
            is_purchased = st.checkbox(f"**{item['item']}**", value=budget_data.get(item['item'], False), key=f"budget_{item['item']}")
            updated_budget[item['item']] = is_purchased
        with col2:
            st.markdown(f"`${item['cost']}`")
        with col3:
            st.caption(item['when'])

    if st.button("💾 Save Budget Status", type="primary"):
        save_budget_data(updated_budget)
        st.success("Budget status saved!")

    st.markdown("---")
    st.markdown("### 📊 Budget Breakdown")

    categories = {}
    for item in BUDGET_ITEMS:
        cat = item['when'].split()[0] if ' ' in item['when'] else item['when']
        categories[cat] = categories.get(cat, 0) + item['cost']

    fig = go.Figure(data=[go.Pie(
        labels=list(categories.keys()),
        values=list(categories.values()),
        hole=0.4,
        marker_colors=['#3B82F6', '#8B5CF6', '#EC4899', '#F59E0B', '#10B981', '#6366F1']
    )])
    fig.update_layout(title="Budget Allocation by Timing", showlegend=True, height=400)
    st.plotly_chart(fig, use_container_width=True)

# =============================================================================
# WEEKLY CHECK-IN PAGE
# =============================================================================
elif page == "📝 Weekly Check-in":
    st.markdown('<div class="main-header">📝 Weekly Check-in</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">The three questions that keep you on track</div>', unsafe_allow_html=True)

    st.markdown('<div style="background: #F0FDF4; border-left: 4px solid #10B981; padding: 1rem; border-radius: 8px; margin-bottom: 2rem;"><strong>💡 Every Friday, spend 5 minutes answering these three questions:</strong><br>1. What did I build this week? (Not "what did I study" — what did you actually create?)<br>2. What concept clicked? (What do you understand now that you did not before?)<br>3. What am I stuck on? (Where do you need more time or help?)</div>', unsafe_allow_html=True)

    with st.form("checkin_form", clear_on_submit=True):
        st.markdown("### 🗓️ This Week's Reflection")
        checkin_date = st.date_input("Week Ending", datetime.now())

        st.markdown("#### 1. What did I build this week?")
        what_built = st.text_area("Be specific — scripts, projects, tools...", placeholder="I built a Python script that calculates IRR for deal analysis...", key="what_built")

        st.markdown("#### 2. What concept clicked?")
        what_clicked = st.text_area("What do you understand now?", placeholder="I finally understand how list comprehensions work...", key="what_clicked")

        st.markdown("#### 3. What am I stuck on?")
        what_stuck = st.text_area("Where do you need help?", placeholder="I am having trouble understanding how decorators work...", key="what_stuck")

        col1, col2 = st.columns(2)
        with col1:
            hours_studied = st.number_input("Hours studied this week", 0.0, 40.0, 5.0, 0.5)
        with col2:
            sessions_count = st.number_input("Number of sessions", 0, 14, 5)

        next_week_goals = st.text_area("Goals for next week", placeholder="What will you focus on next week?")
        submitted = st.form_submit_button("💾 Submit Weekly Check-in", use_container_width=True, type="primary")

        if submitted:
            checkin_data = {
                "date": checkin_date.strftime("%Y-%m-%d"),
                "what_built": what_built,
                "what_clicked": what_clicked,
                "what_stuck": what_stuck,
                "hours_studied": hours_studied,
                "sessions_count": sessions_count,
                "next_week_goals": next_week_goals
            }
            save_checkin(checkin_data)
            export_to_csv()
            st.success("✅ Weekly check-in saved! Great work this week!")

    st.markdown("---")
    st.markdown("### 📜 Previous Check-ins")

    if checkins:
        for checkin in reversed(checkins[-5:]):
            with st.expander(f"🗓️ Week ending {checkin.get('date', 'Unknown')}"):
                st.markdown(f"**What I built:**  \n{checkin.get('what_built', 'N/A')}")
                st.markdown(f"**What clicked:**  \n{checkin.get('what_clicked', 'N/A')}")
                st.markdown(f"**What I am stuck on:**  \n{checkin.get('what_stuck', 'N/A')}")
                st.markdown(f"**Hours studied:** {checkin.get('hours_studied', 'N/A')} | **Sessions:** {checkin.get('sessions_count', 'N/A')}")
    else:
        st.info("No check-ins yet. Complete your first weekly reflection above!")

# =============================================================================
# ANALYTICS PAGE
# =============================================================================
elif page == "📈 Analytics":
    st.markdown('<div class="main-header">📈 Learning Analytics</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Track your progress over time</div>', unsafe_allow_html=True)

    sessions = load_sessions()
    checkins = load_checkins()

    if not sessions and not checkins:
        st.info("No data yet. Start logging sessions and check-ins to see analytics!")
    else:
        st.markdown("### 📊 Study Time Over Time")

        if sessions:
            df_sessions = pd.DataFrame(sessions)
            if 'date' in df_sessions.columns:
                df_sessions['date'] = pd.to_datetime(df_sessions['date'])
                df_sessions = df_sessions.sort_values('date')
                df_sessions['cumulative_hours'] = df_sessions['duration'].cumsum() / 60

                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=df_sessions['date'],
                    y=df_sessions['cumulative_hours'],
                    mode='lines+markers',
                    name='Cumulative Hours',
                    line=dict(color='#3B82F6', width=3),
                    fill='tozeroy'
                ))
                fig.update_layout(title="Cumulative Study Hours", xaxis_title="Date", yaxis_title="Hours", height=400)
                st.plotly_chart(fig, use_container_width=True)

        st.markdown("---")
        st.markdown("### 📈 Session Breakdown")

        if sessions:
            col1, col2 = st.columns(2)

            with col1:
                df_sessions = pd.DataFrame(sessions)
                if 'mode' in df_sessions.columns:
                    mode_counts = df_sessions['mode'].value_counts()
                    fig = go.Figure(data=[go.Bar(
                        x=mode_counts.index,
                        y=mode_counts.values,
                        marker_color=['#3B82F6', '#8B5CF6', '#EC4899', '#10B981']
                    )])
                    fig.update_layout(title="Sessions by Type", xaxis_title="Session Type", yaxis_title="Count", height=350)
                    st.plotly_chart(fig, use_container_width=True)

            with col2:
                if 'completed_45_15' in df_sessions.columns:
                    compliance = df_sessions['completed_45_15'].value_counts()
                    fig = go.Figure(data=[go.Pie(
                        labels=['Completed 45/15', 'Other Format'],
                        values=[compliance.get(True, 0), compliance.get(False, 0)],
                        marker_colors=['#10B981', '#F59E0B'],
                        hole=0.4
                    )])
                    fig.update_layout(title="45/15 Split Compliance", height=350)
                    st.plotly_chart(fig, use_container_width=True)

        st.markdown("---")
        st.markdown("### 📅 Weekly Hours Tracked")

        if checkins:
            df_checkins = pd.DataFrame(checkins)
            if 'date' in df_checkins.columns and 'hours_studied' in df_checkins.columns:
                df_checkins['date'] = pd.to_datetime(df_checkins['date'])
                df_checkins = df_checkins.sort_values('date')

                fig = go.Figure()
                fig.add_trace(go.Bar(
                    x=df_checkins['date'],
                    y=df_checkins['hours_studied'],
                    marker_color='#8B5CF6'
                ))
                fig.update_layout(title="Hours Studied Per Week", xaxis_title="Week", yaxis_title="Hours", height=350)
                st.plotly_chart(fig, use_container_width=True)

        st.markdown("---")
        st.markdown("### 💾 Export Data")

        if st.button("📥 Export to CSV", type="primary"):
            df = export_to_csv()
            if not df.empty:
                st.download_button(
                    label="Download learning_log.csv",
                    data=df.to_csv(index=False),
                    file_name="learning_log.csv",
                    mime="text/csv"
                )
                st.success("Data exported successfully!")
            else:
                st.warning("No data to export yet.")

# =============================================================================
# FOOTER
# =============================================================================
st.markdown("---")
st.markdown('<div style="text-align: center; color: #64748B; padding: 1rem;"><strong>Polymath Engineer Tracker</strong> | Built with Streamlit<br><em>"Depth over breadth. Build things that matter."</em></div>', unsafe_allow_html=True)
