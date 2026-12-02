"""Reglene for å markere som utført, direkte mot servicen (story 4.1).

FR-7, FR-16, FR-18, FR-19, NFR-5, AD-2, AD-3, AD-9. `marker_utfort` går gjennom `endre_status(hjelper_valgt
→ utfort)` med hvem og når i samme betingede `UPDATE` (`ekstra_vilkar`): oppdragsgiveren når tidspunktet er
passert (`utgatt`), og valgt hjelper fra kl. 00:00 norsk tid på datoen (`tid.neste_midnatt`).
`kan_markere_utfort` er den samme regelen for visningen, og én test sjekker at de er enige, også over
sommertidsskiftene. Merket «Er jobben gjort?» kommer fra `merker_lagt_ut` og `merker_hjelper`.

Tidspunktet er fredag 27.11.2026 kl. 15:00 norsk tid (14:00 UTC), med mindre noe annet står. Kall som kan
avvises, kjøres i en SAVEPOINT, som ruta sin transaksjon (AD-17).
"""

from __future__ import annotations

import sqlite3
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import select
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session
from sqlalchemy.sql.dml import Update

from app.core import tid
from app.core.feil import FinnesIkke, Konflikt
from app.oppdrag.models import Oppdrag
from app.oppdrag.service import (
    DU_ER_VALGT,
    ER_JOBBEN_GJORT,
    FERDIGE,
    KONFLIKT,
    PAGAR,
    TRENGER_HANDLING,
    UTFORT,
    antall_trenger_handling,
    avbryt_oppdrag,
    detaljer_url,
    endre_status,
    hent_for_visning,
    hjelper_kan_markere,
    hjelper_med,
    kan_markere,
    kan_markere_utfort,
    lagt_ut_av,
    marker_utfort,
    merker_hjelper,
    merker_lagt_ut,
    rediger_oppdrag,
    telefon_for_motpart,
    utfort_fra,
)

UTC = timezone.utc
OSLO = tid.OSLO
# Fredag 27.11.2026 kl. 15:00 norsk tid.
TIDSPUNKT = datetime(2026, 11, 27, 14, 0, tzinfo=UTC)
MINUTT = timedelta(minutes=1)


def lokal(ar: int, maned: int, dag: int, time: int = 0, minutt: int = 0) -> datetime:
    """Et klokkeslett i norsk tid som aware UTC."""
    return tid.til_utc(datetime(ar, maned, dag, time, minutt))


TORSDAG_2359 = lokal(2026, 11, 26, 23, 59)
FREDAG_0000 = lokal(2026, 11, 27, 0, 0)
FREDAG_1459 = lokal(2026, 11, 27, 14, 59)
FREDAG_1500 = lokal(2026, 11, 27, 15, 0)


@pytest.fixture(autouse=True)
def _klokke(sett_na) -> None:
    sett_na(lokal(2026, 11, 24, 13, 0))


def les(db: Session, oppdrag_id: int) -> Oppdrag:
    db.expire_all()
    return db.scalars(select(Oppdrag).where(Oppdrag.id == oppdrag_id)).one()


def i_savepoint(db: Session, handling):
    """Som ruta: kallet i én transaksjon (SAVEPOINT i testen), som rulles tilbake ved feil."""
    with db.begin_nested():
        return handling()


@pytest.fixture
def parter(lag_bruker, lag_oppdrag):
    """Sofie eier et oppdrag fredag kl. 15 med Jonas valgt. Ola er en annen bruker."""
    sofie = lag_bruker(navn="Sofie Lie", telefon="41000005")
    jonas = lag_bruker(navn="Jonas Dahl", telefon="41000006")
    ola = lag_bruker(navn="Ola Hansen", telefon="41000002")
    oppdrag = lag_oppdrag(oppdragsgiver=sofie, tidspunkt=TIDSPUNKT, status="hjelper_valgt",
                          valgt_hjelper_id=jonas.id, versjon=2)
    return sofie, jonas, ola, oppdrag


def tilstand(db: Session, oppdrag_id: int) -> tuple[str, int, int | None]:
    lagret = les(db, oppdrag_id)
    return lagret.status, lagret.versjon, lagret.valgt_hjelper_id


# ---------- grensene i kan_markere_utfort (FR-19, AD-9) ----------


@pytest.mark.parametrize(
    ("na", "eier", "hjelper"),
    [
        (TORSDAG_2359, False, False),  # matriseraden «Hjelper før datoen»
        (FREDAG_0000, False, True),  # «Hjelper på datoen»
        (FREDAG_1459, False, True),  # «Eier før passert»
        (FREDAG_1500, True, True),  # «Eier passert»: `utgatt` er `tidspunkt <= na`
        (lokal(2026, 12, 3, 9, 0), True, True),  # dager etterpå
    ],
    ids=["torsdag-2359", "fredag-0000", "fredag-1459", "fredag-1500", "uka-etter"],
)
def test_grensene_for_eier_og_hjelper(na: datetime, eier: bool, hjelper: bool) -> None:
    """FR-19: oppdragsgiveren når tidspunktet er passert, og valgt hjelper fra kl. 00:00 norsk tid på datoen."""
    assert kan_markere_utfort("hjelper_valgt", TIDSPUNKT, er_eier=True, er_valgt_hjelper=False, na=na) is eier
    assert kan_markere_utfort("hjelper_valgt", TIDSPUNKT, er_eier=False, er_valgt_hjelper=True, na=na) is hjelper
    assert kan_markere_utfort("hjelper_valgt", TIDSPUNKT, er_eier=False, er_valgt_hjelper=False, na=na) is False


@pytest.mark.parametrize("status", ["apen", "utfort", "avbrutt"])
def test_bare_ved_hjelper_valgt(status: str) -> None:
    """FR-19: Åpen, Utført og Avbrutt gir aldri knappen, heller ikke lenge etter tidspunktet."""
    na = TIDSPUNKT + timedelta(days=3)
    for eier, hjelper in ((True, False), (False, True)):
        assert kan_markere_utfort(status, TIDSPUNKT, er_eier=eier, er_valgt_hjelper=hjelper, na=na) is False


def test_utfort_fra_er_midnatt_pa_datoen() -> None:
    """AD-9: `utfort_fra` er fredag kl. 00:00 norsk tid."""
    assert utfort_fra(TIDSPUNKT) == FREDAG_0000
    assert utfort_fra(TIDSPUNKT).astimezone(OSLO).strftime("%d.%m.%Y %H:%M") == "27.11.2026 00:00"


# ---------- sommertid (matriseraden «Sommertid») ----------

# Søndag 28.03.2027 kl. 12 (klokka stilles fram natt til søndag) og søndag 25.10.2026 kl. 12 (tilbake).
SOMMERTID = [
    (lokal(2027, 3, 28, 12), lokal(2027, 3, 27, 23, 59), lokal(2027, 3, 28, 0, 0)),
    (lokal(2026, 10, 25, 12), lokal(2026, 10, 24, 23, 59), lokal(2026, 10, 25, 0, 0)),
]


@pytest.mark.parametrize(
    ("tidspunkt", "for_", "pa"),
    [(TIDSPUNKT, TORSDAG_2359, FREDAG_0000), *SOMMERTID],
    ids=["vintertid", "vår-2027", "høst-2026"],
)
def test_utfort_fra_og_hjelper_kan_markere_er_samme_regel(tidspunkt: datetime, for_: datetime, pa: datetime) -> None:
    """AD-9: `utfort_fra(t) <= na` er samme regel som `hjelper_kan_markere`, også over sommertidsskiftene."""
    for na in (for_, pa, pa - timedelta(seconds=1), tidspunkt, tidspunkt + timedelta(days=1)):
        assert (utfort_fra(tidspunkt) <= na) is hjelper_kan_markere(tidspunkt, na=na), na


@pytest.mark.parametrize(("tidspunkt", "for_", "pa"), SOMMERTID, ids=["vår-2027", "høst-2026"])
def test_grensen_over_sommertid(tidspunkt: datetime, for_: datetime, pa: datetime) -> None:
    """AD-9: grensen er kl. 00:00 i norsk tid også når klokka stilles samme natt."""
    assert kan_markere_utfort("hjelper_valgt", tidspunkt, er_eier=False, er_valgt_hjelper=True, na=for_) is False
    assert kan_markere_utfort("hjelper_valgt", tidspunkt, er_eier=False, er_valgt_hjelper=True, na=pa) is True
    assert utfort_fra(tidspunkt) == pa


@pytest.mark.parametrize(("tidspunkt", "for_", "pa"), SOMMERTID, ids=["vår-2027", "høst-2026"])
def test_where_og_regelen_er_enige_over_sommertid(
    db: Session, lag_bruker, lag_oppdrag, sett_na, tidspunkt: datetime, for_: datetime, pa: datetime
) -> None:
    """AD-3, AD-9: `marker_utfort` (WHERE) lykkes nøyaktig når `kan_markere_utfort` sier ja, for valgt
    hjelper 23:59 og 00:00 lokal tid, og for eieren ett minutt før og på tidspunktet."""
    eier, hjelper = lag_bruker(), lag_bruker()
    sett_na(tidspunkt - timedelta(days=3))
    oppdrag = lag_oppdrag(oppdragsgiver=eier, tidspunkt=tidspunkt, status="hjelper_valgt",
                          valgt_hjelper_id=hjelper.id, versjon=2)
    for bruker, er_eier, na in (
        (hjelper, False, for_), (hjelper, False, pa), (eier, True, tidspunkt - MINUTT), (eier, True, tidspunkt),
    ):
        sett_na(na)
        forventet = kan_markere_utfort("hjelper_valgt", tidspunkt, er_eier=er_eier, er_valgt_hjelper=not er_eier,
                                       na=na)
        try:
            with db.begin_nested() as savepoint:
                marker_utfort(db, oppdrag.id, bruker_id=bruker.id)
                lyktes = les(db, oppdrag.id).status == "utfort"
                savepoint.rollback()  # tilbake til Hjelper valgt for neste forsøk
        except Konflikt:
            lyktes = False
        assert lyktes is forventet, (bruker.navn, na)
        assert les(db, oppdrag.id).status == "hjelper_valgt"


@pytest.mark.parametrize("na", [TORSDAG_2359, FREDAG_0000, FREDAG_1459, FREDAG_1500], ids=str)
@pytest.mark.parametrize("hvem", ["eier", "hjelper"])
def test_where_og_regelen_er_enige(db: Session, parter, sett_na, na: datetime, hvem: str) -> None:
    """AD-3: knappen (`kan_markere_utfort`) og serveren (`WHERE`) gir samme svar på begge sider av begge
    grensene."""
    sofie, jonas, _, oppdrag = parter
    sett_na(na)
    bruker = sofie if hvem == "eier" else jonas
    forventet = kan_markere_utfort("hjelper_valgt", TIDSPUNKT, er_eier=hvem == "eier",
                                   er_valgt_hjelper=hvem == "hjelper", na=na)
    try:
        i_savepoint(db, lambda: marker_utfort(db, oppdrag.id, bruker_id=bruker.id))
        lyktes = True
    except Konflikt:
        lyktes = False
    assert lyktes is forventet
    assert tilstand(db, oppdrag.id)[0] == ("utfort" if forventet else "hjelper_valgt")


# ---------- marker_utfort (FR-19, AD-2) ----------


@pytest.mark.parametrize("hvem", ["eier", "hjelper"])
def test_marker_utfort_gjor_overgangen(db: Session, parter, sett_na, hvem: str) -> None:
    """FR-19, AD-2: status `utfort`, `versjon` + 1, og `valgt_hjelper_id` beholdes, så erfaringen teller."""
    sofie, jonas, _, oppdrag = parter
    sett_na(FREDAG_1500)
    i_savepoint(db, lambda: marker_utfort(db, oppdrag.id, bruker_id=(sofie if hvem == "eier" else jonas).id))
    assert tilstand(db, oppdrag.id) == ("utfort", 3, jonas.id)


@pytest.mark.parametrize(("hvem", "na"), [("hjelper", TORSDAG_2359), ("eier", FREDAG_1459)])
def test_for_tidlig_gir_konflikt_og_ingen_endring(db: Session, parter, sett_na, hvem: str, na: datetime) -> None:
    """FR-19: en part som er for tidlig, får `Konflikt` («Oppdraget er endret. …») til detaljene."""
    sofie, jonas, _, oppdrag = parter
    sett_na(na)
    bruker = sofie if hvem == "eier" else jonas
    with pytest.raises(Konflikt) as konflikt:
        i_savepoint(db, lambda: marker_utfort(db, oppdrag.id, bruker_id=bruker.id))
    assert (konflikt.value.melding, konflikt.value.til_url) == (KONFLIKT, detaljer_url(oppdrag.id))
    assert tilstand(db, oppdrag.id) == ("hjelper_valgt", 2, jonas.id)


def test_ikke_part_gir_finnes_ikke(db: Session, parter, sett_na) -> None:
    """FR-9, FR-19: en annen bruker ved Hjelper valgt får `FinnesIkke` (404), og ingenting endres."""
    _, jonas, ola, oppdrag = parter
    sett_na(FREDAG_1500)
    with pytest.raises(FinnesIkke):
        i_savepoint(db, lambda: marker_utfort(db, oppdrag.id, bruker_id=ola.id))
    assert tilstand(db, oppdrag.id) == ("hjelper_valgt", 2, jonas.id)


def test_oppdrag_som_ikke_finnes_gir_finnes_ikke(db: Session, parter) -> None:
    _, jonas, _, _ = parter
    with pytest.raises(FinnesIkke):
        i_savepoint(db, lambda: marker_utfort(db, 999_999, bruker_id=jonas.id))


@pytest.mark.parametrize("status", ["apen", "utfort", "avbrutt"])
def test_feil_status(db: Session, lag_bruker, lag_oppdrag, sett_na, status: str) -> None:
    """FR-19: Åpen, Utført og Avbrutt gir `Konflikt` for partene, og ingenting endres. En som ikke er part,
    får 404 ved Utført og Avbrutt, og `Konflikt` ved Åpen (alle kan se et åpent oppdrag, FR-9)."""
    eier, hjelper, annen = lag_bruker(), lag_bruker(), lag_bruker()
    oppdrag = lag_oppdrag(oppdragsgiver=eier, tidspunkt=TIDSPUNKT, status=status,
                          valgt_hjelper_id=None if status == "apen" else hjelper.id, versjon=3)
    sett_na(FREDAG_1500)
    for_ = tilstand(db, oppdrag.id)
    for bruker in (eier, hjelper, annen):
        forventet = FinnesIkke if bruker is annen and status != "apen" else Konflikt
        with pytest.raises(forventet):
            i_savepoint(db, lambda: marker_utfort(db, oppdrag.id, bruker_id=bruker.id))
        assert tilstand(db, oppdrag.id) == for_


def test_andre_gang_gir_konflikt(db: Session, parter, sett_na) -> None:
    """NFR-5: dobbeltklikk, to faner eller den andre parten var først: den andre gir `Konflikt`, og `versjon`
    er økt én gang."""
    sofie, jonas, _, oppdrag = parter
    sett_na(FREDAG_1500)
    i_savepoint(db, lambda: marker_utfort(db, oppdrag.id, bruker_id=jonas.id))
    for bruker in (jonas, sofie):
        with pytest.raises(Konflikt):
            i_savepoint(db, lambda: marker_utfort(db, oppdrag.id, bruker_id=bruker.id))
    assert tilstand(db, oppdrag.id) == ("utfort", 3, jonas.id)


def test_last_database_gir_konflikt(db: Session, parter, sett_na, monkeypatch: pytest.MonkeyPatch) -> None:
    """AD-2: «database is locked» i den betingede `UPDATE`-en gir `Konflikt`, ikke 500."""
    _, jonas, _, oppdrag = parter
    sett_na(FREDAG_1500)
    ekte = Session.execute

    def execute(self, statement, *args, **kwargs):
        if isinstance(statement, Update) and statement.table.name == "oppdrag":
            raise OperationalError("UPDATE oppdrag ...", {}, sqlite3.OperationalError("database is locked"))
        return ekte(self, statement, *args, **kwargs)

    monkeypatch.setattr(Session, "execute", execute)
    with pytest.raises(Konflikt) as konflikt:
        marker_utfort(db, oppdrag.id, bruker_id=jonas.id)
    assert konflikt.value.melding == KONFLIKT


def test_endre_status_uten_ekstra_vilkar_er_som_for(db: Session, parter) -> None:
    """AD-2: uten `ekstra_vilkar` og `bruker_id` er `endre_status` uendret (avbrudd fra Hjelper valgt)."""
    sofie, jonas, _, oppdrag = parter
    endre_status(db, oppdrag.id, fra="hjelper_valgt", til="avbrutt", oppdragsgiver_id=sofie.id)
    assert tilstand(db, oppdrag.id) == ("avbrutt", 3, jonas.id)


# ---------- kan_markere: bekreftelsessiden (FR-19, FR-9) ----------


def test_kan_markere_gir_oppdraget_nar_det_er_lov(db: Session, parter, sett_na) -> None:
    sofie, jonas, _, oppdrag = parter
    sett_na(FREDAG_0000)
    assert kan_markere(db, oppdrag.id, bruker_id=jonas.id).id == oppdrag.id
    sett_na(FREDAG_1500)
    assert kan_markere(db, oppdrag.id, bruker_id=sofie.id).er_eier is True


@pytest.mark.parametrize(("hvem", "na"), [
    ("hjelper", TORSDAG_2359), ("eier", FREDAG_1459), ("annen", FREDAG_1500),
])
def test_kan_markere_gir_404_ellers(db: Session, parter, sett_na, hvem: str, na: datetime) -> None:
    """FR-19, FR-9: 404 når handlingen ikke er lov akkurat nå, som `kan_trekke_seg`."""
    sofie, jonas, ola, oppdrag = parter
    sett_na(na)
    bruker = {"eier": sofie, "hjelper": jonas, "annen": ola}[hvem]
    with pytest.raises(FinnesIkke):
        kan_markere(db, oppdrag.id, bruker_id=bruker.id)


@pytest.mark.parametrize("status", ["apen", "utfort", "avbrutt"])
def test_kan_markere_gir_404_ved_feil_status(db: Session, lag_bruker, lag_oppdrag, sett_na, status: str) -> None:
    eier, hjelper = lag_bruker(), lag_bruker()
    oppdrag = lag_oppdrag(oppdragsgiver=eier, tidspunkt=TIDSPUNKT, status=status,
                          valgt_hjelper_id=None if status == "apen" else hjelper.id)
    sett_na(FREDAG_1500)
    for bruker in (eier, hjelper):
        with pytest.raises(FinnesIkke):
            kan_markere(db, oppdrag.id, bruker_id=bruker.id)
    with pytest.raises(FinnesIkke):
        kan_markere(db, 999_999, bruker_id=eier.id)


# ---------- merket «Er jobben gjort?» (FR-18, AD-3) ----------


def test_merket_hos_oppdragsgiveren() -> None:
    """FR-18: «Er jobben gjort?» ved Hjelper valgt fra og med tidspunktet (`utgatt`), og ellers ikke."""
    assert ER_JOBBEN_GJORT == "Er jobben gjort?"
    assert merker_lagt_ut("hjelper_valgt", TIDSPUNKT, na=FREDAG_1459) == ()
    assert merker_lagt_ut("hjelper_valgt", TIDSPUNKT, na=FREDAG_1500) == (ER_JOBBEN_GJORT,)
    for status in ("apen", "utfort", "avbrutt"):
        assert ER_JOBBEN_GJORT not in merker_lagt_ut(status, TIDSPUNKT, na=FREDAG_1500), status


def test_merket_hos_valgt_hjelper() -> None:
    """FR-18: «Er jobben gjort?» for «Du er valgt» fra og med tidspunktet, ikke ved midnatt, og aldri for
    situasjonene «Utført», «Avbrutt» eller «Ikke valgt»."""
    assert merker_hjelper(DU_ER_VALGT, None, None, tidspunkt=TIDSPUNKT, na=FREDAG_0000) == ()
    assert merker_hjelper(DU_ER_VALGT, None, None, tidspunkt=TIDSPUNKT, na=FREDAG_1459) == ()
    assert merker_hjelper(DU_ER_VALGT, None, None, tidspunkt=TIDSPUNKT, na=FREDAG_1500) == (ER_JOBBEN_GJORT,)
    for situasjon in (UTFORT, "Avbrutt", "Ikke valgt"):
        assert merker_hjelper(situasjon, None, None, tidspunkt=TIDSPUNKT, na=FREDAG_1500) == (), situasjon


def test_merket_gir_trenger_handling_og_tall_hos_begge(db: Session, parter, sett_na) -> None:
    """FR-18, NFR-11: etter tidspunktet står oppdraget under «Trenger handling» i begge fanene og teller i
    menyen for begge parter. Før står det under «Pågår», uten tall."""
    sofie, jonas, _, oppdrag = parter
    sett_na(FREDAG_1459)
    assert (lagt_ut_av(db, sofie.id)[0].gruppe, antall_trenger_handling(db, sofie.id)) == (PAGAR, 0)
    assert (hjelper_med(db, jonas.id)[0].gruppe, antall_trenger_handling(db, jonas.id)) == (PAGAR, 0)
    sett_na(FREDAG_1500)
    rad = lagt_ut_av(db, sofie.id)[0]
    assert (rad.merker, rad.gruppe, antall_trenger_handling(db, sofie.id)) == ((ER_JOBBEN_GJORT,), TRENGER_HANDLING, 1)
    rad = hjelper_med(db, jonas.id)[0]
    assert (rad.situasjon, rad.merker, rad.gruppe) == (DU_ER_VALGT, (ER_JOBBEN_GJORT,), TRENGER_HANDLING)
    assert antall_trenger_handling(db, jonas.id) == 1


def test_etter_utfort_er_merket_borte(db: Session, parter, sett_na) -> None:
    """FR-18, FR-19: etter markeringen har ingen av partene merket eller tall. Hjelperen ser situasjonen
    «Utført» under «Ferdige», og eieren status Utført under «Ferdige»."""
    sofie, jonas, _, oppdrag = parter
    sett_na(FREDAG_1500)
    i_savepoint(db, lambda: marker_utfort(db, oppdrag.id, bruker_id=sofie.id))
    rad = lagt_ut_av(db, sofie.id)[0]
    assert (rad.status, rad.merker, rad.gruppe, rad.hjelper) == ("utfort", (), FERDIGE, "Jonas Dahl")
    rad = hjelper_med(db, jonas.id)[0]
    assert (rad.situasjon, rad.merker, rad.gruppe, rad.lenke) == (UTFORT, (), FERDIGE, True)
    assert antall_trenger_handling(db, sofie.id) == antall_trenger_handling(db, jonas.id) == 0


# ---------- etter Utført (FR-6, FR-7, FR-16) ----------


def test_etter_utfort_kan_det_ikke_redigeres_eller_avbrytes(db: Session, parter, sett_na) -> None:
    """FR-6, FR-7, FR-19: et utført oppdrag kan ikke redigeres eller avbrytes. Begge gir `Konflikt`."""
    sofie, jonas, _, oppdrag = parter
    sett_na(FREDAG_1500)
    i_savepoint(db, lambda: marker_utfort(db, oppdrag.id, bruker_id=jonas.id))
    dato, klokkeslett = tid.skjemaverdier(TIDSPUNKT + timedelta(days=3))
    with pytest.raises(Konflikt):
        i_savepoint(db, lambda: rediger_oppdrag(
            db, oppdrag.id, oppdragsgiver_id=sofie.id, beskrivelse="Trenger noen som kan bære.", tittel="Ny tittel",
            kategori="annet", postnummer="0571", dato=dato, klokkeslett=klokkeslett, tilbud="belop", belop="300",
        ))
    with pytest.raises(Konflikt):
        i_savepoint(db, lambda: avbryt_oppdrag(db, oppdrag.id, oppdragsgiver_id=sofie.id))
    lagret = les(db, oppdrag.id)
    assert (lagret.status, lagret.versjon, lagret.tittel) == ("utfort", 3, "Måke snø i innkjørselen")


def test_etter_utfort_star_telefonboksen_bare_for_partene(db: Session, parter, sett_na) -> None:
    """FR-16, AD-16: telefonboksen står fortsatt for begge parter, og aldri for andre (Ola får ikke engang
    se oppdraget, FR-9)."""
    sofie, jonas, ola, oppdrag = parter
    sett_na(FREDAG_1500)
    i_savepoint(db, lambda: marker_utfort(db, oppdrag.id, bruker_id=jonas.id))
    visning = hent_for_visning(db, oppdrag.id, sofie.id)
    assert telefon_for_motpart(db, visning, sofie.id).nummer == "410 00 006"
    assert telefon_for_motpart(db, visning, jonas.id).nummer == "410 00 005"
    assert telefon_for_motpart(db, visning, ola.id) is None
