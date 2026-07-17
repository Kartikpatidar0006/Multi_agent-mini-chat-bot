import streamlit as st
import time
from AgentTool import Agent
from memory import load_memory, clear_memory, get_memory_stats
from calculator import safe_calculate
from config import APP_TITLE, APP_ICON, APP_DESCRIPTION, AGENT_NAME, MODEL_NAME

# ══════════════════════════════════════════════════════════════════════════════
# PAGE CONFIG
# ══════════════════════════════════════════════════════════════════════════════
st.set_page_config(
    page_title=APP_TITLE,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

# ══════════════════════════════════════════════════════════════════════════════
# CUSTOM CSS — Premium Dark Theme
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("""
<style>
/* ── Google Fonts ──────────────────────────────────────────────────────────── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

/* ── Root Variables ────────────────────────────────────────────────────────── */
:root {
    --accent:      #7C6EFA;
    --accent2:     #A78BFA;
    --accent3:     #34D399;
    --bg-main:     #0F0F1A;
    --bg-card:     #16162A;
    --bg-input:    #1E1E3A;
    --text-main:   #E2E8F0;
    --text-muted:  #94A3B8;
    --border:      rgba(124, 110, 250, 0.2);
    --shadow:      0 8px 32px rgba(0,0,0,0.5);
    --radius:      16px;
    --radius-sm:   10px;
}

/* ── Global Reset ──────────────────────────────────────────────────────────── */
html, body, [data-testid="stAppViewContainer"] {
    background: var(--bg-main) !important;
    font-family: 'Inter', sans-serif !important;
    color: var(--text-main) !important;
}

[data-testid="stSidebar"] {
    background: var(--bg-card) !important;
    border-right: 1px solid var(--border) !important;
}

/* ── Hide default Streamlit chrome ─────────────────────────────────────────── */
#MainMenu, footer, header { visibility: hidden; }

/* ── Hero Header ───────────────────────────────────────────────────────────── */
.hero {
    background: linear-gradient(135deg, #1a1a3e 0%, #12122b 50%, #0f0f1a 100%);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 2rem 2.5rem;
    margin-bottom: 1.5rem;
    position: relative;
    overflow: hidden;
}
.hero::before {
    content: '';
    position: absolute;
    top: -60px; right: -60px;
    width: 200px; height: 200px;
    background: radial-gradient(circle, rgba(124,110,250,0.3) 0%, transparent 70%);
    pointer-events: none;
}
.hero::after {
    content: '';
    position: absolute;
    bottom: -40px; left: -40px;
    width: 160px; height: 160px;
    background: radial-gradient(circle, rgba(52,211,153,0.2) 0%, transparent 70%);
    pointer-events: none;
}
.hero-title {
    font-size: 2.2rem;
    font-weight: 700;
    background: linear-gradient(135deg, #A78BFA, #7C6EFA, #34D399);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0;
    line-height: 1.2;
}
.hero-sub {
    color: var(--text-muted);
    font-size: 0.9rem;
    margin-top: 0.4rem;
    font-weight: 400;
}
.badge {
    display: inline-block;
    background: rgba(124,110,250,0.15);
    border: 1px solid rgba(124,110,250,0.4);
    color: var(--accent2);
    padding: 0.2rem 0.7rem;
    border-radius: 100px;
    font-size: 0.75rem;
    font-weight: 600;
    margin-right: 0.4rem;
    margin-top: 0.6rem;
}
.badge-green {
    background: rgba(52,211,153,0.15);
    border-color: rgba(52,211,153,0.4);
    color: var(--accent3);
}

/* ── Chat Messages ─────────────────────────────────────────────────────────── */
.chat-wrap {
    display: flex;
    flex-direction: column;
    gap: 1rem;
    margin-bottom: 1.5rem;
}
.msg-user {
    background: linear-gradient(135deg, rgba(124,110,250,0.15), rgba(124,110,250,0.05));
    border: 1px solid rgba(124,110,250,0.25);
    border-radius: var(--radius) var(--radius) 4px var(--radius);
    padding: 0.9rem 1.2rem;
    max-width: 80%;
    align-self: flex-end;
    color: var(--text-main);
    font-size: 0.95rem;
    line-height: 1.6;
}
.msg-bot {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius) var(--radius) var(--radius) 4px;
    padding: 0.9rem 1.2rem;
    max-width: 85%;
    align-self: flex-start;
    color: var(--text-main);
    font-size: 0.95rem;
    line-height: 1.6;
    box-shadow: var(--shadow);
}
.msg-label {
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    margin-bottom: 0.35rem;
    color: var(--text-muted);
}
.msg-label.user { color: var(--accent2); }
.msg-label.bot  { color: var(--accent3); }

/* ── Tool Trace Card ───────────────────────────────────────────────────────── */
.tool-trace {
    background: rgba(124,110,250,0.06);
    border: 1px solid rgba(124,110,250,0.2);
    border-left: 3px solid var(--accent);
    border-radius: var(--radius-sm);
    padding: 0.75rem 1rem;
    margin: 0.5rem 0;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.82rem;
    color: var(--accent2);
}
.tool-expr {
    background: rgba(52,211,153,0.06);
    border: 1px solid rgba(52,211,153,0.2);
    border-left: 3px solid var(--accent3);
    border-radius: var(--radius-sm);
    padding: 0.75rem 1rem;
    margin: 0.5rem 0;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.88rem;
    color: var(--accent3);
}
.result-badge {
    display: inline-block;
    background: linear-gradient(135deg, rgba(52,211,153,0.2), rgba(52,211,153,0.1));
    border: 1px solid rgba(52,211,153,0.4);
    border-radius: var(--radius-sm);
    padding: 0.3rem 0.8rem;
    font-family: 'JetBrains Mono', monospace;
    font-weight: 600;
    color: var(--accent3);
    font-size: 1rem;
}

/* ── Quick-Calc Panel ─────────────────────────────────────────────────────── */
.quick-calc {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 1.2rem;
    margin-bottom: 1rem;
}
.quick-title {
    font-size: 0.8rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.07em;
    color: var(--text-muted);
    margin-bottom: 0.8rem;
}

/* ── Stat Cards ────────────────────────────────────────────────────────────── */
.stat-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius-sm);
    padding: 0.9rem 1rem;
    text-align: center;
}
.stat-num {
    font-size: 1.8rem;
    font-weight: 700;
    color: var(--accent2);
    line-height: 1;
}
.stat-lbl {
    font-size: 0.72rem;
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-top: 0.2rem;
}

/* ── Streamlit Widget Overrides ─────────────────────────────────────────────── */
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea {
    background: var(--bg-input) !important;
    border: 1px solid var(--border) !important;
    color: var(--text-main) !important;
    border-radius: var(--radius-sm) !important;
    font-family: 'Inter', sans-serif !important;
}
[data-testid="stTextInput"] input:focus,
[data-testid="stTextArea"] textarea:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px rgba(124,110,250,0.2) !important;
}
.stButton > button {
    background: linear-gradient(135deg, var(--accent), #5B4EDB) !important;
    color: white !important;
    border: none !important;
    border-radius: var(--radius-sm) !important;
    font-weight: 600 !important;
    font-family: 'Inter', sans-serif !important;
    padding: 0.5rem 1.5rem !important;
    transition: all 0.2s ease !important;
    width: 100%;
}
.stButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 20px rgba(124,110,250,0.4) !important;
}
[data-testid="stExpander"] {
    background: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius-sm) !important;
}

/* ── Scrollable Chat Area ───────────────────────────────────────────────────── */
.chat-container {
    max-height: 520px;
    overflow-y: auto;
    padding-right: 0.5rem;
    scrollbar-width: thin;
    scrollbar-color: var(--accent) transparent;
}
.chat-container::-webkit-scrollbar { width: 4px; }
.chat-container::-webkit-scrollbar-thumb {
    background: var(--accent);
    border-radius: 2px;
}

/* ── Divider ─────────────────────────────────────────────────────────────────── */
.fancy-hr {
    border: none;
    height: 1px;
    background: linear-gradient(90deg, transparent, var(--border), transparent);
    margin: 1.2rem 0;
}

/* ── Sidebar Labels ─────────────────────────────────────────────────────────── */
.sidebar-section {
    font-size: 0.75rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--text-muted);
    margin: 1rem 0 0.5rem 0;
}
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# SESSION STATE
# ══════════════════════════════════════════════════════════════════════════════
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []   # list of {"role", "content", "meta"}
if "agent" not in st.session_state:
    st.session_state.agent = Agent()
if "total_queries" not in st.session_state:
    st.session_state.total_queries = 0
if "tool_calls" not in st.session_state:
    st.session_state.tool_calls = 0


# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("""
    <div style="text-align:center;padding:1rem 0 0.5rem 0;">
        <div style="font-size:2.5rem;">🧮</div>
        <div style="font-size:1.1rem;font-weight:700;color:#A78BFA;">CalcuBot</div>
        <div style="font-size:0.75rem;color:#64748B;">AI Math Agent</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="fancy-hr"></div>', unsafe_allow_html=True)

    # ── Stats ──────────────────────────────────────────────────────────────
    st.markdown('<div class="sidebar-section">📊 Session Stats</div>', unsafe_allow_html=True)
    mem_data = load_memory()
    stats = get_memory_stats(mem_data)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-num">{st.session_state.total_queries}</div>
            <div class="stat-lbl">Queries</div>
        </div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-num">{st.session_state.tool_calls}</div>
            <div class="stat-lbl">Calcs</div>
        </div>""", unsafe_allow_html=True)

    st.markdown('<div class="fancy-hr"></div>', unsafe_allow_html=True)

    # ── Quick Calculator ───────────────────────────────────────────────────
    st.markdown('<div class="sidebar-section">⚡ Quick Calculator</div>', unsafe_allow_html=True)
    quick_expr = st.text_input(
        "Expression",
        placeholder="e.g. sqrt(144) + 5^2",
        key="quick_expr",
        label_visibility="collapsed",
    )
    if st.button("Calculate", key="quick_calc_btn"):
        if quick_expr.strip():
            r = safe_calculate(quick_expr.strip())
            if r.success:
                st.markdown(f"""
                <div class="tool-expr">
                    <b>{quick_expr}</b> = <span style="color:#34D399;font-size:1.1rem;">{r.formatted()}</span>
                </div>""", unsafe_allow_html=True)
            else:
                st.error(f"❌ {r.error}")

    st.markdown('<div class="fancy-hr"></div>', unsafe_allow_html=True)

    # ── Model Info ─────────────────────────────────────────────────────────
    st.markdown('<div class="sidebar-section">🤖 Model Info</div>', unsafe_allow_html=True)
    st.markdown(f"""
    <div style="font-size:0.82rem;color:#94A3B8;line-height:1.8;">
        <b style="color:#A78BFA;">Model:</b> {MODEL_NAME}<br>
        <b style="color:#A78BFA;">Agent:</b> {AGENT_NAME}<br>
        <b style="color:#A78BFA;">Memory:</b> {stats['total']} msgs stored
    </div>""", unsafe_allow_html=True)

    st.markdown('<div class="fancy-hr"></div>', unsafe_allow_html=True)

    # ── Example Prompts ────────────────────────────────────────────────────
    st.markdown('<div class="sidebar-section">💡 Try These</div>', unsafe_allow_html=True)
    examples = [
        "What is 15% of 2500?",
        "Calculate sqrt(1764) + 45",
        "A shirt costs ₹850, 20% off. Final price?",
        "If I invest ₹10000 at 8% for 3 years?",
        "Average of 45, 78, 92, 61, 88",
        "2^10 - 5^3",
    ]
    for ex in examples:
        if st.button(ex, key=f"ex_{ex[:15]}"):
            st.session_state["prefill"] = ex

    st.markdown('<div class="fancy-hr"></div>', unsafe_allow_html=True)

    # ── Clear Memory ───────────────────────────────────────────────────────
    if st.button("🗑️ Clear Conversation", key="clear_btn"):
        st.session_state.chat_history = []
        st.session_state.total_queries = 0
        st.session_state.tool_calls = 0
        clear_memory()
        st.success("✅ Memory cleared!")
        st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# MAIN AREA — HERO
# ══════════════════════════════════════════════════════════════════════════════
st.markdown(f"""
<div class="hero">
    <div class="hero-title">{APP_ICON} {AGENT_NAME}</div>
    <div class="hero-sub">{APP_DESCRIPTION}</div>
    <div style="margin-top:0.8rem;">
        <span class="badge">🔮 Mistral AI</span>
        <span class="badge">🔗 LangChain</span>
        <span class="badge badge-green">⚡ ReAct Agent</span>
        <span class="badge badge-green">🧠 Persistent Memory</span>
    </div>
</div>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# CHAT HISTORY DISPLAY
# ══════════════════════════════════════════════════════════════════════════════
def render_chat():
    if not st.session_state.chat_history:
        st.markdown("""
        <div style="text-align:center;padding:3rem 1rem;color:#475569;">
            <div style="font-size:3rem;margin-bottom:0.5rem;">🧮</div>
            <div style="font-size:1.1rem;font-weight:500;color:#64748B;">Start a conversation!</div>
            <div style="font-size:0.85rem;margin-top:0.3rem;">Ask any math question or try the examples in the sidebar.</div>
        </div>
        """, unsafe_allow_html=True)
        return

    chat_html = '<div class="chat-wrap">'
    for msg in st.session_state.chat_history:
        if msg["role"] == "user":
            chat_html += f"""
            <div style="display:flex;flex-direction:column;align-items:flex-end;">
                <div class="msg-label user">You</div>
                <div class="msg-user">{msg["content"]}</div>
            </div>"""
        else:
            meta = msg.get("meta", {})
            chat_html += f"""
            <div style="display:flex;flex-direction:column;align-items:flex-start;">
                <div class="msg-label bot">{AGENT_NAME}</div>
                <div class="msg-bot">{msg["content"]}</div>"""
            if meta.get("used_tool"):
                chat_html += f"""
                <div style="margin-top:0.3rem;margin-left:0.2rem;">
                    <div class="tool-trace">🔧 Tool: <b>{meta.get("tool_name","calculator")}</b></div>
                    <div class="tool-expr">📐 Expression: <b>{meta.get("expression","")}</b></div>
                    <div style="margin:0.3rem 0;">
                        <span class="result-badge">= {meta.get("raw_result","")}</span>
                    </div>
                </div>"""
            chat_html += "</div>"
    chat_html += "</div>"

    st.markdown(f'<div class="chat-container">{chat_html}</div>', unsafe_allow_html=True)


render_chat()

# ══════════════════════════════════════════════════════════════════════════════
# INPUT + SEND
# ══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="fancy-hr"></div>', unsafe_allow_html=True)

# Handle sidebar example prefill
prefill_val = st.session_state.pop("prefill", "")

col_input, col_btn = st.columns([5, 1])
with col_input:
    user_input = st.text_input(
        "Your message",
        value=prefill_val,
        placeholder="Ask a math question or anything else…",
        label_visibility="collapsed",
        key="user_input_box",
    )
with col_btn:
    send_clicked = st.button("Send ➤", key="send_btn")


# ── Submit handler ────────────────────────────────────────────────────────────
def handle_submit(query: str):
    if not query.strip():
        return

    # Add user message
    st.session_state.chat_history.append({
        "role": "user",
        "content": query,
    })
    st.session_state.total_queries += 1

    # Show spinner while agent runs
    with st.spinner("🤔 Thinking…"):
        try:
            response = st.session_state.agent.run(query)
        except Exception as e:
            st.error(f"❌ Agent error: {str(e)}")
            return

    if response.used_tool:
        st.session_state.tool_calls += 1

    # Add bot message with metadata
    st.session_state.chat_history.append({
        "role": "assistant",
        "content": response.answer,
        "meta": {
            "used_tool":  response.used_tool,
            "tool_name":  response.tool_name,
            "expression": response.expression,
            "raw_result": response.raw_result,
        },
    })
    st.rerun()


if send_clicked and user_input:
    handle_submit(user_input)
elif prefill_val:
    handle_submit(prefill_val)


# ══════════════════════════════════════════════════════════════════════════════
# BOTTOM — STEP TRACE EXPANDER
# ══════════════════════════════════════════════════════════════════════════════
if st.session_state.chat_history:
    last_bot = next(
        (m for m in reversed(st.session_state.chat_history) if m["role"] == "assistant"),
        None
    )
    if last_bot and last_bot.get("meta", {}).get("used_tool"):
        with st.expander("🔍 Agent Trace — Last Tool Call", expanded=False):
            meta = last_bot["meta"]
            col1, col2, col3 = st.columns(3)
            with col1:
                st.markdown(f"""
                <div class="stat-card">
                    <div style="font-size:0.8rem;color:#A78BFA;font-weight:600;margin-bottom:0.3rem;">🔧 Tool Used</div>
                    <div style="font-family:'JetBrains Mono';color:#E2E8F0;">{meta.get("tool_name","—")}</div>
                </div>""", unsafe_allow_html=True)
            with col2:
                st.markdown(f"""
                <div class="stat-card">
                    <div style="font-size:0.8rem;color:#A78BFA;font-weight:600;margin-bottom:0.3rem;">📐 Expression</div>
                    <div style="font-family:'JetBrains Mono';color:#34D399;">{meta.get("expression","—")}</div>
                </div>""", unsafe_allow_html=True)
            with col3:
                st.markdown(f"""
                <div class="stat-card">
                    <div style="font-size:0.8rem;color:#A78BFA;font-weight:600;margin-bottom:0.3rem;">✅ Result</div>
                    <div style="font-family:'JetBrains Mono';color:#34D399;font-weight:700;">{meta.get("raw_result","—")}</div>
                </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# FOOTER
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("""
<div style="text-align:center;padding:1.5rem 0 0.5rem 0;color:#334155;font-size:0.78rem;">
    Built with ❤️ using <b style="color:#6C63FF;">Streamlit</b> · 
    <b style="color:#6C63FF;">LangChain</b> · 
    <b style="color:#6C63FF;">Mistral AI</b>
</div>
""", unsafe_allow_html=True)