"""Client for the Microsoft Learn Catalog API."""

from __future__ import annotations

import re

import httpx

from ms_cert_exam.models import Exam
from ms_cert_exam.config import CONFIG

CATALOG_URL = "https://learn.microsoft.com/api/catalog/"


def _extract_exam_from_certification(cert: dict) -> Exam | None:
    """Try to derive an Exam object from a mergedCertification entry.

    Microsoft surfaces current exam information inside certification
    provider URLs (e.g. examUid=exam.AZ-900).
    """
    exam_uid: str | None = None
    display_name: str = ""
    for provider in cert.get("providers", []):
        url = provider.get("examUrl", "")
        match = re.search(r"examUid=exam\.([A-Z0-9-]+)", url, re.IGNORECASE)
        if match:
            display_name = match.group(1).upper()
            exam_uid = f"exam.{display_name}"
            break

    if not exam_uid:
        return None

    return Exam(
        uid=exam_uid,
        title=cert.get("title", ""),
        subtitle=cert.get("summary", "")[:200] + "…" if len(cert.get("summary", "")) > 200 else cert.get("summary", ""),
        display_name=display_name,
        url=cert.get("url", ""),
        levels=cert.get("levels", []),
        roles=cert.get("roles", []),
        products=cert.get("products", []),
        duration_minutes=cert.get("exam_duration_in_minutes", 0),
        skills=cert.get("skills", []),
    )


def fetch_exams(locale: str = "en-us") -> list[Exam]:
    """Fetch the list of Microsoft certification exams from the Learn Catalog.

    Microsoft splits exam data across two arrays in the full catalog response:
    * ``exams`` – mostly older / retired exams.
    * ``mergedCertifications`` – current certifications that embed the exam
      identifier inside provider URLs.

    This function merges both sources and deduplicates by exam UID.
    """
    params = {"locale": locale}
    with httpx.Client(timeout=CONFIG.request_timeout) as client:
        response = client.get(CATALOG_URL, params=params)
        response.raise_for_status()
        data = response.json()

    seen: set[str] = set()
    exams: list[Exam] = []

    # 1. Legacy / retired exams
    for item in data.get("exams", []):
        uid = item.get("uid", "")
        if uid in seen:
            continue
        seen.add(uid)
        exams.append(
            Exam(
                uid=uid,
                title=item.get("title", ""),
                subtitle=item.get("subtitle", ""),
                display_name=item.get("display_name", ""),
                url=item.get("url", ""),
                levels=item.get("levels", []),
                roles=item.get("roles", []),
                products=item.get("products", []),
            )
        )

    # 2. Current certifications that carry exam info
    for cert in data.get("mergedCertifications", []):
        exam = _extract_exam_from_certification(cert)
        if exam is None or exam.uid in seen:
            continue
        seen.add(exam.uid)
        exams.append(exam)

    # Sort by display_name for consistent ordering
    exams.sort(key=lambda e: e.display_name)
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
