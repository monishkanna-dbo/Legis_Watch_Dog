from sentence_transformers import SentenceTransformer
from app.database.supabase_client import get_supabase

# Load the model once at module level to avoid reloading on every call
_model = None


def _get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model


def generate_embedding(text: str) -> list:
    """Generate a single embedding vector for the given text string."""
    return _get_model().encode(text).tolist()


def generate_embeddings():
    """
    Generate and store embeddings for all summarized bills that do not yet have
    an embedding. Processes in batches of 50.
    """
    supabase = get_supabase()
    model = _get_model()

    while True:
        bills = (
            supabase.table("uk_bills_main")
            .select("bill_id, summary")
            .not_.is_("summary", None)
            .is_("embedding", None)
            .limit(50)
            .execute()
        )

        if not bills.data:
            break  # All pending bills have been embedded

        for bill in bills.data:
            try:
                embedding = model.encode(bill["summary"]).tolist()

                supabase.table("uk_bills_main").update(
                    {"embedding": embedding}
                ).eq("bill_id", bill["bill_id"]).execute()

            except Exception as e:
                print(f"Embedding error for bill {bill['bill_id']}: {e}")