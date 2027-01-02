from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.assessment import Assessment
from app.models.enums import AssessmentStatus
from app.schemas.assessment import AssessmentCreate, AssessmentUpdate


class AssessmentService:

    @staticmethod
    def create_assessment(
        db: Session,
        examiner_id: int,
        data: AssessmentCreate
    ) -> Assessment:

        assessment = Assessment(
            **data.model_dump(),
            created_by=examiner_id,
            status=AssessmentStatus.DRAFT
        )

        db.add(assessment)
        db.commit()
        db.refresh(assessment)

        return assessment

    @staticmethod
    def get_examiner_assessment(
        db: Session,
        assessment_id: int,
        examiner_id: int
    ) -> Assessment:

        statement = select(Assessment).where(
            Assessment.id == assessment_id,
            Assessment.created_by == examiner_id
        )

        assessment = db.scalar(statement)

        if assessment is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Assessment not found"
            )

        return assessment

    @staticmethod
    def list_examiner_assessments(
        db: Session,
        examiner_id: int,
        skip: int = 0,
        limit: int = 20
    ) -> list[Assessment]:

        statement = (
            select(Assessment)
            .where(Assessment.created_by == examiner_id)
            .order_by(Assessment.created_at.desc())
            .offset(skip)
            .limit(limit)
        )

        return list(db.scalars(statement).all())

    @staticmethod
    def list_published_assessments(
        db: Session,
        skip: int = 0,
        limit: int = 20
    ) -> list[Assessment]:

        statement = (
            select(Assessment)
            .where(Assessment.status == AssessmentStatus.PUBLISHED)
            .order_by(Assessment.start_time.asc())
            .offset(skip)
            .limit(limit)
        )

        return list(db.scalars(statement).all())

    @staticmethod
    def update_assessment(
        db: Session,
        assessment_id: int,
        examiner_id: int,
        data: AssessmentUpdate
    ) -> Assessment:

        assessment = AssessmentService.get_examiner_assessment(
            db, assessment_id, examiner_id
        )

        if assessment.status != AssessmentStatus.DRAFT:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only draft assessments can be updated"
            )

        update_data = data.model_dump(exclude_unset=True)

        # Validate the final combined values, not just
        # the fields included in this partial update.
        final_total = update_data.get(
            "total_marks", assessment.total_marks
        )
        final_passing = update_data.get(
            "passing_marks", assessment.passing_marks
        )
        final_start = update_data.get(
            "start_time", assessment.start_time
        )
        final_end = update_data.get(
            "end_time", assessment.end_time
        )

        if final_passing > final_total:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Passing marks cannot exceed total marks"
            )

        if (
            final_start is not None
            and final_end is not None
            and final_start >= final_end
        ):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="End time must be later than start time"
            )

        current_question_marks = sum(
            question.marks for question in assessment.questions
        )

        if final_total < current_question_marks:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Total marks cannot be less than the sum of question marks"
            )

        for field, value in update_data.items():
            setattr(assessment, field, value)

        db.commit()
        db.refresh(assessment)

        return assessment

    @staticmethod
    def publish_assessment(
        db: Session,
        assessment_id: int,
        examiner_id: int
    ) -> Assessment:

        assessment = AssessmentService.get_examiner_assessment(
            db, assessment_id, examiner_id
        )

        if assessment.status != AssessmentStatus.DRAFT:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only draft assessments can be published"
            )

        if not assessment.questions:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="An assessment must contain at least one question"
            )

        question_marks = sum(
            question.marks for question in assessment.questions
        )

        if question_marks != assessment.total_marks:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    f"Question marks total {question_marks}, "
                    f"but assessment total is {assessment.total_marks}"
                )
            )

        if assessment.passing_marks > assessment.total_marks:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Passing marks cannot exceed total marks"
            )

        assessment.status = AssessmentStatus.PUBLISHED

        db.commit()
        db.refresh(assessment)

        return assessment

    @staticmethod
    def delete_assessment(
        db: Session,
        assessment_id: int,
        examiner_id: int
    ) -> None:

        assessment = AssessmentService.get_examiner_assessment(
            db, assessment_id, examiner_id
        )

        if assessment.status != AssessmentStatus.DRAFT:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only draft assessments can be deleted"
            )

        db.delete(assessment)
        db.commit()


    @staticmethod
    def get_published_assessment(
        db: Session,
        assessment_id: int
    ) -> Assessment:

        statement = select(Assessment).where(
            Assessment.id == assessment_id,
            Assessment.status == AssessmentStatus.PUBLISHED
        )

        assessment = db.scalar(statement)

        if assessment is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Published assessment not found"
            )

        return assessment