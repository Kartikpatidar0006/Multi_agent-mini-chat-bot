import streamlit as st
from datetime import datetime

from agents import (
    build_reader_agent,
    build_search_agent,
    writer_chain,
    critic_chain
)


# =========================================================
# Page Configuration
# =========================================================
st.set_page_config(
    page_title="ResearchFlow AI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================================
# Custom CSS - Professional Dark SaaS UI
# =========================================================
st.markdown("""
<style>

    /* App Background */
    .stApp {
        background:
            radial-gradient(circle at top left, rgba(79, 70, 229, 0.18), transparent 35%),
            radial-gradient(circle at top right, rgba(14, 165, 233, 0.12), transparent 30%),
            linear-gradient(135deg, #020617 0%, #0f172a 45%, #111827 100%);
        color: #e5e7eb;
    }

    /* Hide Streamlit Default UI */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    /* Main Container */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1400px;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: rgba(2, 6, 23, 0.88);
        border-right: 1px solid rgba(148, 163, 184, 0.16);
    }

    section[data-testid="stSidebar"] * {
        color: #e5e7eb;
    }

    /* Hero Section */
    .hero {
        padding: 34px 36px;
        border-radius: 28px;
        background: linear-gradient(
            135deg,
            rgba(15, 23, 42, 0.95),
            rgba(30, 41, 59, 0.78)
        );
        border: 1px solid rgba(148, 163, 184, 0.18);
        box-shadow: 0 24px 80px rgba(0, 0, 0, 0.35);
        margin-bottom: 28px;
    }

    .badge {
        display: inline-block;
        padding: 7px 13px;
        border-radius: 999px;
        background: rgba(59, 130, 246, 0.12);
        border: 1px solid rgba(96, 165, 250, 0.28);
        color: #93c5fd;
        font-size: 13px;
        font-weight: 700;
        letter-spacing: 0.3px;
        margin-bottom: 18px;
    }

    .hero-title {
        font-size: 48px;
        line-height: 1.08;
        font-weight: 850;
        color: #f8fafc;
        margin-bottom: 14px;
        letter-spacing: -1.4px;
    }

    .hero-subtitle {
        font-size: 17px;
        line-height: 1.7;
        color: #94a3b8;
        max-width: 760px;
    }

    /* Cards */
    .glass-card {
        padding: 24px;
        border-radius: 22px;
        background: rgba(15, 23, 42, 0.72);
        border: 1px solid rgba(148, 163, 184, 0.16);
        box-shadow: 0 18px 45px rgba(0, 0, 0, 0.22);
        backdrop-filter: blur(14px);
        margin-bottom: 18px;
    }

    .mini-card {
        padding: 22px;
        border-radius: 20px;
        background: rgba(15, 23, 42, 0.78);
        border: 1px solid rgba(148, 163, 184, 0.14);
        box-shadow: 0 12px 34px rgba(0, 0, 0, 0.18);
        min-height: 142px;
    }

    .mini-icon {
        font-size: 28px;
        margin-bottom: 10px;
    }

    .mini-title {
        color: #f8fafc;
        font-size: 18px;
        font-weight: 800;
        margin-bottom: 6px;
    }

    .mini-text {
        color: #94a3b8;
        font-size: 14px;
        line-height: 1.55;
    }

    .section-title {
        font-size: 24px;
        font-weight: 850;
        color: #f8fafc;
        margin-bottom: 8px;
    }

    .section-subtitle {
        color: #94a3b8;
        font-size: 15px;
        margin-bottom: 18px;
    }

    /* Input */
    .stTextInput input {
        background: rgba(2, 6, 23, 0.72);
        border: 1px solid rgba(148, 163, 184, 0.22);
        border-radius: 16px;
        color: #f8fafc;
        padding: 16px 18px;
        font-size: 16px;
        height: 54px;
    }

    .stTextInput input:focus {
        border: 1px solid rgba(96, 165, 250, 0.75);
        box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.16);
    }

    /* Button */
    .stButton > button {
        width: 100%;
        height: 54px;
        border-radius: 16px;
        border: 0;
        color: #ffffff;
        font-size: 16px;
        font-weight: 800;
        background: linear-gradient(135deg, #2563eb, #4f46e5);
        box-shadow: 0 15px 38px rgba(37, 99, 235, 0.35);
        transition: all 0.25s ease;
    }

    .stButton > button:hover {
        transform: translateY(-1px);
        background: linear-gradient(135deg, #1d4ed8, #4338ca);
        box-shadow: 0 20px 48px rgba(37, 99, 235, 0.45);
        color: #ffffff;
    }

    /* Download Button */
    .stDownloadButton > button {
        border-radius: 14px;
        background: rgba(15, 23, 42, 0.9);
        border: 1px solid rgba(148, 163, 184, 0.22);
        color: #e5e7eb;
        font-weight: 700;
    }

    .stDownloadButton > button:hover {
        border-color: rgba(96, 165, 250, 0.7);
        color: #ffffff;
    }

    /* Status Timeline */
    .timeline-card {
        padding: 18px 20px;
        border-radius: 18px;
        background: rgba(2, 6, 23, 0.55);
        border: 1px solid rgba(148, 163, 184, 0.12);
        margin-bottom: 12px;
    }

    .timeline-title {
        font-size: 16px;
        font-weight: 800;
        color: #f8fafc;
        margin-bottom: 4px;
    }

    .timeline-text {
        color: #94a3b8;
        font-size: 14px;
    }

    .success-card {
        padding: 18px 20px;
        border-radius: 18px;
        background: rgba(16, 185, 129, 0.10);
        border: 1px solid rgba(16, 185, 129, 0.35);
        color: #a7f3d0;
        font-weight: 750;
        margin-top: 14px;
    }

    .error-card {
        padding: 18px 20px;
        border-radius: 18px;
        background: rgba(239, 68, 68, 0.10);
        border: 1px solid rgba(239, 68, 68, 0.35);
        color: #fecaca;
        font-weight: 750;
        margin-top: 14px;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
        background: rgba(2, 6, 23, 0.45);
        padding: 10px;
        border-radius: 18px;
        border: 1px solid rgba(148, 163, 184, 0.12);
    }

    .stTabs [data-baseweb="tab"] {
        height: 45px;
        border-radius: 13px;
        padding: 10px 18px;
        color: #94a3b8;
        font-weight: 750;
    }

    .stTabs [aria-selected="true"] {
        background: rgba(37, 99, 235, 0.18);
        color: #bfdbfe;
    }

    /* Markdown Result Area */
    .result-box {
        padding: 26px;
        border-radius: 22px;
        background: rgba(15, 23, 42, 0.78);
        border: 1px solid rgba(148, 163, 184, 0.14);
        box-shadow: 0 14px 42px rgba(0, 0, 0, 0.22);
        color: #e5e7eb;
    }

    /* Progress Bar */
    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, #2563eb, #38bdf8);
    }

    /* Expander */
    .streamlit-expanderHeader {
        background-color: rgba(15, 23, 42, 0.72);
        border-radius: 14px;
        color: #e5e7eb;
    }

</style>
""", unsafe_allow_html=True)


# =========================================================
# Helper Function
# =========================================================
def extract_text(result):
    """
    Different LangChain / LangGraph outputs ko normal text me convert karta hai.
    """
    if isinstance(result, str):
        return result

    if isinstance(result, dict):
        if "messages" in result:
            return result["messages"][-1].content
        return str(result)

    if hasattr(result, "content"):
        return result.content

    return str(result)


# =========================================================
# Pipeline Function for Streamlit
# =========================================================
def run_research_pipeline_ui(topic: str):
    state = {}

    progress = st.progress(0)
    status = st.empty()

    step_area = st.container()

    with step_area:
        col_a, col_b = st.columns([1.1, 1])

        with col_a:
            step_box = st.empty()

        with col_b:
            live_box = st.empty()

    # -----------------------------
    # Step 1: Search Agent
    # -----------------------------
    status.markdown("#### Searching reliable information...")
    progress.progress(15)

    with step_box.container():
        st.markdown("""
        <div class="timeline-card">
            <div class="timeline-title">01 · Search Agent</div>
            <div class="timeline-text">Finding recent, reliable and detailed information for your topic.</div>
        </div>
        """, unsafe_allow_html=True)

    with live_box.container():
        st.markdown("""
        <div class="glass-card">
            <div class="section-title">Live Agent Status</div>
            <div class="section-subtitle">Search Agent is active...</div>
        </div>
        """, unsafe_allow_html=True)

    search_agent = build_search_agent()
    search_result = search_agent.invoke({
        "messages": [
            ("user", f"Find recent, reliable and detailed information about: {topic}")
        ]
    })

    state["search_results"] = extract_text(search_result)

    progress.progress(38)

    # -----------------------------
    # Step 2: Reader Agent
    # -----------------------------
    status.markdown("#### Reading and extracting deeper content...")

    with step_box.container():
        st.markdown("""
        <div class="timeline-card">
            <div class="timeline-title">01 · Search Agent</div>
            <div class="timeline-text">Completed successfully.</div>
        </div>

        <div class="timeline-card">
            <div class="timeline-title">02 · Reader Agent</div>
            <div class="timeline-text">Selecting the most useful source and scraping deeper content.</div>
        </div>
        """, unsafe_allow_html=True)

    with live_box.container():
        st.markdown("""
        <div class="glass-card">
            <div class="section-title">Live Agent Status</div>
            <div class="section-subtitle">Reader Agent is analyzing top resources...</div>
        </div>
        """, unsafe_allow_html=True)

    reader_agent = build_reader_agent()
    reader_result = reader_agent.invoke({
        "messages": [
            (
                "user",
                f"Based on the following search results about '{topic}', "
                f"pick the most relevant URL and scrape it for deeper content.\n\n"
                f"Search Results:\n{state['search_results'][:1200]}"
            )
        ]
    })

    state["scraped_content"] = extract_text(reader_result)

    progress.progress(62)

    # -----------------------------
    # Step 3: Writer Chain
    # -----------------------------
    status.markdown("#### Drafting final research report...")

    with step_box.container():
        st.markdown("""
        <div class="timeline-card">
            <div class="timeline-title">01 · Search Agent</div>
            <div class="timeline-text">Completed successfully.</div>
        </div>

        <div class="timeline-card">
            <div class="timeline-title">02 · Reader Agent</div>
            <div class="timeline-text">Completed successfully.</div>
        </div>

        <div class="timeline-card">
            <div class="timeline-title">03 · Writer Agent</div>
            <div class="timeline-text">Preparing a structured professional research report.</div>
        </div>
        """, unsafe_allow_html=True)

    research_combined = (
        f"SEARCH RESULTS:\n{state['search_results']}\n\n"
        f"SCRAPED CONTENT:\n{state['scraped_content']}"
    )

    report_result = writer_chain.invoke({
        "topic": topic,
        "research": research_combined
    })

    state["report"] = extract_text(report_result)

    progress.progress(82)

    # -----------------------------
    # Step 4: Critic Chain
    # -----------------------------
    status.markdown("#### Reviewing quality and completeness...")

    with step_box.container():
        st.markdown("""
        <div class="timeline-card">
            <div class="timeline-title">01 · Search Agent</div>
            <div class="timeline-text">Completed successfully.</div>
        </div>

        <div class="timeline-card">
            <div class="timeline-title">02 · Reader Agent</div>
            <div class="timeline-text">Completed successfully.</div>
        </div>

        <div class="timeline-card">
            <div class="timeline-title">03 · Writer Agent</div>
            <div class="timeline-text">Completed successfully.</div>
        </div>

        <div class="timeline-card">
            <div class="timeline-title">04 · Critic Agent</div>
            <div class="timeline-text">Reviewing the report for clarity, reliability and completeness.</div>
        </div>
        """, unsafe_allow_html=True)

    feedback_result = critic_chain.invoke({
        "report": state["report"]
    })

    state["feedback"] = extract_text(feedback_result)

    progress.progress(100)
    status.markdown("""
    <div class="success-card">
        Research completed successfully. Your final report is ready.
    </div>
    """, unsafe_allow_html=True)

    with step_box.container():
        st.markdown("""
        <div class="timeline-card">
            <div class="timeline-title">01 · Search Agent</div>
            <div class="timeline-text">Completed successfully.</div>
        </div>

        <div class="timeline-card">
            <div class="timeline-title">02 · Reader Agent</div>
            <div class="timeline-text">Completed successfully.</div>
        </div>

        <div class="timeline-card">
            <div class="timeline-title">03 · Writer Agent</div>
            <div class="timeline-text">Completed successfully.</div>
        </div>

        <div class="timeline-card">
            <div class="timeline-title">04 · Critic Agent</div>
            <div class="timeline-text">Completed successfully.</div>
        </div>
        """, unsafe_allow_html=True)

    return state


# =========================================================
# Sidebar
# =========================================================
with st.sidebar:
    st.markdown("## ResearchFlow AI")
    st.caption("Multi-Agent Research Assistant")

    st.markdown("---")

    st.markdown("### Agent Workflow")
    st.markdown("""
    **01. Search Agent**  
    Finds reliable research information.

    **02. Reader Agent**  
    Extracts deeper content from source.

    **03. Writer Agent**  
    Creates final structured report.

    **04. Critic Agent**  
    Reviews quality and completeness.
    """)

    st.markdown("---")

    st.markdown("### Best Topic Examples")
    st.markdown("""
    - Agentic AI in software development  
    - Latest RAG techniques  
    - AI agents in healthcare  
    - Multimodal AI trends  
    - Future of generative AI
    """)


# =========================================================
# Hero Section
# =========================================================
st.markdown("""
<div class="hero">
    <div class="badge">MULTI-AGENT RESEARCH SYSTEM</div>
    <div class="hero-title">ResearchFlow AI</div>
    <div class="hero-subtitle">
        A professional AI research workspace that searches reliable information,
        reads important sources, writes a structured report and reviews it using
        a critic agent.
    </div>
</div>
""", unsafe_allow_html=True)


# =========================================================
# Feature Cards
# =========================================================
c1, c2, c3, c4 = st.columns(4)

with c1:
    st.markdown("""
    <div class="mini-card">
        <div class="mini-icon">🔎</div>
        <div class="mini-title">Search</div>
        <div class="mini-text">Finds relevant and reliable information from the web.</div>
    </div>
    """, unsafe_allow_html=True)

with c2:
    st.markdown("""
    <div class="mini-card">
        <div class="mini-icon">📖</div>
        <div class="mini-title">Read</div>
        <div class="mini-text">Extracts deeper content from the selected source.</div>
    </div>
    """, unsafe_allow_html=True)

with c3:
    st.markdown("""
    <div class="mini-card">
        <div class="mini-icon">✍️</div>
        <div class="mini-title">Write</div>
        <div class="mini-text">Generates a clean and structured research report.</div>
    </div>
    """, unsafe_allow_html=True)

with c4:
    st.markdown("""
    <div class="mini-card">
        <div class="mini-icon">🧠</div>
        <div class="mini-title">Review</div>
        <div class="mini-text">Critic agent checks clarity, gaps and quality.</div>
    </div>
    """, unsafe_allow_html=True)


st.markdown("<br>", unsafe_allow_html=True)


# =========================================================
# Input Panel
# =========================================================
st.markdown("""
<div class="glass-card">
    <div class="section-title">Start New Research</div>
    <div class="section-subtitle">
        Enter your research topic below. The agents will work step-by-step and generate the final report.
    </div>
</div>
""", unsafe_allow_html=True)

input_col, button_col = st.columns([3, 1])

with input_col:
    topic = st.text_input(
        "Research Topic",
        placeholder="Example: Latest advancements in Retrieval-Augmented Generation",
        label_visibility="collapsed"
    )

with button_col:
    run_button = st.button("Run Research")


# =========================================================
# Run Button Logic
# =========================================================
if run_button:
    if not topic.strip():
        st.markdown("""
        <div class="error-card">
            Please enter a research topic before running the pipeline.
        </div>
        """, unsafe_allow_html=True)
    else:
        try:
            st.session_state["topic"] = topic
            st.session_state["research_state"] = run_research_pipeline_ui(topic)

        except Exception as e:
            st.markdown("""
            <div class="error-card">
                Something went wrong while running the research pipeline.
            </div>
            """, unsafe_allow_html=True)
            st.exception(e)


# =========================================================
# Output Section
# =========================================================
if "research_state" in st.session_state:
    state = st.session_state["research_state"]
    topic = st.session_state["topic"]

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("## Research Output")

    tab1, tab2, tab3, tab4 = st.tabs([
        "Final Report",
        "Search Results",
        "Scraped Content",
        "Critic Feedback"
    ])

    with tab1:
        st.markdown('<div class="result-box">', unsafe_allow_html=True)
        st.markdown(state["report"])
        st.markdown('</div>', unsafe_allow_html=True)

        report_file = f"""
ResearchFlow AI Report

Topic: {topic}
Generated At: {datetime.now().strftime("%d-%m-%Y %H:%M")}

==================================================
FINAL REPORT
==================================================

{state["report"]}

==================================================
CRITIC FEEDBACK
==================================================

{state["feedback"]}
"""

        st.download_button(
            label="Download Report",
            data=report_file,
            file_name=f"{topic.replace(' ', '_')}_research_report.txt",
            mime="text/plain"
        )

    with tab2:
        st.markdown('<div class="result-box">', unsafe_allow_html=True)
        st.markdown(state["search_results"])
        st.markdown('</div>', unsafe_allow_html=True)

    with tab3:
        st.markdown('<div class="result-box">', unsafe_allow_html=True)
        st.markdown(state["scraped_content"])
        st.markdown('</div>', unsafe_allow_html=True)

    with tab4:
        st.markdown('<div class="result-box">', unsafe_allow_html=True)
        st.markdown(state["feedback"])
        st.markdown('</div>', unsafe_allow_html=True)