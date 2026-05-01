"""Moonshot AI client for generating exam questions."""

from __future__ import annotations

import json
import random
import string
from typing import Any

import httpx

from ms_cert_exam.models import Exam, Question
from ms_cert_exam.config import CONFIG


def _generate_question_id() -> str:
    return "".join(random.choices(string.ascii_lowercase + string.digits, k=8))


def _build_prompt(exam: Exam, count: int) -> str:
    return (
        f"You are an expert Microsoft certification exam author. "
        f"Generate {count} realistic multiple-choice questions for the "
        f"Microsoft exam **{exam.display_name} – {exam.title}**.\n\n"
        f"Exam description: {exam.subtitle or 'No description provided.'}\n"
        f"Related products: {', '.join(exam.products) or 'Microsoft Azure / Microsoft 365'}.\n\n"
        f"Requirements:\n"
        f"- Each question must have exactly 4 answer options (A, B, C, D).\n"
        f"- Only one option is correct.\n"
        f"- Questions should reflect real exam difficulty and style.\n"
        f"- Include a brief explanation for the correct answer.\n"
        f"- Tag each question with a relevant topic area.\n\n"
        f"Respond with **only** a valid JSON array. Do not include markdown code fences. "
        f"Use this exact shape for every object:\n"
        f'[{{"question":"...","options":["...","...","...","..."],'
        f'"correct_index":0,"explanation":"...","topic":"..."}}, ...]\n'
    )


def _parse_questions(raw: str) -> list[Question]:
    # Sometimes the model wraps JSON in markdown code blocks; strip those.
    text = raw.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        # Remove first and last fence lines
        if lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].startswith("```"):
            lines = lines[:-1]
        text = "\n".join(lines).strip()

    data: list[dict[str, Any]] = json.loads(text)
    questions = []
    for item in data:
        options = item.get("options", [])
        correct = item.get("correct_index", 0)
        # Sanity-check bounds
        if not isinstance(options, list) or len(options) != 4:
            continue
        if not (0 <= correct < len(options)):
            correct = 0
        questions.append(
            Question(
                id=_generate_question_id(),
                question=item.get("question", ""),
                options=options,
                correct_index=correct,
                explanation=item.get("explanation", ""),
                topic=item.get("topic", "General"),
            )
        )
    return questions


def generate_questions(exam: Exam, count: int) -> list[Question]:
    """Generate exam questions using the Moonshot AI API."""
    if not CONFIG.ai_enabled:
        raise RuntimeError("MOONSHOT_API_KEY is not set. Cannot generate questions via AI.")

    prompt = _build_prompt(exam, count)
    payload = {
        "model": CONFIG.moonshot_model,
        "messages": [
            {"role": "system", "content": "You are a helpful assistant that outputs strict JSON only."},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.7,
    }

    with httpx.Client(timeout=CONFIG.request_timeout) as client:
        response = client.post(
            f"{CONFIG.moonshot_base_url}/chat/completions",
            headers={
                "Authorization": f"Bearer {CONFIG.moonshot_api_key}",
                "Content-Type": "application/json",
            },
            json=payload,
        )
        response.raise_for_status()
        data = response.json()

    content = data["choices"][0]["message"]["content"]
    return _parse_questions(content)
