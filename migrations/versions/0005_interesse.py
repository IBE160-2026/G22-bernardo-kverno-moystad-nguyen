"""Interesse (story 3.1).

Tabellen `interesse` med én rad per bruker og oppdrag (FR-12, FR-13). Unik-constrainten
`uq_interesse_oppdrag_id_bruker_id` stopper dobbel innsending og to faner (AD-2,
NFR-5). `melding` er valgfri, høyst 500 tegn (AD-10). Indeksen på `bruker_id` gir
«Oppdrag jeg hjelper med» (FR-18). Ingen `ON DELETE CASCADE` (AD-2): radene slettes
eksplisitt før oppdraget. `tidligere_hjelper` kommer i en egen migrering i story 3.4.

Bare et tillegg, så en tilbakerulling av koden er trygg (AD-13).

Revision ID: 0005
Revises: 0004
Opprettet: 2026-11-28
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

from app.core.db import UtcDateTime

revision: str = "0005"
down_revision: str | None = "0004"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "interesse",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("oppdrag_id", sa.Integer(), nullable=False),
        sa.Column("bruker_id", sa.Integer(), nullable=False),
        sa.Column("melding", sa.String(500), nullable=True),
        sa.Column("opprettet", UtcDateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_interesse"),
        sa.UniqueConstraint("oppdrag_id", "bruker_id", name="uq_interesse_oppdrag_id_bruker_id"),
        sa.ForeignKeyConstraint(
            ["oppdrag_id"], ["oppdrag.id"], name="fk_interesse_oppdrag_id_oppdrag"
        ),
        sa.ForeignKeyConstraint(["bruker_id"], ["bruker.id"], name="fk_interesse_bruker_id_bruker"),
    )
    op.create_index("ix_interesse_bruker_id", "interesse", ["bruker_id"])


def downgrade() -> None:
    op.drop_index("ix_interesse_bruker_id", table_name="interesse")
    op.drop_table("interesse")
