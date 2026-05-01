# Roadmap & Upcoming Features

This document captures planned enhancements, open design decisions, and technical notes so that future implementation is fast and precise.

---

## 1. Persistent Score History (SQLite)

### Goal
Track every exam attempt over time so users can review progress, identify weak topics, and see improvement trends.

### Proposed Schema
```sql
CREATE TABLE sessions (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    exam_uid    TEXT NOT NULL,
    exam_name   TEXT NOT NULL,
    score       INTEGER NOT NULL,          -- raw correct count
    total       INTEGER NOT NULL,
    percent     REAL NOT NULL,
    passed      BOOLEAN NOT NULL,
    duration_s  INTEGER NOT NULL,
    mode        TEXT NOT NULL DEFAULT 'fallback', -- 'ai' or 'fallback'
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE answers (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id      INTEGER NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    question_id     TEXT,
    topic           TEXT,
    user_answer     TEXT,   -- e.g. 'A', 'B', null if skipped
    correct_answer  TEXT,
    is_correct      BOOLEAN NOT NULL,
    explanation     TEXT
);

CREATE INDEX idx_sessions_exam ON sessions(exam_uid);
CREATE INDEX idx_answers_session ON answers(session_id);
CREATE INDEX idx_answers_topic ON answers(topic);
```

### Data Flow
1. `exam_engine.run_exam()` already produces an `ExamResult` with a list of `QuestionResult`.
2. After `show_results()`, `main.py` should call a new `history.save_result(result, exam, mode)` function.
3. The `history` module (new file: `ms_cert_exam/history.py`) handles all DB I/O using the stdlib `sqlite3` module.

### UX Additions
- New main-menu option: **"View History"** that shows a Rich table of past sessions.
- Drill-down: selecting a session prints per-question details (same format as current results).
- Stats summary:
  - Total sessions per exam
  - Average score per exam
  - Weakest topics (topics with lowest % correct across all sessions)
  - Best streak (consecutive passes)

### Open Questions
- Where should the DB live? `~/.local/share/ms-cert-exam/history.db` (XDG) or inside the project root as `data/history.db`?
- Should we prune old sessions (e.g., keep only last 100)?
- Export to CSV/JSON for external analysis?

### Implementation Checklist (for later)
- [ ] Create `ms_cert_exam/history.py` with schema migration logic (`PRAGMA user_version`).
- [ ] Add `get_db_path()` helper respecting XDG directories (or project-local fallback).
- [ ] Integrate `history.save_result()` into `main.py` post-exam.
- [ ] Add history viewer to the CLI menu in `exam_engine.py`.
- [ ] Add `history.get_stats()` and render with Rich.
- [ ] Tests: in-memory SQLite assertions for save / retrieve / stats.

---

## 2. Configurable Time Limits

### Goal
Make exams feel more realistic by optionally enforcing a time limit per question or per exam.

### Configuration Options (`.env` or CLI flags)
```dotenv
# Global defaults
TIME_LIMIT_MODE=exam        # 'exam' | 'question' | 'off'
TIME_LIMIT_MINUTES=30       # Applies when mode = 'exam'
TIME_LIMIT_SECONDS=90       # Applies when mode = 'question'
```

### Behavior
| Mode | Description |
|------|-------------|
| `off` | No timer (current behavior). |
| `exam` | Countdown starts when the first question appears. If time expires, unanswered questions are marked skipped and the exam ends immediately. |
| `question` | Each question has its own countdown. If time expires, the question is auto-submitted as skipped and the exam advances. |

### UX Additions
- A persistent timer banner (Rich `Live` or updated header) showing remaining time.
- Color shift: green → yellow at 50% → red at 15% → flashing at 5%.
- Optional sound or terminal bell on timeout (cross-platform `print('\a')`).
- Post-results: "You finished with 4m 12s remaining" or "Time expired after 30m".

### Technical Notes
- `exam_engine.run_exam()` already tracks `time.monotonic()` for total duration.
- For per-exam mode, add a deadline timestamp at the start and check it before each question render.
- For per-question mode, spawn a lightweight background thread that sets an `Event` on timeout; the main input loop checks the event. Because `input()` is blocking, we may need:
  - A short `select`-based input reader (Unix), or
  - A simple thread + shared flag with a non-blocking prompt alternative (e.g., using `rich.prompt` with a timeout wrapper).
- **Cross-platform caution:** Windows does not support `select` on stdin easily. A threading approach with a timeout exception or periodic polling is safer.

### Open Questions
- Should time limits be configurable **per exam** (e.g., AZ-900 = 45 min, AI-102 = 100 min) based on real exam durations from the Learn API? The catalog does not currently expose exam duration, but we could hardcode a mapping for popular exams.
- Pause/resume? Probably not; real exams don't pause.

### Implementation Checklist (for later)
- [ ] Add `TimeLimitConfig` dataclass to `config.py`.
- [ ] Update `exam_engine.run_exam()` signature to accept `time_limit: TimeLimitConfig | None`.
- [ ] Implement countdown header using Rich `Live` display or periodic console updates.
- [ ] Handle timeout gracefully: force-skip remaining questions, show "TIME UP" banner.
- [ ] Add `--time-limit` CLI arg to `main.py` (optional `argparse` integration).
- [ ] Tests: mock `time.monotonic` to simulate fast-forward timeouts.

---

## 3. AI Prompt Tuning & Question Style Customization

### Goal
Give users control over the *flavor* of AI-generated questions so they can target weak areas, mimic specific Microsoft exam styles, or adjust difficulty.

### Motivation
Microsoft exams vary wildly in style:
- **Case studies** (long scenario + 4–6 follow-up questions)
- **Short-form multiple choice** (1–2 sentences)
- **Drag-and-drop / ordering** (not supported yet, but the prompt could ask for them)
- **Yes/No or multi-select** (e.g., "Choose 2 correct answers")

Allowing the user to pick a style (or letting the app infer it from the exam code) would make practice more targeted.

### Configuration Options
```dotenv
# Global style default
QUESTION_STYLE=adaptive   # 'adaptive' | 'short' | 'case-study' | 'scenario-heavy' | 'drag-drop-description'
DIFFICULTY_BIAS=hard      # 'easy' | 'medium' | 'hard' | 'exam-realistic'
FOCUS_TOPICS=             # comma-separated; e.g. "networking,identity"
AVOID_TOPICS=             # comma-separated; e.g. "pricing"
```

### Prompt Engineering Details
The current prompt in `ai_client.py` is generic. We can parameterize it:

1. **Style tokens**
   - `short` → "Each question must be 1–2 sentences. No lengthy scenarios."
   - `scenario-heavy` → "Each question must include a realistic workplace scenario (3–5 sentences) followed by a single best-answer question."
   - `case-study` → "Generate a single case study (a paragraph describing a company's architecture and requirements) followed by 3 related questions."
   - `drag-drop-description` → "Generate questions that describe a drag-and-drop or ordering task. Present the items as multiple-choice options where the correct answer is the proper sequence or grouping."

2. **Difficulty tokens**
   - `easy` → Focus on definitions and surface-level facts.
   - `hard` → Focus on edge cases, multi-step reasoning, and troubleshooting.
   - `exam-realistic` → Mix easy/medium/hard to mirror official exam item distribution.

3. **Topic constraints**
   - If `FOCUS_TOPICS` is set, append: "Prioritize questions about: {topics}."
   - If `AVOID_TOPICS` is set, append: "Avoid questions about: {topics}."

4. **Exam-specific prompt augmentation**
   - Maintain a small mapping (e.g., `AZ-104` → "Focus on Azure administration tasks: VM management, storage, networking, and RBAC.") to enrich the prompt even when the exam subtitle is vague.

### Output Parsing Challenges
- Case studies break the current assumption of 1 JSON object = 1 question.
  - Proposed shape for case-study mode:
    ```json
    {
      "case_study": "...",
      "questions": [
        {"question":"...","options":["..."],"correct_index":0,"explanation":"...","topic":"..."}
      ]
    }
    ```
- Multi-select questions (choose 2) would need a new model field: `correct_indices: list[int]` and updated UI to allow multiple answers.

### UX Additions
- Pre-exam menu: "Choose question style" (defaults to `adaptive` which picks based on exam code).
- In-history stats, show performance per style/difficulty once tracked.

### Open Questions
- Should we cache AI-generated questions per exam+style so that repeated attempts on the same exam don't cost API tokens? A simple SQLite cache table keyed by `(exam_uid, style, hash_of_prompt)` could work.
- How do we validate that the LLM actually respected the style instructions? We could add a lightweight post-parse check (e.g., `case-study` mode must contain a `case_study` key).
- Should `FOCUS_TOPICS` be pulled from the user's weakest topics in history (auto-personalization)?

### Implementation Checklist (for later)
- [ ] Refactor `_build_prompt()` to accept a `PromptConfig` dataclass.
- [ ] Add `question_style`, `difficulty_bias`, `focus_topics`, `avoid_topics` to `config.py`.
- [ ] Extend `Question` model to support `correct_indices: list[int] | None` for multi-select.
- [ ] Extend `exam_engine.py` to handle multi-select input (e.g., "AB", "ACD").
- [ ] Add prompt-templates directory or inline template strings per style.
- [ ] Add a question-cache table in SQLite (overlaps with Feature 1).
- [ ] Add pre-exam style selector in `exam_engine.py`.
- [ ] Tests: mock the AI client to return each style shape and assert parsing succeeds.

---

## Cross-Cutting Concerns

### Settings Precedence
When these features land, configuration should follow this precedence (highest to lowest):
1. CLI flags (`--time-limit`, `--style`)
2. Interactive menu choices (per-session overrides)
3. `.env` file values
4. Built-in defaults

### New Dependencies Likely Needed
| Feature | Candidate Libraries |
|---------|--------------------|
| SQLite history | stdlib `sqlite3` (no new deps) |
| Time limit UI | `rich.live.Live` (already in deps) |
| CLI args | stdlib `argparse` (no new deps) |
| XDG dirs | `platformdirs` (lightweight, optional) |

### Testing Strategy
- Keep unit tests fast by mocking HTTP and using in-memory SQLite (`:memory:`).
- Add an integration test that runs a 2-question fallback exam with simulated keyboard input using `pexpect` or a custom stdin wrapper.
