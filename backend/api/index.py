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


# ---------------------------------------------------------------------------
# Previous Year Question Bank APIs (2022 - 2026)
# ---------------------------------------------------------------------------
class AttemptRequest(BaseModel):
    is_correct: bool = False
    selected_option: str | None = None


def try_get_user_id(authorization: str | None) -> str | None:
    if not authorization:
        return None
    try:
        return get_supabase_user_id(authorization)
    except HTTPException:
        return None


@app.get("/api/qb/summary")
def qb_summary(authorization: str | None = Header(default=None)):
    user_id = try_get_user_id(authorization)
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    COUNT(*) AS total,
                    COUNT(*) FILTER (WHERE marks = 1) AS m1,
                    COUNT(*) FILTER (WHERE marks = 2) AS m2,
                    COUNT(*) FILTER (WHERE marks = 3) AS m3,
                    COUNT(*) FILTER (WHERE marks = 5) AS m5
                FROM exam_questions;
                """
            )
            total, m1, m2, m3, m5 = cur.fetchone()

            cur.execute("SELECT DISTINCT exam_year FROM exam_questions ORDER BY exam_year DESC;")
            years = [r[0] for r in cur.fetchall()]

            cur.execute("SELECT DISTINCT chapter_name FROM exam_questions ORDER BY chapter_name;")
            chapters = [r[0] for r in cur.fetchall()]

            cur.execute(
                """
                SELECT COUNT(*) FROM (
                    SELECT repeat_group FROM exam_questions
                    WHERE repeat_group IS NOT NULL
                    GROUP BY repeat_group HAVING COUNT(*) > 1
                ) t;
                """
            )
            repeated_groups = cur.fetchone()[0]

            bookmarked_count = 0
            attempted_count = 0
            correct_count = 0
            if user_id:
                cur.execute("SELECT COUNT(*) FROM user_bookmarks WHERE user_id = %s;", (user_id,))
                bookmarked_count = cur.fetchone()[0]
                cur.execute(
                    "SELECT COUNT(*), COUNT(*) FILTER (WHERE is_correct) FROM user_qb_progress WHERE user_id = %s;",
                    (user_id,),
                )
                attempted_count, correct_count = cur.fetchone()

        return {
            "total": total,
            "marks_1": m1,
            "marks_2": m2,
            "marks_3": m3,
            "marks_5": m5,
            "repeated_groups": repeated_groups,
            "years": years,
            "chapters": chapters,
            "bookmarked_count": bookmarked_count,
            "attempted_count": attempted_count,
            "correct_count": correct_count,
        }
    finally:
        conn.close()


@app.get("/api/qb/questions")
def qb_list_questions(
    year: int | None = None,
    marks: int | None = None,
    chapter: str | None = None,
    search: str | None = None,
    repeated_only: bool = False,
    bookmarked_only: bool = False,
    authorization: str | None = Header(default=None),
):
    user_id = try_get_user_id(authorization)
    conn = get_connection()
    try:
        conditions = []
        params: list = []
        if year is not None:
            conditions.append("eq.exam_year = %s")
            params.append(year)
        if marks is not None:
            conditions.append("eq.marks = %s")
            params.append(marks)
        if chapter:
            conditions.append("eq.chapter_name = %s")
            params.append(chapter)
        if search:
            like = f"%{search.strip()}%"
            conditions.append(
                "(eq.question_en ILIKE %s OR eq.question_ta ILIKE %s OR eq.chapter_name ILIKE %s OR eq.answer_en ILIKE %s OR CAST(eq.exam_year AS TEXT) ILIKE %s)"
            )
            params.extend([like, like, like, like, like])
        if repeated_only:
            conditions.append("rc.occurrences > 1")
        if bookmarked_only:
            if not user_id:
                return []
            conditions.append("ub.user_id IS NOT NULL")

        where_sql = f"WHERE {' AND '.join(conditions)}" if conditions else ""

        query = f"""
            WITH repeat_counts AS (
                SELECT repeat_group, COUNT(*) AS occurrences, ARRAY_AGG(exam_year ORDER BY exam_year) AS years
                FROM exam_questions
                WHERE repeat_group IS NOT NULL
                GROUP BY repeat_group
            )
            SELECT
                eq.id, eq.exam_year, eq.exam_session, eq.question_number, eq.sub_part,
                eq.marks, eq.question_type, eq.chapter_name,
                eq.question_en, eq.question_ta, eq.options, eq.correct_option,
                eq.answer_en, eq.answer_ta, eq.answer_tanglish, eq.answer_tables,
                eq.source_qp_file, eq.source_qp_page, eq.source_ak_file, eq.source_ak_page,
                eq.repeat_group,
                COALESCE(rc.occurrences, 1) AS occurrences,
                COALESCE(rc.years, ARRAY[eq.exam_year]) AS appeared_years,
                (ub.user_id IS NOT NULL) AS is_bookmarked,
                COALESCE(up.is_attempted, FALSE) AS is_attempted,
                COALESCE(up.is_correct, FALSE) AS is_correct,
                up.selected_option
            FROM exam_questions eq
            LEFT JOIN repeat_counts rc ON rc.repeat_group = eq.repeat_group
            LEFT JOIN user_bookmarks ub ON ub.exam_question_id = eq.id AND ub.user_id = %s
            LEFT JOIN user_qb_progress up ON up.exam_question_id = eq.id AND up.user_id = %s
            {where_sql}
            ORDER BY eq.exam_year DESC, eq.marks ASC, eq.question_number ASC, eq.sub_part ASC;
        """

        with conn.cursor() as cur:
            cur.execute(query, [user_id or "", user_id or ""] + params)
            rows = cur.fetchall()

        return [
            {
                "id": r[0],
                "exam_year": r[1],
                "exam_session": r[2],
                "question_number": r[3],
                "sub_part": r[4],
                "marks": r[5],
                "question_type": r[6],
                "chapter_name": r[7],
                "question_en": r[8],
                "question_ta": r[9],
                "options": r[10],
                "correct_option": r[11],
                "answer_en": r[12],
                "answer_ta": r[13],
                "answer_tanglish": r[14],
                "answer_tables": r[15],
                "source_qp_file": r[16],
                "source_qp_page": r[17],
                "source_ak_file": r[18],
                "source_ak_page": r[19],
                "repeat_group": r[20],
                "occurrences": r[21],
                "appeared_years": r[22],
                "is_bookmarked": bool(r[23]),
                "is_attempted": bool(r[24]),
                "is_correct": bool(r[25]),
                "selected_option": r[26],
            }
            for r in rows
        ]
    finally:
        conn.close()


@app.get("/api/qb/repeated")
def qb_repeated_questions():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    eq.repeat_group,
                    COUNT(*) AS occurrences,
                    ARRAY_AGG(eq.exam_year ORDER BY eq.exam_year) AS years,
                    MIN(eq.marks) AS marks,
                    MIN(eq.chapter_name) AS chapter_name,
                    MIN(eq.question_en) AS question_en,
                    MIN(eq.question_ta) AS question_ta,
                    (ARRAY_AGG(eq.options ORDER BY eq.exam_year DESC))[1] AS options,
                    MIN(eq.correct_option) AS correct_option,
                    MIN(eq.answer_en) AS answer_en,
                    MIN(eq.answer_ta) AS answer_ta,
                    MIN(eq.answer_tanglish) AS answer_tanglish
                FROM exam_questions eq
                WHERE eq.repeat_group IS NOT NULL
                GROUP BY eq.repeat_group
                HAVING COUNT(*) > 1
                ORDER BY COUNT(*) DESC, MIN(eq.marks) ASC;
                """
            )
            rows = cur.fetchall()
        return [
            {
                "repeat_group": r[0],
                "occurrences": r[1],
                "years": r[2],
                "marks": r[3],
                "chapter_name": r[4],
                "question_en": r[5],
                "question_ta": r[6],
                "options": r[7],
                "correct_option": r[8],
                "answer_en": r[9],
                "answer_ta": r[10],
                "answer_tanglish": r[11],
            }
            for r in rows
        ]
    finally:
        conn.close()


@app.post("/api/qb/bookmarks/{question_id}")
def qb_toggle_bookmark(question_id: int, authorization: str | None = Header(default=None)):
    user_id = get_supabase_user_id(authorization)
    conn = get_connection()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT 1 FROM user_bookmarks WHERE user_id = %s AND exam_question_id = %s;",
                    (user_id, question_id),
                )
                exists = cur.fetchone() is not None
                if exists:
                    cur.execute(
                        "DELETE FROM user_bookmarks WHERE user_id = %s AND exam_question_id = %s;",
                        (user_id, question_id),
                    )
                    return {"bookmarked": False}
                cur.execute(
                    "INSERT INTO user_bookmarks (user_id, exam_question_id) VALUES (%s, %s);",
                    (user_id, question_id),
                )
                return {"bookmarked": True}
    finally:
        conn.close()


@app.post("/api/qb/questions/{question_id}/attempt")
def qb_record_attempt(
    question_id: int,
    payload: AttemptRequest,
    authorization: str | None = Header(default=None),
):
    user_id = get_supabase_user_id(authorization)
    conn = get_connection()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO user_qb_progress (user_id, exam_question_id, is_attempted, is_correct, selected_option, updated_at)
                    VALUES (%s, %s, TRUE, %s, %s, NOW())
                    ON CONFLICT (user_id, exam_question_id) DO UPDATE
                    SET is_attempted = TRUE,
                        is_correct = EXCLUDED.is_correct,
                        selected_option = EXCLUDED.selected_option,
                        updated_at = NOW();
                    """,
                    (user_id, question_id, payload.is_correct, payload.selected_option),
                )
        return {"status": "ok"}
    finally:
        conn.close()


@app.get("/api/qb/mock-test")
def qb_mock_test(
    year: int | None = None,
    marks: int | None = 1,
    limit: int = 10,
):
    limit = max(1, min(limit, 30))
    conn = get_connection()
    try:
        conditions = []
        params: list = []
        if year is not None:
            conditions.append("exam_year = %s")
            params.append(year)
        if marks is not None:
            conditions.append("marks = %s")
            params.append(marks)
        where_sql = f"WHERE {' AND '.join(conditions)}" if conditions else ""
        params.append(limit)
        with conn.cursor() as cur:
            cur.execute(
                f"""
                SELECT id, exam_year, exam_session, question_number, marks, question_type,
                       chapter_name, question_en, question_ta, options, correct_option,
                       answer_en, answer_ta, answer_tanglish, answer_tables
                FROM exam_questions
                {where_sql}
                ORDER BY RANDOM()
                LIMIT %s;
                """,
                params,
            )
            rows = cur.fetchall()
        return [
            {
                "id": r[0],
                "exam_year": r[1],
                "exam_session": r[2],
                "question_number": r[3],
                "marks": r[4],
                "question_type": r[5],
                "chapter_name": r[6],
                "question_en": r[7],
                "question_ta": r[8],
                "options": r[9],
                "correct_option": r[10],
                "answer_en": r[11],
                "answer_ta": r[12],
                "answer_tanglish": r[13],
                "answer_tables": r[14],
            }
            for r in rows
        ]
    finally:
        conn.close()
