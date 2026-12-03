"""Samtidige forespørsler med hver sin tilkobling (AD-2, §4.0, spec 2.5).

Testene i resten av pakken deler én tilkobling (tests/conftest.py), så samtidighet syns
ikke der. Her får to tråder hver sin `Session` fra `motor`. Den første holder
transaksjonen åpen et øyeblikk etter den betingede `UPDATE`-en, så den andre må vente:
SQLite på låsen (`BEGIN IMMEDIATE`), Postgres på raden. Når den første har committet,
endrer den andres `UPDATE` 0 rader, og det gir `Konflikt`. Nøyaktig én lykkes.

Story 3.1: to samtidige «Meld interesse» for samme bruker og oppdrag. Den andre venter på
den første, og da gjør dens `UPDATE` 1 rad (oppdraget er fortsatt åpent), men innsettingen
bryter unik-constrainten og gir `Konflikt` (AD-2). Nøyaktig én interesse.

Story 3.3 (FR-15): to samtidige valg av hver sin hjelper. Den andre venter på den første, og
da endrer dens `UPDATE` 0 rader (status er ikke lenger Åpen), og det gir `Konflikt`. Nøyaktig
én `valgt_hjelper_id`.

Story 3.4 (FR-17): Nora fjerner hjelperen og hjelperen trekker seg samtidig. Den andre venter på den
første, og da endrer dens `UPDATE` 0 rader (status er Åpen, og hjelperen står ikke lenger i `WHERE`),
og det gir `Konflikt`. Nøyaktig én rad i `tidligere_hjelper`.

Story 4.1 (FR-19): oppdragsgiveren og valgt hjelper markerer oppdraget som utført samtidig. Den andre
venter på den første, og da endrer dens `UPDATE` 0 rader (status er ikke lenger Hjelper valgt), og det gir
`Konflikt`. Nøyaktig én overgang, og `versjon` er økt én gang.

Story 7.1 (FR-28, AD-19): samme skjema sendt to ganger samtidig gir én melding og `Duplikat`, og en
melding som sendes mens oppdraget avbrytes, venter på avbruddet og gir `Konflikt`, uten melding.

Radene committes og slettes i `finally`, samtalene og meldingene først, interessene og radene i `tidligere_hjelper` før oppdraget
(ingen `ON DELETE CASCADE`), og `valgt_hjelper_id` nullstilles før hjelperne slettes. Kjøres mot SQLite lokalt og mot Postgres i jobben `test-postgres` i CI
(`TEST_DATABASE_URL`).
"""

from __future__ import annotations

import secrets
import threading
import time
from collections.abc import Callable, Iterator
from datetime import date, datetime, timedelta, timezone

import pytest
from sqlalchemy import Engine, delete, func, select, update
from sqlalchemy.orm import Session

from app.core import tid
from app.core.feil import Duplikat, Konflikt
from app.identity.models import Bruker
from app.oppdrag import meldinger
from app.oppdrag.models import Interesse, Melding, Oppdrag, TidligereHjelper, Tilbakemelding
from app.oppdrag.service import (
    avbryt_oppdrag,
    fjern_hjelper,
    gi_tilbakemelding,
    marker_utfort,
    meld_interesse,
    rediger_oppdrag,
    trekk_seg,
    velg_hjelper,
)

from app.profil.service import slett_konto

HOLD = 0.3  # sekunder den første holder transaksjonen åpen etter UPDATE-en
VENT = 10  # sekunder før testen gir opp en tråd


@pytest.fixture
def oppdrag_i_egen_tilkobling(motor: Engine) -> Iterator[tuple[int, int]]:
    """(oppdrag_id, eier_id): en bruker og et åpent oppdrag, committet. Slettes etterpå."""
    na = datetime.now(timezone.utc)
    with Session(motor) as db:
        bruker = Bruker(
            navn="Samtidig Kari",
            epost=f"samtidig-{secrets.token_hex(4)}@eksempel.no",
            telefon="40000000",
            postnummer="0571",
            fodselsdato=date(1954, 5, 3),
            opprettet=na,
            passord_hash=None,
        )
        db.add(bruker)
        db.flush()
        oppdrag = Oppdrag(
            oppdragsgiver_id=bruker.id,
            tittel="Måke snø i innkjørselen",
            beskrivelse="Trenger noen som kan måke snø i innkjørselen min i morgen.",
            kategori="snomaking",
            postnummer="0571",
            tidspunkt=na + timedelta(days=2),
            belop=200,
            status="apen",
            versjon=1,
            skjema_id=secrets.token_urlsafe(16),
            opprettet=na,
        )
        db.add(oppdrag)
        db.commit()
        ider = (oppdrag.id, bruker.id)
    try:
        yield ider
    finally:
        with Session(motor) as db:
            meldinger.slett_samtaler_for_oppdrag(db, [ider[0]])
            db.execute(delete(Interesse).where(Interesse.oppdrag_id == ider[0]))
            db.execute(delete(TidligereHjelper).where(TidligereHjelper.oppdrag_id == ider[0]))
            db.execute(delete(Oppdrag).where(Oppdrag.id == ider[0]))
            db.execute(delete(Bruker).where(Bruker.id == ider[1]))
            db.commit()


@pytest.fixture
def hjelper_i_egen_tilkobling(motor: Engine, oppdrag_i_egen_tilkobling) -> Iterator[int]:
    """Id-en til en annen bruker, committet. Interessene og brukeren slettes etterpå."""
    with Session(motor) as db:
        bruker = Bruker(
            navn="Samtidig Ola",
            epost=f"samtidig-{secrets.token_hex(4)}@eksempel.no",
            telefon="40000001",
            postnummer="0571",
            fodselsdato=date(1968, 9, 12),
            opprettet=datetime.now(timezone.utc),
            passord_hash=None,
        )
        db.add(bruker)
        db.commit()
        bruker_id = bruker.id
    try:
        yield bruker_id
    finally:
        with Session(motor) as db:
            meldinger.slett_samtaler_for(db, bruker_id)
            db.execute(delete(Interesse).where(Interesse.bruker_id == bruker_id))
            db.execute(delete(Bruker).where(Bruker.id == bruker_id))
            db.commit()


@pytest.fixture
def to_hjelpere_med_interesse(motor: Engine, oppdrag_i_egen_tilkobling) -> Iterator[tuple[int, int]]:
    """Id-ene til to brukere med interesse for oppdraget, committet (story 3.3). Etterpå nullstilles
    `valgt_hjelper_id`, og interessene og brukerne slettes."""
    oppdrag_id, _ = oppdrag_i_egen_tilkobling
    na = datetime.now(timezone.utc)
    with Session(motor) as db:
        hjelpere = [
            Bruker(
                navn=f"Samtidig hjelper {nr}",
                epost=f"samtidig-{secrets.token_hex(4)}@eksempel.no",
                telefon=f"4000001{nr}",
                postnummer="0571",
                fodselsdato=date(1990, 1, 1),
                opprettet=na,
                passord_hash=None,
            )
            for nr in (1, 2)
        ]
        db.add_all(hjelpere)
        db.flush()
        for hjelper in hjelpere:
            db.add(Interesse(oppdrag_id=oppdrag_id, bruker_id=hjelper.id, opprettet=na))
        db.commit()
        ider = (hjelpere[0].id, hjelpere[1].id)
    try:
        yield ider
    finally:
        with Session(motor) as db:
            db.execute(update(Oppdrag).where(Oppdrag.id == oppdrag_id).values(valgt_hjelper_id=None))
            for hjelper_id in ider:
                meldinger.slett_samtaler_for(db, hjelper_id)
            db.execute(delete(Interesse).where(Interesse.bruker_id.in_(ider)))
            db.execute(delete(TidligereHjelper).where(TidligereHjelper.bruker_id.in_(ider)))
            db.execute(delete(Bruker).where(Bruker.id.in_(ider)))
            db.commit()


def _fjern(oppdrag_id: int, eier_id: int) -> Callable[[Session], None]:
    return lambda db: fjern_hjelper(db, oppdrag_id, eier_id=eier_id)


def _trekk_seg(oppdrag_id: int, hjelper_id: int) -> Callable[[Session], None]:
    return lambda db: trekk_seg(db, oppdrag_id, hjelper_id=hjelper_id)


def _marker(oppdrag_id: int, bruker_id: int) -> Callable[[Session], None]:
    return lambda db: marker_utfort(db, oppdrag_id, bruker_id=bruker_id)


def _velg(oppdrag_id: int, eier_id: int, hjelper_id: int) -> Callable[[Session], None]:
    return lambda db: velg_hjelper(db, oppdrag_id, eier_id=eier_id, hjelper_id=hjelper_id)


def _meld(oppdrag_id: int, bruker_id: int, melding: str) -> Callable[[Session], None]:
    return lambda db: meld_interesse(db, oppdrag_id, bruker_id=bruker_id, melding=melding)


def _avbryt(oppdrag_id: int, eier_id: int) -> Callable[[Session], None]:
    return lambda db: avbryt_oppdrag(db, oppdrag_id, oppdragsgiver_id=eier_id)


def _rediger(oppdrag_id: int, eier_id: int) -> Callable[[Session], None]:
    dato, klokkeslett = tid.skjemaverdier(datetime.now(timezone.utc) + timedelta(days=3))
    felt = {
        "beskrivelse": "Trenger noen som kan måke snø i innkjørselen min i morgen.",
        "tittel": "Endret samtidig",
        "kategori": "snomaking",
        "postnummer": "0571",
        "dato": dato,
        "klokkeslett": klokkeslett,
        "tilbud": "belop",
        "belop": "300",
    }
    return lambda db: rediger_oppdrag(db, oppdrag_id, oppdragsgiver_id=eier_id, **felt)


def kjor_samtidig(
    motor: Engine, forste: Callable[[Session], None], andre: Callable[[Session], None]
) -> tuple[list, float]:
    """Kjører handlingene i hver sin tråd og tilkobling.

    Gir utfallet per tråd ("ok" eller unntaket) og hvor lenge den andre tråden brukte på
    sin transaksjon. Den tiden viser at transaksjonene faktisk overlappet: den andre måtte
    vente på at den første committet.

    Begge starter ved samme `Barrier`. Den første gjør UPDATE-en, gir signal og holder
    transaksjonen åpen i `HOLD` sekunder. Den andre starter sin transaksjon etter signalet
    og må vente på den første.
    """
    start = threading.Barrier(2, timeout=VENT)
    oppdatert = threading.Event()
    utfall: list = [None, None]
    ventetid = [0.0]

    def trad(nr: int, handling: Callable[[Session], None]) -> None:
        try:
            start.wait()
            with Session(motor) as db:
                if nr == 1:
                    oppdatert.wait(VENT)
                start_tid = time.monotonic()
                try:
                    with db.begin():
                        handling(db)
                        if nr == 0:
                            oppdatert.set()
                            time.sleep(HOLD)
                finally:
                    if nr == 1:
                        ventetid[0] = time.monotonic() - start_tid
            utfall[nr] = "ok"
        except BaseException as feil:  # noqa: BLE001 – utfallet sjekkes i testen
            oppdatert.set()
            utfall[nr] = feil

    trader = [threading.Thread(target=trad, args=(nr, h)) for nr, h in enumerate((forste, andre))]
    for t in trader:
        t.start()
    for t in trader:
        t.join(VENT)
        assert not t.is_alive(), "en tråd ble ikke ferdig"
    return utfall, ventetid[0]


def les(motor: Engine, oppdrag_id: int) -> tuple[str, int, str]:
    with Session(motor) as db:
        rad = db.execute(
            select(Oppdrag.status, Oppdrag.versjon, Oppdrag.tittel).where(Oppdrag.id == oppdrag_id)
        ).one()
    return rad.status, rad.versjon, rad.tittel


def test_to_samtidige_avbrudd_gir_ett_avbrudd_og_en_konflikt(motor: Engine, oppdrag_i_egen_tilkobling) -> None:
    """AD-2, §4.0: «Ja, avbryt oppdraget» i to faner samtidig. Nøyaktig én lykkes."""
    oppdrag_id, eier_id = oppdrag_i_egen_tilkobling
    utfall, ventetid = kjor_samtidig(motor, _avbryt(oppdrag_id, eier_id), _avbryt(oppdrag_id, eier_id))
    assert ventetid >= HOLD * 0.8, ventetid  # transaksjonene overlappet
    assert utfall[0] == "ok", utfall
    assert isinstance(utfall[1], Konflikt), utfall
    assert les(motor, oppdrag_id) == ("avbrutt", 2, "Måke snø i innkjørselen")


def test_avbrudd_og_samtidig_redigering_gir_en_konflikt(motor: Engine, oppdrag_i_egen_tilkobling) -> None:
    """AD-2, FR-7: avbrudd i fane 1 og «Lagre endringer» i fane 2. Redigeringen gir `Konflikt`."""
    oppdrag_id, eier_id = oppdrag_i_egen_tilkobling
    utfall, ventetid = kjor_samtidig(motor, _avbryt(oppdrag_id, eier_id), _rediger(oppdrag_id, eier_id))
    assert ventetid >= HOLD * 0.8, ventetid  # transaksjonene overlappet
    assert utfall[0] == "ok", utfall
    assert isinstance(utfall[1], Konflikt), utfall
    assert les(motor, oppdrag_id) == ("avbrutt", 2, "Måke snø i innkjørselen")


def test_to_samtidige_meldinger_gir_en_interesse_og_en_konflikt(
    motor: Engine, oppdrag_i_egen_tilkobling, hjelper_i_egen_tilkobling
) -> None:
    """AD-2, FR-12, NFR-5: «Meld interesse» i to faner samtidig for samme bruker og oppdrag. Nøyaktig
    én rad i `interesse`, med den første meldingen, og den andre gir `Konflikt`. `versjon` er økt én
    gang, fordi den andre transaksjonen rulles tilbake."""
    oppdrag_id, _ = oppdrag_i_egen_tilkobling
    hjelper_id = hjelper_i_egen_tilkobling
    utfall, ventetid = kjor_samtidig(
        motor, _meld(oppdrag_id, hjelper_id, "Første"), _meld(oppdrag_id, hjelper_id, "Andre")
    )
    assert ventetid >= HOLD * 0.8, ventetid  # transaksjonene overlappet
    assert utfall[0] == "ok", utfall
    assert isinstance(utfall[1], Konflikt), utfall
    with Session(motor) as db:
        meldinger = db.scalars(select(Interesse.melding).where(Interesse.oppdrag_id == oppdrag_id)).all()
        antall = db.scalar(select(func.count()).select_from(Interesse).where(Interesse.oppdrag_id == oppdrag_id))
    assert (antall, list(meldinger)) == (1, ["Første"])
    assert les(motor, oppdrag_id) == ("apen", 2, "Måke snø i innkjørselen")


def test_to_samtidige_valg_gir_en_valgt_hjelper_og_en_konflikt(
    motor: Engine, oppdrag_i_egen_tilkobling, to_hjelpere_med_interesse
) -> None:
    """AD-2, FR-15, §4.0, akseptansekriterium 3: Kari velger hver sin hjelper i to faner samtidig. Nøyaktig
    én `valgt_hjelper_id` (den første), den andre gir `Konflikt`, og `versjon` er økt én gang. Kjøres mot
    SQLite lokalt og mot Postgres i `test-postgres`."""
    oppdrag_id, eier_id = oppdrag_i_egen_tilkobling
    forste, andre = to_hjelpere_med_interesse
    utfall, ventetid = kjor_samtidig(
        motor, _velg(oppdrag_id, eier_id, forste), _velg(oppdrag_id, eier_id, andre)
    )
    assert ventetid >= HOLD * 0.8, ventetid  # transaksjonene overlappet
    assert utfall[0] == "ok", utfall
    assert isinstance(utfall[1], Konflikt), utfall
    with Session(motor) as db:
        valgt = db.scalar(select(Oppdrag.valgt_hjelper_id).where(Oppdrag.id == oppdrag_id))
        interesser = db.scalar(select(func.count()).select_from(Interesse).where(Interesse.oppdrag_id == oppdrag_id))
    assert valgt == forste
    assert interesser == 2
    assert les(motor, oppdrag_id) == ("hjelper_valgt", 2, "Måke snø i innkjørselen")


@pytest.mark.parametrize("forst", ["fjerne", "trekke"])
def test_fjerne_og_trekke_seg_samtidig_gir_en_rad_og_en_konflikt(
    motor: Engine, oppdrag_i_egen_tilkobling, to_hjelpere_med_interesse, forst: str
) -> None:
    """AD-2, FR-17, §4.0, akseptansekriterium 3: Nora fjerner hjelperen og hjelperen trekker seg samtidig
    (begge rekkefølger). Den første teller, og den andre gir `Konflikt`. Nøyaktig én rad i
    `tidligere_hjelper`, den valgte hjelperens interesse er slettet og den andres står, og `versjon` er økt
    én gang etter valget. Kjøres mot SQLite lokalt og mot Postgres i `test-postgres`."""
    oppdrag_id, eier_id = oppdrag_i_egen_tilkobling
    hjelper, annen = to_hjelpere_med_interesse
    with Session(motor) as db, db.begin():
        velg_hjelper(db, oppdrag_id, eier_id=eier_id, hjelper_id=hjelper)
    fjern, trekk = _fjern(oppdrag_id, eier_id), _trekk_seg(oppdrag_id, hjelper)
    utfall, ventetid = kjor_samtidig(motor, *((fjern, trekk) if forst == "fjerne" else (trekk, fjern)))
    assert ventetid >= HOLD * 0.8, ventetid  # transaksjonene overlappet
    assert utfall[0] == "ok", utfall
    assert isinstance(utfall[1], Konflikt), utfall
    with Session(motor) as db:
        rader = db.execute(
            select(TidligereHjelper.bruker_id, TidligereHjelper.arsak).where(TidligereHjelper.oppdrag_id == oppdrag_id)
        ).all()
        interesser = set(db.scalars(select(Interesse.bruker_id).where(Interesse.oppdrag_id == oppdrag_id)))
        valgt = db.scalar(select(Oppdrag.valgt_hjelper_id).where(Oppdrag.id == oppdrag_id))
    assert [tuple(r) for r in rader] == [(hjelper, "fjernet" if forst == "fjerne" else "trakk_seg")]
    assert interesser == {annen}
    assert valgt is None
    assert les(motor, oppdrag_id) == ("apen", 3, "Måke snø i innkjørselen")


@pytest.mark.parametrize("forst", ["eier", "hjelper"])
def test_begge_parter_markerer_utfort_samtidig_gir_en_overgang_og_en_konflikt(
    motor: Engine, oppdrag_i_egen_tilkobling, to_hjelpere_med_interesse, forst: str
) -> None:
    """AD-2, FR-19, NFR-5, §4.0 (matriseraden «Samtidig»): oppdragsgiveren og valgt hjelper markerer samtidig
    (begge rekkefølger) etter tidspunktet. Den første teller, og den andre gir `Konflikt`. Status `utfort`,
    hjelperen er fortsatt valgt, og `versjon` er økt én gang etter valget. Kjøres mot SQLite lokalt og mot
    Postgres i `test-postgres`."""
    oppdrag_id, eier_id = oppdrag_i_egen_tilkobling
    hjelper, _ = to_hjelpere_med_interesse
    with Session(motor) as db, db.begin():
        velg_hjelper(db, oppdrag_id, eier_id=eier_id, hjelper_id=hjelper)
        # Tidspunktet er passert, så begge kan markere (`velg_hjelper` krever at det ikke er det).
        db.execute(
            update(Oppdrag)
            .where(Oppdrag.id == oppdrag_id)
            .values(tidspunkt=datetime.now(timezone.utc) - timedelta(hours=1))
        )
    eier, valgt = _marker(oppdrag_id, eier_id), _marker(oppdrag_id, hjelper)
    utfall, ventetid = kjor_samtidig(motor, *((eier, valgt) if forst == "eier" else (valgt, eier)))
    assert ventetid >= HOLD * 0.8, ventetid  # transaksjonene overlappet
    assert utfall[0] == "ok", utfall
    assert isinstance(utfall[1], Konflikt), utfall
    with Session(motor) as db:
        valgt_id = db.scalar(select(Oppdrag.valgt_hjelper_id).where(Oppdrag.id == oppdrag_id))
    assert valgt_id == hjelper
    assert les(motor, oppdrag_id) == ("utfort", 3, "Måke snø i innkjørselen")


def test_to_samtidige_tilbakemeldinger_fra_samme_part(
    motor: Engine, oppdrag_i_egen_tilkobling, to_hjelpere_med_interesse
) -> None:
    """FR-20, NFR-5, AD-2: overlappende innsendinger gir én rad på SQLite og Postgres."""
    oppdrag_id, eier_id = oppdrag_i_egen_tilkobling
    hjelper_id, _ = to_hjelpere_med_interesse

    def send(db: Session) -> None:
        gi_tilbakemelding(db, oppdrag_id, giver_id=eier_id, vurdering=4, kommentar=None)

    with Session(motor) as db, db.begin():
        velg_hjelper(db, oppdrag_id, eier_id=eier_id, hjelper_id=hjelper_id)
        db.execute(
            update(Oppdrag)
            .where(Oppdrag.id == oppdrag_id)
            .values(tidspunkt=datetime.now(timezone.utc) - timedelta(hours=1))
        )
        marker_utfort(db, oppdrag_id, bruker_id=eier_id)
    try:
        utfall, ventetid = kjor_samtidig(motor, send, send)
        assert ventetid >= HOLD * 0.8, ventetid
        assert utfall[0] == "ok", utfall
        assert isinstance(utfall[1], Konflikt), utfall
        with Session(motor) as db:
            (rad,) = db.scalars(select(Tilbakemelding).where(Tilbakemelding.oppdrag_id == oppdrag_id)).all()
            assert (rad.giver_id, rad.mottaker_id, rad.vurdering) == (eier_id, hjelper_id, 4)
    finally:
        with Session(motor) as db, db.begin():
            db.execute(delete(Tilbakemelding).where(Tilbakemelding.oppdrag_id == oppdrag_id))


@pytest.mark.parametrize("sletting_forst", [True, False])
def test_tilbakemelding_og_sletting_av_mottaker(
    motor: Engine, oppdrag_i_egen_tilkobling, to_hjelpere_med_interesse, sletting_forst: bool
) -> None:
    """T8, R3 (FR-4, FR-20): en slettet mottaker kan ikke beholde en tilbakemelding."""
    oppdrag_id, eier_id = oppdrag_i_egen_tilkobling
    hjelper_id, _ = to_hjelpere_med_interesse
    with Session(motor) as db, db.begin():
        velg_hjelper(db, oppdrag_id, eier_id=eier_id, hjelper_id=hjelper_id)
        db.execute(
            update(Oppdrag)
            .where(Oppdrag.id == oppdrag_id)
            .values(tidspunkt=datetime.now(timezone.utc) - timedelta(hours=1))
        )
        marker_utfort(db, oppdrag_id, bruker_id=eier_id)

    def send(db: Session) -> None:
        gi_tilbakemelding(db, oppdrag_id, giver_id=eier_id, vurdering=4, kommentar="God hjelp")

    def slett(db: Session) -> None:
        slett_konto(db, hjelper_id)

    try:
        handlinger = (slett, send) if sletting_forst else (send, slett)
        utfall, ventetid = kjor_samtidig(motor, *handlinger)
        assert ventetid >= HOLD * 0.8, ventetid
        assert utfall[0] == "ok", utfall
        if sletting_forst:
            assert isinstance(utfall[1], Konflikt), utfall
        else:
            assert utfall[1] == "ok", utfall
        with Session(motor) as db:
            assert db.scalar(select(Bruker.slettet_tidspunkt).where(Bruker.id == hjelper_id)) is not None
            assert not db.scalars(select(Tilbakemelding).where(Tilbakemelding.oppdrag_id == oppdrag_id)).all()
    finally:
        with Session(motor) as db, db.begin():
            db.execute(delete(Tilbakemelding).where(Tilbakemelding.oppdrag_id == oppdrag_id))


# ---------- meldinger (story 7.1, FR-28, AD-19) ----------


@pytest.fixture
def samtale_i_egen_tilkobling(motor: Engine, oppdrag_i_egen_tilkobling, hjelper_i_egen_tilkobling) -> int:
    """Id-en til samtalen fra en committet «Meld interesse». Slettes av fixturene over."""
    oppdrag_id, _ = oppdrag_i_egen_tilkobling
    with Session(motor) as db, db.begin():
        meld_interesse(db, oppdrag_id, bruker_id=hjelper_i_egen_tilkobling, melding=None)
    with Session(motor) as db:
        return meldinger.samtale_id_for(db, oppdrag_id, hjelper_i_egen_tilkobling)


def _send(samtale_id: int, avsender_id: int, skjema_id: str) -> Callable[[Session], None]:
    return lambda db: meldinger.send_melding(
        db, samtale_id, avsender_id=avsender_id, tekst="Kan jeg ta det lørdag?", skjema_id=skjema_id
    )


def _antall_meldinger(motor: Engine, samtale_id: int) -> int:
    with Session(motor) as db:
        return db.scalar(select(func.count()).select_from(Melding).where(Melding.samtale_id == samtale_id))


def test_samme_skjema_sendt_to_ganger_samtidig_gir_en_melding(
    motor: Engine, samtale_i_egen_tilkobling, hjelper_i_egen_tilkobling
) -> None:
    """AD-2, AD-19, FR-28, NFR-5: dobbel innsending i to tråder gir én melding og `Duplikat` til samtalen."""
    skjema_id = secrets.token_urlsafe(16)
    hent = _send(samtale_i_egen_tilkobling, hjelper_i_egen_tilkobling, skjema_id)
    utfall, ventetid = kjor_samtidig(motor, hent, hent)
    assert ventetid >= HOLD * 0.8, ventetid
    assert utfall[0] == "ok", utfall
    assert isinstance(utfall[1], Duplikat), utfall
    assert utfall[1].til_url == f"/meldinger/{samtale_i_egen_tilkobling}?fokus=ny"
    assert _antall_meldinger(motor, samtale_i_egen_tilkobling) == 1


def test_melding_mens_oppdraget_avbrytes_gir_konflikt(
    motor: Engine, oppdrag_i_egen_tilkobling, samtale_i_egen_tilkobling, hjelper_i_egen_tilkobling
) -> None:
    """AD-19, FR-28: `kan_skrive` sjekkes i samme transaksjon som innsettingen. Meldingen venter på
    avbruddet, og gir så `Konflikt` uten å lagre noe. `versjon` økes bare av avbruddet."""
    oppdrag_id, eier_id = oppdrag_i_egen_tilkobling
    utfall, ventetid = kjor_samtidig(
        motor,
        _avbryt(oppdrag_id, eier_id),
        _send(samtale_i_egen_tilkobling, hjelper_i_egen_tilkobling, secrets.token_urlsafe(16)),
    )
    assert ventetid >= HOLD * 0.8, ventetid
    assert utfall[0] == "ok", utfall
    assert isinstance(utfall[1], Konflikt), utfall
    assert utfall[1].til_url == f"/meldinger/{samtale_i_egen_tilkobling}"
    assert _antall_meldinger(motor, samtale_i_egen_tilkobling) == 0
    assert les(motor, oppdrag_id) == ("avbrutt", 3, "Måke snø i innkjørselen")
