"""account approval, role assignments and email outbox

Revision ID: 0002
Revises: 0001

Existing accounts keep their access: their single role becomes an assignment.
DEPARTMENT_HEAD is not a blueprint role and maps to DEPARTMENT_COORDINATOR.
"""

import sqlalchemy as sa
from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None

ROLES = (
    "'SUPER_ADMIN', 'RESEARCH_ADMINISTRATOR', 'DEPARTMENT_COORDINATOR', "
    "'FACULTY', 'RESEARCH_OFFICE_STAFF'"
)
TO_NEW_ROLE = """CASE {column}
    WHEN 'TEACHER' THEN 'FACULTY'
    WHEN 'COORDINATOR' THEN 'DEPARTMENT_COORDINATOR'
    WHEN 'DEPARTMENT_HEAD' THEN 'DEPARTMENT_COORDINATOR'
    ELSE {column} END"""


def _timestamp(name: str, *, nullable: bool = False, now: bool = True) -> sa.Column:
    return sa.Column(
        name,
        sa.DateTime(timezone=True),
        server_default=sa.func.now() if now else None,
        nullable=nullable,
    )


def upgrade() -> None:
    op.create_table(
        "role_assignments",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("role", sa.String(32), nullable=False),
        sa.Column("granted_by", sa.Uuid(), nullable=True),
        _timestamp("granted_at"),
        _timestamp("revoked_at", nullable=True, now=False),
        sa.CheckConstraint(
            f"role IN ({ROLES})", name=op.f("ck_role_assignments_role_valid")
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name=op.f("fk_role_assignments_user_id_users"),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_role_assignments")),
    )
    op.create_index(
        op.f("ix_role_assignments_user_id"), "role_assignments", ["user_id"]
    )
    op.create_index(
        "uq_role_assignments_active",
        "role_assignments",
        ["user_id", "role"],
        unique=True,
        postgresql_where=sa.text("revoked_at IS NULL"),
    )
    op.execute(
        "INSERT INTO role_assignments (id, user_id, role) "
        f"SELECT gen_random_uuid(), id, {TO_NEW_ROLE.format(column='role::text')} "
        "FROM users"
    )

    # users: free the enum types so statuses and roles can evolve.
    op.add_column("users", sa.Column("proposed_role", sa.String(32), nullable=True))
    op.execute(
        f"UPDATE users SET proposed_role = {TO_NEW_ROLE.format(column='role::text')}"
    )
    op.alter_column("users", "proposed_role", nullable=False)
    op.drop_column("users", "role")
    op.alter_column(
        "users",
        "status",
        type_=sa.String(24),
        postgresql_using=(
            "CASE status::text WHEN 'DISABLED' THEN 'SUSPENDED' ELSE status::text END"
        ),
    )
    op.create_check_constraint(
        op.f("ck_users_status_valid"),
        "users",
        "status IN ('PENDING_APPROVAL', 'ACTIVE', 'REJECTED', 'SUSPENDED')",
    )
    op.create_index(
        op.f("ix_users_status_created_at_id"), "users", ["status", "created_at", "id"]
    )

    op.alter_column(
        "teacher_invitations",
        "role",
        new_column_name="proposed_role",
        type_=sa.String(32),
        postgresql_using="role::text",
    )
    op.execute(
        "UPDATE teacher_invitations SET proposed_role = "
        + TO_NEW_ROLE.format(column="proposed_role")
    )
    op.create_check_constraint(
        op.f("ck_teacher_invitations_proposed_role_valid"),
        "teacher_invitations",
        f"proposed_role IN ({ROLES})",
    )
    op.execute("DROP TYPE user_role")
    op.execute("DROP TYPE user_status")

    op.create_table(
        "email_outbox",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("status", sa.String(16), nullable=False),
        sa.Column("payload", sa.Text(), nullable=True),
        sa.Column("attempts", sa.Integer(), nullable=False),
        _timestamp("next_attempt_at"),
        _timestamp("expires_at", nullable=True, now=False),
        sa.Column("last_error", sa.String(80), nullable=True),
        _timestamp("created_at"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_email_outbox")),
    )
    op.create_index(
        "ix_email_outbox_due",
        "email_outbox",
        ["next_attempt_at"],
        postgresql_where=sa.text("status = 'PENDING'"),
    )


def downgrade() -> None:
    """Lossy: only one role per account fits the old schema, and accounts that
    were never approved come back as disabled."""
    op.drop_table("email_outbox")

    op.execute(
        "CREATE TYPE user_role AS ENUM "
        "('SUPER_ADMIN', 'DEPARTMENT_HEAD', 'COORDINATOR', 'TEACHER')"
    )
    op.execute("CREATE TYPE user_status AS ENUM ('ACTIVE', 'DISABLED')")
    to_old = """(CASE {column}
        WHEN 'SUPER_ADMIN' THEN 'SUPER_ADMIN'
        WHEN 'DEPARTMENT_COORDINATOR' THEN 'COORDINATOR'
        ELSE 'TEACHER' END)::user_role"""

    op.drop_constraint(
        op.f("ck_teacher_invitations_proposed_role_valid"), "teacher_invitations"
    )
    op.alter_column(
        "teacher_invitations",
        "proposed_role",
        new_column_name="role",
        type_=sa.Enum(name="user_role", create_type=False),
        postgresql_using=to_old.format(column="proposed_role"),
    )

    op.drop_index(op.f("ix_users_status_created_at_id"), table_name="users")
    op.drop_constraint(op.f("ck_users_status_valid"), "users")
    op.execute(
        "ALTER TABLE users ALTER COLUMN status TYPE user_status USING "
        "(CASE status WHEN 'ACTIVE' THEN 'ACTIVE' ELSE 'DISABLED' END)::user_status"
    )
    op.execute("ALTER TABLE users ADD COLUMN role user_role")
    op.execute(f"UPDATE users SET role = {to_old.format(column='proposed_role')}")
    op.execute(
        "UPDATE users SET role = 'SUPER_ADMIN' WHERE id IN (SELECT user_id FROM "
        "role_assignments WHERE role = 'SUPER_ADMIN' AND revoked_at IS NULL)"
    )
    op.alter_column("users", "role", nullable=False)
    op.drop_column("users", "proposed_role")
    op.drop_table("role_assignments")
