from airflow.models import Variable
from supabase import create_client

_client = None


def get_supabase():
    """Return a cached Supabase client, creating one if it doesn't exist."""
    global _client
    if _client is None:
        _client = create_client(
            Variable.get("SUPABASE_URL"),
            Variable.get("SUPABASE_SERVICE_ROLE_KEY"),
        )
    return _client