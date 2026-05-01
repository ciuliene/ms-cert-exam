"""Client for the Microsoft Learn Catalog API."""

from __future__ import annotations

import httpx

from ms_cert_exam.models import Exam
from ms_cert_exam.config import CONFIG

CATALOG_URL = "https://learn.microsoft.com/api/catalog/"


def fetch_exams(locale: str = "en-us") -> list[Exam]:
    """Fetch the list of Microsoft certification exams from the Learn Catalog."""
    params = {"type": "exams", "locale": locale}
    with httpx.Client(timeout=CONFIG.request_timeout) as client:
        response = client.get(CATALOG_URL, params=params)
        response.raise_for_status()
        data = response.json()

    exams = []
    for item in data.get("exams", []):
        exams.append(
            Exam(
                uid=item.get("uid", ""),
                title=item.get("title", ""),
                subtitle=item.get("subtitle", ""),
                display_name=item.get("display_name", ""),
                url=item.get("url", ""),
                levels=item.get("levels", []),
                roles=item.get("roles", []),
                products=item.get("products", []),
            )
        )
    return exams


def search_exams(query: str, exams: list[Exam] | None = None) -> list[Exam]:
    """Search exams by display name, title, or product."""
    if exams is None:
        exams = fetch_exams()

    query_lower = query.lower()
    results = []
    for exam in exams:
        if (
            query_lower in exam.display_name.lower()
            or query_lower in exam.title.lower()
            or any(query_lower in p.lower() for p in exam.products)
        ):
            results.append(exam)
    return results
