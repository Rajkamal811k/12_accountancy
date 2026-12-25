import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import psycopg2
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="12th Accountancy API", version="0.1.0")

# Allow frontend origin (can be restricted via FRONTEND_URL env var after deployment)
frontend_url = os.getenv("FRONTEND_URL", "*")
allowed_origins = [frontend_url] if frontend_url != "*" else ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def read_root():
    return {
        "status": "ok",
        "message": "12th Accountancy FastAPI backend is running on Vercel!",
    }


@app.get("/api/health")
def health_check():
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        return {
            "status": "warning",
            "backend": "ok",
            "database": "DATABASE_URL environment variable is not set",
        }

    try:
        conn = psycopg2.connect(database_url, connect_timeout=5)
        cur = conn.cursor()
        cur.execute("SELECT 1;")
        result = cur.fetchone()
        cur.close()
        conn.close()
        return {
            "status": "ok",
            "backend": "ok",
            "database": "connected",
            "query_result": result[0] if result else None,
        }
    except Exception as e:
        return {
            "status": "error",
            "backend": "ok",
            "database": "connection_failed",
            "detail": str(e),
        }


@app.get("/api/sample")
def get_sample_data():
    return {
        "app": "12th Accountancy",
        "items": [
            {"id": 1, "chapter": "Accounts from Incomplete Records"},
            {"id": 2, "chapter": "Accounts of Not-for-Profit Organisation"},
            {"id": 3, "chapter": "Accounts of Partnership Firms - Fundamentals"},
        ],
    }
