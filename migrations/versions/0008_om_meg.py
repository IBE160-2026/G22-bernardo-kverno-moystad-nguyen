"""Legger til valgfri «om meg» på profilen (FR-21, story 4.3)."""

import sqlalchemy as sa
from alembic import op

revision = "0008"
down_revision = "0007"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("bruker", sa.Column("om_meg", sa.String(500), nullable=True))


def downgrade() -> None:
    op.drop_column("bruker", "om_meg")
