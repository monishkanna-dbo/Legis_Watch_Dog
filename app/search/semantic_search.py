import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.database.supabase_client import get_supabase
from app.processing.embeddings_generator import generate_embedding


# ── Low-level search functions ─────────────────────────────────────────────────

def semantic_search(
    query: str,
    top_k: int = 10,
    industry: str | None = None,
) -> list:
    """Vector similarity search using pgvector."""
    supabase = get_supabase()
    try:
        query_embedding = generate_embedding(query)
        results = supabase.rpc(
            "match_uk_bills",
            {"query_embedding": query_embedding, "match_count": top_k},
        ).execute().data or []
        return _filter_by_industry(results, industry)
    except Exception as e:
        print(f"Semantic search error: {e}")
        return []


def keyword_search(
    query: str,
    top_k: int = 10,
    industry: str | None = None,
) -> list:
    """Postgres full-text search using tsvector (requires search_uk_bills RPC)."""
    supabase = get_supabase()
    try:
        results = supabase.rpc(
            "search_uk_bills",
            {"query_text": query, "match_count": top_k},
        ).execute().data or []
        return _filter_by_industry(results, industry)
    except Exception as e:
        print(f"Keyword search error: {e}")
        return []


def hybrid_search(
    query: str,
    top_k: int = 10,
    industry: str | None = None,
) -> list:
    """
    
    Run both semantic and keyword search, deduplicate by bill_id,
    and return semantic hits first (higher relevance) followed by
    keyword-only hits.

    """
    sem = semantic_search(query, top_k, industry)
    kw  = keyword_search(query, top_k, industry)

    seen, results = set(), []
    for r in sem + kw:               # semantic results ranked first
        if r["bill_id"] not in seen:
            seen.add(r["bill_id"])
            results.append(r)

    return results[:top_k]


# ── Unified entry point ────────────────────────────────────────────────────────

def search_bills(
    query: str,
    mode: str = "semantic",         # "semantic" | "keyword" | "hybrid"
    top_k: int = 10,
    industry: str | None = None,
) -> list:
    """
    Single entry point for all search modes.

    Args:
        query:    Natural-language or keyword search string.
        mode:     "semantic", "keyword", or "hybrid".
        top_k:    Maximum number of results to return.
        industry: Optional industry tag filter (post-filter, case-insensitive).

    Returns:
        List of bill dicts ordered by relevance.
    """
    mode = mode.lower().strip()

    if mode == "semantic":
        return semantic_search(query, top_k, industry)
    elif mode == "keyword":
        return keyword_search(query, top_k, industry)
    elif mode == "hybrid":
        return hybrid_search(query, top_k, industry)
    else:
        raise ValueError(f"Unknown search mode '{mode}'. Use 'semantic', 'keyword', or 'hybrid'.")


# ── Shared filter helper ───────────────────────────────────────────────────────

def _filter_by_industry(results: list, industry: str | None) -> list:
    """Post-filter results by industry tag (case-insensitive substring match)."""
    if not industry or industry == "All":
        return results
    return [
        r for r in results
        if any(
            industry.lower() in tag.lower()
            for tag in (r.get("industry_tags") or [])
        )
    ]