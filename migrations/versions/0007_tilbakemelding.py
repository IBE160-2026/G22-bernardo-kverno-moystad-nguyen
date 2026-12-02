"""Tilbakemelding (story 4.2).

Tabellen `tilbakemelding` får én rad når en part gir den andre parten stjerner og eventuelt en
kommentar etter et utført oppdrag (FR-20, AD-2). Unik-constrainten
`uq_tilbakemelding_oppdrag_id_giver_id` gir én tilbakemelding per giver og oppdrag, også ved
dobbel innsending og samtidige forespørsler (NFR-5). `vurdering` er 1–5 (CHECK
`ck_tilbakemelding_vurdering`), og `kommentar` er NULL når brukeren ikke skrev noe, ellers høyst
500 tegn. Indeksene på `mottaker_id` og `giver_id` gir profilen (4.3) og slettingen av konto (4.5).
Ingen `ON DELETE CASCADE` (AD-2): radene slettes eksplisitt før oppdraget.

Bare et tillegg, så en tilbakerulling av koden er trygg (AD-13).

Revision ID: 0007
Revises: 0006
Opprettet: 2026-12-02
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

from app.core.db import UtcDateTime

revision: str = "0007"
down_revision: str | None = "0006"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "tilbakemelding",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("oppdrag_id", sa.Integer(), nullable=False),
        sa.Column("giver_id", sa.Integer(), nullable=False),
        sa.Column("mottaker_id", sa.Integer(), nullable=False),
        sa.Column("vurdering", sa.Integer(), nullable=False),
        sa.Column("kommentar", sa.String(500), nullable=True),
        sa.Column("opprettet", UtcDateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_tilbakemelding"),
        sa.UniqueConstraint("oppdrag_id", "giver_id", name="uq_tilbakemelding_oppdrag_id_giver_id"),
        sa.CheckConstraint(
            "vurdering >= 1 AND vurdering <= 5", name=op.f("ck_tilbakemelding_vurdering")
        ),
        sa.ForeignKeyConstraint(
            ["oppdrag_id"], ["oppdrag.id"], name="fk_tilbakemelding_oppdrag_id_oppdrag"
        ),
        sa.ForeignKeyConstraint(
            ["giver_id"], ["bruker.id"], name="fk_tilbakemelding_giver_id_bruker"
        ),
        sa.ForeignKeyConstraint(
            ["mottaker_id"], ["bruker.id"], name="fk_tilbakemelding_mottaker_id_bruker"
        ),
    )
    op.create_index("ix_tilbakemelding_giver_id", "tilbakemelding", ["giver_id"])
    op.create_index("ix_tilbakemelding_mottaker_id", "tilbakemelding", ["mottaker_id"])


def downgrade() -> None:
    op.drop_index("ix_tilbakemelding_mottaker_id", table_name="tilbakemelding")
    op.drop_index("ix_tilbakemelding_giver_id", table_name="tilbakemelding")
    op.drop_table("tilbakemelding")
