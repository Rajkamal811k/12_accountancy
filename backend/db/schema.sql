CREATE TABLE IF NOT EXISTS chapters (
    id SERIAL PRIMARY KEY,
    number INTEGER NOT NULL UNIQUE,
    title_en TEXT NOT NULL,
    title_ta TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS questions (
    id SERIAL PRIMARY KEY,
    chapter_id INTEGER NOT NULL REFERENCES chapters(id) ON DELETE CASCADE,
    question_number INTEGER NOT NULL,
    template_type TEXT NOT NULL,
    title_en TEXT NOT NULL,
    title_ta TEXT NOT NULL,
    sort_order INTEGER NOT NULL,
    UNIQUE (chapter_id, question_number)
);

CREATE TABLE IF NOT EXISTS question_sets (
    id SERIAL PRIMARY KEY,
    question_id INTEGER NOT NULL REFERENCES questions(id) ON DELETE CASCADE,
    set_number INTEGER NOT NULL CHECK (set_number BETWEEN 1 AND 5),
    prompt_en TEXT NOT NULL,
    prompt_ta TEXT NOT NULL,
    given_data JSONB NOT NULL,
    answer_tables JSONB NOT NULL,
    explanation_en TEXT NOT NULL,
    explanation_ta TEXT NOT NULL,
    explanation_tanglish TEXT NOT NULL,
    UNIQUE (question_id, set_number)
);

CREATE INDEX IF NOT EXISTS idx_questions_chapter ON questions(chapter_id, sort_order);
CREATE INDEX IF NOT EXISTS idx_question_sets_qid_set ON question_sets(question_id, set_number);

CREATE TABLE IF NOT EXISTS user_progress (
    user_id TEXT NOT NULL,
    question_id INTEGER NOT NULL REFERENCES questions(id) ON DELETE CASCADE,
    solved BOOLEAN NOT NULL DEFAULT FALSE,
    current_set INTEGER NOT NULL DEFAULT 1,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (user_id, question_id)
);

CREATE TABLE IF NOT EXISTS exam_questions (
    id SERIAL PRIMARY KEY,
    exam_year INTEGER NOT NULL,
    exam_session TEXT NOT NULL,
    question_number INTEGER NOT NULL,
    sub_part TEXT NOT NULL DEFAULT '',
    marks INTEGER NOT NULL,
    question_type TEXT NOT NULL,
    chapter_name TEXT NOT NULL DEFAULT 'General',
    question_en TEXT NOT NULL,
    question_ta TEXT NOT NULL DEFAULT '',
    options JSONB,
    correct_option TEXT,
    answer_en TEXT NOT NULL DEFAULT 'Answer not available',
    answer_ta TEXT NOT NULL DEFAULT '',
    answer_tanglish TEXT NOT NULL DEFAULT '',
    answer_tables JSONB NOT NULL DEFAULT '[]'::jsonb,
    source_qp_file TEXT NOT NULL,
    source_qp_page INTEGER,
    source_ak_file TEXT,
    source_ak_page INTEGER,
    repeat_group TEXT,
    UNIQUE (exam_year, question_number, sub_part)
);

CREATE INDEX IF NOT EXISTS idx_exam_q_year_marks ON exam_questions(exam_year, marks, question_number);
CREATE INDEX IF NOT EXISTS idx_exam_q_repeat ON exam_questions(repeat_group);

CREATE TABLE IF NOT EXISTS user_bookmarks (
    user_id TEXT NOT NULL,
    exam_question_id INTEGER NOT NULL REFERENCES exam_questions(id) ON DELETE CASCADE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (user_id, exam_question_id)
);

CREATE TABLE IF NOT EXISTS user_qb_progress (
    user_id TEXT NOT NULL,
    exam_question_id INTEGER NOT NULL REFERENCES exam_questions(id) ON DELETE CASCADE,
    is_attempted BOOLEAN NOT NULL DEFAULT TRUE,
    is_correct BOOLEAN NOT NULL DEFAULT FALSE,
    selected_option TEXT,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (user_id, exam_question_id)
);

