import random
import re
import streamlit as st
import time
from agents import build_reader_agent, build_search_agent, writer_chain, critic_chain


def _msg_text(content) -> str:
    """Normalize a LangChain message .content into plain text.

    Some models (Gemini included) sometimes return content as a list of
    content-block dicts instead of a plain string; flatten either shape.
    """
    if isinstance(content, list):
        return "\n".join(
            part.get("text", "") if isinstance(part, dict) else str(part)
            for part in content
        )
    return content or ""


def extract_source_urls(text: str) -> list[str]:
    """Extract unique source URLs from text while preserving order."""
    url_pattern = r"https?://[^\s]+"
    raw_urls = re.findall(url_pattern, text)
    cleaned = []
    for u in raw_urls:
        u = re.sub(r"[\.,;:!?)\]\'}\"]+$", "", u)
        cleaned.append(u)
    return list(dict.fromkeys(cleaned))


def extract_source_urls_from_messages(messages) -> list[str]:
    """Pull URLs from ALL messages an agent produced (including raw tool
    output), not just its final paraphrased answer — the model's summary
    often drops the links even though the search tool returned them."""
    combined = "\n".join(_msg_text(getattr(m, "content", "")) for m in messages)
    return extract_source_urls(combined)

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="ResearchMind · AI Research Agent",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ============================================================
#  DESIGN SYSTEM — "ResearchMind" v2
#  Palette: near-black obsidian surfaces, bioluminescent
#  violet → cyan accent (fits a "thinking system" brand)
#  Type kept from original build: Syne (display), DM Mono
#  (labels/mono), DM Sans (body) — already a strong pairing
#  Signature: a slow-drifting 3D particle field + tilted
#  perspective grid horizon behind frosted-glass panels
# ============================================================

random.seed(11)
PARTICLES = "".join(
    f'<span class="p" style="'
    f'left:{random.uniform(2,98):.1f}%;'
    f'animation-delay:{random.uniform(0,14):.1f}s;'
    f'animation-duration:{random.uniform(11,20):.1f}s;'
    f'--drift:{random.uniform(-40,40):.0f}px;'
    f'width:{random.uniform(2,4):.1f}px;height:{random.uniform(2,4):.1f}px;'
    f'"></span>'
    for _ in range(28)
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Mono:wght@300;400;500&family=DM+Sans:ital,wght@0,300;0,400;0,500;1,300&display=swap');

:root {{
    --bg-0: #05060c;
    --bg-1: #090b16;
    --surface: rgba(19, 21, 36, 0.68);
    --surface-2: rgba(25, 28, 48, 0.6);
    --border: rgba(255,255,255,0.08);
    --border-strong: rgba(255,255,255,0.15);
    --accent: #7c6fee;      /* violet */
    --accent-2: #22d3ee;    /* cyan */
    --accent-glow: rgba(124, 111, 238, 0.35);
    --cyan-glow: rgba(34, 211, 238, 0.25);
    --success: #34d399;
    --success-glow: rgba(52, 211, 153, 0.25);
    --text: #eef0f8;
    --text-muted: #8b90ab;
    --text-dim: #565b78;
}}

/* ── Reset & base ── */
html, body, [class*="css"] {{
    font-family: 'DM Sans', sans-serif;
    color: var(--text);
}}

.stApp {{
    background: var(--bg-0);
}}

/* ── Hide default streamlit chrome ── */
#MainMenu, footer, header {{ visibility: hidden; }}
.block-container {{ padding: 2rem 3rem 4rem; max-width: 1200px; position: relative; z-index: 1; }}

/* =========================================================
   LIVING 3D BACKGROUND
   Layer 1: tilted perspective grid horizon (slow scroll)
   Layer 2: soft parallax glow orbs (slow float)
   Layer 3: drifting particle field (depth via size/opacity)
   ========================================================= */
.bg-scene {{
    position: fixed;
    inset: 0;
    z-index: 0;
    overflow: hidden;
    background:
        radial-gradient(circle at 18% 6%, rgba(124,111,238,0.16), transparent 42%),
        radial-gradient(circle at 84% 18%, rgba(34,211,238,0.10), transparent 45%),
        linear-gradient(180deg, var(--bg-0) 0%, #080a14 55%, var(--bg-1) 100%);
    perspective: 600px;
    perspective-origin: 50% 20%;
}}

.grid-floor {{
    position: absolute;
    left: -50%; right: -50%; bottom: -10%;
    height: 70%;
    background-image:
        linear-gradient(rgba(124,111,238,0.20) 1px, transparent 1px),
        linear-gradient(90deg, rgba(124,111,238,0.20) 1px, transparent 1px);
    background-size: 64px 64px;
    transform: rotateX(72deg);
    transform-origin: bottom;
    -webkit-mask-image: linear-gradient(to top, rgba(0,0,0,0.9), transparent 85%);
            mask-image: linear-gradient(to top, rgba(0,0,0,0.9), transparent 85%);
    animation: gridDrift 9s linear infinite;
    opacity: 0.5;
}}
@keyframes gridDrift {{
    0%   {{ background-position: 0 0, 0 0; }}
    100% {{ background-position: 0 64px, 64px 0; }}
}}

.orb {{
    position: absolute;
    border-radius: 50%;
    filter: blur(50px);
    opacity: 0.55;
    will-change: transform;
}}
.orb-a {{
    width: 380px; height: 380px; top: 4%; left: 6%;
    background: radial-gradient(circle, var(--accent-glow), transparent 70%);
    animation: floatA 16s ease-in-out infinite;
}}
.orb-b {{
    width: 320px; height: 320px; top: 55%; right: 4%;
    background: radial-gradient(circle, var(--cyan-glow), transparent 70%);
    animation: floatB 20s ease-in-out infinite;
}}
.orb-c {{
    width: 260px; height: 260px; bottom: 2%; left: 40%;
    background: radial-gradient(circle, var(--success-glow), transparent 70%);
    animation: floatC 18s ease-in-out infinite;
}}
@keyframes floatA {{
    0%,100% {{ transform: translate3d(0,0,0) scale(1); }}
    50%     {{ transform: translate3d(30px,40px,0) scale(1.08); }}
}}
@keyframes floatB {{
    0%,100% {{ transform: translate3d(0,0,0) scale(1); }}
    50%     {{ transform: translate3d(-35px,-25px,0) scale(1.1); }}
}}
@keyframes floatC {{
    0%,100% {{ transform: translate3d(0,0,0) scale(1); }}
    50%     {{ transform: translate3d(20px,-30px,0) scale(0.95); }}
}}

.p {{
    position: absolute;
    bottom: -5%;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(210,205,255,0.9), rgba(140,130,240,0));
    box-shadow: 0 0 6px rgba(150,140,255,0.7);
    animation-name: drift;
    animation-timing-function: linear;
    animation-iteration-count: infinite;
    opacity: 0;
}}
@keyframes drift {{
    0%   {{ transform: translate3d(0, 0, 0); opacity: 0; }}
    8%   {{ opacity: 0.85; }}
    92%  {{ opacity: 0.5; }}
    100% {{ transform: translate3d(var(--drift), -115vh, 0); opacity: 0; }}
}}

@media (prefers-reduced-motion: reduce) {{
    .grid-floor, .orb, .p {{ animation: none !important; }}
}}

/* ── Hero header ── */
.hero {{
    text-align: center;
    padding: 3.5rem 0 2.5rem;
    position: relative;
}}
.hero-eyebrow {{
    font-family: 'DM Mono', monospace;
    font-size: 0.7rem;
    font-weight: 500;
    letter-spacing: 0.25em;
    text-transform: uppercase;
    color: var(--accent-2);
    margin-bottom: 1rem;
    opacity: 0.95;
}}
.hero h1 {{
    font-family: 'Syne', sans-serif;
    font-size: clamp(2.8rem, 6vw, 5rem);
    font-weight: 800;
    line-height: 1.0;
    letter-spacing: -0.03em;
    color: var(--text);
    margin: 0 0 1rem;
}}
.hero h1 span {{
    background: linear-gradient(135deg, var(--accent) 0%, var(--accent-2) 100%);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
}}
.hero-sub {{
    font-size: 1.05rem;
    font-weight: 300;
    color: var(--text-muted);
    max-width: 520px;
    margin: 0 auto;
    line-height: 1.65;
}}

/* ── Divider ── */
.divider {{
    height: 1px;
    background: linear-gradient(90deg, transparent, var(--accent-glow), transparent);
    margin: 2rem 0;
}}

/* ── Input card ── */
.input-card {{
    background: var(--surface);
    border: 1px solid var(--border-strong);
    border-radius: 16px;
    padding: 2rem 2.5rem;
    margin-bottom: 2rem;
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    box-shadow:
        0 1px 0 rgba(255,255,255,0.05) inset,
        0 24px 48px -28px rgba(0,0,0,0.8);
}}

/* ── Streamlit input overrides ── */
.stTextInput > div > div > input {{
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid var(--border-strong) !important;
    border-radius: 10px !important;
    color: var(--text) !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 1rem !important;
    padding: 0.75rem 1rem !important;
    transition: border-color 0.2s, box-shadow 0.2s !important;
}}
.stTextInput > div > div > input:focus {{
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px var(--accent-glow) !important;
}}
.stTextInput > label {{
    font-family: 'DM Mono', monospace !important;
    font-size: 0.72rem !important;
    letter-spacing: 0.15em !important;
    text-transform: uppercase !important;
    color: var(--accent-2) !important;
    font-weight: 500 !important;
}}

/* ── Button ── */
.stButton > button {{
    background: linear-gradient(135deg, var(--accent) 0%, #4f46e5 100%) !important;
    color: #ffffff !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.95rem !important;
    letter-spacing: 0.04em !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 0.7rem 2.2rem !important;
    cursor: pointer !important;
    transition: transform 0.15s, box-shadow 0.15s, opacity 0.15s !important;
    box-shadow:
        0 1px 0 rgba(255,255,255,0.15) inset,
        0 10px 28px -8px var(--accent-glow) !important;
    width: 100%;
}}
.stButton > button:hover {{
    transform: translateY(-2px) !important;
    box-shadow:
        0 1px 0 rgba(255,255,255,0.2) inset,
        0 16px 34px -8px var(--accent-glow) !important;
    opacity: 0.97 !important;
}}
.stButton > button:active {{
    transform: translateY(0) !important;
}}

/* ── Pipeline step cards ── */
.step-card {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 1.5rem 1.8rem;
    margin-bottom: 1.2rem;
    position: relative;
    overflow: hidden;
    backdrop-filter: blur(12px);
    transition: border-color 0.3s, background 0.3s;
}}
.step-card.active {{
    border-color: rgba(124,111,238,0.45);
    background: rgba(124,111,238,0.06);
}}
.step-card.done {{
    border-color: rgba(52,211,153,0.35);
    background: rgba(52,211,153,0.04);
}}
.step-card::before {{
    content: '';
    position: absolute;
    left: 0; top: 0; bottom: 0;
    width: 3px;
    border-radius: 14px 0 0 14px;
    background: rgba(255,255,255,0.05);
    transition: background 0.3s;
}}
.step-card.active::before {{ background: var(--accent); box-shadow: 0 0 12px var(--accent-glow); }}
.step-card.done::before   {{ background: var(--success); box-shadow: 0 0 12px var(--success-glow); }}

.step-header {{
    display: flex;
    align-items: center;
    gap: 0.8rem;
    margin-bottom: 0.3rem;
}}
.step-num {{
    font-family: 'DM Mono', monospace;
    font-size: 0.68rem;
    font-weight: 500;
    letter-spacing: 0.15em;
    color: var(--accent-2);
    opacity: 0.8;
}}
.step-title {{
    font-family: 'Syne', sans-serif;
    font-size: 0.95rem;
    font-weight: 700;
    color: var(--text);
}}
.step-status {{
    margin-left: auto;
    font-family: 'DM Mono', monospace;
    font-size: 0.68rem;
    letter-spacing: 0.1em;
}}
.status-waiting  {{ color: var(--text-dim); }}
.status-running  {{ color: var(--accent-2); }}
.status-done     {{ color: var(--success); }}

/* ── Result panels ── */
.result-panel {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 1.8rem 2rem;
    margin-top: 1rem;
    margin-bottom: 1.5rem;
    backdrop-filter: blur(12px);
}}
.result-panel-title {{
    font-family: 'DM Mono', monospace;
    font-size: 0.7rem;
    font-weight: 500;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: var(--accent-2);
    margin-bottom: 1rem;
    padding-bottom: 0.7rem;
    border-bottom: 1px solid var(--border-strong);
}}
.result-content {{
    font-size: 0.92rem;
    line-height: 1.8;
    color: #cbd0e6;
    white-space: pre-wrap;
    font-family: 'DM Sans', sans-serif;
}}

/* ── Report & feedback panels ── */
.report-panel {{
    background: var(--surface);
    border: 1px solid rgba(124,111,238,0.28);
    border-radius: 16px;
    padding: 2rem 2.5rem;
    margin-top: 1rem;
    backdrop-filter: blur(16px);
    box-shadow: 0 26px 52px -30px rgba(0,0,0,0.85);
}}
.feedback-panel {{
    background: var(--surface);
    border: 1px solid rgba(52,211,153,0.28);
    border-radius: 16px;
    padding: 2rem 2.5rem;
    margin-top: 1rem;
    backdrop-filter: blur(16px);
    box-shadow: 0 26px 52px -30px rgba(0,0,0,0.85);
}}
.panel-label {{
    font-family: 'DM Mono', monospace;
    font-size: 0.7rem;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    margin-bottom: 1.2rem;
    padding-bottom: 0.7rem;
}}
.panel-label.violet {{
    color: var(--accent-2);
    border-bottom: 1px solid rgba(124,111,238,0.2);
}}
.panel-label.green {{
    color: var(--success);
    border-bottom: 1px solid rgba(52,211,153,0.2);
}}

/* ── Progress text ── */
.stSpinner > div {{ color: var(--accent-2) !important; }}

/* ── Expander ── */
details summary {{
    font-family: 'DM Mono', monospace !important;
    font-size: 0.75rem !important;
    color: var(--text-muted) !important;
    letter-spacing: 0.1em !important;
    cursor: pointer;
}}

/* ── Section heading ── */
.section-heading {{
    font-family: 'Syne', sans-serif;
    font-size: 1.3rem;
    font-weight: 700;
    color: var(--text);
    margin: 2rem 0 1rem;
}}

/* ── Toast-style notice ── */
.notice {{
    font-family: 'DM Mono', monospace;
    font-size: 0.72rem;
    color: var(--text-dim);
    text-align: center;
    margin-top: 3rem;
    letter-spacing: 0.08em;
}}
</style>

<div class="bg-scene">
    <div class="orb orb-a"></div>
    <div class="orb orb-b"></div>
    <div class="orb orb-c"></div>
    <div class="grid-floor"></div>
    {PARTICLES}
</div>
""", unsafe_allow_html=True)


# ── Helper: render a step card ────────────────────────────────────────────────
def step_card(num: str, title: str, state: str, desc: str = ""):
    status_map = {
        "waiting": ("WAITING", "status-waiting"),
        "running": ("● RUNNING", "status-running"),
        "done":    ("✓ DONE",   "status-done"),
    }
    label, cls = status_map.get(state, ("", ""))
    card_cls = {"running": "active", "done": "done"}.get(state, "")
    st.markdown(f"""
    <div class="step-card {card_cls}">
        <div class="step-header">
            <span class="step-num">{num}</span>
            <span class="step-title">{title}</span>
            <span class="step-status {cls}">{label}</span>
        </div>
        {"<div style='font-size:0.82rem;color:#706860;margin-top:0.3rem;'>"+desc+"</div>" if desc else ""}
    </div>
    """, unsafe_allow_html=True)


# ── Session state init ────────────────────────────────────────────────────────
for key in ("results", "running", "done"):
    if key not in st.session_state:
        st.session_state[key] = {} if key == "results" else False


# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <div class="hero-eyebrow">◆ Multi-Agent AI System</div>
    <h1>Research<span>Mind</span></h1>
    <p class="hero-sub">
        Four specialized AI agents collaborate — searching, scraping, writing,
        and critiquing — to deliver a polished research report on any topic.
    </p>
</div>
<div class="divider"></div>
""", unsafe_allow_html=True)


# ── Layout: input left, pipeline right ───────────────────────────────────────
col_input, col_spacer, col_pipeline = st.columns([5, 0.5, 4])

with col_input:
    st.markdown('<div class="input-card">', unsafe_allow_html=True)
    topic = st.text_input(
        "Research Topic",
        placeholder="e.g. Quantum computing breakthroughs in 2025",
        key="topic_input",
        label_visibility="visible",
    )
    run_btn = st.button("⚡  Run Research Pipeline", use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # Example chips
    st.markdown("""
    <div style="display:flex;gap:0.5rem;flex-wrap:wrap;margin-bottom:1.5rem;">
        <span style="font-family:'DM Mono',monospace;font-size:0.68rem;color:#605850;letter-spacing:0.1em;">TRY →</span>
    """, unsafe_allow_html=True)
    examples = ["LLM agents 2025", "CRISPR gene editing", "Fusion energy progress"]
    for ex in examples:
        st.markdown(f"""
        <span style="
            background:rgba(255,255,255,0.04);
            border:1px solid rgba(255,255,255,0.08);
            border-radius:6px;
            padding:0.25rem 0.7rem;
            font-size:0.75rem;
            color:#a09890;
            font-family:'DM Sans',sans-serif;
            cursor:default;
        ">{ex}</span>
        """, unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

with col_pipeline:
    st.markdown('<div class="section-heading">Pipeline</div>', unsafe_allow_html=True)

    r = st.session_state.results
    done = st.session_state.done

    def s(step):
        if not r:
            return "waiting"
        steps = ["search", "reader", "writer", "critic"]
        idx = steps.index(step)
        completed = list(r.keys())
        # figure out which steps are done
        if step in r:
            return "done"
        # which step is running now (first not in r)
        if st.session_state.running:
            for i, k in enumerate(steps):
                if k not in r:
                    return "running" if k == step else "waiting"
        return "waiting"

    step_card("01", "Search Agent",  s("search"), "Gathers recent web information")
    step_card("02", "Reader Agent",  s("reader"), "Scrapes & extracts deep content")
    step_card("03", "Writer Chain",  s("writer"), "Drafts the full research report")
    step_card("04", "Critic Chain",  s("critic"), "Reviews & scores the report")


# ── Run pipeline ──────────────────────────────────────────────────────────────
if run_btn:
    if not topic.strip():
        st.warning("Please enter a research topic first.")
    else:
        st.session_state.results = {}
        st.session_state.running = True
        st.session_state.done = False
        st.rerun()

if st.session_state.running and not st.session_state.done:
    results = dict(st.session_state.results)  # carry forward whatever's already completed
    topic_val = st.session_state.topic_input

    try:
        if "search" not in results:
            with st.spinner("🔍  Search Agent is working…"):
                search_agent = build_search_agent()
                sr = search_agent.invoke({
                    "messages": [("user", f"Find recent, reliable and detailed information about: {topic_val}")]
                })
                results["search"] = sr["messages"][-1].content
                # Pull URLs from ALL messages (including raw tool output),
                # since the agent's final summary often drops them.
                results["search_urls"] = extract_source_urls_from_messages(sr["messages"])
            st.session_state.results = dict(results)
            st.rerun()

        elif "reader" not in results:
            with st.spinner("📄  Reader Agent is scraping top resources…"):
                reader_agent = build_reader_agent()
                rr = reader_agent.invoke({
                    "messages": [("user",
                        f"Based on the following search results about '{topic_val}', "
                        f"pick the most relevant URL and scrape it for deeper content.\n\n"
                        f"Search Results:\n{results['search'][:800]}"
                    )]
                })
                results["reader"] = rr["messages"][-1].content
            st.session_state.results = dict(results)
            st.rerun()

        elif "writer" not in results:
            with st.spinner("✍️  Writer is drafting the report…"):
                research_combined = (
                    f"SEARCH RESULTS:\n{results['search']}\n\n"
                    f"DETAILED SCRAPED CONTENT:\n{results['reader']}"
                )
                results["writer"] = writer_chain.invoke({
                    "topic": topic_val,
                    "research": research_combined
                })

                # The writer model doesn't reliably follow "list all URLs" —
                # guarantee real sources appear by appending the ones we
                # deterministically extracted from the search agent's messages.
                source_urls = results.get("search_urls", [])
                already_has_sources = any(u in results["writer"] for u in source_urls)
                if source_urls and not already_has_sources:
                    sources_block = "\n\n## Sources\n" + "\n".join(f"- {u}" for u in source_urls)
                    results["writer"] = results["writer"] + sources_block

            st.session_state.results = dict(results)
            st.rerun()

        elif "critic" not in results:
            with st.spinner("🧐  Critic is reviewing the report…"):
                results["critic"] = critic_chain.invoke({
                    "report": results["writer"]
                })
            st.session_state.results = dict(results)
            st.session_state.running = False
            st.session_state.done = True
            st.rerun()

    except Exception as e:
        st.session_state.running = False
        st.error(f"Pipeline failed: {e}")
        with st.expander("Show technical details"):
            st.exception(e)


# ── Results display ───────────────────────────────────────────────────────────
r = st.session_state.results

if r:
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">Results</div>', unsafe_allow_html=True)

    # Raw outputs in expanders
    if "search" in r:
        with st.expander("🔍 Search Results (raw)", expanded=False):
            st.markdown(f'<div class="result-panel"><div class="result-panel-title">Search Agent Output</div>'
                        f'<div class="result-content">{r["search"]}</div></div>', unsafe_allow_html=True)

    if "reader" in r:
        with st.expander("📄 Scraped Content (raw)", expanded=False):
            st.markdown(f'<div class="result-panel"><div class="result-panel-title">Reader Agent Output</div>'
                        f'<div class="result-content">{r["reader"]}</div></div>', unsafe_allow_html=True)

    # Final report
    if "writer" in r:
        st.markdown("""
        <div class="report-panel">
            <div class="panel-label violet">📝 Final Research Report</div>
        """, unsafe_allow_html=True)
        st.markdown(r["writer"])   # render markdown natively
        st.markdown("</div>", unsafe_allow_html=True)

        # Download
        st.download_button(
            label="⬇  Download Report (.md)",
            data=r["writer"],
            file_name=f"research_report_{int(time.time())}.md",
            mime="text/markdown",
        )

    # Critic feedback
    if "critic" in r:
        st.markdown("""
        <div class="feedback-panel">
            <div class="panel-label green">🧐 Critic Feedback</div>
        """, unsafe_allow_html=True)
        st.markdown(r["critic"])
        st.markdown("</div>", unsafe_allow_html=True)


# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="notice">
    ResearchMind · Powered by LangChain multi-agent pipeline · Built with Streamlit
</div>
""", unsafe_allow_html=True)