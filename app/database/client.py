
from supabase import create_client, Client
from config import SUPABASE_URL, SUPABASE_KEY


def get_supabase_client(access_token: str | None = None) -> Client:
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise ValueError(
            "Supabase URL or API key is missing. Check your .env file."
        )

    client = create_client(SUPABASE_URL, SUPABASE_KEY)

    if access_token:
        client.postgrest.auth(access_token)

    return client
