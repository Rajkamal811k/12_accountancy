import os
import re
import sys
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

load_dotenv(BACKEND_DIR / ".env")

from db.connection import get_connection

app = FastAPI(title="12th Accountancy API", version="0.2.0")

frontend_url = os.getenv(
    "FRONTEND_URL",
    "https://12accountancy-frontend-5qhs.vercel.app,http://localhost:5173,http://127.0.0.1:5173",
)
if frontend_url.strip() == "*":
    allowed_origins = ["*"]
else:
    allowed_origins = [
        origin.strip().rstrip("/") for origin in frontend_url.split(",") if origin.strip()
    ]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class CheckRequest(BaseModel):
    answers: dict[str, str | int | float | None]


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
                SELECT q.id, q.question_number, q.title_en, q.title_ta,
                       qs.set_number, qs.prompt_en, qs.prompt_ta,
                       qs.given_data, qs.answer_tables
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
            "title_en": row[2],
            "title_ta": row[3],
            "set_number": row[4],
            "prompt_en": row[5],
            "prompt_ta": row[6],
            "given_data": row[7],
            "answer_tables": strip_expected(row[8]),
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
                "SELECT answer_tables FROM question_sets WHERE question_id = %s AND set_number = %s;",
                (question_id, set_number),
            )
            row = cur.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Question set not found")

        expected_map = extract_expected_map(row[0])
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
            "next_set": set_number + 1 if (not all_correct and set_number < 5) else None,
            "is_last_set": set_number == 5,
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
                SELECT answer_tables, explanation_en, explanation_ta, explanation_tanglish
                FROM question_sets
                WHERE question_id = %s AND set_number = %s;
                """,
                (question_id, set_number),
            )
            row = cur.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Solution not found")
        return {
            "answer_tables": row[0],
            "explanation_en": row[1],
            "explanation_ta": row[2],
            "explanation_tanglish": row[3],
        }
    finally:
        conn.close()
