import streamlit as st
import random
import re
import os
import plotly.graph_objects as go
from collections import defaultdict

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
.shuffle-toggle { background: linear-gradient(145deg, #10102a, #1a1a3e); border: 1px solid rgba(168,85,247,0.1); border-radius: 12px; padding: 1rem 1.5rem; margin-bottom: 1rem; }
.shuffle-toggle p { color: #c8c8e0 !important; margin: 0; }
</style>
""", unsafe_allow_html=True)


# ─── Parse Questions ───
@st.cache_data
def load_questions():
    # Support both local and deployed paths
    script_dir = os.path.dirname(os.path.abspath(__file__))
    filepath = os.path.join(script_dir, "Untitled.txt")
    with open(filepath, "r", encoding="utf-8") as f:
        raw = f.read()
    raw = raw.replace("\r\n", "\n").replace("\r", "\n")

    week_blocks = []
    lines = raw.split("\n")
    current_week = None
    current_lines = []
    for line in lines:
        stripped = line.strip()
        if stripped.lower().startswith("week ") and ("assignment" in stripped.lower()):
            if current_week is not None:
                week_blocks.append((current_week, current_lines))
            parts = stripped.split()
            week_num = int(parts[1].strip(":").strip())
            current_week = week_num
            current_lines = []
        else:
            if current_week is not None:
                current_lines.append(line)
    if current_week is not None:
        week_blocks.append((current_week, current_lines))

    all_questions = []
    for week_num, block_lines in week_blocks:
        block_text = "\n".join(block_lines)
        segments = re.split(r'\n\s*(?:1 point|0 points)\s*\n', block_text)
        for seg in segments[1:]:
            seg_lines = [l.strip() for l in seg.strip().split("\n") if l.strip()]
            footer_kw = ["you have not attempted", "click 'cancel'", "atleast one question", "please wait while", "onlinecourses.nptel"]
            filtered = []
            for sl in seg_lines:
                if any(kw in sl.lower() for kw in footer_kw):
                    break
                filtered.append(sl)
            if len(filtered) < 2:
                continue
            question_text = ""
            options = []
            for fl in filtered:
                fs = fl.strip()
                if re.match(r'^A\.\s', fs) and not options: options.append(fs)
                elif re.match(r'^B\.\s', fs) and len(options) >= 1: options.append(fs)
                elif re.match(r'^C\.\s', fs) and len(options) >= 2: options.append(fs)
                elif re.match(r'^D\.\s', fs) and len(options) >= 3: options.append(fs)
                elif not options:
                    question_text = (question_text + " " + fs).strip() if question_text else fs
            if len(options) < 2 or not question_text:
                continue
            all_questions.append({"week": week_num, "question": question_text, "options": options, "answer": options[0]})

    answer_key = {
        (1,0):"D",(1,1):"C",(1,2):"A",(1,3):"B",(1,4):"A",(1,5):"C",(1,6):"B",(1,7):"D",(1,8):"A",(1,9):"C",
        (2,0):"C",(2,1):"C",(2,2):"A",(2,3):"B",(2,4):"D",(2,5):"C",(2,6):"D",(2,7):"D",(2,8):"A",(2,9):"C",
        (3,0):"D",(3,1):"C",(3,2):"A",(3,3):"C",(3,4):"D",(3,5):"C",(3,6):"D",(3,7):"D",(3,8):"A",(3,9):"C",
        (4,0):"A",(4,1):"D",(4,2):"A",(4,3):"D",(4,4):"B",(4,5):"D",(4,6):"A",(4,7):"D",(4,8):"C",(4,9):"C",
        (5,0):"C",(5,1):"D",(5,2):"D",(5,3):"D",(5,4):"D",(5,5):"D",(5,6):"A",(5,7):"D",(5,8):"A",(5,9):"A",
        (6,0):"A",(6,1):"D",(6,2):"C",(6,3):"B",(6,4):"D",(6,5):"D",(6,6):"D",(6,7):"A",(6,8):"A",(6,9):"A",
        (7,0):"D",(7,1):"D",(7,2):"B",(7,3):"B",(7,4):"D",(7,5):"D",(7,6):"A",(7,7):"A",(7,8):"A",(7,9):"A",
        (8,0):"D",(8,1):"B",(8,2):"A",(8,3):"B",(8,4):"D",(8,5):"B",(8,6):"A",(8,7):"A",(8,8):"A",(8,9):"A",
        (9,0):"B",(9,1):"B",(9,2):"C",(9,3):"A",(9,4):"A",(9,5):"B",(9,6):"A",(9,7):"A",(9,8):"C",(9,9):"A",
        (10,0):"B",(10,1):"C",(10,2):"A",(10,3):"D",(10,4):"D",(10,5):"B",(10,6):"C",(10,7):"D",(10,8):"A",(10,9):"C",
        (11,0):"B",(11,1):"D",(11,2):"D",(11,3):"D",(11,4):"D",(11,5):"D",(11,6):"A",(11,7):"D",(11,8):"C",(11,9):"C",
        (12,0):"B",(12,1):"B",(12,2):"A",(12,3):"A",(12,4):"D",(12,5):"D",(12,6):"A",(12,7):"A",(12,8):"A",(12,9):"A",
    }
    for i, q in enumerate(all_questions):
        same_week = [qq for qq in all_questions[:i] if qq["week"] == q["week"]]
        key = (q["week"], len(same_week))
        if key in answer_key:
            letter_idx = ord(answer_key[key]) - ord("A")
            if letter_idx < len(q["options"]):
                q["answer"] = q["options"][letter_idx]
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
    """Prepare quiz data: optionally shuffle question order and option order.
    Returns list of dicts with shuffled options and correct answer tracked."""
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
            "answer": answer,  # answer is tracked by value, not position
        })
    return prepared


# ─── Session State ───
def init_state():
    defaults = {
        "mode": None, "current_week": None, "q_index": 0, "answers": {},
        "show_results": False, "quiz_questions": [],  # list of prepared dicts
        "sequential_feedback": {}, "quiz_finished": False,
        "history": [],
        "shuffle_questions": False, "shuffle_options": False,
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
    color_map = {"Week": "#3b82f6", "Sequential": "#a855f7", "Random": "#fb923c"}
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


# ─── Shuffle Toggle UI ───
def show_shuffle_toggles():
    """Show shuffle toggles and return (shuffle_questions, shuffle_options)."""
    st.markdown('<div class="shuffle-toggle">', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        sq = st.toggle("Shuffle question order", value=False, key="toggle_sq")
    with c2:
        so = st.toggle("Shuffle option order", value=False, key="toggle_so")
    st.markdown('</div>', unsafe_allow_html=True)
    return sq, so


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
            st.markdown(f"**Mode:** {st.session_state.mode.title()}")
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
        st.markdown("### Choose Your Quiz Mode")

        # Shuffle toggles on home
        sq, so = show_shuffle_toggles()
        st.session_state.shuffle_questions = sq
        st.session_state.shuffle_options = so

        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown('<div class="mode-card mode-card-week"><h3>Week by Week</h3><p>Study one week at a time. See your score after each week and move to the next.</p></div>', unsafe_allow_html=True)
            if st.button("Start Week Mode", key="week_btn", use_container_width=True):
                st.session_state.mode = "week"; st.rerun()
        with col2:
            st.markdown('<div class="mode-card mode-card-seq"><h3>All 120 Sequential</h3><p>Attempt all 120 questions in order with instant feedback after each question.</p></div>', unsafe_allow_html=True)
            if st.button("Start Sequential", key="seq_btn", use_container_width=True):
                st.session_state.mode = "sequential"
                st.session_state.quiz_questions = prepare_quiz(range(len(questions)), questions, sq, so)
                st.rerun()
        with col3:
            st.markdown('<div class="mode-card mode-card-rand"><h3>Random Quiz</h3><p>All 120 questions in random order. Results shown at the end only.</p></div>', unsafe_allow_html=True)
            if st.button("Start Random", key="rand_btn", use_container_width=True):
                st.session_state.mode = "random"
                st.session_state.quiz_questions = prepare_quiz(range(len(questions)), questions, True, so)  # random always shuffles questions
                st.rerun()

        st.markdown("---")
        st.markdown("### Overview")
        cols = st.columns(4)
        cols[0].metric("Weeks", len(weeks)); cols[1].metric("Questions", len(questions))
        cols[2].metric("Per Week", "10"); cols[3].metric("Modes", "3")
        st.markdown("### Week Topics")
        for w in weeks:
            st.markdown(f'<span class="week-pill week-pill-{w}">Week {w}: {WEEK_TOPICS.get(w, "")}</span>', unsafe_allow_html=True)
        if st.session_state.history:
            st.markdown("---"); st.markdown("### Your Progress"); render_history_chart()

    # ─── WEEK MODE ───
    elif st.session_state.mode == "week":
        if st.session_state.current_week is None and not st.session_state.show_results:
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
                        st.session_state.q_index = 0; st.session_state.answers = {}; st.session_state.show_results = False
                        wqs = get_week_questions(questions, w)
                        indices = [questions.index(q) for q in wqs]
                        st.session_state.quiz_questions = prepare_quiz(indices, questions,
                            st.session_state.shuffle_questions, st.session_state.shuffle_options)
                        st.rerun()
                    st.markdown('</div>', unsafe_allow_html=True)

        elif st.session_state.show_results:
            week = st.session_state.current_week
            quiz_qs = st.session_state.quiz_questions
            st.markdown(f'<div class="hero-banner" style="padding:1.5rem;"><h1 style="font-size:1.6rem;">Week {week} — Results</h1></div>', unsafe_allow_html=True)
            show_results_section(quiz_qs, st.session_state.answers, f"Week {week}")
            st.markdown("---")
            c1, c2 = st.columns(2)
            next_week = week + 1
            if next_week in weeks:
                with c1:
                    st.markdown('<div class="next-btn">', unsafe_allow_html=True)
                    if st.button(f"Continue to Week {next_week}", use_container_width=True):
                        st.session_state.current_week = next_week
                        st.session_state.q_index = 0; st.session_state.answers = {}; st.session_state.show_results = False
                        wqs = get_week_questions(questions, next_week)
                        indices = [questions.index(q) for q in wqs]
                        st.session_state.quiz_questions = prepare_quiz(indices, questions,
                            st.session_state.shuffle_questions, st.session_state.shuffle_options)
                        st.rerun()
                    st.markdown('</div>', unsafe_allow_html=True)
            with c2 if next_week in weeks else c1:
                st.markdown('<div class="home-btn">', unsafe_allow_html=True)
                if st.button("Back to Home", key="home_res", use_container_width=True):
                    reset_quiz(); st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)
        else:
            quiz_qs = st.session_state.quiz_questions
            total = len(quiz_qs); idx = st.session_state.q_index
            st.markdown(f'<div class="hero-banner" style="padding:1rem 1.5rem;"><h1 style="font-size:1.4rem;">Week {st.session_state.current_week}</h1><p>Question {idx+1} of {total}</p></div>', unsafe_allow_html=True)
            st.markdown('<div class="submit-btn">', unsafe_allow_html=True)
            if st.button("Submit Week", use_container_width=True, key="sub_w"):
                if sel := st.session_state.get(f"wq_{idx}"): st.session_state.answers[idx] = sel
                st.session_state.show_results = True; st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)
            st.progress((idx + 1) / total)
            q = quiz_qs[idx]
            st.markdown(f'<div class="question-card"><div class="q-number">Question {idx+1} of {total}</div><div class="q-text">{q["question"]}</div></div>', unsafe_allow_html=True)
            prev_ans = st.session_state.answers.get(idx, None)
            selected = st.radio("Select:", q["options"], index=q["options"].index(prev_ans) if prev_ans in q["options"] else None, key=f"wq_{idx}", label_visibility="collapsed")
            c1, c2 = st.columns(2)
            with c1:
                if idx > 0:
                    st.markdown('<div class="prev-btn">', unsafe_allow_html=True)
                    if st.button("Previous", use_container_width=True, key="prev_w"):
                        if selected: st.session_state.answers[idx] = selected
                        st.session_state.q_index = idx - 1; st.rerun()
                    st.markdown('</div>', unsafe_allow_html=True)
            with c2:
                if idx < total - 1:
                    st.markdown('<div class="next-btn">', unsafe_allow_html=True)
                    if st.button("Next", use_container_width=True, key="next_w"):
                        if selected: st.session_state.answers[idx] = selected
                        st.session_state.q_index = idx + 1; st.rerun()
                    st.markdown('</div>', unsafe_allow_html=True)

    # ─── SEQUENTIAL ───
    elif st.session_state.mode == "sequential":
        quiz_qs = st.session_state.quiz_questions
        if st.session_state.show_results:
            st.markdown('<div class="hero-banner" style="padding:1.5rem;"><h1 style="font-size:1.6rem;">Final Results — All 120 Questions</h1></div>', unsafe_allow_html=True)
            show_results_section(quiz_qs, st.session_state.answers, "Sequential")
            st.markdown('<div class="home-btn">', unsafe_allow_html=True)
            if st.button("Back to Home", use_container_width=True): reset_quiz(); st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            total = len(quiz_qs); idx = st.session_state.q_index
            q = quiz_qs[idx]
            st.markdown(f'<div class="hero-banner" style="padding:1rem 1.5rem;"><h1 style="font-size:1.4rem;">Sequential Mode</h1><p>Question {idx+1} of {total} | Week {q["week"]}</p></div>', unsafe_allow_html=True)
            st.markdown('<div class="submit-btn">', unsafe_allow_html=True)
            if st.button("Finish and See Results", use_container_width=True, key="fin_s"):
                st.session_state.show_results = True; st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)
            st.progress((idx + 1) / total)
            st.markdown(f'<div class="question-card"><div class="q-number">Question {idx+1} of {total} | Week {q["week"]}</div><div class="q-text">{q["question"]}</div></div>', unsafe_allow_html=True)
            already = idx in st.session_state.sequential_feedback
            if not already:
                selected = st.radio("Select:", q["options"], index=None, key=f"sq_{idx}", label_visibility="collapsed")
                if selected is not None:
                    st.session_state.answers[idx] = selected
                    st.session_state.sequential_feedback[idx] = (selected == q["answer"])
                    st.rerun()
            else:
                user_ans = st.session_state.answers[idx]; is_correct = st.session_state.sequential_feedback[idx]
                for opt in q["options"]:
                    if opt == user_ans and is_correct: st.markdown(f'<div class="opt-correct">&#10003; {opt} — Correct</div>', unsafe_allow_html=True)
                    elif opt == user_ans and not is_correct: st.markdown(f'<div class="opt-wrong">&#10007; {opt}</div>', unsafe_allow_html=True)
                    elif opt == q["answer"] and not is_correct: st.markdown(f'<div class="opt-correct">&#10003; {opt} — Correct Answer</div>', unsafe_allow_html=True)
                    else: st.markdown(f'<div class="opt-neutral">{opt}</div>', unsafe_allow_html=True)
                if is_correct: st.markdown('<div class="feedback-correct">Correct!</div>', unsafe_allow_html=True)
                else: st.markdown(f'<div class="feedback-wrong">Incorrect. The correct answer is: {q["answer"]}</div>', unsafe_allow_html=True)
                if idx < total - 1:
                    st.markdown('<div class="next-btn">', unsafe_allow_html=True)
                    if st.button("Next Question", use_container_width=True, key="nxt_s"):
                        st.session_state.q_index = idx + 1; st.rerun()
                    st.markdown('</div>', unsafe_allow_html=True)

    # ─── RANDOM ───
    elif st.session_state.mode == "random":
        quiz_qs = st.session_state.quiz_questions
        if st.session_state.show_results:
            st.markdown('<div class="hero-banner" style="padding:1.5rem;"><h1 style="font-size:1.6rem;">Random Quiz — Results</h1></div>', unsafe_allow_html=True)
            show_results_section(quiz_qs, st.session_state.answers, "Random")
            st.markdown('<div class="home-btn">', unsafe_allow_html=True)
            if st.button("Back to Home", use_container_width=True): reset_quiz(); st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            total = len(quiz_qs); idx = st.session_state.q_index
            q = quiz_qs[idx]
            st.markdown(f'<div class="hero-banner" style="padding:1rem 1.5rem;"><h1 style="font-size:1.4rem;">Random Quiz</h1><p>Question {idx+1} of {total} | Week {q["week"]}</p></div>', unsafe_allow_html=True)
            st.markdown('<div class="submit-btn">', unsafe_allow_html=True)
            if st.button("Submit Quiz", use_container_width=True, key="sub_r"):
                if sel := st.session_state.get(f"rq_{idx}"): st.session_state.answers[idx] = sel
                st.session_state.show_results = True; st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)
            st.progress((idx + 1) / total)
            st.markdown(f'<div class="question-card"><div class="q-number">Question {idx+1} of {total} | Week {q["week"]}</div><div class="q-text">{q["question"]}</div></div>', unsafe_allow_html=True)
            prev_ans = st.session_state.answers.get(idx, None)
            selected = st.radio("Select:", q["options"], index=q["options"].index(prev_ans) if prev_ans in q["options"] else None, key=f"rq_{idx}", label_visibility="collapsed")
            c1, c2 = st.columns(2)
            with c1:
                if idx > 0:
                    st.markdown('<div class="prev-btn">', unsafe_allow_html=True)
                    if st.button("Previous", use_container_width=True, key="prev_r"):
                        if selected: st.session_state.answers[idx] = selected
                        st.session_state.q_index = idx - 1; st.rerun()
                    st.markdown('</div>', unsafe_allow_html=True)
            with c2:
                if idx < total - 1:
                    st.markdown('<div class="next-btn">', unsafe_allow_html=True)
                    if st.button("Next", use_container_width=True, key="nxt_r"):
                        if selected: st.session_state.answers[idx] = selected
                        st.session_state.q_index = idx + 1; st.rerun()
                    st.markdown('</div>', unsafe_allow_html=True)


if __name__ == "__main__":
    main()
