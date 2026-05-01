"""Moonshot AI client for generating exam questions."""

from __future__ import annotations

import concurrent.futures
import json
import random
import string
from typing import Any

from openai import OpenAI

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


def _parse_questions(raw: str | None) -> list[Question]:
    if raw is None:
        return []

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


def _generate_batch(exam: Exam, count: int, client: OpenAI) -> list[Question]:
    """Generate a single batch of questions."""
    prompt = _build_prompt(exam, count)
    completion = client.chat.completions.create(
        model=CONFIG.moonshot_model,
        messages=[
            {"role": "system", "content": "You are a helpful assistant that outputs strict JSON only."},
            {"role": "user", "content": prompt},
        ],
    )
    content = completion.choices[0].message.content
    return _parse_questions(content)


def _split_into_batches(total: int, max_batch_size: int = 4) -> list[int]:
    """Split total count into batches of at most max_batch_size."""
    batches = []
    remaining = total
    while remaining > 0:
        batch = min(remaining, max_batch_size)
        batches.append(batch)
        remaining -= batch
    return batches


def generate_questions(exam: Exam, count: int) -> list[Question]:
    """Generate exam questions using the Moonshot AI API.

    Uses parallel batches to speed up generation. Each batch requests
    a smaller number of questions concurrently."""
    if not CONFIG.ai_enabled:
        raise RuntimeError("MOONSHOT_API_KEY is not set. Cannot generate questions via AI.")

    client = OpenAI(
        api_key=CONFIG.moonshot_api_key,
        base_url=CONFIG.moonshot_base_url,
    )

    batches = _split_into_batches(count, max_batch_size=4)
    all_questions: list[Question] = []
    failed_batches = 0

    with concurrent.futures.ThreadPoolExecutor(max_workers=len(batches)) as executor:
        futures = {
            executor.submit(_generate_batch, exam, batch_size, client): batch_size
            for batch_size in batches
        }
        for future in concurrent.futures.as_completed(futures):
            batch_size = futures[future]
            try:
                questions = future.result()
                all_questions.extend(questions)
            except Exception:
                failed_batches += 1

    if failed_batches > 0:
        raise RuntimeError(
            f"{failed_batches}/{len(batches)} batch(es) failed. "
            f"Only {len(all_questions)}/{count} questions generated."
        )

    # Truncate to the requested count in case we got extras
    return all_questions[:count]
