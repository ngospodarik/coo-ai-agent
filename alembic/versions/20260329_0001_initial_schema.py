"""initial schema

Revision ID: 20260329_0001
Revises: None
Create Date: 2026-03-29 14:45:00
"""

from alembic import op
import sqlalchemy as sa


revision = "20260329_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    approval_risk_level = sa.Enum(
        "LOW",
        "MEDIUM",
        "HIGH",
        "CRITICAL",
        name="approvalrisklevel",
        native_enum=False,
    )
    approval_status = sa.Enum(
        "PENDING",
        "APPROVED",
        "REJECTED",
        "EXPIRED",
        name="approvalstatus",
        native_enum=False,
    )
    audit_event_type = sa.Enum(
        "USER_REQUEST",
        "AGENT_DECISION",
        "TOOL_CALL",
        "TOOL_RESULT",
        "APPROVAL_REQUESTED",
        "APPROVAL_RESOLVED",
        "POLICY_BLOCK",
        name="auditeventtype",
        native_enum=False,
    )
    connector_provider = sa.Enum(
        "GOOGLE",
        "SLACK",
        "TELEGRAM",
        "NOTION",
        "CUSTOM",
        name="connectorprovider",
        native_enum=False,
    )
    memory_kind = sa.Enum(
        "PROFILE",
        "PROJECT",
        "EPISODIC",
        name="memorykind",
        native_enum=False,
    )
    memory_sensitivity = sa.Enum(
        "LOW",
        "INTERNAL",
        "SENSITIVE",
        name="memorysensitivity",
        native_enum=False,
    )

    op.create_table(
        "users",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("email", sa.String(), nullable=False),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_users_email"), "users", ["email"], unique=True)

    op.create_table(
        "approvals",
        sa.Column("id", sa.String(length=64), nullable=False),
        sa.Column("user_id", sa.String(length=255), nullable=False),
        sa.Column("workspace", sa.String(length=50), nullable=False),
        sa.Column("action_type", sa.String(length=100), nullable=False),
        sa.Column("resource", sa.String(length=255), nullable=False),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.Column("payload_json", sa.Text(), nullable=False),
        sa.Column("status", approval_status, nullable=False),
        sa.Column("risk_level", approval_risk_level, nullable=False),
        sa.Column("requested_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_approvals_action_type"), "approvals", ["action_type"], unique=False)
    op.create_index(op.f("ix_approvals_status"), "approvals", ["status"], unique=False)
    op.create_index(op.f("ix_approvals_user_id"), "approvals", ["user_id"], unique=False)
    op.create_index(op.f("ix_approvals_workspace"), "approvals", ["workspace"], unique=False)

    op.create_table(
        "audit_events",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("actor_id", sa.String(length=255), nullable=False),
        sa.Column("workspace", sa.String(length=50), nullable=False),
        sa.Column("event_type", audit_event_type, nullable=False),
        sa.Column("run_id", sa.String(length=64), nullable=True),
        sa.Column("summary", sa.String(length=255), nullable=False),
        sa.Column("details_json", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_audit_events_actor_id"), "audit_events", ["actor_id"], unique=False)
    op.create_index(op.f("ix_audit_events_created_at"), "audit_events", ["created_at"], unique=False)
    op.create_index(op.f("ix_audit_events_event_type"), "audit_events", ["event_type"], unique=False)
    op.create_index(op.f("ix_audit_events_run_id"), "audit_events", ["run_id"], unique=False)
    op.create_index(op.f("ix_audit_events_workspace"), "audit_events", ["workspace"], unique=False)

    op.create_table(
        "connector_accounts",
        sa.Column("id", sa.String(length=64), nullable=False),
        sa.Column("user_id", sa.String(length=255), nullable=False),
        sa.Column("workspace", sa.String(length=50), nullable=False),
        sa.Column("provider", connector_provider, nullable=False),
        sa.Column("external_account_id", sa.String(length=255), nullable=False),
        sa.Column("scopes_json", sa.Text(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("last_synced_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_connector_accounts_is_active"),
        "connector_accounts",
        ["is_active"],
        unique=False,
    )
    op.create_index(op.f("ix_connector_accounts_provider"), "connector_accounts", ["provider"], unique=False)
    op.create_index(op.f("ix_connector_accounts_user_id"), "connector_accounts", ["user_id"], unique=False)
    op.create_index(op.f("ix_connector_accounts_workspace"), "connector_accounts", ["workspace"], unique=False)

    op.create_table(
        "memory_items",
        sa.Column("id", sa.String(length=64), nullable=False),
        sa.Column("user_id", sa.String(length=255), nullable=False),
        sa.Column("workspace", sa.String(length=50), nullable=False),
        sa.Column("kind", memory_kind, nullable=False),
        sa.Column("source", sa.String(length=100), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("summary", sa.String(length=255), nullable=False),
        sa.Column("sensitivity", memory_sensitivity, nullable=False),
        sa.Column("embedding_ref", sa.String(length=255), nullable=True),
        sa.Column("confidence", sa.Float(), nullable=False),
        sa.Column("is_pinned", sa.Boolean(), nullable=False),
        sa.Column("access_count", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_memory_items_is_pinned"), "memory_items", ["is_pinned"], unique=False)
    op.create_index(op.f("ix_memory_items_kind"), "memory_items", ["kind"], unique=False)
    op.create_index(op.f("ix_memory_items_sensitivity"), "memory_items", ["sensitivity"], unique=False)
    op.create_index(op.f("ix_memory_items_source"), "memory_items", ["source"], unique=False)
    op.create_index(op.f("ix_memory_items_user_id"), "memory_items", ["user_id"], unique=False)
    op.create_index(op.f("ix_memory_items_workspace"), "memory_items", ["workspace"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_memory_items_workspace"), table_name="memory_items")
    op.drop_index(op.f("ix_memory_items_user_id"), table_name="memory_items")
    op.drop_index(op.f("ix_memory_items_source"), table_name="memory_items")
    op.drop_index(op.f("ix_memory_items_sensitivity"), table_name="memory_items")
    op.drop_index(op.f("ix_memory_items_kind"), table_name="memory_items")
    op.drop_index(op.f("ix_memory_items_is_pinned"), table_name="memory_items")
    op.drop_table("memory_items")

    op.drop_index(op.f("ix_connector_accounts_workspace"), table_name="connector_accounts")
    op.drop_index(op.f("ix_connector_accounts_user_id"), table_name="connector_accounts")
    op.drop_index(op.f("ix_connector_accounts_provider"), table_name="connector_accounts")
    op.drop_index(op.f("ix_connector_accounts_is_active"), table_name="connector_accounts")
    op.drop_table("connector_accounts")

    op.drop_index(op.f("ix_audit_events_workspace"), table_name="audit_events")
    op.drop_index(op.f("ix_audit_events_run_id"), table_name="audit_events")
    op.drop_index(op.f("ix_audit_events_event_type"), table_name="audit_events")
    op.drop_index(op.f("ix_audit_events_created_at"), table_name="audit_events")
    op.drop_index(op.f("ix_audit_events_actor_id"), table_name="audit_events")
    op.drop_table("audit_events")

    op.drop_index(op.f("ix_approvals_workspace"), table_name="approvals")
    op.drop_index(op.f("ix_approvals_user_id"), table_name="approvals")
    op.drop_index(op.f("ix_approvals_status"), table_name="approvals")
    op.drop_index(op.f("ix_approvals_action_type"), table_name="approvals")
    op.drop_table("approvals")

    op.drop_index(op.f("ix_users_email"), table_name="users")
    op.drop_table("users")
