from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import QuestionType, DifficultyLevel


class QuestionBase(BaseModel):
    title: str = Field(min_length=3, max_length=255)

    description: str = Field(min_length=5)

    question_type: QuestionType

    marks: int = Field(gt=0)

    difficulty: DifficultyLevel = DifficultyLevel.MEDIUM

    options: list[dict[str, Any]] | None = None

    display_order: int = Field(gt=0)


class QuestionCreate(QuestionBase):
    correct_answer: str | None = None


class QuestionUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=255)

    description: str | None = Field(default=None, min_length=5)

    question_type: QuestionType | None = None

    marks: int | None = Field(default=None, gt=0)

    difficulty: DifficultyLevel | None = None

    options: list[dict[str, Any]] | None = None

    correct_answer: str | None = None

    display_order: int | None = Field(default=None, gt=0)


class ExaminerQuestionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    assessment_id: int

    title: str
    description: str

    question_type: QuestionType
    marks: int
    difficulty: DifficultyLevel

    options: list[dict[str, Any]] | None
    correct_answer: str | None

    display_order: int

    created_at: datetime
    updated_at: datetime


class StudentQuestionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    assessment_id: int

    title: str
    description: str

    question_type: QuestionType
    marks: int
    difficulty: DifficultyLevel

    options: list[dict[str, Any]] | None

    display_order: int

    created_at: datetime