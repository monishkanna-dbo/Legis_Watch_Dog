import sys
from pathlib import Path

project_root = str(Path(__file__).parent.parent)  # → Legislative-watchdog/
if project_root not in sys.path:
    sys.path.insert(0, project_root)

import streamlit as st
from app.database.supabase_client import get_supabase
from app.processing.embeddings_generator import generate_embedding

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Legislative Watchdog",
    page_icon="🏛",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;600;700&family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@300;400;500&display=swap');

/* ── Base ── */
html, body, [class*="css"] {
    font-family: 'IBM Plex Sans', sans-serif;
    background-color: #0d0f14;
    color: #e2e4e9;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background-color: #111318 !important;
    border-right: 1px solid #1e2130;
}
[data-testid="stSidebar"] .stMarkdown h1,
[data-testid="stSidebar"] .stMarkdown h2,
[data-testid="stSidebar"] .stMarkdown h3 {
    font-family: 'Playfair Display', serif;
    color: #e2e4e9;
}

/* ── Header ── */
.lw-header {
    display: flex;
    align-items: baseline;
    gap: 14px;
    margin-bottom: 6px;
}
.lw-title {
    font-family: 'Playfair Display', serif;
    font-size: 2.4rem;
    font-weight: 700;
    color: #f0f1f4;
    letter-spacing: -0.5px;
    line-height: 1;
}
.lw-subtitle {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.72rem;
    color: #c9a84c;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    border: 1px solid #c9a84c44;
    padding: 2px 8px;
    border-radius: 2px;
}
.lw-divider {
    height: 1px;
    background: linear-gradient(90deg, #c9a84c55, #1e2130 70%);
    margin: 10px 0 24px 0;
}

/* ── Stat bar ── */
.stat-bar {
    display: flex;
    gap: 32px;
    background: #111318;
    border: 1px solid #1e2130;
    border-radius: 4px;
    padding: 14px 24px;
    margin-bottom: 24px;
}
.stat-item { display: flex; flex-direction: column; gap: 2px; }
.stat-value {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 1.5rem;
    font-weight: 500;
    color: #c9a84c;
}
.stat-label {
    font-size: 0.7rem;
    color: #6b7280;
    text-transform: uppercase;
    letter-spacing: 0.1em;
}

/* ── Bill card ── */
.bill-card {
    background: #111318;
    border: 1px solid #1e2130;
    border-left: 3px solid #c9a84c;
    border-radius: 4px;
    padding: 20px 24px;
    margin-bottom: 14px;
    transition: border-color 0.2s, background 0.2s;
}
.bill-card:hover {
    background: #13161e;
    border-color: #1e2130;
    border-left-color: #e8c45a;
}
.bill-title {
    font-family: 'Playfair Display', serif;
    font-size: 1.15rem;
    font-weight: 600;
    color: #f0f1f4;
    margin-bottom: 8px;
    line-height: 1.4;
}
.bill-meta {
    display: flex;
    flex-wrap: wrap;
    gap: 14px;
    margin-bottom: 12px;
}
.meta-item {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.7rem;
    color: #6b7280;
    display: flex;
    align-items: center;
    gap: 4px;
}
.meta-item span { color: #9ca3af; }
.bill-summary {
    font-size: 0.875rem;
    color: #9ca3af;
    line-height: 1.7;
    margin-bottom: 14px;
    display: -webkit-box;
    -webkit-line-clamp: 4;
    -webkit-box-orient: vertical;
    overflow: hidden;
}
.tag-row { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 14px; }
.tag {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.65rem;
    padding: 2px 8px;
    border-radius: 2px;
    background: #1a1f2e;
    border: 1px solid #2a3050;
    color: #7b9fff;
    text-transform: lowercase;
    letter-spacing: 0.04em;
}
.bill-footer {
    display: flex;
    align-items: center;
    justify-content: space-between;
}
.similarity-badge {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.68rem;
    color: #c9a84c;
    background: #1f1a0e;
    border: 1px solid #c9a84c33;
    padding: 2px 8px;
    border-radius: 2px;
}
.pdf-link {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.7rem;
    color: #7b9fff;
    text-decoration: none;
    border-bottom: 1px solid #7b9fff44;
    padding-bottom: 1px;
}

/* ── Search mode tabs ── */
.stRadio > div { gap: 6px !important; }
.stRadio label {
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 0.75rem !important;
}

/* ── Inputs ── */
.stTextInput input, .stSelectbox select {
    background: #111318 !important;
    border: 1px solid #1e2130 !important;
    color: #e2e4e9 !important;
    font-family: 'IBM Plex Sans', sans-serif !important;
    border-radius: 3px !important;
}
.stTextInput input:focus {
    border-color: #c9a84c !important;
    box-shadow: 0 0 0 1px #c9a84c33 !important;
}

/* ── Buttons ── */
.stButton button {
    background: #c9a84c !important;
    color: #0d0f14 !important;
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 0.78rem !important;
    font-weight: 500 !important;
    border: none !important;
    border-radius: 3px !important;
    letter-spacing: 0.06em !important;
    text-transform: uppercase !important;
    padding: 0.45rem 1.2rem !important;
}
.stButton button:hover {
    background: #e8c45a !important;
}

/* ── No results ── */
.no-results {
    text-align: center;
    padding: 60px 20px;
    color: #4b5563;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.8rem;
    letter-spacing: 0.1em;
}

/* ── Section label ── */
.section-label {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.68rem;
    color: #6b7280;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    margin-bottom: 6px;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: #0d0f14; }
::-webkit-scrollbar-thumb { background: #1e2130; border-radius: 2px; }
</style>
""", unsafe_allow_html=True)

# ── Constants ──────────────────────────────────────────────────────────────────
INDUSTRY_OPTIONS = [
    "All", "fintech", "healthcare", "technology", "energy", "education",
    "housing", "transport", "defence", "environment", "finance",
    "labour", "immigration", "justice", "agriculture",
]

STAGE_OPTIONS = ["All Stages", "1st reading", "2nd reading", "Committee stage",
                 "Report stage", "3rd reading", "Royal Assent"]

# ── Helpers ────────────────────────────────────────────────────────────────────
@st.cache_resource
def get_db():
    return get_supabase()


def keyword_search(query: str, limit: int = 20) -> list:
    supabase = get_db()
    try:
        resp = supabase.rpc(
            "search_uk_bills",
            {"query_text": query, "match_count": limit},
        ).execute()
        return resp.data or []
    except Exception as e:
        st.error(f"Keyword search error: {e}")
        return []


def semantic_search(query: str, limit: int = 20) -> list:
    supabase = get_db()
    try:
        embedding = generate_embedding(query)
        resp = supabase.rpc(
            "match_uk_bills",
            {"query_embedding": embedding, "match_count": limit},
        ).execute()
        return resp.data or []
    except Exception as e:
        st.error(f"Semantic search error: {e}")
        return []


def hybrid_search(query: str, limit: int = 20) -> list:
    kw = keyword_search(query, limit)
    sem = semantic_search(query, limit)
    seen, results = set(), []
    for r in sem + kw:
        if r["bill_id"] not in seen:
            seen.add(r["bill_id"])
            results.append(r)
    return results[:limit]


def apply_filters(results: list, industry: str, stage: str, year: str) -> list:
    if industry != "All":
        results = [
            r for r in results
            if any(industry.lower() in tag.lower()
                   for tag in (r.get("industry_tags") or []))
        ]
    if stage != "All Stages":
        results = [
            r for r in results
            if (r.get("current_stage") or "").lower() == stage.lower()
        ]
    if year != "All Years":
        results = [
            r for r in results
            if str(r.get("introduced_date") or "").startswith(year)
        ]
    return results


def get_stats() -> dict:
    supabase = get_db()
    try:
        total = supabase.table("uk_bills_main").select("bill_id", count="exact").execute()
        summarized = supabase.table("uk_bills_main").select("bill_id", count="exact").not_.is_("summary", None).execute()
        embedded = supabase.table("uk_bills_main").select("bill_id", count="exact").not_.is_("embedding", None).execute()
        return {
            "total": total.count or 0,
            "summarized": summarized.count or 0,
            "embedded": embedded.count or 0,
        }
    except Exception:
        return {"total": 0, "summarized": 0, "embedded": 0}


def render_bill_card(bill: dict, show_similarity: bool = False):
    tags = bill.get("industry_tags") or []
    tag_html = "".join(f'<span class="tag">{t}</span>' for t in tags[:6])
    similarity = bill.get("similarity")
    rank = bill.get("rank")

    score_html = ""
    if show_similarity and similarity is not None:
        score_html = f'<span class="similarity-badge">sim {similarity:.2f}</span>'
    elif show_similarity and rank is not None:
        score_html = f'<span class="similarity-badge">rank {rank:.4f}</span>'

    pdf_url = bill.get("pdf_public_url") or "#"
    pdf_html = f'<a class="pdf-link" href="{pdf_url}" target="_blank">↗ View PDF</a>' if pdf_url != "#" else ""

    summary = bill.get("summary") or "Summary not yet available."
    title = bill.get("title") or f"Bill #{bill.get('bill_id')}"
    date = bill.get("introduced_date") or "—"
    stage = bill.get("current_stage") or "—"
    sponsor = bill.get("sponsor") or "—"

    st.markdown(f"""
    <div class="bill-card">
        <div class="bill-title">{title}</div>
        <div class="bill-meta">
            <div class="meta-item">📅 <span>{date}</span></div>
            <div class="meta-item">🏛 <span>{stage}</span></div>
            <div class="meta-item">👤 <span>{sponsor}</span></div>
        </div>
        <div class="bill-summary">{summary}</div>
        <div class="tag-row">{tag_html}</div>
        <div class="bill-footer">
            {pdf_html}
            {score_html}
        </div>
    </div>
    """, unsafe_allow_html=True)


# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="padding: 8px 0 20px 0;">
        <div style="font-family:'Playfair Display',serif; font-size:1.3rem; font-weight:700; color:#f0f1f4;">
            🏛 Watchdog
        </div>
        <div style="font-family:'IBM Plex Mono',monospace; font-size:0.62rem; color:#c9a84c; letter-spacing:0.12em; margin-top:2px;">
            UK PARLIAMENT MONITOR
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="section-label">Search Mode</div>', unsafe_allow_html=True)
    search_mode = st.radio(
        "",
        options=["Semantic", "Keyword", "Hybrid"],
        index=0,
        horizontal=True,
        label_visibility="collapsed",
    )

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-label">Filters</div>', unsafe_allow_html=True)

    industry_filter = st.selectbox("Industry", INDUSTRY_OPTIONS, index=0)
    stage_filter = st.selectbox("Stage", STAGE_OPTIONS, index=0)

    current_year = 2026
    year_options = ["All Years"] + [str(y) for y in range(current_year, 2019, -1)]
    year_filter = st.selectbox("Year", year_options, index=0)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-label">Results</div>', unsafe_allow_html=True)
    result_limit = st.slider("Max results", 5, 50, 20, step=5)

    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown("""
    <div style="font-family:'IBM Plex Mono',monospace; font-size:0.62rem; color:#374151; letter-spacing:0.08em;">
        DATA SOURCE<br>
        <span style="color:#4b5563;">UK Parliament API</span><br><br>
        PIPELINE<br>
        <span style="color:#4b5563;">Apache Airflow · Daily</span><br><br>
        EMBEDDINGS<br>
        <span style="color:#4b5563;">all-MiniLM-L6-v2</span>
    </div>
    """, unsafe_allow_html=True)


# ── Main ───────────────────────────────────────────────────────────────────────
# Header
st.markdown("""
<div class="lw-header">
    <div class="lw-title">Legislative Watchdog</div>
    <div class="lw-subtitle">UK Parliament · Live</div>
</div>
<div class="lw-divider"></div>
""", unsafe_allow_html=True)

# Stats bar
stats = get_stats()
st.markdown(f"""
<div class="stat-bar">
    <div class="stat-item">
        <div class="stat-value">{stats['total']:,}</div>
        <div class="stat-label">Bills Tracked</div>
    </div>
    <div class="stat-item">
        <div class="stat-value">{stats['summarized']:,}</div>
        <div class="stat-label">Summarised</div>
    </div>
    <div class="stat-item">
        <div class="stat-value">{stats['embedded']:,}</div>
        <div class="stat-label">Searchable</div>
    </div>
    <div class="stat-item">
        <div class="stat-value" style="color:#7b9fff;">{search_mode}</div>
        <div class="stat-label">Search Mode</div>
    </div>
</div>
""", unsafe_allow_html=True)

# Search bar
col_input, col_btn = st.columns([5, 1])
with col_input:
    query = st.text_input(
        "",
        placeholder="Search bills — e.g. 'digital assets regulation', 'NHS workforce', 'net zero'...",
        label_visibility="collapsed",
        key="search_query",
    )
with col_btn:
    search_clicked = st.button("Search", use_container_width=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Search execution ───────────────────────────────────────────────────────────
if query and (search_clicked or st.session_state.get("last_query") != query):
    st.session_state["last_query"] = query

    with st.spinner("Searching parliamentary records..."):
        if search_mode == "Semantic":
            raw_results = semantic_search(query, result_limit)
            show_score = True
        elif search_mode == "Keyword":
            raw_results = keyword_search(query, result_limit)
            show_score = True
        else:
            raw_results = hybrid_search(query, result_limit)
            show_score = True

    results = apply_filters(raw_results, industry_filter, stage_filter, year_filter)

    # Results header
    result_count = len(results)
    filter_note = ""
    if industry_filter != "All":
        filter_note += f" · {industry_filter}"
    if stage_filter != "All Stages":
        filter_note += f" · {stage_filter}"

    st.markdown(f"""
    <div style="display:flex; align-items:baseline; justify-content:space-between; margin-bottom:16px;">
        <div style="font-family:'Playfair Display',serif; font-size:1.1rem; color:#f0f1f4;">
            {result_count} result{"s" if result_count != 1 else ""} for
            <em style="color:#c9a84c;">"{query}"</em>
        </div>
        <div style="font-family:'IBM Plex Mono',monospace; font-size:0.68rem; color:#6b7280;">
            {search_mode.upper()}{filter_note}
        </div>
    </div>
    """, unsafe_allow_html=True)

    if not results:
        st.markdown("""
        <div class="no-results">
            ◌ NO MATCHING BILLS FOUND<br><br>
            <span style="font-size:0.72rem;">Try broadening your search or changing filters</span>
        </div>
        """, unsafe_allow_html=True)
    else:
        for bill in results:
            render_bill_card(bill, show_similarity=show_score)

elif not query:
    # Landing state — show recent bills
    st.markdown('<div class="section-label" style="margin-bottom:12px;">Recent Bills</div>', unsafe_allow_html=True)

    with st.spinner("Loading recent bills..."):
        try:
            supabase = get_db()
            recent = (
                supabase.table("uk_bills_main")
                .select("bill_id, title, introduced_date, current_stage, sponsor, pdf_public_url, summary, industry_tags")
                .not_.is_("summary", None)
                .order("introduced_date", desc=True)
                .limit(10)
                .execute()
            )
            recent_bills = apply_filters(
                recent.data or [],
                industry_filter,
                stage_filter,
                year_filter,
            )
        except Exception as e:
            st.error(f"Could not load recent bills: {e}")
            recent_bills = []

    if recent_bills:
        for bill in recent_bills:
            render_bill_card(bill, show_similarity=False)
    else:
        st.markdown("""
        <div class="no-results">
            ◌ NO BILLS AVAILABLE YET<br><br>
            <span style="font-size:0.72rem;">Run the Airflow pipeline to ingest data</span>
        </div>
        """, unsafe_allow_html=True)