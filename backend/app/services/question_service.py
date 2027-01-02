from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.assessment import Assessment
from app.models.question import Question
from app.models.enums import AssessmentStatus
from app.schemas.question import QuestionCreate, QuestionUpdate


class QuestionService:

    @staticmethod
    def _get_owned_assessment(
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

        if assessment.status != AssessmentStatus.DRAFT:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Questions can only be managed in draft assessments"
            )

        return assessment

    @staticmethod
    def create_question(
        db: Session,
        assessment_id: int,
        examiner_id: int,
        data: QuestionCreate
    ) -> Question:

        assessment = QuestionService._get_owned_assessment(
            db, assessment_id, examiner_id
        )

        current_marks = sum(
            question.marks for question in assessment.questions
        )

        if current_marks + data.marks > assessment.total_marks:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Question marks exceed assessment total marks"
            )

        question = Question(
            **data.model_dump(),
            assessment_id=assessment_id
        )

        db.add(question)
        db.commit()
        db.refresh(question)

        return question

    @staticmethod
    def list_questions(
        db: Session,
        assessment_id: int,
        examiner_id: int
    ) -> list[Question]:

        QuestionService._get_owned_assessment(
            db, assessment_id, examiner_id
        )

        statement = (
            select(Question)
            .where(Question.assessment_id == assessment_id)
            .order_by(Question.display_order.asc())
        )

        return list(db.scalars(statement).all())

    @staticmethod
    def get_question(
        db: Session,
        assessment_id: int,
        question_id: int,
        examiner_id: int
    ) -> Question:

        QuestionService._get_owned_assessment(
            db, assessment_id, examiner_id
        )

        statement = select(Question).where(
            Question.id == question_id,
            Question.assessment_id == assessment_id
        )

        question = db.scalar(statement)

        if question is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Question not found"
            )

        return question

    @staticmethod
    def update_question(
        db: Session,
        assessment_id: int,
        question_id: int,
        examiner_id: int,
        data: QuestionUpdate
    ) -> Question:

        assessment = QuestionService._get_owned_assessment(
            db, assessment_id, examiner_id
        )

        question = QuestionService.get_question(
            db, assessment_id, question_id, examiner_id
        )

        update_data = data.model_dump(exclude_unset=True)

        new_marks = update_data.get("marks", question.marks)

        current_marks = sum(
            item.marks for item in assessment.questions
        )

        updated_total = current_marks - question.marks + new_marks

        if updated_total > assessment.total_marks:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Updated question marks exceed assessment total marks"
            )

        for field, value in update_data.items():
            setattr(question, field, value)

        db.commit()
        db.refresh(question)

        return question

    @staticmethod
    def delete_question(
        db: Session,
        assessment_id: int,
        question_id: int,
        examiner_id: int
    ) -> None:

        question = QuestionService.get_question(
            db, assessment_id, question_id, examiner_id
        )

        db.delete(question)
        db.commit()