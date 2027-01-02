from datetime import datetime
from pydantic import BaseModel, ConfigDict


# -------------------------------
# Student Dashboard Schemas
# -------------------------------

class StudentDashboardResponse(BaseModel):
    total_assessments: int = 0
    completed_assessments: int = 0
    upcoming_assessments: int = 0
    average_score: float = 0.0
    recent_activity: list[dict] = []


# -------------------------------
# Examiner Dashboard Schemas
# -------------------------------

class ExaminerDashboardResponse(BaseModel):
    total_assessments_created: int = 0
    active_assessments: int = 0
    total_registered_students: int = 0
    pending_reviews: int = 0


# -------------------------------
# Reviewer Dashboard Schemas
# -------------------------------

class ReviewerDashboardResponse(BaseModel):
    pending_evaluations: int = 0
    completed_evaluations: int = 0
    total_evaluations: int = 0
    recent_activity: list[dict] = []