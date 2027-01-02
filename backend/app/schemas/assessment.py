from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.enums import AssessmentType, AssessmentStatus


class AssessmentBase(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    description: str | None = None

    assessment_type: AssessmentType

    duration_minutes: int = Field(gt=0)
    total_marks: int = Field(gt=0)
    passing_marks: int = Field(ge=0)

    start_time: datetime | None = None
    end_time: datetime | None = None

    @model_validator(mode="after")
    def validate_assessment(self):
        if self.passing_marks > self.total_marks:
            raise ValueError(
                "Passing marks cannot exceed total marks"
            )

        if (
            self.start_time is not None
            and self.end_time is not None
            and self.start_time >= self.end_time
        ):
            raise ValueError(
                "End time must be later than start time"
            )

        return self


class AssessmentCreate(AssessmentBase):
    pass


class AssessmentUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=200)
    description: str | None = None

    assessment_type: AssessmentType | None = None

    duration_minutes: int | None = Field(default=None, gt=0)
    total_marks: int | None = Field(default=None, gt=0)
    passing_marks: int | None = Field(default=None, ge=0)

    start_time: datetime | None = None
    end_time: datetime | None = None


class AssessmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None

    assessment_type: AssessmentType

    duration_minutes: int
    total_marks: int
    passing_marks: int

    status: AssessmentStatus

    start_time: datetime | None
    end_time: datetime | None

    created_by: int
    created_at: datetime
    updated_at: datetime

from app.schemas.question import StudentQuestionResponse


class StudentAssessmentDetailResponse(AssessmentResponse):
    questions: list[StudentQuestionResponse] = Field(default_factory=list)