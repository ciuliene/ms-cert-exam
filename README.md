# Microsoft Certification Exam Simulator

A beautiful, interactive CLI tool to help you prepare for Microsoft certification exams. It pulls real exam metadata from the [Microsoft Learn Catalog API](https://learn.microsoft.com/en-us/training/support/catalog-api) and can generate realistic practice questions using the Moonshot AI (Kimi) API.

## Features

- **Real exam catalog** – Browse the complete list of Microsoft certification exams fetched live from Microsoft Learn.
- **AI-generated questions** – When `MOONSHOT_API_KEY` is configured, questions are generated on-demand for any exam you select, ensuring a fresh experience every time.
- **Fallback question bank** – Works out-of-the-box without any API key using a built-in set of general cloud/Microsoft questions.
- **Interactive CLI** – Rich terminal UI with paginated exam lists, color-coded feedback, per-question explanations, and a detailed score breakdown.
- **Search & filter** – Quickly find exams by code, title, or product during the selection flow.

## Requirements

- Python **≥ 3.13**
- [uv](https://docs.astral.sh/uv/) for dependency management and running the script
- *(Optional)* **Moonshot API Key** – for AI-generated questions (`MOONSHOT_API_KEY`)

## Installation

```bash
# Clone the repository and enter the project directory
git clone <repo-url>
cd ms-cert-exam

# Install dependencies
uv sync
```

## Configuration

Copy `.env.example` to `.env` and fill in your API key:

```bash
cp .env.example .env
```

Then edit `.env`:

```dotenv
# Required only if you want AI-generated questions
MOONSHOT_API_KEY=your-api-key-here

# Optional overrides
MOONSHOT_BASE_URL=https://api.moonshot.cn/v1
MOONSHOT_MODEL=moonshot-v1-8k
QUESTIONS_PER_EXAM=10
REQUEST_TIMEOUT=60
```

> **Tip:** You can obtain a Moonshot API key from the [Moonshot AI console](https://platform.moonshot.cn/).

## Usage

```bash
# Run the simulator
uv run main.py

# Or, if the package is installed
uv run ms-cert-exam
```

### What to expect

1. The app fetches the latest exam catalog from Microsoft Learn.
2. You browse or search the list of exams and pick one.
3. If `MOONSHOT_API_KEY` is set, the app generates custom questions for that exam via AI; otherwise it uses the built-in fallback bank.
4. Answer each multiple-choice question (A–D). You receive immediate feedback with an explanation after every question.
5. At the end you get a score summary, pass/fail status, and a breakdown of every question.

### Keyboard shortcuts during exam selection

| Key | Action |
|-----|--------|
| `1..N` | Choose exam by number |
| `n` | Next page |
| `p` | Previous page |
| `s` | Search exams by keyword |
| `q` | Quit |

## Project Structure

```
.
├── main.py                      # Entry point
├── ms_cert_exam/
│   ├── __init__.py
│   ├── models.py                # Pydantic data models
│   ├── config.py                # Settings & .env loader
│   ├── microsoft_learn.py       # Microsoft Learn Catalog API client
│   ├── ai_client.py             # Moonshot AI question generator
│   ├── fallback_questions.py    # Built-in demo questions
│   └── exam_engine.py           # Interactive CLI engine
├── pyproject.toml
├── uv.lock
└── README.md
```

## Testing

```bash
uv run python -m unittest discover tests -v
```

## Customization

- **Change the number of questions:** Set `QUESTIONS_PER_EXAM` in your `.env` file (default is `10`).
- **Use a different model:** Update `MOONSHOT_MODEL` (e.g. `moonshot-v1-32k`, `kimi-k2-6`, etc.).
- **Add more fallback questions:** Edit `ms_cert_exam/fallback_questions.py` and append to `_FALLBACK_QUESTIONS`.

## License

MIT
