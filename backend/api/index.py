import os
import re
import sys
import json
import urllib.request
import urllib.error
from pathlib import Path
from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

load_dotenv(BACKEND_DIR / ".env")

from db.connection import get_connection

app = FastAPI(title="12th Accountancy API", version="0.2.0")

# Allow known frontend origins plus any additional origins from FRONTEND_URL
default_origins = [
    "https://12accountancy-frontend.vercel.app",
    "https://12accountancy-frontend-5qhs.vercel.app",
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]
frontend_url = os.getenv("FRONTEND_URL", "")
if frontend_url.strip() == "*":
    allowed_origins = ["*"]
    origin_regex = None
else:
    extra_origins = [
        origin.strip().rstrip("/") for origin in frontend_url.split(",") if origin.strip()
    ]
    allowed_origins = list(dict.fromkeys(default_origins + extra_origins))
    origin_regex = r"https://12accountancy-frontend.*\.vercel\.app"

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_origin_regex=origin_regex,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class CheckRequest(BaseModel):
    answers: dict[str, str | int | float | None]


class ProgressUpdateRequest(BaseModel):
    question_id: int
    solved: bool = False
    current_set: int = 1


def get_supabase_user_id(authorization: str | None) -> str:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Missing Bearer token")
    token = authorization.split(" ", 1)[1].strip()
    supabase_url = (
        os.getenv("SUPABASE_URL")
        or os.getenv("ACC_12_DB_SUPABASE_URL")
        or "https://fkanajeppbrksdhttims.supabase.co"
    ).rstrip("/")
    anon_key = (
        os.getenv("SUPABASE_ANON_KEY")
        or os.getenv("NEXT_PUBLIC_ACC_12_DB_SUPABASE_ANON_KEY")
        or ""
    )
    headers = {"Authorization": f"Bearer {token}"}
    if anon_key:
        headers["apikey"] = anon_key
    req = urllib.request.Request(f"{supabase_url}/auth/v1/user", headers=headers, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            user_id = data.get("id")
            if not user_id:
                raise HTTPException(status_code=401, detail="Invalid user token")
            return user_id
    except urllib.error.HTTPError as e:
        raise HTTPException(status_code=401, detail=f"Auth verification failed ({e.code})")
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"Auth verification error: {e}")


def parse_amount(raw: str | int | float | None) -> int | None:
    if raw is None:
        return None
    if isinstance(raw, (int, float)):
        return int(round(raw))
    s = str(raw).strip()
    if not s:
        return None
    # Handle accounting parentheses e.g. (30,000) -> -30000
    is_neg = False
    if s.startswith("(") and s.endswith(")"):
        is_neg = True
        s = s[1:-1].strip()
    s = re.sub(r"[₹,\s]", "", s)
    if not s:
        return None
    try:
        val = int(round(float(s)))
        return -val if is_neg else val
    except ValueError:
        return None


def strip_given_data(given_data: dict) -> dict:
    if not given_data or "mcq" not in given_data:
        return given_data
    mcq = {k: v for k, v in given_data["mcq"].items() if k != "correct_key"}
    return {**given_data, "mcq": mcq}


def strip_expected(answer_tables: list[dict]) -> list[dict]:
    sanitized = []
    for table in answer_tables:
        new_rows = []
        for row in table.get("rows", []):
            new_row = []
            for cell in row:
                if cell.get("type") == "input":
                    new_row.append({"type": "input", "cell_id": cell["cell_id"]})
                else:
                    new_row.append(cell)
            new_rows.append(new_row)
        sanitized.append({**table, "rows": new_rows})
    return sanitized


def extract_expected_map(answer_tables: list[dict]) -> dict[str, int]:
    expected = {}
    for table in answer_tables:
        for row in table.get("rows", []):
            for cell in row:
                if cell.get("type") == "input" and "cell_id" in cell:
                    expected[cell["cell_id"]] = int(cell["expected"])
    return expected


@app.get("/")
def read_root():
    return {
        "status": "ok",
        "message": "12th Accountancy FastAPI backend is running!",
    }


@app.get("/api/health")
def health_check():
    if not os.getenv("DATABASE_URL"):
        return {
            "status": "warning",
            "backend": "ok",
            "database": "DATABASE_URL environment variable is not set",
        }
    try:
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1;")
                result = cur.fetchone()
            return {
                "status": "ok",
                "backend": "ok",
                "database": "connected",
                "query_result": result[0] if result else None,
            }
        finally:
            conn.close()
    except Exception as e:
        return {
            "status": "error",
            "backend": "ok",
            "database": "connection_failed",
            "detail": str(e),
        }


@app.get("/api/chapters")
def list_chapters():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id, number, title_en, title_ta FROM chapters ORDER BY number;")
            rows = cur.fetchall()
        return [
            {"id": r[0], "number": r[1], "title_en": r[2], "title_ta": r[3]}
            for r in rows
        ]
    finally:
        conn.close()


@app.get("/api/chapters/{chapter_number}/questions")
def list_chapter_questions(chapter_number: int):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT q.id, q.question_number, q.template_type, q.title_en, q.title_ta
                FROM questions q
                JOIN chapters c ON c.id = q.chapter_id
                WHERE c.number = %s
                ORDER BY q.sort_order;
                """,
                (chapter_number,),
            )
            rows = cur.fetchall()
        return [
            {
                "id": r[0],
                "question_number": r[1],
                "template_type": r[2],
                "title_en": r[3],
                "title_ta": r[4],
            }
            for r in rows
        ]
    finally:
        conn.close()


@app.get("/api/questions/{question_id}/sets/{set_number}")
def get_question_set(question_id: int, set_number: int):
    if set_number < 1 or set_number > 5:
        raise HTTPException(status_code=400, detail="set_number must be between 1 and 5")
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT q.id, q.question_number, q.template_type, q.title_en, q.title_ta,
                       qs.set_number, qs.prompt_en, qs.prompt_ta,
                       qs.given_data, qs.answer_tables,
                       (SELECT MAX(set_number) FROM question_sets WHERE question_id = q.id) AS total_sets
                FROM question_sets qs
                JOIN questions q ON q.id = qs.question_id
                WHERE qs.question_id = %s AND qs.set_number = %s;
                """,
                (question_id, set_number),
            )
            row = cur.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Question set not found")
        return {
            "question_id": row[0],
            "question_number": row[1],
            "template_type": row[2],
            "title_en": row[3],
            "title_ta": row[4],
            "set_number": row[5],
            "total_sets": row[10] or 1,
            "prompt_en": row[6],
            "prompt_ta": row[7],
            "given_data": strip_given_data(row[8]),
            "answer_tables": strip_expected(row[9]),
        }
    finally:
        conn.close()


@app.post("/api/questions/{question_id}/sets/{set_number}/check")
def check_question_set(question_id: int, set_number: int, payload: CheckRequest):
    if set_number < 1 or set_number > 5:
        raise HTTPException(status_code=400, detail="set_number must be between 1 and 5")
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT q.template_type, qs.given_data, qs.answer_tables,
                       (SELECT MAX(set_number) FROM question_sets WHERE question_id = q.id) AS total_sets
                FROM question_sets qs
                JOIN questions q ON q.id = qs.question_id
                WHERE qs.question_id = %s AND qs.set_number = %s;
                """,
                (question_id, set_number),
            )
            row = cur.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Question set not found")

        template_type, given_data, answer_tables, total_sets = row
        max_set = total_sets or 1

        if template_type == "mcq":
            correct_key = str(given_data.get("mcq", {}).get("correct_key", "")).strip().lower()
            user_key = str(payload.answers.get("mcq") or "").strip().lower()
            is_right = bool(user_key) and user_key == correct_key
            return {
                "all_correct": is_right,
                "correct_count": 1 if is_right else 0,
                "total_count": 1,
                "results": {"mcq": is_right},
                "next_set": None,
                "is_last_set": True,
            }

        expected_map = extract_expected_map(answer_tables)
        results: dict[str, bool] = {}
        correct_count = 0
        for cell_id, expected_val in expected_map.items():
            user_val = parse_amount(payload.answers.get(cell_id))
            is_right = user_val is not None and user_val == expected_val
            results[cell_id] = is_right
            if is_right:
                correct_count += 1

        total_count = len(expected_map)
        all_correct = total_count > 0 and correct_count == total_count
        return {
            "all_correct": all_correct,
            "correct_count": correct_count,
            "total_count": total_count,
            "results": results,
            "next_set": set_number + 1 if (not all_correct and set_number < max_set) else None,
            "is_last_set": set_number >= max_set,
        }
    finally:
        conn.close()


@app.get("/api/questions/{question_id}/sets/{set_number}/solution")
def get_question_solution(question_id: int, set_number: int):
    if set_number < 1 or set_number > 5:
        raise HTTPException(status_code=400, detail="set_number must be between 1 and 5")
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT qs.given_data, qs.answer_tables, qs.explanation_en, qs.explanation_ta, qs.explanation_tanglish
                FROM question_sets qs
                WHERE qs.question_id = %s AND qs.set_number = %s;
                """,
                (question_id, set_number),
            )
            row = cur.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Solution not found")
        given_data, answer_tables, exp_en, exp_ta, exp_tanglish = row
        correct_key = given_data.get("mcq", {}).get("correct_key") if given_data else None
        return {
            "correct_key": correct_key,
            "answer_tables": answer_tables,
            "explanation_en": exp_en,
            "explanation_ta": exp_ta,
            "explanation_tanglish": exp_tanglish,
        }
    finally:
        conn.close()


@app.get("/api/progress")
def get_user_progress(authorization: str | None = Header(default=None)):
    user_id = get_supabase_user_id(authorization)
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT question_id, solved, current_set FROM user_progress WHERE user_id = %s;",
                (user_id,),
            )
            rows = cur.fetchall()
        return {
            str(r[0]): {"solved": bool(r[1]), "currentSet": int(r[2])}
            for r in rows
        }
    finally:
        conn.close()


@app.post("/api/progress")
def upsert_user_progress(
    payload: ProgressUpdateRequest,
    authorization: str | None = Header(default=None),
):
    user_id = get_supabase_user_id(authorization)
    conn = get_connection()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO user_progress (user_id, question_id, solved, current_set, updated_at)
                    VALUES (%s, %s, %s, %s, NOW())
                    ON CONFLICT (user_id, question_id) DO UPDATE
                    SET solved = EXCLUDED.solved OR user_progress.solved,
                        current_set = EXCLUDED.current_set,
                        updated_at = NOW();
                    """,
                    (user_id, payload.question_id, payload.solved, payload.current_set),
                )
        return {"status": "ok"}
    finally:
        conn.close()
