from datetime import datetime
from typing import Any

from sqlalchemy import (
    String,
    Text,
    Integer,
    DateTime,
    ForeignKey,
    JSON,
    Enum as SQLAlchemyEnum,
    CheckConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.enums import QuestionType, DifficultyLevel


class Question(Base):
    __tablename__ = "questions"

    __table_args__ = (
        CheckConstraint(
            "marks > 0",
            name="ck_question_marks_positive"
        ),
        CheckConstraint(
            "display_order > 0",
            name="ck_question_display_order_positive"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    assessment_id: Mapped[int] = mapped_column(
        ForeignKey("assessments.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    description: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    question_type: Mapped[QuestionType] = mapped_column(
        SQLAlchemyEnum(QuestionType, name="question_type_enum"),
        nullable=False
    )

    marks: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    difficulty: Mapped[DifficultyLevel] = mapped_column(
        SQLAlchemyEnum(DifficultyLevel, name="difficulty_level_enum"),
        nullable=False,
        default=DifficultyLevel.MEDIUM
    )

    options: Mapped[list[dict[str, Any]] | None] = mapped_column(
        JSON,
        nullable=True
    )

    correct_answer: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    display_order: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    assessment = relationship(
        "Assessment",
        back_populates="questions"
    )

    def __repr__(self):
        return f"<Question(id={self.id}, title='{self.title}')>"