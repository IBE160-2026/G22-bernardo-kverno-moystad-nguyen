"""Migreringen og databasen mot SQLite og Postgres (AD-9, AD-13, AR-4).

I CI kjører de samme testene mot en Postgres-container (`TEST_DATABASE_URL`).
"""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

import pytest
from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.runtime.migration import MigrationContext
from alembic.script import ScriptDirectory
from sqlalchemy import Connection, bindparam, event, func, inspect, select, text
from sqlalchemy.exc import IntegrityError, OperationalError
from sqlalchemy.orm import Session
from sqlalchemy.pool import NullPool

import app.identity.models  # noqa: F401  (registrerer tabellene i metadataen)
import app.oppdrag.models  # noqa: F401
from app.core.db import Base, UtcDateTime, lag_motor
from app.core.postnummer import les_tsv, postnummer_tabell
from app.identity.models import Bruker
from app.oppdrag.models import Oppdrag

from ..conftest import alembic_config


def test_ett_alembic_hode() -> None:
    """AD-13: nøyaktig ett hode."""
    assert len(ScriptDirectory.from_config(alembic_config()).get_heads()) == 1


def test_hele_migreringskjeden_kan_rulles_tilbake_og_kjores_pa_nytt(
    tilkobling: Connection,
) -> None:
    """Story 6.3, AD-13: alle migreringene kan reverseres og bygges opp igjen."""
    config = alembic_config(tilkobling)
    antall_postnumre = tilkobling.scalar(select(func.count()).select_from(postnummer_tabell))
    assert antall_postnumre > 0
    command.downgrade(config, "base")
    assert set(inspect(tilkobling).get_table_names()) <= {"alembic_version"}
    assert MigrationContext.configure(tilkobling).get_current_heads() == ()

    command.upgrade(config, "head")
    assert MigrationContext.configure(tilkobling).get_current_heads() == tuple(
        ScriptDirectory.from_config(config).get_heads()
    )
    assert compare_metadata(MigrationContext.configure(tilkobling), Base.metadata) == []
    assert tilkobling.scalar(select(func.count()).select_from(postnummer_tabell)) == antall_postnumre


def test_om_meg_migreres_med_eksisterende_bruker(tilkobling: Connection) -> None:
    """FR-21: en eksisterende konto beholdes og får NULL i det nye feltet."""
    config = alembic_config(tilkobling)
    command.downgrade(config, "0007")
    tilkobling.execute(
        text("INSERT INTO bruker (navn, opprettet) VALUES (:navn, :opprettet)").bindparams(
            bindparam("opprettet", type_=UtcDateTime())
        ),
        {"navn": "Eksisterende bruker", "opprettet": datetime(2026, 11, 24, tzinfo=timezone.utc)},
    )
    command.upgrade(config, "0008")
    rad = tilkobling.execute(select(Bruker.navn, Bruker.om_meg)).one()
    assert tuple(rad) == ("Eksisterende bruker", None)
    command.downgrade(config, "0007")
    assert tilkobling.scalar(select(Bruker.navn)) == "Eksisterende bruker"
    assert "om_meg" not in {k["name"] for k in inspect(tilkobling).get_columns("bruker")}


def test_tilbakemelding_migreres_opp_og_ned(tilkobling: Connection) -> None:
    """FR-20, AR-12: migrering 0007 oppretter og fjerner tabellen med indeksene."""
    config = alembic_config(tilkobling)
    command.downgrade(config, "0006")
    assert not inspect(tilkobling).has_table("tilbakemelding")
    command.upgrade(config, "0007")
    skjema = inspect(tilkobling)
    assert skjema.has_table("tilbakemelding")
    assert {
        indeks["name"] for indeks in skjema.get_indexes("tilbakemelding")
        if not indeks.get("duplicates_constraint")
    } == {
        "ix_tilbakemelding_giver_id", "ix_tilbakemelding_mottaker_id",
    }
    assert [unik["column_names"] for unik in skjema.get_unique_constraints("tilbakemelding")] == [
        ["oppdrag_id", "giver_id"],
    ]
    assert {fk["referred_table"] for fk in skjema.get_foreign_keys("tilbakemelding")} == {"oppdrag", "bruker"}
    assert all(not fk["options"].get("ondelete") for fk in skjema.get_foreign_keys("tilbakemelding"))


def test_samtale_og_melding_migreres_opp_og_ned_med_eksisterende_data(tilkobling: Connection) -> None:
    """AD-19, FR-28, story 7.1: migrering 0010 lager tabellene, og eksisterende data får samtaler. Hver
    interesse får én samtale, og en ikke-tom interessemelding blir første melding uten `skjema_id`.
    Valgt hjelper uten interesse og en tidligere hjelper (én samtale selv med to rader i
    `tidligere_hjelper`) får også en samtale, men ingen samtale lages med en slettet bruker (FR-4).
    Nedgraderingen fjerner tabellene og beholder resten."""
    from app.oppdrag.models import Interesse, Melding, Samtale, TidligereHjelper

    config = alembic_config(tilkobling)
    command.downgrade(config, "0009")
    skjema = inspect(tilkobling)
    assert not skjema.has_table("samtale") and not skjema.has_table("melding")
    na = datetime(2026, 11, 24, 12, 0, tzinfo=timezone.utc)

    def bruker(navn: str) -> int:
        return tilkobling.execute(Bruker.__table__.insert().values(navn=navn, opprettet=na)).inserted_primary_key[0]

    kari, ola, nora, jonas = (bruker(n) for n in ("Kari", "Ola", "Nora", "Jonas"))
    # Gravsteiner (FR-4): ingen samtale med en slettet bruker, verken som hjelper eller oppdragsgiver.
    slettet_hjelper, slettet_giver = (
        tilkobling.execute(
            Bruker.__table__.insert().values(navn=None, opprettet=na, slettet_tidspunkt=na)
        ).inserted_primary_key[0]
        for _ in range(2)
    )

    def oppdrag(**felt) -> int:
        verdier = {
            "oppdragsgiver_id": kari, "tittel": "Måke snø", "beskrivelse": "Trenger hjelp med snøen.",
            "kategori": "snomaking", "postnummer": "0571", "tidspunkt": na + timedelta(days=1), "belop": 200,
            "status": "apen", "versjon": 1, "skjema_id": f"skjema-{len(felt)}-{felt.get('tittel', 'x')}",
            "opprettet": na - timedelta(days=1), **felt,
        }
        return tilkobling.execute(Oppdrag.__table__.insert().values(**verdier)).inserted_primary_key[0]

    apent = oppdrag(tittel="Åpent")
    valgt = oppdrag(tittel="Valgt", status="hjelper_valgt", valgt_hjelper_id=jonas)
    valgt_med_interesse = oppdrag(tittel="Valgt med interesse", status="hjelper_valgt", valgt_hjelper_id=ola)
    oppdrag(tittel="Utført med slettet hjelper", status="utfort", valgt_hjelper_id=slettet_hjelper)
    slettet_giver_oppdrag = oppdrag(
        tittel="Utført for slettet giver", status="utfort", valgt_hjelper_id=nora, oppdragsgiver_id=slettet_giver
    )
    tilkobling.execute(Interesse.__table__.insert(), [
        {"oppdrag_id": apent, "bruker_id": ola, "melding": "Kan jeg ta det lørdag?", "opprettet": na},
        {"oppdrag_id": apent, "bruker_id": nora, "melding": None, "opprettet": na},
        {"oppdrag_id": valgt_med_interesse, "bruker_id": ola, "melding": "Jeg kan.", "opprettet": na},
        {"oppdrag_id": slettet_giver_oppdrag, "bruker_id": nora, "melding": "Hei", "opprettet": na},
    ])
    # Jonas trakk seg og ble senere fjernet fra samme oppdrag: to rader, én samtale fra den første.
    tidligere = oppdrag(tittel="Åpent igjen")
    tilkobling.execute(TidligereHjelper.__table__.insert(), [
        {"oppdrag_id": tidligere, "bruker_id": jonas, "arsak": "fjernet", "tidspunkt": na},
        {"oppdrag_id": tidligere, "bruker_id": jonas, "arsak": "trakk_seg", "tidspunkt": na - timedelta(hours=2)},
        {"oppdrag_id": tidligere, "bruker_id": slettet_hjelper, "arsak": "trakk_seg", "tidspunkt": na},
    ])

    command.upgrade(config, "0010")
    samtaler = {
        (rad.oppdrag_id, rad.hjelper_id): rad
        for rad in tilkobling.execute(select(Samtale.__table__))
    }
    assert set(samtaler) == {
        (apent, ola), (apent, nora), (valgt_med_interesse, ola), (valgt, jonas), (tidligere, jonas),
    }
    assert samtaler[(tidligere, jonas)].opprettet.replace(tzinfo=timezone.utc) == na - timedelta(hours=2)
    assert samtaler[(apent, ola)].opprettet.replace(tzinfo=timezone.utc) == na
    assert samtaler[(apent, ola)].giver_lest_til is None and samtaler[(apent, ola)].hjelper_lest_til is None
    meldinger = tilkobling.execute(
        select(Melding.samtale_id, Melding.avsender_id, Melding.tekst, Melding.skjema_id).order_by(Melding.id)
    ).all()
    assert [tuple(m) for m in meldinger] == [
        (samtaler[(apent, ola)].id, ola, "Kan jeg ta det lørdag?", None),
        (samtaler[(valgt_med_interesse, ola)].id, ola, "Jeg kan.", None),
    ]
    skjema = inspect(tilkobling)
    assert [u["column_names"] for u in skjema.get_unique_constraints("samtale")] == [["oppdrag_id", "hjelper_id"]]
    assert [u["column_names"] for u in skjema.get_unique_constraints("melding")] == [["skjema_id"]]
    for tabell in ("samtale", "melding"):
        assert all(not fk["options"].get("ondelete") for fk in skjema.get_foreign_keys(tabell)), tabell

    command.downgrade(config, "0009")
    skjema = inspect(tilkobling)
    assert not skjema.has_table("samtale") and not skjema.has_table("melding")
    assert tilkobling.scalar(select(func.count()).select_from(Interesse.__table__)) == 4
    command.upgrade(config, "head")


def test_postnummer_har_alle_gateadressene(db: Session) -> None:
    rader = db.execute(select(postnummer_tabell).order_by(postnummer_tabell.c.nummer)).all()
    assert [(r.nummer, r.poststed) for r in rader] == les_tsv()


def test_tabellene_bruker_og_sesjon_finnes(tilkobling: Connection) -> None:
    inspektor = inspect(tilkobling)
    tabeller = set(inspektor.get_table_names())
    assert {"postnummer", "bruker", "sesjon", "alembic_version"} <= tabeller
    kolonner = {k["name"]: k for k in inspektor.get_columns("bruker")}
    assert set(kolonner) == {
        "id", "navn", "epost", "passord_hash", "telefon", "postnummer",
        "fodselsdato", "om_meg", "opprettet", "slettet_tidspunkt",
    }  # NFR-9: ingen adresse
    assert kolonner["om_meg"]["type"].length == 500
    for personfelt in ("navn", "epost", "passord_hash", "telefon", "postnummer", "fodselsdato", "om_meg"):
        assert kolonner[personfelt]["nullable"], personfelt  # AD-8: gravstein
    assert {k["name"] for k in inspektor.get_columns("sesjon")} == {
        "nokkel", "bruker_id", "opprettet", "utloper",
    }


def test_tabellen_oppdrag(tilkobling: Connection) -> None:
    """AR-12, NFR-9: kolonnene i `oppdrag`, uten adresse, og indeksene på eier og tidspunkt."""
    inspektor = inspect(tilkobling)
    kolonner = {k["name"]: k for k in inspektor.get_columns("oppdrag")}
    assert set(kolonner) == {
        "id", "oppdragsgiver_id", "tittel", "beskrivelse", "kategori", "postnummer", "tidspunkt",
        "belop", "status", "valgt_hjelper_id", "versjon", "skjema_id", "opprettet", "vesentlig_endret",
    }
    assert not any("adresse" in navn for navn in kolonner)  # NFR-9
    for valgfri in ("belop", "valgt_hjelper_id", "vesentlig_endret"):
        assert kolonner[valgfri]["nullable"], valgfri
    for pakrevd in set(kolonner) - {"id", "belop", "valgt_hjelper_id", "vesentlig_endret"}:
        assert not kolonner[pakrevd]["nullable"], pakrevd
    assert {i["name"] for i in inspektor.get_indexes("oppdrag")} >= {
        "ix_oppdrag_oppdragsgiver_id", "ix_oppdrag_tidspunkt",
    }
    # AD-2: ingen ON DELETE CASCADE
    for fremmednokkel in inspektor.get_foreign_keys("oppdrag"):
        assert (fremmednokkel.get("options") or {}).get("ondelete") is None, fremmednokkel


def test_tabellen_oppdragsbilde(tilkobling: Connection) -> None:
    """AD-18, AD-2 (story 2.7): kolonnene i `oppdragsbilde`, `oppdrag_id` som primærnøkkel og
    fremmednøkkel, og ingen ON DELETE CASCADE."""
    inspektor = inspect(tilkobling)
    kolonner = {k["name"]: k for k in inspektor.get_columns("oppdragsbilde")}
    assert set(kolonner) == {"oppdrag_id", "bilde", "miniatyr", "bildetekst", "bredde", "hoyde", "opprettet"}
    assert not any(k["nullable"] for k in kolonner.values())
    assert inspektor.get_pk_constraint("oppdragsbilde")["constrained_columns"] == ["oppdrag_id"]
    (fremmednokkel,) = inspektor.get_foreign_keys("oppdragsbilde")
    assert fremmednokkel["name"] == "fk_oppdragsbilde_oppdrag_id_oppdrag"
    assert (fremmednokkel["referred_table"], fremmednokkel["referred_columns"]) == ("oppdrag", ["id"])
    assert (fremmednokkel.get("options") or {}).get("ondelete") is None


def test_tabellen_interesse(tilkobling: Connection) -> None:
    """AD-2, FR-12 (story 3.1): kolonnene i `interesse`, unik `(oppdrag_id, bruker_id)`, indeksen på
    `bruker_id`, fremmednøklene til `oppdrag` og `bruker`, og ingen ON DELETE CASCADE."""
    inspektor = inspect(tilkobling)
    kolonner = {k["name"]: k for k in inspektor.get_columns("interesse")}
    assert set(kolonner) == {"id", "oppdrag_id", "bruker_id", "melding", "opprettet"}
    assert kolonner["melding"]["nullable"]
    for pakrevd in ("oppdrag_id", "bruker_id", "opprettet"):
        assert not kolonner[pakrevd]["nullable"], pakrevd
    assert kolonner["melding"]["type"].length == 500
    unike = [(u["name"], u["column_names"]) for u in inspektor.get_unique_constraints("interesse")]
    assert unike == [("uq_interesse_oppdrag_id_bruker_id", ["oppdrag_id", "bruker_id"])]
    assert "ix_interesse_bruker_id" in {i["name"] for i in inspektor.get_indexes("interesse")}
    fremmede = {f["name"]: f for f in inspektor.get_foreign_keys("interesse")}
    assert set(fremmede) == {"fk_interesse_oppdrag_id_oppdrag", "fk_interesse_bruker_id_bruker"}
    assert fremmede["fk_interesse_oppdrag_id_oppdrag"]["referred_table"] == "oppdrag"
    assert fremmede["fk_interesse_bruker_id_bruker"]["referred_table"] == "bruker"
    for fremmednokkel in fremmede.values():
        assert (fremmednokkel.get("options") or {}).get("ondelete") is None, fremmednokkel


def test_interesse_unik_og_uten_cascade(db: Session, eier: Bruker) -> None:
    """AD-2: samme bruker og oppdrag to ganger avvises, og et oppdrag med interesse kan ikke slettes
    før interessen, i begge databasene (`test-postgres` i CI)."""
    from app.oppdrag.models import Interesse

    na = datetime(2026, 11, 24, tzinfo=timezone.utc)
    oppdrag = _oppdrag(eier.id, skjema_id="interesse-skjema-id-1")
    db.add(oppdrag)
    db.flush()
    db.add(Interesse(oppdrag_id=oppdrag.id, bruker_id=eier.id, opprettet=na))
    db.flush()
    with pytest.raises(IntegrityError):
        with db.begin_nested():
            db.add(Interesse(oppdrag_id=oppdrag.id, bruker_id=eier.id, opprettet=na))
            db.flush()
    with pytest.raises(IntegrityError):
        with db.begin_nested():
            db.execute(text("DELETE FROM oppdrag WHERE id = :id"), {"id": oppdrag.id})


def test_tabellen_tidligere_hjelper(tilkobling: Connection) -> None:
    """AD-2, AR-12, FR-12, FR-17 (story 3.4): kolonnene i `tidligere_hjelper`, CHECK på `arsak`, indeksene
    på `oppdrag_id` og `bruker_id`, fremmednøklene til `oppdrag` og `bruker`, ingen unik-constraint og ingen ON DELETE
    CASCADE."""
    inspektor = inspect(tilkobling)
    kolonner = {k["name"]: k for k in inspektor.get_columns("tidligere_hjelper")}
    assert set(kolonner) == {"id", "oppdrag_id", "bruker_id", "arsak", "tidspunkt"}
    assert not any(k["nullable"] for k in kolonner.values())
    assert inspektor.get_unique_constraints("tidligere_hjelper") == []
    indekser = {i["name"]: i["column_names"] for i in inspektor.get_indexes("tidligere_hjelper")}
    assert indekser == {
        "ix_tidligere_hjelper_oppdrag_id": ["oppdrag_id"],
        "ix_tidligere_hjelper_bruker_id": ["bruker_id"],
    }
    assert not any(i["unique"] for i in inspektor.get_indexes("tidligere_hjelper"))
    assert "ck_tidligere_hjelper_arsak" in {c["name"] for c in inspektor.get_check_constraints("tidligere_hjelper")}
    fremmede = {f["name"]: f for f in inspektor.get_foreign_keys("tidligere_hjelper")}
    assert set(fremmede) == {"fk_tidligere_hjelper_oppdrag_id_oppdrag", "fk_tidligere_hjelper_bruker_id_bruker"}
    assert fremmede["fk_tidligere_hjelper_oppdrag_id_oppdrag"]["referred_table"] == "oppdrag"
    assert fremmede["fk_tidligere_hjelper_bruker_id_bruker"]["referred_table"] == "bruker"
    for fremmednokkel in fremmede.values():
        assert (fremmednokkel.get("options") or {}).get("ondelete") is None, fremmednokkel


def test_tidligere_hjelper_check_flere_rader_og_uten_cascade(db: Session, eier: Bruker) -> None:
    """AD-2, AD-13 (story 3.4): alle tre årsakene godtas, også flere rader for samme bruker og oppdrag (ingen
    unik-constraint), en ukjent årsak avvises av CHECK, og et oppdrag med rader kan ikke slettes før dem, i
    begge databasene (`test-postgres` i CI)."""
    from app.oppdrag.models import ARSAKER, TidligereHjelper

    na = datetime(2026, 11, 24, tzinfo=timezone.utc)
    oppdrag = _oppdrag(eier.id, skjema_id="tidligere-skjema-id-1")
    db.add(oppdrag)
    db.flush()
    for arsak in ARSAKER + ARSAKER:
        db.add(TidligereHjelper(oppdrag_id=oppdrag.id, bruker_id=eier.id, arsak=arsak, tidspunkt=na))
    db.flush()
    assert ARSAKER == ("fjernet", "trakk_seg", "slettet")
    for ugyldig in ("fjerna", "trakk-seg", ""):
        with pytest.raises(IntegrityError):
            with db.begin_nested():
                db.add(TidligereHjelper(oppdrag_id=oppdrag.id, bruker_id=eier.id, arsak=ugyldig, tidspunkt=na))
                db.flush()
    with pytest.raises(IntegrityError):
        with db.begin_nested():
            db.execute(text("DELETE FROM oppdrag WHERE id = :id"), {"id": oppdrag.id})


def test_largebinary_lagres_og_hentes_likt(db: Session, eier: Bruker) -> None:
    """AD-13, FR-27: binærdata (alle 256 byteverdier, også NUL) kommer tilbake byte for byte, i
    både SQLite og Postgres (`test-postgres` i CI)."""
    from app.oppdrag.models import Oppdragsbilde

    oppdrag = _oppdrag(eier.id, skjema_id="bilde-skjema-id-1")
    db.add(oppdrag)
    db.flush()
    data = bytes(range(256)) * 1000
    db.add(Oppdragsbilde(oppdrag_id=oppdrag.id, bilde=data, miniatyr=data[:1000], bildetekst="Snø",
                         bredde=10, hoyde=20, opprettet=datetime(2026, 11, 24, tzinfo=timezone.utc)))
    db.flush()
    db.expire_all()
    rad = db.get(Oppdragsbilde, oppdrag.id)
    assert bytes(rad.bilde) == data and bytes(rad.miniatyr) == data[:1000]


def test_bilde_uten_oppdrag_avvises_og_oppdrag_med_bilde_kan_ikke_slettes_alene(
    db: Session, eier: Bruker
) -> None:
    """AD-2: fremmednøkkelen håndheves i begge databasene, uten ON DELETE CASCADE."""
    from app.oppdrag.models import Oppdragsbilde

    na = datetime(2026, 11, 24, tzinfo=timezone.utc)
    with pytest.raises(IntegrityError):
        with db.begin_nested():
            db.add(Oppdragsbilde(oppdrag_id=999999, bilde=b"x", miniatyr=b"x", bildetekst="Snø",
                                 bredde=1, hoyde=1, opprettet=na))
            db.flush()
    oppdrag = _oppdrag(eier.id, skjema_id="bilde-skjema-id-2")
    db.add(oppdrag)
    db.flush()
    db.add(Oppdragsbilde(oppdrag_id=oppdrag.id, bilde=b"x", miniatyr=b"x", bildetekst="Snø",
                         bredde=1, hoyde=1, opprettet=na))
    db.flush()
    with pytest.raises(IntegrityError):
        with db.begin_nested():
            db.execute(text("DELETE FROM oppdrag WHERE id = :id"), {"id": oppdrag.id})


def _oppdrag(eier_id: int, **felt) -> Oppdrag:
    na = datetime(2026, 11, 24, tzinfo=timezone.utc)
    verdier = {
        "oppdragsgiver_id": eier_id, "tittel": "Tittel", "beskrivelse": "Beskrivelse her",
        "kategori": "hage", "postnummer": "0571", "tidspunkt": na + timedelta(days=1), "belop": 200,
        "status": "apen", "versjon": 1, "skjema_id": f"skjema-{len(felt)}-{sorted(felt)}", "opprettet": na,
        **felt,
    }
    return Oppdrag(**verdier)


@pytest.fixture
def eier(db: Session) -> Bruker:
    bruker = Bruker(navn="Eier", opprettet=datetime(2026, 11, 24, tzinfo=timezone.utc))
    db.add(bruker)
    db.flush()
    return bruker


def test_skjema_id_er_unik(db: Session, eier: Bruker) -> None:
    """AD-2, NFR-5: samme `skjema_id` to ganger avvises av databasen."""
    db.add(_oppdrag(eier.id, skjema_id="samme-skjema-id-123"))
    db.flush()
    with pytest.raises(IntegrityError):
        with db.begin_nested():
            db.add(_oppdrag(eier.id, skjema_id="samme-skjema-id-123"))
            db.flush()


@pytest.mark.parametrize(
    "felt",
    [
        {"status": "open"},
        {"status": "utgatt"},
        {"kategori": "Snømåking"},
        {"kategori": "hagearbeid"},
        {"belop": 0},
        {"belop": 10001},
        {"belop": -5},
        {"postnummer": "0000"},
    ],
    ids=["status-engelsk", "status-utgatt", "kategori-tekst", "kategori-ukjent", "belop-0",
         "belop-10001", "belop-negativt", "postnummer-ukjent"],
)
def test_databasen_avviser_ugyldige_verdier(db: Session, eier: Bruker, felt: dict) -> None:
    """AD-10, AR-12: CHECK-constraintene og fremmednøkkelen avviser i både SQLite og Postgres."""
    with pytest.raises(IntegrityError):
        with db.begin_nested():
            db.add(_oppdrag(eier.id, **felt))
            db.flush()


def test_databasen_godtar_alle_koder_i_domene(db: Session, eier: Bruker) -> None:
    """AD-10: CHECK-listene i migreringene er skrevet for hånd, og `compare_metadata` sammenligner
    dem ikke. En ny kode i `core/domene.py` uten migrering skal feile her, ikke i produksjon."""
    from app.core.domene import KATEGORIKODER, STATUSKODER

    for kode in sorted(KATEGORIKODER):
        db.add(_oppdrag(eier.id, kategori=kode, skjema_id=f"kategori-{kode}"))
    for kode in sorted(STATUSKODER):
        db.add(_oppdrag(eier.id, status=kode, skjema_id=f"status-{kode}"))
    db.flush()


@pytest.mark.parametrize("belop", [None, 1, 10000])
def test_databasen_godtar_belop_grensene(db: Session, eier: Bruker, belop: int | None) -> None:
    db.add(_oppdrag(eier.id, belop=belop))
    db.flush()


def test_epost_er_unik(db: Session) -> None:
    na = datetime(2026, 11, 24, tzinfo=timezone.utc)
    db.add(Bruker(navn="A", epost="a@eksempel.no", opprettet=na))
    db.flush()
    with pytest.raises(IntegrityError):
        with db.begin_nested():
            db.add(Bruker(navn="B", epost="a@eksempel.no", opprettet=na))
            db.flush()


def test_fremmednokkel_til_postnummer_handheves(db: Session) -> None:
    """AD-2: `foreign_keys=ON` i SQLite, så begge databasene avviser ukjent postnummer."""
    with pytest.raises(IntegrityError):
        with db.begin_nested():
            db.add(Bruker(navn="C", postnummer="0000", opprettet=datetime.now(timezone.utc)))
            db.flush()


def test_utcdatetime_gir_tilbake_aware_utc(db: Session) -> None:
    """AD-9: lagres i UTC, kommer tilbake som aware UTC."""
    oslo_sommertid = timezone(timedelta(hours=2))
    lagret = datetime(2026, 7, 1, 14, 30, tzinfo=oslo_sommertid)
    bruker = Bruker(navn="D", fodselsdato=date(1954, 5, 3), opprettet=lagret)
    db.add(bruker)
    db.flush()
    db.expire_all()
    lest = db.get(Bruker, bruker.id)
    assert lest.opprettet == datetime(2026, 7, 1, 12, 30, tzinfo=timezone.utc)
    assert lest.opprettet.utcoffset() == timedelta(0)
    assert lest.fodselsdato == date(1954, 5, 3)


def test_utcdatetime_avviser_naiv_tid() -> None:
    with pytest.raises(ValueError):
        UtcDateTime().process_bind_param(datetime(2026, 1, 1), None)


def test_savepoint_ruller_tilbake_bare_det_indre(db: Session) -> None:
    """AD-17: `begin_nested()` virker i begge databasene."""
    na = datetime(2026, 11, 24, tzinfo=timezone.utc)
    db.add(Bruker(navn="Ytre", opprettet=na))
    db.flush()
    try:
        with db.begin_nested():
            db.add(Bruker(navn="Indre", opprettet=na))
            db.flush()
            raise RuntimeError
    except RuntimeError:
        pass
    navn = set(db.scalars(select(Bruker.navn)).all())
    assert "Ytre" in navn and "Indre" not in navn


def test_sqlite_har_fremmednokler_pa(tilkobling: Connection) -> None:
    if tilkobling.dialect.name != "sqlite":
        pytest.skip("Gjelder bare SQLite")
    assert tilkobling.execute(text("PRAGMA foreign_keys")).scalar() == 1


def test_modellene_og_migreringene_stemmer(tilkobling: Connection) -> None:
    """AD-13: modellene og migreringene beskriver samme skjema."""
    forskjeller = compare_metadata(MigrationContext.configure(tilkobling), Base.metadata)
    assert forskjeller == []


def test_sqlite_starter_skrivetransaksjoner_med_begin_immediate(
    tilkobling: Connection, tmp_path
) -> None:
    """AD-2: en transaksjon i SQLite tar skrivelåsen med en gang, også før den skriver."""
    if tilkobling.dialect.name != "sqlite":
        pytest.skip("Gjelder bare SQLite")
    motor = lag_motor(f"sqlite:///{(tmp_path / 'laas.db').as_posix()}?timeout=0.1")
    try:
        with motor.connect() as a, motor.connect() as b:
            transaksjon_a = a.begin()  # skriver ingenting
            with pytest.raises(OperationalError):
                b.begin()
            transaksjon_a.rollback()
    finally:
        motor.dispose()


class _Stopp(Exception):
    pass


def test_postgres_motor_bruker_nullpool_og_ingen_prepared_statements() -> None:
    """AD-13: Supabase sin transaction pooler krever NullPool og prepare_threshold=None."""
    motor = lag_motor("postgresql+psycopg://u@h/d")
    fanget: dict = {}

    @event.listens_for(motor, "do_connect")
    def _fang(dialect, conn_rec, cargs, cparams):
        fanget.update(cparams)
        raise _Stopp  # ingen ekte tilkobling

    try:
        assert isinstance(motor.pool, NullPool)
        with pytest.raises(Exception):
            motor.connect()
        assert "prepare_threshold" in fanget
        assert fanget["prepare_threshold"] is None
    finally:
        motor.dispose()
