"""trusted device browser and email delivery status columns

Revision ID: 0005
Revises: 0004
"""

import sqlalchemy as sa
from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("trusted_devices", sa.Column("user_agent", sa.String(400)))
    op.add_column("email_outbox", sa.Column("recipient", sa.String(320)))
    op.add_column("email_outbox", sa.Column("subject", sa.String(200)))


def downgrade() -> None:
    op.drop_column("email_outbox", "subject")
    op.drop_column("email_outbox", "recipient")
    op.drop_column("trusted_devices", "user_agent")
