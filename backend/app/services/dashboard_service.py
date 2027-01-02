from sqlalchemy.orm import Session

from app.schemas.dashboard import (
    StudentDashboardResponse,
    ExaminerDashboardResponse,
    ReviewerDashboardResponse,
)


class DashboardService:

    @staticmethod
    def get_student_dashboard(
        db: Session,
        user_id: int
    ) -> StudentDashboardResponse:

        # Assessment statistics will be integrated
        # after implementing assessment and submission models.

        return StudentDashboardResponse()

    @staticmethod
    def get_examiner_dashboard(
        db: Session,
        user_id: int
    ) -> ExaminerDashboardResponse:

        # Assessment creation and registration statistics
        # will be integrated in the upcoming modules.

        return ExaminerDashboardResponse()

    @staticmethod
    def get_reviewer_dashboard(
        db: Session,
        user_id: int
    ) -> ReviewerDashboardResponse:

        # Evaluation statistics will be integrated
        # after implementing submission and evaluation models.

        return ReviewerDashboardResponse()