"""add follow ups table

Revision ID: 20260329_0002
Revises: 20260329_0001
Create Date: 2026-03-29 17:20:00
"""

from alembic import op
import sqlalchemy as sa


revision = "20260329_0002"
down_revision = "20260329_0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    follow_up_status = sa.Enum(
        "NEW",
        "IN_PROGRESS",
        "DONE",
        "SNOOZED",
        name="followupstatus",
        native_enum=False,
    )
    follow_up_priority = sa.Enum(
        "LOW",
        "NORMAL",
        "HIGH",
        name="followuppriority",
        native_enum=False,
    )
    follow_up_source = sa.Enum(
        "DAILY_BRIEF",
        "MEETING_PREP",
        "MANUAL",
        name="followupsource",
        native_enum=False,
    )

    op.create_table(
        "follow_ups",
        sa.Column("id", sa.String(length=64), nullable=False),
        sa.Column("user_id", sa.String(length=255), nullable=False),
        sa.Column("workspace", sa.String(length=50), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("details", sa.Text(), nullable=False),
        sa.Column("status", follow_up_status, nullable=False),
        sa.Column("priority", follow_up_priority, nullable=False),
        sa.Column("source", follow_up_source, nullable=False),
        sa.Column("source_run_id", sa.String(length=64), nullable=True),
        sa.Column("source_label", sa.String(length=255), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_follow_ups_priority"), "follow_ups", ["priority"], unique=False)
    op.create_index(op.f("ix_follow_ups_source"), "follow_ups", ["source"], unique=False)
    op.create_index(op.f("ix_follow_ups_source_run_id"), "follow_ups", ["source_run_id"], unique=False)
    op.create_index(op.f("ix_follow_ups_status"), "follow_ups", ["status"], unique=False)
    op.create_index(op.f("ix_follow_ups_user_id"), "follow_ups", ["user_id"], unique=False)
    op.create_index(op.f("ix_follow_ups_workspace"), "follow_ups", ["workspace"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_follow_ups_workspace"), table_name="follow_ups")
    op.drop_index(op.f("ix_follow_ups_user_id"), table_name="follow_ups")
    op.drop_index(op.f("ix_follow_ups_status"), table_name="follow_ups")
    op.drop_index(op.f("ix_follow_ups_source_run_id"), table_name="follow_ups")
    op.drop_index(op.f("ix_follow_ups_source"), table_name="follow_ups")
    op.drop_index(op.f("ix_follow_ups_priority"), table_name="follow_ups")
    op.drop_table("follow_ups")
