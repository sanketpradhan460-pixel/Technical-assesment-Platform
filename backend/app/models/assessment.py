from datetime import datetime

from sqlalchemy import (
    String,
    Text,
    Integer,
    DateTime,
    ForeignKey,
    Enum as SQLAlchemyEnum,
    CheckConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.enums import AssessmentType, AssessmentStatus


class Assessment(Base):
    __tablename__ = "assessments"

    __table_args__ = (
        CheckConstraint(
            "duration_minutes > 0",
            name="ck_assessment_duration_positive"
        ),
        CheckConstraint(
            "total_marks > 0",
            name="ck_assessment_total_marks_positive"
        ),
        CheckConstraint(
            "passing_marks >= 0 AND passing_marks <= total_marks",
            name="ck_assessment_passing_marks_valid"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    assessment_type: Mapped[AssessmentType] = mapped_column(
        SQLAlchemyEnum(AssessmentType, name="assessment_type_enum"),
        nullable=False
    )

    duration_minutes: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    total_marks: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    passing_marks: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0
    )

    status: Mapped[AssessmentStatus] = mapped_column(
        SQLAlchemyEnum(AssessmentStatus, name="assessment_status_enum"),
        nullable=False,
        default=AssessmentStatus.DRAFT
    )

    start_time: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    end_time: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    created_by: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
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

    examiner = relationship(
        "User",
        back_populates="created_assessments"
    )

    questions = relationship(
        "Question",
        back_populates="assessment",
        cascade="all, delete-orphan",
        passive_deletes=True,
        order_by="Question.display_order"
    )

    def __repr__(self):
        return f"<Assessment(id={self.id}, title='{self.title}')>"