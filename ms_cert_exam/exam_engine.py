"""Interactive exam engine with rich CLI output."""

from __future__ import annotations

import time
from typing import Callable

from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.prompt import IntPrompt, Prompt
from rich.table import Table
from rich.text import Text

from ms_cert_exam.models import Exam, ExamResult, Question, QuestionResult

console = Console()


def _clear() -> None:
    console.clear()


def _header(title: str) -> None:
    console.print(Panel.fit(f"[bold cyan]{title}[/bold cyan]", border_style="cyan"))


def select_exam(exams: list[Exam]) -> Exam:
    """Present a paginated list of exams and let the user pick one."""
    if not exams:
        console.print("[red]No exams available.[/red]")
        raise SystemExit(1)

    _clear()
    _header("Microsoft Certification Exam Simulator")
    console.print(f"[dim]Loaded {len(exams)} exams from Microsoft Learn Catalog.[/dim]\n")

    # Simple paginated listing
    page_size = 20
    page = 0
    while True:
        start = page * page_size
        end = start + page_size
        page_exams = exams[start:end]

        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("#", style="dim", width=4)
        table.add_column("Code", width=10)
        table.add_column("Title", min_width=30)
        table.add_column("Level", width=12)
        table.add_column("Products")

        for idx, exam in enumerate(page_exams, start=start + 1):
            table.add_row(
                str(idx),
                exam.display_name,
                exam.title,
                ", ".join(exam.levels) or "—",
                ", ".join(exam.products[:3]) or "—",
            )

        console.print(table)
        console.print(
            f"\n[dim]Page {page + 1} of {(len(exams) + page_size - 1) // page_size}[/dim]"
        )

        choice = Prompt.ask(
            "\nEnter exam number, n=next, p=prev, s=search, q=quit",
            default="1",
        ).strip().lower()

        if choice == "q":
            console.print("[dim]Goodbye![/dim]")
            raise SystemExit(0)

        if choice == "n":
            if end < len(exams):
                page += 1
            else:
                console.print("[yellow]Already on the last page.[/yellow]")
            continue
        if choice == "p":
            if page > 0:
                page -= 1
            else:
                console.print("[yellow]Already on the first page.[/yellow]")
            continue
        if choice == "s":
            query = Prompt.ask("Search term").strip().lower()
            filtered = [e for e in exams if query in e.display_name.lower() or query in e.title.lower() or any(query in p.lower() for p in e.products)]
            if not filtered:
                console.print("[red]No exams matched your search.[/red]")
            else:
                return select_exam(filtered)
            continue

        try:
            num = int(choice)
            if 1 <= num <= len(exams):
                return exams[num - 1]
        except ValueError:
            pass
        console.print("[red]Invalid choice. Try again.[/red]")


def run_exam(
    exam: Exam,
    questions: list[Question],
    time_limit_seconds: int | None = None,
) -> ExamResult:
    """Run an interactive exam session and return the results."""
    _clear()
    _header(f"Exam: {exam.display_name} – {exam.title}")
    console.print(f"[bold]{len(questions)} questions[/bold]  |  Good luck!\n")

    if time_limit_seconds:
        console.print(f"[yellow]Time limit: {time_limit_seconds // 60} minutes[/yellow]\n")

    Prompt.ask("[dim]Press Enter to start the exam[/dim]", default="")

    start_time = time.monotonic()
    results: list[QuestionResult] = []

    for q_idx, question in enumerate(questions, start=1):
        _clear()
        elapsed = int(time.monotonic() - start_time)

        if time_limit_seconds and elapsed >= time_limit_seconds:
            console.print("[bold red]TIME IS UP![/bold red]")
            break

        # Progress header
        progress_text = f"Question {q_idx} of {len(questions)}"
        if time_limit_seconds:
            remaining = time_limit_seconds - elapsed
            progress_text += f"  |  Time remaining: {remaining // 60}:{remaining % 60:02d}"
        console.print(Panel.fit(f"[bold]{progress_text}[/bold]", border_style="blue"))

        # Topic tag
        console.print(f"[dim]Topic:[/dim] [italic]{question.topic}[/italic]\n")

        # Question text
        console.print(f"[bold]{question.question}[/bold]\n")

        # Options
        for opt_idx, option in enumerate(question.options):
            letter = chr(ord("A") + opt_idx)
            console.print(f"  [bold]{letter}.[/bold] {option}")

        console.print()

        # Get valid answer
        valid_letters = [chr(ord("A") + i) for i in range(len(question.options))]
        valid_letters.append("q")  # quit option

        while True:
            answer = (
                Prompt.ask(
                    "Your answer (A–D, or Q to quit)",
                    choices=valid_letters,
                    show_choices=False,
                )
                .strip()
                .upper()
            )
            if answer == "Q":
                confirm = Prompt.ask(
                    "Are you sure you want to quit?",
                    choices=["y", "n"],
                    default="n",
                )
                if confirm == "y":
                    break
                continue
            break

        if answer == "Q":
            # Mark remaining as unanswered
            for remaining_q in questions[q_idx - 1 :]:
                results.append(
                    QuestionResult(
                        question=remaining_q,
                        user_index=None,
                        is_correct=False,
                    )
                )
            break

        user_index = ord(answer) - ord("A")
        is_correct = user_index == question.correct_index
        results.append(
            QuestionResult(
                question=question,
                user_index=user_index,
                is_correct=is_correct,
            )
        )

        # Immediate feedback
        if is_correct:
            console.print("\n[bold green]✓ Correct![/bold green]")
        else:
            console.print(
                f"\n[bold red]✗ Incorrect. The correct answer was {question.correct_letter}.[/bold red]"
            )
        console.print(f"[dim]{question.explanation}[/dim]\n")
        Prompt.ask("[dim]Press Enter to continue[/dim]", default="")

    total_time = int(time.monotonic() - start_time)
    correct_count = sum(1 for r in results if r.is_correct)

    return ExamResult(
        exam_name=f"{exam.display_name} – {exam.title}",
        total_questions=len(questions),
        correct_count=correct_count,
        time_taken_seconds=total_time,
        results=results,
    )


def show_results(result: ExamResult) -> None:
    """Display the final exam results in a rich formatted panel."""
    _clear()
    _header("Exam Results")

    status = "[bold green]PASSED[/bold green]" if result.passed else "[bold red]FAILED[/bold red]"
    console.print(f"\nStatus: {status}")
    console.print(f"Score: [bold]{result.correct_count}/{result.total_questions}[/bold] ({result.score_percent}%)")
    console.print(f"Time: {result.time_taken_seconds // 60}m {result.time_taken_seconds % 60}s\n")

    # Detailed breakdown
    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("#", width=4)
    table.add_column("Topic", width=20)
    table.add_column("Your Answer", width=12, justify="center")
    table.add_column("Correct", width=12, justify="center")
    table.add_column("Result", width=10, justify="center")

    for idx, r in enumerate(result.results, start=1):
        result_text = (
            "[green]✓[/green]" if r.is_correct else "[red]✗[/red]"
        )
        table.add_row(
            str(idx),
            r.question.topic,
            r.user_letter,
            r.question.correct_letter,
            result_text,
        )

    console.print(table)
    console.print("\n[dim]Tip: Review the questions you missed and revisit Microsoft Learn for those topics.[/dim]\n")
