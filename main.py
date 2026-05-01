"""Entry point for the Microsoft Certification Exam Simulator."""

from __future__ import annotations

import sys

from rich.console import Console
from rich.panel import Panel

from ms_cert_exam.ai_client import generate_questions
from ms_cert_exam.config import CONFIG
from ms_cert_exam.exam_engine import run_exam, select_exam, show_results
from ms_cert_exam.fallback_questions import get_fallback_questions
from ms_cert_exam.microsoft_learn import fetch_exams, search_exams

console = Console()


def _print_welcome() -> None:
    console.print(
        Panel.fit(
            "[bold cyan]Microsoft Certification Exam Simulator[/bold cyan]\n"
            "[dim]Practice exams powered by Microsoft Learn & AI[/dim]",
            border_style="cyan",
        )
    )


def main() -> int:
    _print_welcome()

    # ------------------------------------------------------------------
    # 1. Load exams
    # ------------------------------------------------------------------
    console.print("\n[dim]Loading Microsoft Learn exam catalog…[/dim]")
    try:
        exams = fetch_exams()
    except Exception as exc:
        console.print(f"[red]Failed to fetch exams: {exc}[/red]")
        return 1

    if not exams:
        console.print("[red]No exams found in catalog.[/red]")
        return 1

    # ------------------------------------------------------------------
    # 2. Select exam
    # ------------------------------------------------------------------
    try:
        exam = select_exam(exams)
    except (KeyboardInterrupt, EOFError):
        console.print("\n[dim]Goodbye![/dim]")
        return 0

    # ------------------------------------------------------------------
    # 3. Determine question source
    # ------------------------------------------------------------------
    console.print(f"\n[bold]Selected:[/bold] {exam.display_name} – {exam.title}")

    if CONFIG.ai_enabled:
        # Show a spinner because generation can take minutes on reasoning models
        with console.status(
            f"[bold green]AI generation enabled ({CONFIG.moonshot_model}). "
            f"Generating {CONFIG.questions_per_exam} questions…[/bold green]\n"
            "[dim]Large reasoning models like kimi-k2.6 can take several minutes. "
            "Press Ctrl+C to cancel and use fallback questions.[/dim]",
            spinner="dots",
        ):
            try:
                questions = generate_questions(exam, CONFIG.questions_per_exam)
            except Exception as exc:
                console.print(
                    f"\n[yellow]AI generation failed ({exc}). "
                    f"Falling back to built-in questions.[/yellow]"
                )
                questions = get_fallback_questions(CONFIG.questions_per_exam)
    else:
        console.print(
            "[yellow]MOONSHOT_API_KEY not set. Using built-in fallback questions.[/yellow]\n"
            "[dim]Set MOONSHOT_API_KEY in your .env file to enable AI-generated questions.[/dim]"
        )
        questions = get_fallback_questions(CONFIG.questions_per_exam)

    if not questions:
        console.print("[red]No questions available. Cannot start the exam.[/red]")
        return 1

    # ------------------------------------------------------------------
    # 4. Run exam
    # ------------------------------------------------------------------
    try:
        result = run_exam(exam, questions)
    except (KeyboardInterrupt, EOFError):
        console.print("\n[dim]Exam cancelled.[/dim]")
        return 0

    # ------------------------------------------------------------------
    # 5. Show results
    # ------------------------------------------------------------------
    show_results(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
