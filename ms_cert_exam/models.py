"""Pydantic data models for the exam simulator."""

from pydantic import BaseModel, Field


class Exam(BaseModel):
    """A Microsoft certification exam from the Learn Catalog."""

    uid: str
    title: str
    subtitle: str = ""
    display_name: str
    url: str = ""
    levels: list[str] = Field(default_factory=list)
    roles: list[str] = Field(default_factory=list)
    products: list[str] = Field(default_factory=list)
    duration_minutes: int = 0
    skills: list[str] = Field(default_factory=list)

    def __str__(self) -> str:
        parts = [f"{self.display_name}: {self.title}"]
        if self.levels:
            parts.append(f"Level: {', '.join(self.levels)}")
        if self.roles:
            parts.append(f"Roles: {', '.join(self.roles)}")
        return " | ".join(parts)


class Question(BaseModel):
    """A single multiple-choice exam question."""

    id: str
    question: str
    options: list[str]
    correct_index: int = Field(..., ge=0)
    explanation: str
    topic: str = "General"

    @property
    def correct_letter(self) -> str:
        return chr(ord("A") + self.correct_index)


class QuestionResult(BaseModel):
    """The result for a single answered question."""

    question: Question
    user_index: int | None
    is_correct: bool

    @property
    def user_letter(self) -> str:
        if self.user_index is None:
            return "—"
        return chr(ord("A") + self.user_index)


class ExamResult(BaseModel):
    """The overall result of an exam session."""

    exam_name: str
    total_questions: int
    correct_count: int
    time_taken_seconds: int
    results: list[QuestionResult]

    @property
    def score_percent(self) -> float:
        if self.total_questions == 0:
            return 0.0
        return round((self.correct_count / self.total_questions) * 100, 1)

    @property
    def passed(self) -> bool:
        # Microsoft typically requires ~700/1000 (70%)
        return self.score_percent >= 70.0
