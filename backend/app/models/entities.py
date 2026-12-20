import enum
from datetime import datetime, timezone
from uuid import uuid4

from geoalchemy2 import Geometry
from sqlalchemy import Boolean, DateTime, Enum, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class UserRole(str, enum.Enum):
    CITIZEN = "CITIZEN"
    INSPECTOR = "INSPECTOR"
    DISPATCHER = "DISPATCHER"
    CONTRACTOR = "CONTRACTOR"
    ADMIN = "ADMIN"


class DefectType(str, enum.Enum):
    POTHOLE = "POTHOLE"
    CRACK_NETWORK = "CRACK_NETWORK"
    SURFACE_SUBSIDENCE = "SURFACE_SUBSIDENCE"
    RUTTING = "RUTTING"


class ReportStatus(str, enum.Enum):
    SUBMITTED = "SUBMITTED"
    ANALYZED = "ANALYZED"
    DISPATCHED = "DISPATCHED"
    IN_REPAIR = "IN_REPAIR"
    VERIFIED = "VERIFIED"
    REWORK_REQUIRED = "REWORK_REQUIRED"


class WorkOrderStatus(str, enum.Enum):
    ASSIGNED = "ASSIGNED"
    IN_PROGRESS = "IN_PROGRESS"
    REPAIRED = "REPAIRED"
    VERIFIED = "VERIFIED"
    REWORK_REQUIRED = "REWORK_REQUIRED"


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    full_name: Mapped[str] = mapped_column(String(120))
    role: Mapped[UserRole] = mapped_column(Enum(UserRole), default=UserRole.CITIZEN)
    company_name: Mapped[str | None] = mapped_column(String(160), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )


class RoadReport(Base):
    __tablename__ = "road_reports"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    code: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(180))
    description: Mapped[str] = mapped_column(Text)
    road_name: Mapped[str] = mapped_column(String(180))
    road_class: Mapped[str] = mapped_column(String(40), default="ARTERIAL")
    latitude: Mapped[float] = mapped_column(Float)
    longitude: Mapped[float] = mapped_column(Float)
    location: Mapped[object] = mapped_column(Geometry("POINT", srid=4326), nullable=True)
    media_key: Mapped[str] = mapped_column(String(255))
    annotated_key: Mapped[str | None] = mapped_column(String(255), nullable=True)
    media_type: Mapped[str] = mapped_column(String(20), default="IMAGE")
    defect_type: Mapped[DefectType] = mapped_column(Enum(DefectType), default=DefectType.POTHOLE)
    severity_score: Mapped[float] = mapped_column(Float, default=0.0)
    confidence: Mapped[float] = mapped_column(Float, default=0.0)
    detected_count: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[ReportStatus] = mapped_column(Enum(ReportStatus), default=ReportStatus.SUBMITTED)
    reporter_id: Mapped[str | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    work_orders: Mapped[list["RepairWorkOrder"]] = relationship(
        back_populates="report", cascade="all, delete-orphan"
    )


class RepairWorkOrder(Base):
    __tablename__ = "repair_work_orders"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    report_id: Mapped[str] = mapped_column(ForeignKey("road_reports.id"), index=True)
    contractor_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    assigned_by_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    status: Mapped[WorkOrderStatus] = mapped_column(
        Enum(WorkOrderStatus), default=WorkOrderStatus.ASSIGNED
    )
    instructions: Mapped[str] = mapped_column(Text)
    after_media_key: Mapped[str | None] = mapped_column(String(255), nullable=True)
    repair_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    quality_delta_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    verified_passed: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    assigned_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    report: Mapped[RoadReport] = relationship(back_populates="work_orders")
    contractor: Mapped[User] = relationship(foreign_keys=[contractor_id])
