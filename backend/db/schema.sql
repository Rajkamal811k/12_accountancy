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

