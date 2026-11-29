"""sequences for research codes and issued document serial numbers

Revision ID: 0004
Revises: 0003

Numbers taken from row counts collided under parallel requests.
"""

from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None

_SEQUENCES = {
    "research_project_number": ("research_projects", "code", 4),
    "issued_document_number": ("issued_documents", "serial_no", 5),
}


def upgrade() -> None:
    for sequence, (table, column, width) in _SEQUENCES.items():
        op.execute(f"CREATE SEQUENCE {sequence}")
        # Continue after the highest number already issued.
        op.execute(
            f"SELECT setval('{sequence}', highest) FROM ("
            f"SELECT max(substring({column} from '[0-9]{{{width},}}$')::int) "
            f"AS highest FROM {table}) AS existing WHERE highest IS NOT NULL"
        )


def downgrade() -> None:
    for sequence in _SEQUENCES:
        op.execute(f"DROP SEQUENCE {sequence}")
