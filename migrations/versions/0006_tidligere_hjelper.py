"""Tidligere hjelper (story 3.4).

Tabellen `tidligere_hjelper` får én rad hver gang valgt hjelper går fra et oppdrag, så appen
husker hvem som har vært valgt (FR-12, FR-17, FR-18, AD-2, AD-3). `arsak` er `fjernet`,
`trakk_seg` eller `slettet` (CHECK `ck_tidligere_hjelper_arsak`). `slettet` skrives først av
FR-4 i Epic 4. Ingen unik-constraint: samme bruker kan gå fra samme oppdrag flere ganger, og
den nyeste raden gjelder. Indeksen på `bruker_id` gir «Oppdrag jeg hjelper med» (FR-18), og
indeksen på `oppdrag_id` gir `er_fjernet`, nyeste rad per oppdrag og fremmednøkkelsjekken når et
oppdrag slettes.
Ingen `ON DELETE CASCADE` (AD-2): radene slettes eksplisitt før oppdraget.

Bare et tillegg, så en tilbakerulling av koden er trygg (AD-13).

Revision ID: 0006
Revises: 0005
Opprettet: 2026-12-01
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

from app.core.db import UtcDateTime

revision: str = "0006"
down_revision: str | None = "0005"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "tidligere_hjelper",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("oppdrag_id", sa.Integer(), nullable=False),
        sa.Column("bruker_id", sa.Integer(), nullable=False),
        sa.Column("arsak", sa.String(20), nullable=False),
        sa.Column("tidspunkt", UtcDateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_tidligere_hjelper"),
        sa.CheckConstraint(
            "arsak IN ('fjernet', 'trakk_seg', 'slettet')", name=op.f("ck_tidligere_hjelper_arsak")
        ),
        sa.ForeignKeyConstraint(
            ["oppdrag_id"], ["oppdrag.id"], name="fk_tidligere_hjelper_oppdrag_id_oppdrag"
        ),
        sa.ForeignKeyConstraint(
            ["bruker_id"], ["bruker.id"], name="fk_tidligere_hjelper_bruker_id_bruker"
        ),
    )
    op.create_index("ix_tidligere_hjelper_oppdrag_id", "tidligere_hjelper", ["oppdrag_id"])
    op.create_index("ix_tidligere_hjelper_bruker_id", "tidligere_hjelper", ["bruker_id"])


def downgrade() -> None:
    op.drop_index("ix_tidligere_hjelper_bruker_id", table_name="tidligere_hjelper")
    op.drop_index("ix_tidligere_hjelper_oppdrag_id", table_name="tidligere_hjelper")
    op.drop_table("tidligere_hjelper")
