from datetime import datetime
from pydantic import BaseModel, EmailStr, Field

from app.models.entities import DefectType, ReportStatus, UserRole, WorkOrderStatus


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)
    full_name: str = Field(min_length=2, max_length=120)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)


class UserOut(BaseModel):
    id: str
    email: str
    full_name: str
    role: UserRole
    company_name: str | None = None

    model_config = {"from_attributes": True}


class AuthResponse(BaseModel):
    access_token: str
    user: UserOut


class ReportOut(BaseModel):
    id: str
    code: str
    title: str
    description: str
    road_name: str
    road_class: str
    latitude: float
    longitude: float
    media_type: str
    media_url: str | None = None
    annotated_url: str | None = None
    defect_type: DefectType
    severity_score: float
    confidence: float
    detected_count: int
    status: ReportStatus
    created_at: datetime


class WorkOrderAssignRequest(BaseModel):
    report_id: str
    contractor_id: str
    instructions: str = Field(min_length=5, max_length=1000)


class WorkOrderVerifyRequest(BaseModel):
    approved: bool
    notes: str | None = None


class WorkOrderOut(BaseModel):
    id: str
    report_id: str
    report_code: str | None = None
    report_title: str | None = None
    contractor_id: str
    contractor_name: str | None = None
    status: WorkOrderStatus
    instructions: str
    before_url: str | None = None
    after_url: str | None = None
    repair_notes: str | None = None
    quality_delta_score: float | None = None
    verified_passed: bool | None = None
    assigned_at: datetime
    completed_at: datetime | None = None
    verified_at: datetime | None = None
