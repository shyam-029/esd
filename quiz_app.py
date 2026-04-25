import streamlit as st
import random
import re
import os
import plotly.graph_objects as go
from collections import defaultdict
import PyPDF2
import base64

# ─── Page Config ───
st.set_page_config(
    page_title="NPTEL ESD Quiz",
    page_icon="Q",
    layout="centered",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ───
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp { background-color: #0b0b18; }
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}
.main .block-container { padding-top: 2rem; max-width: 850px; }

.hero-banner {
    background: linear-gradient(135deg, #1a0533 0%, #2d1b69 30%, #6c3ce0 60%, #a855f7 100%);
    padding: 2.5rem 2rem; border-radius: 20px; text-align: center;
    margin-bottom: 1.5rem; box-shadow: 0 8px 35px rgba(168, 85, 247, 0.25);
    position: relative; overflow: hidden;
}
.hero-banner::before {
    content: ''; position: absolute; top: -50%; left: -50%; width: 200%; height: 200%;
    background: radial-gradient(circle at 30% 50%, rgba(56,189,248,0.1) 0%, transparent 50%),
                radial-gradient(circle at 70% 50%, rgba(251,146,60,0.08) 0%, transparent 50%);
}
.hero-banner h1 {
    color: white; font-size: 2rem; font-weight: 800; margin: 0; position: relative;
    background: linear-gradient(to right, #ffffff, #e0bbff);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
}
.hero-banner p { color: rgba(255,255,255,0.8); font-size: 0.95rem; margin-top: 0.5rem; position: relative; }

.mode-card { border-radius: 16px; padding: 1.8rem; margin-bottom: 1rem; transition: all 0.3s ease; min-height: 160px; }
.mode-card:hover { transform: translateY(-2px); }
.mode-card-week { background: linear-gradient(145deg, #0c2340, #164e7a); border: 1px solid rgba(56,189,248,0.15); box-shadow: 0 4px 20px rgba(56,189,248,0.08); }
.mode-card-week:hover { border-color: rgba(56,189,248,0.4); }
.mode-card-week h3 { color: #38bdf8; }
.mode-card-seq { background: linear-gradient(145deg, #1a0c2e, #3b1d6e); border: 1px solid rgba(168,85,247,0.15); box-shadow: 0 4px 20px rgba(168,85,247,0.08); }
.mode-card-seq:hover { border-color: rgba(168,85,247,0.4); }
.mode-card-seq h3 { color: #a855f7; }
.mode-card-rand { background: linear-gradient(145deg, #2a1507, #6b3410); border: 1px solid rgba(251,146,60,0.15); box-shadow: 0 4px 20px rgba(251,146,60,0.08); }
.mode-card-rand:hover { border-color: rgba(251,146,60,0.4); }
.mode-card-rand h3 { color: #fb923c; }
.mode-card h3 { font-size: 1.15rem; margin: 0 0 0.5rem 0; font-weight: 700; }
.mode-card p { color: rgba(255,255,255,0.55); font-size: 0.85rem; margin: 0; line-height: 1.5; }

.question-card {
    background: linear-gradient(145deg, #10102a, #1a1a40); border: 1px solid rgba(168,85,247,0.1);
    border-radius: 16px; padding: 2rem; margin-bottom: 1.5rem; box-shadow: 0 4px 25px rgba(0,0,0,0.4);
}
.question-card .q-number { color: #a855f7; font-size: 0.8rem; font-weight: 600; text-transform: uppercase; letter-spacing: 1.5px; margin-bottom: 0.8rem; }
.question-card .q-text { color: #e8e8f0; font-size: 1.05rem; font-weight: 500; line-height: 1.7; }

.score-card {
    background: linear-gradient(145deg, #1a0533, #2d1b69, #4c1d95); border-radius: 20px;
    padding: 2.5rem; text-align: center; margin: 1.5rem 0;
    box-shadow: 0 10px 40px rgba(168,85,247,0.2); border: 1px solid rgba(168,85,247,0.15);
}
.score-card .score-value { font-size: 3.5rem; font-weight: 800; margin: 0; background: linear-gradient(to right, #38bdf8, #a855f7, #fb923c); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
.score-card .score-label { color: rgba(255,255,255,0.7); font-size: 1rem; margin-top: 0.3rem; }
.score-card .grade-text { font-size: 1.4rem; font-weight: 700; margin-bottom: 0.5rem; background: linear-gradient(to right, #34d399, #38bdf8); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }

.result-correct { background: rgba(52,211,153,0.07); border-left: 4px solid #34d399; border-radius: 0 12px 12px 0; padding: 1rem 1.5rem; margin-bottom: 0.6rem; }
.result-correct strong { color: #d0d0e0; }
.result-wrong { background: rgba(248,113,113,0.07); border-left: 4px solid #f87171; border-radius: 0 12px 12px 0; padding: 1rem 1.5rem; margin-bottom: 0.6rem; }
.result-wrong strong { color: #d0d0e0; }
.result-wrong .your-ans { color: #f87171; font-weight: 600; }
.result-wrong .correct-ans { color: #34d399; font-weight: 600; }

.feedback-correct { background: rgba(52,211,153,0.1); border: 1px solid rgba(52,211,153,0.3); border-radius: 12px; padding: 1rem 1.5rem; margin: 1rem 0; color: #34d399; font-weight: 600; }
.feedback-wrong { background: rgba(248,113,113,0.1); border: 1px solid rgba(248,113,113,0.3); border-radius: 12px; padding: 1rem 1.5rem; margin: 1rem 0; color: #f87171; font-weight: 600; }

.opt-correct { color: #34d399; font-weight: 600; padding: 0.5rem 0; }
.opt-wrong { color: #f87171; text-decoration: line-through; padding: 0.5rem 0; }
.opt-neutral { color: rgba(255,255,255,0.3); padding: 0.5rem 0; }

.stProgress > div > div > div > div { background: linear-gradient(90deg, #6c3ce0, #a855f7, #38bdf8); border-radius: 10px; }

.week-pill { display: inline-block; padding: 0.35rem 0.9rem; border-radius: 18px; font-size: 0.78rem; font-weight: 600; margin-right: 0.3rem; margin-bottom: 0.4rem; color: white; }
.week-pill-1 { background: linear-gradient(135deg, #1d4ed8, #3b82f6); }
.week-pill-2 { background: linear-gradient(135deg, #6d28d9, #8b5cf6); }
.week-pill-3 { background: linear-gradient(135deg, #0e7490, #06b6d4); }
.week-pill-4 { background: linear-gradient(135deg, #b45309, #f59e0b); }
.week-pill-5 { background: linear-gradient(135deg, #047857, #10b981); }
.week-pill-6 { background: linear-gradient(135deg, #b91c1c, #ef4444); }
.week-pill-7 { background: linear-gradient(135deg, #9333ea, #c084fc); }
.week-pill-8 { background: linear-gradient(135deg, #0369a1, #38bdf8); }
.week-pill-9 { background: linear-gradient(135deg, #a16207, #fbbf24); }
.week-pill-10 { background: linear-gradient(135deg, #065f46, #34d399); }
.week-pill-11 { background: linear-gradient(135deg, #7e22ce, #a855f7); }
.week-pill-12 { background: linear-gradient(135deg, #c2410c, #fb923c); }

.week-list-card { background: linear-gradient(145deg, #10102a, #1a1a3e); border-radius: 14px; padding: 1rem 1.5rem; margin-bottom: 0.6rem; transition: all 0.2s ease; }
.week-list-card:hover { transform: translateX(4px); }
.week-list-card h3 { font-size: 1.05rem; margin: 0 0 0.15rem 0; font-weight: 700; }
.week-list-card p { color: rgba(255,255,255,0.45); font-size: 0.82rem; margin: 0; }

section[data-testid="stSidebar"] { background: linear-gradient(180deg, #080816 0%, #10102a 100%); }
section[data-testid="stSidebar"] .stMarkdown h1, section[data-testid="stSidebar"] .stMarkdown h2, section[data-testid="stSidebar"] .stMarkdown h3 { color: #a855f7; }
section[data-testid="stSidebar"] p, section[data-testid="stSidebar"] span { color: rgba(255,255,255,0.65); }

.stButton > button { color: white; border: none; border-radius: 10px; padding: 0.55rem 1.8rem; font-weight: 600; font-size: 0.9rem; transition: all 0.25s ease; background: linear-gradient(135deg, #6c3ce0, #a855f7); box-shadow: 0 3px 12px rgba(168,85,247,0.25); }
.stButton > button:hover { transform: translateY(-1px); box-shadow: 0 6px 24px rgba(168,85,247,0.35); background: linear-gradient(135deg, #7c4ce8, #b86df7); }
.stButton > button:active { transform: translateY(0); }

div[role="radiogroup"] label { background: rgba(168,85,247,0.04); border: 1.5px solid rgba(168,85,247,0.12); border-radius: 12px; padding: 0.7rem 1.2rem !important; margin-bottom: 0.5rem; transition: all 0.2s ease; color: #d0d0e0 !important; }
div[role="radiogroup"] label:nth-child(1) { border-color: rgba(56,189,248,0.2); background: rgba(56,189,248,0.03); }
div[role="radiogroup"] label:nth-child(1):hover { border-color: rgba(56,189,248,0.5); background: rgba(56,189,248,0.08); box-shadow: 0 0 12px rgba(56,189,248,0.1); }
div[role="radiogroup"] label:nth-child(2) { border-color: rgba(168,85,247,0.2); background: rgba(168,85,247,0.03); }
div[role="radiogroup"] label:nth-child(2):hover { border-color: rgba(168,85,247,0.5); background: rgba(168,85,247,0.08); box-shadow: 0 0 12px rgba(168,85,247,0.1); }
div[role="radiogroup"] label:nth-child(3) { border-color: rgba(251,146,60,0.2); background: rgba(251,146,60,0.03); }
div[role="radiogroup"] label:nth-child(3):hover { border-color: rgba(251,146,60,0.5); background: rgba(251,146,60,0.08); box-shadow: 0 0 12px rgba(251,146,60,0.1); }
div[role="radiogroup"] label:nth-child(4) { border-color: rgba(52,211,153,0.2); background: rgba(52,211,153,0.03); }
div[role="radiogroup"] label:nth-child(4):hover { border-color: rgba(52,211,153,0.5); background: rgba(52,211,153,0.08); box-shadow: 0 0 12px rgba(52,211,153,0.1); }
div[role="radiogroup"] label p { color: #d0d0e0 !important; }

[data-testid="stMetricValue"] { color: #a855f7; }
[data-testid="stMetricLabel"] p { color: rgba(255,255,255,0.55) !important; }
.stMarkdown p, .stMarkdown li, .stMarkdown span { color: #c8c8e0; }
h1, h2, h3, h4 { color: #e8e8f8 !important; }
hr { border-color: rgba(168,85,247,0.1) !important; }

.history-card { background: linear-gradient(145deg, #10102a, #1a1a40); border: 1px solid rgba(168,85,247,0.1); border-radius: 14px; padding: 1rem 1.5rem; margin-bottom: 0.5rem; }
.history-card .h-mode { color: #a855f7; font-weight: 600; font-size: 0.82rem; text-transform: uppercase; letter-spacing: 1px; }
.history-card .h-score { color: #e8e8f8; font-size: 1.3rem; font-weight: 700; }

.submit-btn button { background: linear-gradient(135deg, #dc2626, #f87171) !important; box-shadow: 0 3px 12px rgba(248,113,113,0.25) !important; }
.submit-btn button:hover { background: linear-gradient(135deg, #ef4444, #fca5a5) !important; box-shadow: 0 6px 24px rgba(248,113,113,0.35) !important; }
.next-btn button { background: linear-gradient(135deg, #0e7490, #38bdf8) !important; box-shadow: 0 3px 12px rgba(56,189,248,0.25) !important; }
.next-btn button:hover { background: linear-gradient(135deg, #0891b2, #7dd3fc) !important; box-shadow: 0 6px 24px rgba(56,189,248,0.35) !important; }
.prev-btn button { background: linear-gradient(135deg, #b45309, #fb923c) !important; box-shadow: 0 3px 12px rgba(251,146,60,0.25) !important; }
.prev-btn button:hover { background: linear-gradient(135deg, #d97706, #fdba74) !important; box-shadow: 0 6px 24px rgba(251,146,60,0.35) !important; }
.home-btn button { background: linear-gradient(135deg, #047857, #34d399) !important; box-shadow: 0 3px 12px rgba(52,211,153,0.25) !important; }
.home-btn button:hover { background: linear-gradient(135deg, #059669, #6ee7b7) !important; box-shadow: 0 6px 24px rgba(52,211,153,0.35) !important; }
.week-start-btn button { background: linear-gradient(135deg, #1d4ed8, #3b82f6) !important; box-shadow: 0 3px 12px rgba(59,130,246,0.25) !important; }
.week-start-btn button:hover { background: linear-gradient(135deg, #2563eb, #60a5fa) !important; }

/* Toggle styling */
.settings-panel { background: linear-gradient(145deg, #10102a, #1a1a3e); border: 1px solid rgba(168,85,247,0.1); border-radius: 12px; padding: 1.5rem; margin-bottom: 1.5rem; }
.settings-panel p { color: #c8c8e0 !important; margin: 0; }
.settings-title { color: #a855f7 !important; font-weight: 700; margin-bottom: 1rem !important; }
</style>
""", unsafe_allow_html=True)


# ─── Parse Questions from PDF ───
@st.cache_data
def load_questions():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    filepath = os.path.join(script_dir, "NPTEL SOLNS.pdf")

    # Extract all text from PDF
    with open(filepath, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        raw = ""
        for page in reader.pages:
            raw += page.extract_text() + "\n"

    raw = raw.replace("\r\n", "\n").replace("\r", "\n")

    # Split into assignment blocks using the Assignment header pattern
    # Headers look like: "Assignment-12", "- Assignment-8", "- 5 Assignment", "- 1 Assignment"
    assignment_splits = re.split(r'(?=Education for Sustainable Development\s*\n)', raw)

    all_questions = []

    for block in assignment_splits:
        # Extract week/assignment number from the block header
        # Patterns: "Assignment-12", "Assignment-11", "- Assignment-8", "- 5 Assignment", "- 1 Assignment"
        week_match = re.search(r'Assignment[- ]*(\d+)', block)
        if not week_match:
            week_match = re.search(r'-\s*(\d+)\s*Assignment', block)
        if not week_match:
            continue
        week_num = int(week_match.group(1))

        # Split into individual questions using "QUESTION N:" pattern
        q_splits = re.split(r'QUESTION\s+\d+\s*:\s*', block)

        for q_block in q_splits[1:]:  # skip the header before first question
            lines = q_block.strip().split("\n")

            # Extract the answer line first
            answer_letter = None
            answer_line_idx = None
            for i, line in enumerate(lines):
                ans_match = re.match(r'\s*Ans[\.\s:]+([A-D])[\.\s=]+(.*)$', line.strip())
                if ans_match:
                    answer_letter = ans_match.group(1)
                    answer_line_idx = i
                    break

            if answer_letter is None:
                continue

            # Everything before the Ans line is question + options
            content_lines = lines[:answer_line_idx]

            # Parse question text and options from content lines
            question_text = ""
            options = []
            option_pattern = re.compile(r'^([A-D])\.\s+(.+)$')

            for line in content_lines:
                stripped = line.strip()
                if not stripped:
                    continue
                # Skip header/noise lines
                if any(kw in stripped for kw in ["NPTEL Online", "Indian Institute", "TYPE OF QUESTIONS",
                                                  "Number of questions", "___________", "Education for Sustainable"]):
                    continue

                # Check if line contains one or more options (sometimes multiple on same line)
                # Try to find options like "A. xxx B. xxx C. xxx D. xxx" on single line
                multi_opt = re.findall(r'([A-D])\.\s+(.+?)(?=\s+[A-D]\.\s|$)', stripped)
                if multi_opt and len(multi_opt) >= 2:
                    for letter, text in multi_opt:
                        opt_text = f"{letter}. {text.strip()}"
                        options.append(opt_text)
                    continue

                opt_match = option_pattern.match(stripped)
                if opt_match:
                    options.append(stripped)
                else:
                    # It's part of the question text
                    # Strip leading "Q1.", "Q2.", etc.
                    cleaned = re.sub(r'^Q\d+\.\s*', '', stripped)
                    if cleaned:
                        question_text = (question_text + " " + cleaned).strip() if question_text else cleaned

            if not question_text or len(options) < 2:
                continue

            # Clean up options - normalize spacing
            clean_options = []
            for opt in options:
                # Remove extra interior spaces caused by PDF extraction
                clean_opt = re.sub(r'\s{2,}', ' ', opt).strip()
                clean_options.append(clean_opt)

            # Determine the correct answer option
            correct_answer = None
            for opt in clean_options:
                if opt.startswith(f"{answer_letter}."):
                    correct_answer = opt
                    break

            if correct_answer is None:
                continue

            # Clean up question text - remove extra interior spaces from PDF
            question_text = re.sub(r'\s{2,}', ' ', question_text).strip()

            all_questions.append({
                "week": week_num,
                "question": question_text,
                "options": clean_options,
                "answer": correct_answer,
            })

    # Sort by week number, then by original order within each week
    all_questions.sort(key=lambda q: q["week"])

    return all_questions


def get_weeks(questions):
    return sorted(set(q["week"] for q in questions))

def get_week_questions(questions, week):
    return [q for q in questions if q["week"] == week]

WEEK_TOPICS = {
    1:"SDGs & Global Goals",2:"ESD Framework & Peace",3:"Global Citizenship & TVET",
    4:"Green Skills & Health",5:"Healthcare & Food Security",6:"Hunger & Agriculture",
    7:"Energy & Climate Change",8:"ESD Competencies",9:"Pedagogy & Learning",
    10:"Sustainable Leadership",11:"Global Leadership",12:"Resources & Consumption",
}
WEEK_COLORS = {
    1:"#3b82f6",2:"#8b5cf6",3:"#06b6d4",4:"#f59e0b",5:"#10b981",6:"#ef4444",
    7:"#c084fc",8:"#38bdf8",9:"#fbbf24",10:"#34d399",11:"#a855f7",12:"#fb923c",
}


# ─── Shuffle Helpers ───
def prepare_quiz(question_indices, questions, shuffle_questions, shuffle_options):
    indices = list(question_indices)
    if shuffle_questions:
        random.shuffle(indices)

    prepared = []
    for gi in indices:
        q = questions[gi]
        opts = list(q["options"])
        answer = q["answer"]
        if shuffle_options:
            random.shuffle(opts)
        prepared.append({
            "global_index": gi,
            "week": q["week"],
            "question": q["question"],
            "options": opts,
            "answer": answer,
        })
    return prepared


# ─── Session State ───
def init_state():
    defaults = {
        "mode": None, "current_week": None, "q_index": 0, "answers": {},
        "show_results": False, "quiz_questions": [],
        "sequential_feedback": {}, "quiz_finished": False,
        "history": [],
        "shuffle_questions": False, "shuffle_options": False,
        "instant_feedback": False,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

def reset_quiz():
    st.session_state.mode = None
    st.session_state.current_week = None
    st.session_state.q_index = 0
    st.session_state.answers = {}
    st.session_state.show_results = False
    st.session_state.quiz_questions = []
    st.session_state.sequential_feedback = {}
    st.session_state.quiz_finished = False

def save_result(mode_label, quiz_qs, answers):
    correct = sum(1 for i, q in enumerate(quiz_qs) if answers.get(i) == q["answer"])
    total = len(quiz_qs)
    pct = (correct / total * 100) if total > 0 else 0
    wb = defaultdict(lambda: {"correct": 0, "total": 0})
    for i, q in enumerate(quiz_qs):
        wb[q["week"]]["total"] += 1
        if answers.get(i) == q["answer"]:
            wb[q["week"]]["correct"] += 1
    st.session_state.history.append({
        "mode": mode_label, "score": correct, "total": total,
        "pct": round(pct, 1), "week_breakdown": dict(wb),
        "attempt": len(st.session_state.history) + 1,
    })


# ─── Charts ───
def render_week_chart(quiz_qs, answers):
    wd = defaultdict(lambda: {"correct": 0, "total": 0})
    for i, q in enumerate(quiz_qs):
        wd[q["week"]]["total"] += 1
        if answers.get(i) == q["answer"]:
            wd[q["week"]]["correct"] += 1
    ws = sorted(wd.keys())
    labels = [f"W{w}" for w in ws]
    correct_vals = [wd[w]["correct"] for w in ws]
    total_vals = [wd[w]["total"] for w in ws]
    colors = [WEEK_COLORS.get(w, "#a855f7") for w in ws]

    fig = go.Figure()
    fig.add_trace(go.Bar(x=labels, y=total_vals, name="Total", marker_color="rgba(255,255,255,0.08)", marker_line=dict(width=1, color="rgba(255,255,255,0.15)")))
    fig.add_trace(go.Bar(x=labels, y=correct_vals, name="Correct", marker_color=colors, marker_line=dict(width=0)))
    fig.update_layout(barmode="overlay", plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#c8c8e0", family="Inter"), title=dict(text="Week-wise Performance", font=dict(size=16, color="#e8e8f8")),
        xaxis=dict(gridcolor="rgba(255,255,255,0.05)", title="Week"), yaxis=dict(gridcolor="rgba(255,255,255,0.05)", title="Questions", dtick=2),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
        margin=dict(l=40, r=20, t=60, b=40), height=350)
    st.plotly_chart(fig, use_container_width=True)

def render_history_chart():
    hist = st.session_state.history
    if len(hist) < 2:
        return
    color_map = {"Week": "#3b82f6", "120": "#a855f7", "Random": "#fb923c"}
    attempts = [h["attempt"] for h in hist]
    pcts = [h["pct"] for h in hist]
    colors = [color_map.get(h["mode"].split()[0], "#a855f7") for h in hist]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=attempts, y=pcts, mode="lines+markers",
        line=dict(color="#a855f7", width=2), marker=dict(size=10, color=colors, line=dict(width=2, color="#0b0b18")),
        text=[f"{m}: {p}%" for m, p in zip([h["mode"] for h in hist], pcts)], hovertemplate="%{text}<extra></extra>"))
    fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#c8c8e0", family="Inter"), title=dict(text="Score Progression", font=dict(size=16, color="#e8e8f8")),
        xaxis=dict(gridcolor="rgba(255,255,255,0.05)", title="Attempt", dtick=1),
        yaxis=dict(gridcolor="rgba(255,255,255,0.05)", title="Score %", range=[0, 105]),
        margin=dict(l=40, r=20, t=60, b=40), height=300)
    st.plotly_chart(fig, use_container_width=True)


# ─── Results ───
def show_results_section(quiz_qs, answers, mode_label):
    save_result(mode_label, quiz_qs, answers)
    correct = sum(1 for i, q in enumerate(quiz_qs) if answers.get(i) == q["answer"])
    total = len(quiz_qs)
    pct = (correct / total * 100) if total > 0 else 0
    if pct >= 80: grade = "Excellent"
    elif pct >= 60: grade = "Good"
    elif pct >= 40: grade = "Needs Improvement"
    else: grade = "Review Required"

    st.markdown(f"""<div class="score-card">
        <div class="grade-text">{grade}</div>
        <p class="score-value">{correct}/{total}</p>
        <p class="score-label">{pct:.0f}% correct</p>
    </div>""", unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    c1.metric("Correct", correct); c2.metric("Wrong", total - correct); c3.metric("Accuracy", f"{pct:.0f}%")
    st.markdown("---")
    render_week_chart(quiz_qs, answers)
    render_history_chart()
    st.markdown("---")
    st.subheader("Detailed Review")
    for i, q in enumerate(quiz_qs):
        user_ans = answers.get(i, "Not Attempted")
        if user_ans == q["answer"]:
            st.markdown(f'<div class="result-correct"><strong>Q{i+1}. {q["question"]}</strong><br><span style="color:#34d399;">Correct — {user_ans}</span></div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="result-wrong"><strong>Q{i+1}. {q["question"]}</strong><br><span class="your-ans">Your answer: {user_ans}</span><br><span class="correct-ans">Correct answer: {q["answer"]}</span></div>', unsafe_allow_html=True)


# ─── Settings UI ───
def show_settings():
    st.markdown('<div class="settings-panel"><h3 class="settings-title">⚙️ Quiz Settings</h3>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    with c1:
        sq = st.toggle("Shuffle Question Order", value=st.session_state.shuffle_questions, key="toggle_sq")
    with c2:
        so = st.toggle("Shuffle Option Order", value=st.session_state.shuffle_options, key="toggle_so")
    with c3:
        inst = st.toggle("Show Answer After Each Q", value=st.session_state.instant_feedback, key="toggle_inst")
    st.markdown('</div>', unsafe_allow_html=True)
    return sq, so, inst


# ─── Unified Question Renderer ───
def render_active_question():
    quiz_qs = st.session_state.quiz_questions
    total = len(quiz_qs)
    idx = st.session_state.q_index
    q = quiz_qs[idx]

    # Mode specifics
    if st.session_state.mode == "week":
        title = f"Week {st.session_state.current_week}"
        subtext = f"Question {idx+1} of {total}"
        btn_text = "Submit Week"
    elif st.session_state.mode == "120":
        title = "120 Questions Mode"
        subtext = f"Question {idx+1} of {total} | Week {q['week']}"
        btn_text = "Finish & See Results"
    else:
        title = "Random Quiz"
        subtext = f"Question {idx+1} of {total} | Week {q['week']}"
        btn_text = "Submit Quiz"

    st.markdown(f'<div class="hero-banner" style="padding:1rem 1.5rem;"><h1 style="font-size:1.4rem;">{title}</h1><p>{subtext}</p></div>', unsafe_allow_html=True)

    # Top Submit Button
    st.markdown('<div class="submit-btn">', unsafe_allow_html=True)
    if st.button(btn_text, use_container_width=True, key="sub_btn_top"):
        if not st.session_state.instant_feedback:
            if sel := st.session_state.get(f"q_{idx}"): st.session_state.answers[idx] = sel
        st.session_state.show_results = True; st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

    st.progress((idx + 1) / total)
    st.markdown(f'<div class="question-card"><div class="q-number">Question {idx+1} of {total} | Week {q["week"]}</div><div class="q-text">{q["question"]}</div></div>', unsafe_allow_html=True)

    if st.session_state.instant_feedback:
        already = idx in st.session_state.sequential_feedback
        if not already:
            selected = st.radio("Select:", q["options"], index=None, key=f"q_{idx}", label_visibility="collapsed")
            if selected is not None:
                st.session_state.answers[idx] = selected
                st.session_state.sequential_feedback[idx] = (selected == q["answer"])
                st.rerun()
        else:
            user_ans = st.session_state.answers.get(idx)
            is_correct = st.session_state.sequential_feedback[idx]
            for opt in q["options"]:
                if opt == user_ans and is_correct: st.markdown(f'<div class="opt-correct">&#10003; {opt} — Correct</div>', unsafe_allow_html=True)
                elif opt == user_ans and not is_correct: st.markdown(f'<div class="opt-wrong">&#10007; {opt}</div>', unsafe_allow_html=True)
                elif opt == q["answer"] and not is_correct: st.markdown(f'<div class="opt-correct">&#10003; {opt} — Correct Answer</div>', unsafe_allow_html=True)
                else: st.markdown(f'<div class="opt-neutral">{opt}</div>', unsafe_allow_html=True)

            if is_correct: st.markdown('<div class="feedback-correct">✅ Correct!</div>', unsafe_allow_html=True)
            else: st.markdown(f'<div class="feedback-wrong">❌ Incorrect. The correct answer is: {q["answer"]}</div>', unsafe_allow_html=True)

            if idx < total - 1:
                st.markdown('<div class="next-btn">', unsafe_allow_html=True)
                if st.button("Next Question", use_container_width=True, key="nxt_btn"):
                    st.session_state.q_index = idx + 1; st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)
    else:
        prev_ans = st.session_state.answers.get(idx, None)
        selected = st.radio("Select:", q["options"], index=q["options"].index(prev_ans) if prev_ans in q["options"] else None, key=f"q_{idx}", label_visibility="collapsed")
        c1, c2 = st.columns(2)
        with c1:
            if idx > 0:
                st.markdown('<div class="prev-btn">', unsafe_allow_html=True)
                if st.button("Previous Question", use_container_width=True, key="prev_btn"):
                    if selected: st.session_state.answers[idx] = selected
                    st.session_state.q_index = idx - 1; st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)
        with c2:
            if idx < total - 1:
                st.markdown('<div class="next-btn">', unsafe_allow_html=True)
                if st.button("Next Question", use_container_width=True, key="next_btn"):
                    if selected: st.session_state.answers[idx] = selected
                    st.session_state.q_index = idx + 1; st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)


# ─── Main App ───
def main():
    init_state()
    questions = load_questions()
    weeks = get_weeks(questions)

    with st.sidebar:
        st.markdown("## NPTEL ESD Quiz")
        st.markdown("---")
        st.markdown(f"**Total Questions:** {len(questions)}")
        st.markdown(f"**Total Weeks:** {len(weeks)}")
        if st.session_state.mode is not None:
            st.markdown("---")
            if st.session_state.mode == "pdf_viewer":
                m_text = "Previous Year Qs"
            else:
                m_text = "120 Questions" if st.session_state.mode == "120" else st.session_state.mode.title()
            st.markdown(f"**Mode:** {m_text}")
            if st.session_state.mode == "week" and st.session_state.current_week:
                st.markdown(f"**Week:** {st.session_state.current_week}")
        if st.session_state.history:
            st.markdown("---")
            st.markdown("### Past Attempts")
            for h in reversed(st.session_state.history):
                st.markdown(f'<div class="history-card"><div class="h-mode">{h["mode"]}</div><div class="h-score">{h["score"]}/{h["total"]} ({h["pct"]}%)</div></div>', unsafe_allow_html=True)
        st.markdown("---")
        st.markdown('<div class="home-btn">', unsafe_allow_html=True)
        if st.button("Back to Home", use_container_width=True):
            reset_quiz(); st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    # ─── HOME ───
    if st.session_state.mode is None:
        st.markdown("""<div class="hero-banner"><h1>NPTEL ESD Quiz</h1><p>Education for Sustainable Development — 120 Questions</p></div>""", unsafe_allow_html=True)
        
        # Settings Panel
        sq, so, inst = show_settings()
        st.session_state.shuffle_questions = sq
        st.session_state.shuffle_options = so
        st.session_state.instant_feedback = inst

        st.markdown("### Choose Your Quiz Mode")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown('<div class="mode-card mode-card-week"><h3>Week by Week</h3><p>Study one week at a time. Pick any week from 1 to 12.</p></div>', unsafe_allow_html=True)
            if st.button("Start Week Mode", key="week_btn", use_container_width=True):
                st.session_state.mode = "week"; st.rerun()
        with col2:
            st.markdown('<div class="mode-card mode-card-seq"><h3>All 120 Questions</h3><p>Attempt all 120 questions from start to finish in order.</p></div>', unsafe_allow_html=True)
            if st.button("Start 120 Questions", key="seq_btn", use_container_width=True):
                st.session_state.mode = "120"
                st.session_state.quiz_questions = prepare_quiz(range(len(questions)), questions, sq, so)
                st.rerun()
        with col3:
            st.markdown('<div class="mode-card mode-card-rand"><h3>Random Quiz</h3><p>All 120 questions randomized. A complete mix-up.</p></div>', unsafe_allow_html=True)
            if st.button("Start Random", key="rand_btn", use_container_width=True):
                st.session_state.mode = "random"
                st.session_state.quiz_questions = prepare_quiz(range(len(questions)), questions, True, so)
                st.rerun()

        st.markdown("---")
        st.markdown("### Overview")
        cols = st.columns(4)
        cols[0].metric("Weeks", len(weeks)); cols[1].metric("Questions", len(questions))
        cols[2].metric("Per Week", "10"); cols[3].metric("Modes", "3")
        st.markdown("### Week Topics")
        for w in weeks:
            st.markdown(f'<span class="week-pill week-pill-{w}">Week {w}: {WEEK_TOPICS.get(w, "")}</span>', unsafe_allow_html=True)
        st.markdown("---")
        st.markdown("### Previous Year Questions")
        st.markdown('<div class="mode-card" style="background: linear-gradient(145deg, #2a101f, #4a1d35); border: 1px solid rgba(236,72,153,0.15); box-shadow: 0 4px 20px rgba(236,72,153,0.08); min-height: auto; padding: 1.2rem;"><h3 style="color:#ec4899; margin-bottom: 0.2rem;">ESD 2025 Questions</h3><p style="margin-bottom: 0.8rem;">View the previous year question paper in PDF format.</p></div>', unsafe_allow_html=True)
        if st.button("View Previous Year Questions", key="pdf_btn", use_container_width=True):
            st.session_state.mode = "pdf_viewer"; st.rerun()

        if st.session_state.history:
            st.markdown("---"); st.markdown("### Your Progress"); render_history_chart()

    # ─── WEEK MODE (Pre-Game Selection) ───
    elif st.session_state.mode == "week" and st.session_state.current_week is None:
        st.markdown('<div class="hero-banner" style="padding:1.5rem;"><h1 style="font-size:1.6rem;">Week by Week Mode</h1><p>Select a week to begin</p></div>', unsafe_allow_html=True)
        for w in weeks:
            topic = WEEK_TOPICS.get(w, ""); color = WEEK_COLORS.get(w, "#a855f7")
            wq = get_week_questions(questions, w)
            c1, c2 = st.columns([3, 1])
            with c1:
                st.markdown(f'<div class="week-list-card" style="border-left:4px solid {color};"><h3 style="color:{color};">Week {w}</h3><p>{topic} — {len(wq)} questions</p></div>', unsafe_allow_html=True)
            with c2:
                st.markdown('<div class="week-start-btn">', unsafe_allow_html=True)
                if st.button("Start", key=f"week_{w}", use_container_width=True):
                    st.session_state.current_week = w
                    st.session_state.q_index = 0; st.session_state.answers = {}; st.session_state.sequential_feedback = {}; st.session_state.show_results = False
                    wqs = get_week_questions(questions, w)
                    indices = [questions.index(q) for q in wqs]
                    st.session_state.quiz_questions = prepare_quiz(indices, questions,
                        st.session_state.shuffle_questions, st.session_state.shuffle_options)
                    st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)

    # ─── RESULTS SCREEN ───
    elif st.session_state.show_results:
        quiz_qs = st.session_state.quiz_questions
        if st.session_state.mode == "week":
            title = f"Week {st.session_state.current_week} — Results"
            label = f"Week {st.session_state.current_week}"
        elif st.session_state.mode == "120":
            title = "All 120 Questions — Results"
            label = "120 Questions"
        else:
            title = "Random Quiz — Results"
            label = "Random"

        st.markdown(f'<div class="hero-banner" style="padding:1.5rem;"><h1 style="font-size:1.6rem;">{title}</h1></div>', unsafe_allow_html=True)
        show_results_section(quiz_qs, st.session_state.answers, label)
        
        st.markdown("---")
        if st.session_state.mode == "week":
            has_next = st.session_state.current_week + 1 in weeks
            cols = st.columns(3) if has_next else st.columns(2)
            
            with cols[0]:
                st.markdown('<div class="week-start-btn">', unsafe_allow_html=True)
                if st.button(f"Retake Week {st.session_state.current_week}", use_container_width=True):
                    w = st.session_state.current_week
                    st.session_state.q_index = 0; st.session_state.answers = {}; st.session_state.sequential_feedback = {}; st.session_state.show_results = False
                    wqs = get_week_questions(questions, w)
                    indices = [questions.index(q) for q in wqs]
                    st.session_state.quiz_questions = prepare_quiz(indices, questions, st.session_state.shuffle_questions, st.session_state.shuffle_options)
                    st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)
                
            if has_next:
                next_w = st.session_state.current_week + 1
                with cols[1]:
                    st.markdown('<div class="next-btn">', unsafe_allow_html=True)
                    if st.button(f"Continue to Week {next_w}", use_container_width=True):
                        st.session_state.current_week = next_w
                        st.session_state.q_index = 0; st.session_state.answers = {}; st.session_state.sequential_feedback = {}; st.session_state.show_results = False
                        wqs = get_week_questions(questions, next_w)
                        indices = [questions.index(q) for q in wqs]
                        st.session_state.quiz_questions = prepare_quiz(indices, questions, st.session_state.shuffle_questions, st.session_state.shuffle_options)
                        st.rerun()
                    st.markdown('</div>', unsafe_allow_html=True)
                with cols[2]:
                    st.markdown('<div class="home-btn">', unsafe_allow_html=True)
                    if st.button("Back to Home", key="home_res", use_container_width=True):
                        reset_quiz(); st.rerun()
                    st.markdown('</div>', unsafe_allow_html=True)
            else:
                with cols[1]:
                    st.markdown('<div class="home-btn">', unsafe_allow_html=True)
                    if st.button("Back to Home", key="home_res2", use_container_width=True):
                        reset_quiz(); st.rerun()
                    st.markdown('</div>', unsafe_allow_html=True)
        else:
            c1, c2 = st.columns(2)
            with c1:
                st.markdown('<div class="week-start-btn">', unsafe_allow_html=True)
                m_text = "120 Questions" if st.session_state.mode == "120" else "Random Quiz"
                if st.button(f"Retake {m_text}", use_container_width=True):
                    st.session_state.q_index = 0; st.session_state.answers = {}; st.session_state.sequential_feedback = {}; st.session_state.show_results = False
                    if st.session_state.mode == "random":
                         st.session_state.quiz_questions = prepare_quiz(range(len(questions)), questions, True, st.session_state.shuffle_options)
                    else:
                         st.session_state.quiz_questions = prepare_quiz(range(len(questions)), questions, st.session_state.shuffle_questions, st.session_state.shuffle_options)
                    st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)
            with c2:
                st.markdown('<div class="home-btn">', unsafe_allow_html=True)
                if st.button("Back to Home", key="home_res3", use_container_width=True):
                    reset_quiz(); st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)

    # ─── PDF VIEWER MODE ───
    elif st.session_state.mode == "pdf_viewer":
        st.markdown('<div class="hero-banner" style="padding:1.5rem;"><h1 style="font-size:1.6rem;">Previous Year Questions</h1><p>ESD 2025</p></div>', unsafe_allow_html=True)
        pdf_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ESD_2025.pdf")
        if os.path.exists(pdf_path):
            with open(pdf_path, "rb") as f:
                base64_pdf = base64.b64encode(f.read()).decode('utf-8')
            pdf_display = f'<iframe src="data:application/pdf;base64,{base64_pdf}" width="100%" height="800px" type="application/pdf" style="border:1px solid rgba(255,255,255,0.1); border-radius: 12px;"></iframe>'
            st.markdown(pdf_display, unsafe_allow_html=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            with open(pdf_path, "rb") as f:
                st.download_button(label="Download PDF", data=f, file_name="ESD_2025.pdf", mime="application/pdf", use_container_width=True)
        else:
            st.error("ESD_2025.pdf file not found in the application directory.")

    # ─── ACTIVE QUESTION RENDERER (Unified) ───
    else:
        render_active_question()


if __name__ == "__main__":
    main()
