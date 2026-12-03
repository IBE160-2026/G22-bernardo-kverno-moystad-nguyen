"""Samtale og melding (story 7.1).

Tabellen `samtale` har én samtale per oppdrag og hjelper (FR-28, AD-19), sikret med unik-constrainten
`uq_samtale_oppdrag_id_hjelper_id`. Oppdragsgiveren står på oppdraget. `giver_lest_til` og
`hjelper_lest_til` er lest-status for story 7.2 (id-en til siste leste melding, NULL når ingenting er
lest), uten fremmednøkkel. Tabellen `melding` har tekst (høyst 1000 tegn), avsender, tidspunkt og en
unik `skjema_id` mot dobbel innsending (AD-2, NFR-5), som er NULL for meldinger fra «Meld interesse».
Ingen `ON DELETE CASCADE` (AD-2): meldingene slettes eksplisitt før samtalen, og samtalene før oppdraget.

Eksisterende data får samtaler, så lenkene «Skriv til …» virker også for oppdrag som fantes før:
- én samtale per rad i `interesse`, med `interesse.opprettet`, og en ikke-tom interessemelding som
  første melding fra hjelperen (`skjema_id` NULL),
- én samtale for valgt hjelper på oppdrag som ikke har den fra før, med `oppdrag.opprettet`,
- én samtale for en tidligere hjelper (fjernet eller trakk seg, `tidligere_hjelper`) som ikke har den
  fra før, med første `tidligere_hjelper.tidspunkt`.
Ingen samtale lages der oppdragsgiveren eller hjelperen har slettet kontoen (gravstein med
`slettet_tidspunkt`), fordi FR-4 sletter alle samtalene til en slettet bruker.
Spørringene er vanlig SQL som virker i både SQLite og Postgres.

Bare et tillegg, så en tilbakerulling av koden er trygg (AD-13). Nedgraderingen sletter tabellene.

Revision ID: 0010
Revises: 0009
Opprettet: 2026-12-03
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

from app.core.db import UtcDateTime

revision: str = "0010"
down_revision: str | None = "0009"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


_BEGGE_AKTIVE = (
    "JOIN bruker giver ON giver.id = o.oppdragsgiver_id AND giver.slettet_tidspunkt IS NULL "
    "JOIN bruker hjelper ON hjelper.id = {hjelper} AND hjelper.slettet_tidspunkt IS NULL "
)


def upgrade() -> None:
    op.create_table(
        "samtale",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("oppdrag_id", sa.Integer(), nullable=False),
        sa.Column("hjelper_id", sa.Integer(), nullable=False),
        sa.Column("opprettet", UtcDateTime(), nullable=False),
        sa.Column("giver_lest_til", sa.Integer(), nullable=True),
        sa.Column("hjelper_lest_til", sa.Integer(), nullable=True),
        sa.PrimaryKeyConstraint("id", name="pk_samtale"),
        sa.UniqueConstraint("oppdrag_id", "hjelper_id", name="uq_samtale_oppdrag_id_hjelper_id"),
        sa.ForeignKeyConstraint(["oppdrag_id"], ["oppdrag.id"], name="fk_samtale_oppdrag_id_oppdrag"),
        sa.ForeignKeyConstraint(["hjelper_id"], ["bruker.id"], name="fk_samtale_hjelper_id_bruker"),
    )
    op.create_index("ix_samtale_hjelper_id", "samtale", ["hjelper_id"])
    op.create_table(
        "melding",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("samtale_id", sa.Integer(), nullable=False),
        sa.Column("avsender_id", sa.Integer(), nullable=False),
        sa.Column("tekst", sa.String(1000), nullable=False),
        sa.Column("opprettet", UtcDateTime(), nullable=False),
        sa.Column("skjema_id", sa.String(64), nullable=True),
        sa.PrimaryKeyConstraint("id", name="pk_melding"),
        sa.UniqueConstraint("skjema_id", name="uq_melding_skjema_id"),
        sa.ForeignKeyConstraint(["samtale_id"], ["samtale.id"], name="fk_melding_samtale_id_samtale"),
        sa.ForeignKeyConstraint(["avsender_id"], ["bruker.id"], name="fk_melding_avsender_id_bruker"),
    )
    op.create_index("ix_melding_samtale_id", "melding", ["samtale_id"])

    # Samtaler for eksisterende data (beslutningen i spec 7.1).
    op.execute(
        "INSERT INTO samtale (oppdrag_id, hjelper_id, opprettet) "
        "SELECT i.oppdrag_id, i.bruker_id, i.opprettet FROM interesse i "
        "JOIN oppdrag o ON o.id = i.oppdrag_id "
        + _BEGGE_AKTIVE.format(hjelper="i.bruker_id")
        + "ORDER BY i.opprettet, i.id"
    )
    op.execute(
        "INSERT INTO melding (samtale_id, avsender_id, tekst, opprettet) "
        "SELECT s.id, i.bruker_id, i.melding, i.opprettet FROM interesse i "
        "JOIN samtale s ON s.oppdrag_id = i.oppdrag_id AND s.hjelper_id = i.bruker_id "
        "WHERE i.melding IS NOT NULL AND i.melding <> '' ORDER BY i.opprettet, i.id"
    )
    op.execute(
        "INSERT INTO samtale (oppdrag_id, hjelper_id, opprettet) "
        "SELECT o.id, o.valgt_hjelper_id, o.opprettet FROM oppdrag o "
        + _BEGGE_AKTIVE.format(hjelper="o.valgt_hjelper_id")
        + "WHERE o.valgt_hjelper_id IS NOT NULL AND NOT EXISTS ("
        "SELECT 1 FROM samtale s WHERE s.oppdrag_id = o.id AND s.hjelper_id = o.valgt_hjelper_id"
        ") ORDER BY o.id"
    )
    op.execute(
        "INSERT INTO samtale (oppdrag_id, hjelper_id, opprettet) "
        "SELECT t.oppdrag_id, t.bruker_id, MIN(t.tidspunkt) FROM tidligere_hjelper t "
        "JOIN oppdrag o ON o.id = t.oppdrag_id "
        + _BEGGE_AKTIVE.format(hjelper="t.bruker_id")
        + "WHERE NOT EXISTS ("
        "SELECT 1 FROM samtale s WHERE s.oppdrag_id = t.oppdrag_id AND s.hjelper_id = t.bruker_id"
        ") GROUP BY t.oppdrag_id, t.bruker_id ORDER BY MIN(t.tidspunkt), t.oppdrag_id, t.bruker_id"
    )


def downgrade() -> None:
    op.drop_index("ix_melding_samtale_id", table_name="melding")
    op.drop_table("melding")
    op.drop_index("ix_samtale_hjelper_id", table_name="samtale")
    op.drop_table("samtale")
