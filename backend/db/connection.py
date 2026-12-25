import os
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse
import psycopg2


def get_clean_database_url() -> str | None:
    raw_url = os.getenv("DATABASE_URL")
    if not raw_url:
        return None
    parsed = urlparse(raw_url.strip())
    allowed_params = {"sslmode", "connect_timeout", "application_name"}
    filtered_query = [
        (k, v) for k, v in parse_qsl(parsed.query) if k in allowed_params
    ]
    if "sslmode" not in dict(filtered_query):
        filtered_query.append(("sslmode", "require"))
    return urlunparse(parsed._replace(query=urlencode(filtered_query)))


def get_connection():
    dsn = get_clean_database_url()
    if not dsn:
        raise RuntimeError("DATABASE_URL environment variable is not set")
    return psycopg2.connect(dsn, connect_timeout=10)
