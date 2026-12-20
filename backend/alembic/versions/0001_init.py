"""Initial RoadWatch PostGIS schema."""

from alembic import op
import sqlalchemy as sa
import geoalchemy2

revision = "0001_init"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS postgis")
    op.create_table(
        "users",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("full_name", sa.String(120), nullable=False),
        sa.Column(
            "role",
            sa.Enum("CITIZEN", "INSPECTOR", "DISPATCHER", "CONTRACTOR", "ADMIN", name="userrole"),
            nullable=False,
        ),
        sa.Column("company_name", sa.String(160), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_table(
        "road_reports",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("code", sa.String(32), nullable=False, unique=True),
        sa.Column("title", sa.String(180), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("road_name", sa.String(180), nullable=False),
        sa.Column("road_class", sa.String(40), nullable=False),
        sa.Column("latitude", sa.Float(), nullable=False),
        sa.Column("longitude", sa.Float(), nullable=False),
        sa.Column("location", geoalchemy2.Geometry(geometry_type="POINT", srid=4326), nullable=True),
        sa.Column("media_key", sa.String(255), nullable=False),
        sa.Column("annotated_key", sa.String(255), nullable=True),
        sa.Column("media_type", sa.String(20), nullable=False),
        sa.Column(
            "defect_type",
            sa.Enum("POTHOLE", "CRACK_NETWORK", "SURFACE_SUBSIDENCE", "RUTTING", name="defecttype"),
            nullable=False,
        ),
        sa.Column("severity_score", sa.Float(), nullable=False),
        sa.Column("confidence", sa.Float(), nullable=False),
        sa.Column("detected_count", sa.Integer(), nullable=False),
        sa.Column(
            "status",
            sa.Enum(
                "SUBMITTED",
                "ANALYZED",
                "DISPATCHED",
                "IN_REPAIR",
                "VERIFIED",
                "REWORK_REQUIRED",
                name="reportstatus",
            ),
            nullable=False,
        ),
        sa.Column("reporter_id", sa.String(36), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_table(
        "repair_work_orders",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("report_id", sa.String(36), sa.ForeignKey("road_reports.id"), nullable=False),
        sa.Column("contractor_id", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("assigned_by_id", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column(
            "status",
            sa.Enum(
                "ASSIGNED",
                "IN_PROGRESS",
                "REPAIRED",
                "VERIFIED",
                "REWORK_REQUIRED",
                name="workorderstatus",
            ),
            nullable=False,
        ),
        sa.Column("instructions", sa.Text(), nullable=False),
        sa.Column("after_media_key", sa.String(255), nullable=True),
        sa.Column("repair_notes", sa.Text(), nullable=True),
        sa.Column("quality_delta_score", sa.Float(), nullable=True),
        sa.Column("verified_passed", sa.Boolean(), nullable=True),
        sa.Column("assigned_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("verified_at", sa.DateTime(timezone=True), nullable=True),
    )


def downgrade() -> None:
    op.drop_table("repair_work_orders")
    op.drop_table("road_reports")
    op.drop_table("users")
