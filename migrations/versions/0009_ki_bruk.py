"""Registrerer tidspunkt for KI-kvoten (AD-12, story 5.1)."""

import sqlalchemy as sa
from alembic import op

revision = "0009"
down_revision = "0008"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "ki_bruk",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "bruker_id", sa.Integer(), sa.ForeignKey("bruker.id"), nullable=False
        ),
        sa.Column("tidspunkt", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_ki_bruk_bruker_tid", "ki_bruk", ["bruker_id", "tidspunkt"])
    op.create_index("ix_ki_bruk_tidspunkt", "ki_bruk", ["tidspunkt"])


def downgrade() -> None:
    op.drop_table("ki_bruk")
