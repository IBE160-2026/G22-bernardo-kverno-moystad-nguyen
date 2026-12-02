"""«Trenger handling», grupper og tall i menyen: radene i I/O-matrisen i spec 3.5.

FR-17, FR-18, NFR-11, AR-13, AD-3, AD-16, UX-DR9, UX-DR23. Første del går direkte mot de rene
funksjonene i servicen: én test per rad i situasjonstabellen i FR-18 (gruppe og lenke), én test per
merke med `sett_na` på begge sider av tidspunktet, gruppene for lagt ut, sorteringen med like
tidspunkt, standardfanen og menytallet. Andre del går over HTTP med eksempeldataene fra seed.
Klokka står fast på tirsdag 24.11.2026 kl. 13:00 norsk tid.

Seed (story 3.1–3.4): Kari har «Velg hjelper» på «Måke snø i innkjørselen» og «Raking av løv i
hagen» og «Tidspunktet er passert» på «Bære ved opp til tredje etasje» (3). Ola har «Oppdraget er
endret …» på «Raking av løv i hagen» (1). Nora har «Hjelperen trakk seg» på «Måke trappa før
helgen» (1). Sofie og Jonas har «Er jobben gjort?» på «Bære ut gammelt kjøleskap» (1 hver, story 4.1).
Amir har ingen merker.
"""

from __future__ import annotations

import html as html_lib
import re
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app import seed
from app.oppdrag.models import TidligereHjelper
from app.oppdrag.service import (
    AVBRUTT,
    DU_ER_IKKE_LENGER_VALGT,
    DU_ER_VALGT,
    DU_TRAKK_DEG,
    ENDRET_ETTER_INTERESSE,
    FANE_HJELPER,
    FANE_LAGT_UT,
    FERDIGE,
    HJELPEREN_TRAKK_SEG,
    IKKE_VALGT,
    PAGAR,
    SITUASJON_PASSERT,
    TIDSPUNKTET_ER_PASSERT,
    TRENGER_HANDLING,
    UTFORT,
    VELG_HJELPER,
    VENTER_PA_SVAR,
    HjelperRad,
    OppdragRad,
    antall_trenger_handling,
    gruppe_hjelper,
    gruppe_lagt_ut,
    hjelper_med,
    hjelperen_trakk_seg,
    kan_apnes,
    lagt_ut_av,
    merker_hjelper,
    merker_lagt_ut,
    situasjon_hjelper,
    sorter_i_grupper,
    standardfane,
)

from .test_avbryte import avbryt
from .test_interesse import faner, hjelper_rader, meld
from .test_mine_oppdrag import forklaring, menytall
from .test_mine_oppdrag import rader as lagt_ut_rader
from .test_redigere import hent_testbruker, lagre, oppdrag_med_tittel
from .test_velge import velg

T0 = datetime(2026, 11, 24, 12, 0, tzinfo=timezone.utc)
TIDSPUNKT = datetime(2026, 11, 26, 9, 0, tzinfo=timezone.utc)
SEKUND = timedelta(seconds=1)
FOR = TIDSPUNKT - SEKUND  # tidspunktet er ikke passert
PA = TIDSPUNKT  # `utgatt` er `tidspunkt <= na`, så tidspunktet er passert

BAERE = "Bære ved opp til tredje etasje"
MAKE = "Måke snø i innkjørselen"
RAKING = "Raking av løv i hagen"
NETTBRETT = "Hjelp med nytt nettbrett"
LUFTE = "Lufte hunden mens jeg er bortreist"
LYSPAERE = "Bytte lyspære i taket"
TRAPPA = "Måke trappa før helgen"
GARDINER = "Henge opp gardiner"
KJOLESKAP = "Bære ut gammelt kjøleskap"


# ======================= de rene funksjonene (FR-18, AD-3) =======================


# ---------- situasjonstabellen i FR-18: gruppe og lenke, én test per rad ----------

# (situasjonen i FR-18, status, valgt hjelper, har interesse, tidligere, tidspunkt passert,
#  forventet situasjon, gruppe uten merke, lenkerad). Brukeren har id 1, og en annen hjelper 2.
SITUASJONSTABELLEN = [
    ("har interesse, Åpen, ikke passert", "apen", None, True, None, False, VENTER_PA_SVAR, PAGAR, True),
    ("har interesse, utgått", "apen", None, True, None, True, SITUASJON_PASSERT, FERDIGE, True),
    ("har interesse, en annen valgt", "hjelper_valgt", 2, True, None, False, IKKE_VALGT, FERDIGE, False),
    ("har interesse, Avbrutt uten valgt", "avbrutt", None, True, None, False, AVBRUTT, FERDIGE, False),
    ("valgt hjelper, Hjelper valgt", "hjelper_valgt", 1, False, None, False, DU_ER_VALGT, PAGAR, True),
    ("valgt hjelper, Utført", "utfort", 1, False, None, True, UTFORT, FERDIGE, True),
    ("valgt hjelper, Avbrutt", "avbrutt", 1, False, None, False, AVBRUTT, FERDIGE, True),
    ("fjernet", "apen", None, False, "fjernet", False, DU_ER_IKKE_LENGER_VALGT, FERDIGE, True),
    ("trakk seg", "apen", None, False, "trakk_seg", False, DU_TRAKK_DEG, FERDIGE, True),
]


@pytest.mark.parametrize(
    ("status", "valgt", "interesse", "tidligere", "passert", "situasjon", "gruppe", "lenke"),
    [rad[1:] for rad in SITUASJONSTABELLEN],
    ids=[rad[0] for rad in SITUASJONSTABELLEN],
)
def test_situasjonstabellen_gruppe_og_lenke(
    status: str, valgt: int | None, interesse: bool, tidligere: str | None, passert: bool,
    situasjon: str, gruppe: str, lenke: bool,
) -> None:
    """FR-18: hver rad i situasjonstabellen gir én situasjon, én gruppe og om raden er en lenke.

    Uten merke gir «Venter på svar» og «Du er valgt» «Pågår», og de sju andre «Ferdige», også når
    oppdraget fortsatt er Åpent. Situasjonene er ikke merker, så ingen av radene får «Trenger
    handling» uten et merke. Med et merke står alle under «Trenger handling».
    """
    na = PA if passert else FOR
    funnet = situasjon_hjelper(
        status, TIDSPUNKT, valgt, 1, na=na, har_interesse=interesse, tidligere=tidligere
    )
    assert funnet == situasjon
    assert gruppe_hjelper(funnet, ()) == gruppe
    assert gruppe_hjelper(funnet, (ENDRET_ETTER_INTERESSE,)) == TRENGER_HANDLING
    assert kan_apnes(funnet, er_valgt_hjelper=valgt == 1, status=status) is lenke


def test_situasjoner_er_ikke_merker() -> None:
    """FR-18: «Tidspunktet er passert» er en situasjon i hjelper-fanen og gir «Ferdige», selv om
    oppdragsgiveren har et merke med samme tekst."""
    assert gruppe_hjelper(SITUASJON_PASSERT, ()) == FERDIGE
    assert merker_hjelper(SITUASJON_PASSERT, T0 - timedelta(days=2), T0, tidspunkt=T0 - timedelta(days=1),
                          na=T0) == ()
    assert gruppe_lagt_ut("apen", (TIDSPUNKTET_ER_PASSERT,)) == TRENGER_HANDLING


# ---------- merkene, én test per merke, med `sett_na` på begge sider ----------


def test_merket_velg_hjelper() -> None:
    """FR-18: «Velg hjelper» ved Åpen, ikke passert og minst én interessert. Er tidspunktet passert,
    står «Tidspunktet er passert» i stedet. Ingen interesserte, Hjelper valgt og Avbrutt gir ikke merket."""
    assert merker_lagt_ut("apen", TIDSPUNKT, na=FOR, antall_interesserte=1) == (VELG_HJELPER,)
    assert merker_lagt_ut("apen", TIDSPUNKT, na=PA, antall_interesserte=1) == (TIDSPUNKTET_ER_PASSERT,)
    assert merker_lagt_ut("apen", TIDSPUNKT, na=FOR, antall_interesserte=0) == ()
    for status in ("hjelper_valgt", "utfort", "avbrutt"):
        assert merker_lagt_ut(status, TIDSPUNKT, na=FOR, antall_interesserte=2) == (), status
    assert VELG_HJELPER == "Velg hjelper"


def test_merket_tidspunktet_er_passert() -> None:
    """FR-8, FR-18: bare ved Åpen, fra og med tidspunktet (`utgatt`), med eller uten interesserte."""
    assert merker_lagt_ut("apen", TIDSPUNKT, na=FOR) == ()
    assert merker_lagt_ut("apen", TIDSPUNKT, na=PA) == (TIDSPUNKTET_ER_PASSERT,)
    assert merker_lagt_ut("apen", TIDSPUNKT, na=PA, antall_interesserte=3) == (TIDSPUNKTET_ER_PASSERT,)
    for status in ("utfort", "avbrutt"):
        assert merker_lagt_ut(status, TIDSPUNKT, na=PA) == (), status
    # Ved Hjelper valgt står «Er jobben gjort?» i stedet (story 4.1, test_utfort_regler.py).
    assert TIDSPUNKTET_ER_PASSERT not in merker_lagt_ut("hjelper_valgt", TIDSPUNKT, na=PA)


@pytest.mark.parametrize("na", [FOR, PA], ids=["for", "passert"])
def test_merket_hjelperen_trakk_seg(na: datetime) -> None:
    """FR-17, FR-18, FR-4: Åpen og nyeste rad `trakk_seg` eller `slettet`, også etter tidspunktet.
    `fjernet`, ingen rad og andre statuser gir ikke merket."""
    assert hjelperen_trakk_seg("apen", "trakk_seg") and hjelperen_trakk_seg("apen", "slettet")
    assert not hjelperen_trakk_seg("apen", "fjernet") and not hjelperen_trakk_seg("apen", None)
    for status in ("hjelper_valgt", "utfort", "avbrutt"):
        assert not hjelperen_trakk_seg(status, "trakk_seg"), status
    merker = merker_lagt_ut("apen", TIDSPUNKT, na=na, hjelperen_trakk_seg=True)
    assert merker == ((HJELPEREN_TRAKK_SEG,) if na == FOR else (HJELPEREN_TRAKK_SEG, TIDSPUNKTET_ER_PASSERT))
    assert HJELPEREN_TRAKK_SEG == "Hjelperen trakk seg"


def test_merkene_i_fast_rekkefolge() -> None:
    """FR-18: alle merkene vises, i rekkefølgen «Hjelperen trakk seg», «Velg hjelper», «Tidspunktet er
    passert». «Velg hjelper» og «Tidspunktet er passert» står aldri sammen."""
    assert merker_lagt_ut("apen", TIDSPUNKT, na=FOR, antall_interesserte=1, hjelperen_trakk_seg=True) == (
        HJELPEREN_TRAKK_SEG, VELG_HJELPER,
    )
    assert merker_lagt_ut("apen", TIDSPUNKT, na=PA, antall_interesserte=1, hjelperen_trakk_seg=True) == (
        HJELPEREN_TRAKK_SEG, TIDSPUNKTET_ER_PASSERT,
    )


def test_merket_oppdraget_er_endret(db: Session, lag_oppdrag, lag_interesse, lag_bruker, sett_na) -> None:
    """FR-6, FR-18: bare ved «Venter på svar». Etter tidspunktet er situasjonen «Tidspunktet er passert»,
    og merket forsvinner, så raden går fra «Trenger handling» til «Ferdige»."""
    sett_na(T0)
    ola = lag_bruker()
    oppdrag = lag_oppdrag(tidspunkt=TIDSPUNKT, vesentlig_endret=T0)
    lag_interesse(oppdrag, bruker=ola, opprettet=T0 - timedelta(hours=1))
    sett_na(FOR)
    rad = hjelper_med(db, ola.id)[0]
    assert (rad.situasjon, rad.merker, rad.gruppe) == (VENTER_PA_SVAR, (ENDRET_ETTER_INTERESSE,), TRENGER_HANDLING)
    assert antall_trenger_handling(db, ola.id) == 1
    sett_na(PA)
    rad = hjelper_med(db, ola.id)[0]
    assert (rad.situasjon, rad.merker, rad.gruppe) == (SITUASJON_PASSERT, (), FERDIGE)
    assert antall_trenger_handling(db, ola.id) == 0


# ---------- gruppene for lagt ut ----------


@pytest.mark.parametrize(
    ("status", "gruppe"),
    [("apen", PAGAR), ("hjelper_valgt", PAGAR), ("utfort", FERDIGE), ("avbrutt", FERDIGE)],
)
def test_gruppene_for_lagt_ut(status: str, gruppe: str) -> None:
    """FR-18: uten merke gir Åpen og Hjelper valgt «Pågår», og Utført og Avbrutt «Ferdige». Med merke
    blir det «Trenger handling»."""
    assert gruppe_lagt_ut(status, ()) == gruppe
    assert gruppe_lagt_ut(status, (VELG_HJELPER,)) == TRENGER_HANDLING


# ---------- sorteringen (FR-18, FR-10) ----------


def _rad(id: int, tidspunkt: datetime, status: str = "apen", merker: tuple[str, ...] = ()) -> OppdragRad:
    return OppdragRad(id=id, tittel=f"Oppdrag {id}", status=status, tidspunkt=tidspunkt, merker=merker)


def test_sorter_i_grupper_uten_tomme_grupper() -> None:
    """FR-18: gruppene i rekkefølgen «Trenger handling», «Pågår», «Ferdige». En gruppe uten rader er ikke
    med, og hver rad står i nøyaktig én gruppe."""
    rader = [_rad(1, T0, "utfort"), _rad(2, T0 + timedelta(days=1), merker=(VELG_HJELPER,))]
    grupper = sorter_i_grupper(rader)
    assert [(g.navn, g.nokkel, [r.id for r in g.rader]) for g in grupper] == [
        (TRENGER_HANDLING, "trenger-handling", [2]),
        (FERDIGE, "ferdige", [1]),
    ]
    assert sorter_i_grupper([]) == []


def test_sorteringen_i_gruppene() -> None:
    """FR-18: «Trenger handling» og «Pågår» med tidligste tidspunkt først, «Ferdige» med nyeste først."""
    rader = [  # sortert som fra `lagt_ut_av`: tidspunkt, så lagt ut, så id
        _rad(1, T0 - timedelta(days=3), "avbrutt"),
        _rad(2, T0 - timedelta(days=2), merker=(TIDSPUNKTET_ER_PASSERT,)),
        _rad(3, T0 + timedelta(days=1)),
        _rad(4, T0 + timedelta(days=2), merker=(VELG_HJELPER,)),
        _rad(5, T0 + timedelta(days=3), "hjelper_valgt"),
        _rad(6, T0 + timedelta(days=4), "utfort"),
    ]
    grupper = {g.navn: [r.id for r in g.rader] for g in sorter_i_grupper(rader)}
    assert grupper == {TRENGER_HANDLING: [2, 4], PAGAR: [3, 5], FERDIGE: [6, 1]}


def test_like_tidspunkt_eldste_utlagte_forst_ogsa_i_ferdige(
    db: Session, lag_oppdrag, lag_bruker, sett_na
) -> None:
    """FR-18, FR-10: like tidspunkt gir eldste utlagte først, så id, i alle tre gruppene. «Nyeste først»
    i «Ferdige» gjelder bare tidspunktet."""
    sett_na(T0)
    kari = lag_bruker()
    pa = T0 + timedelta(days=2)
    ider: dict[str, list[int]] = {}
    for gruppe, status in ((PAGAR, "apen"), (FERDIGE, "avbrutt"), (TRENGER_HANDLING, "apen")):
        tid = T0 - timedelta(days=1) if gruppe == TRENGER_HANDLING else pa
        nyest = lag_oppdrag(oppdragsgiver=kari, status=status, tidspunkt=tid, opprettet=T0 - timedelta(hours=1))
        eldst = lag_oppdrag(oppdragsgiver=kari, status=status, tidspunkt=tid, opprettet=T0 - timedelta(days=2))
        likt_a = lag_oppdrag(oppdragsgiver=kari, status=status, tidspunkt=tid, opprettet=T0 - timedelta(days=1))
        likt_b = lag_oppdrag(oppdragsgiver=kari, status=status, tidspunkt=tid, opprettet=T0 - timedelta(days=1))
        ider[gruppe] = [eldst.id, likt_a.id, likt_b.id, nyest.id]
    grupper = {g.navn: [r.id for r in g.rader] for g in sorter_i_grupper(lagt_ut_av(db, kari.id))}
    assert grupper == ider


# ---------- standardfanen (UX-DR23) ----------


def _hjelper(merker: tuple[str, ...] = ()) -> HjelperRad:
    return HjelperRad(id=9, tittel="Hjelp", status="apen", tidspunkt=T0, situasjon=VENTER_PA_SVAR,
                      lenke=True, merker=merker)


@pytest.mark.parametrize(
    ("lagt_ut", "hjelper", "fane"),
    [
        ([], [], FANE_LAGT_UT),
        ([_rad(1, T0)], [_hjelper()], FANE_LAGT_UT),
        ([_rad(1, T0, merker=(VELG_HJELPER,))], [], FANE_LAGT_UT),
        ([_rad(1, T0)], [_hjelper((ENDRET_ETTER_INTERESSE,))], FANE_HJELPER),
        ([], [_hjelper((ENDRET_ETTER_INTERESSE,))], FANE_HJELPER),
        ([_rad(1, T0, merker=(VELG_HJELPER,))], [_hjelper((ENDRET_ETTER_INTERESSE,))], FANE_LAGT_UT),
    ],
    ids=["ingen-rader", "ingen-merker", "bare-lagt-ut", "bare-hjelper", "bare-hjelper-uten-egne", "begge"],
)
def test_standardfane(lagt_ut: list, hjelper: list, fane: str) -> None:
    """UX-DR23: fanen med «Trenger handling», «lagt ut» når begge har det, og ellers «lagt ut»."""
    assert standardfane(lagt_ut, hjelper) == fane


# ---------- menytallet (NFR-11, AR-13) ----------


def test_menytallet_teller_ett_oppdrag_med_flere_merker_en_gang(
    db: Session, lag_oppdrag, lag_interesse, lag_bruker, sett_na
) -> None:
    """FR-18, NFR-11: «Hjelperen trakk seg» og «Velg hjelper» på samme oppdrag gir 1."""
    sett_na(T0)
    kari, jonas = lag_bruker(), lag_bruker()
    oppdrag = lag_oppdrag(oppdragsgiver=kari, tidspunkt=TIDSPUNKT)
    db.add(TidligereHjelper(oppdrag_id=oppdrag.id, bruker_id=jonas.id, arsak="trakk_seg", tidspunkt=T0))
    db.commit()
    lag_interesse(oppdrag)
    rad = lagt_ut_av(db, kari.id)[0]
    assert rad.merker == (HJELPEREN_TRAKK_SEG, VELG_HJELPER)
    assert antall_trenger_handling(db, kari.id) == 1


def test_menytallet_teller_begge_fanene(db: Session, lag_oppdrag, lag_interesse, lag_bruker, sett_na) -> None:
    """FR-18, NFR-11, AR-13: tallet er antall rader med merker i «lagt ut» pluss i «hjelper med», og er
    lik det lista viser (AD-3)."""
    sett_na(T0)
    kari, nora = lag_bruker(), lag_bruker()
    eget = lag_oppdrag(oppdragsgiver=kari, tidspunkt=TIDSPUNKT)
    lag_interesse(eget)  # «Velg hjelper»
    lag_oppdrag(oppdragsgiver=kari, tidspunkt=T0 - timedelta(days=1))  # «Tidspunktet er passert»
    lag_oppdrag(oppdragsgiver=kari, tidspunkt=TIDSPUNKT)  # ingen merker
    andres = lag_oppdrag(oppdragsgiver=nora, tidspunkt=TIDSPUNKT, vesentlig_endret=T0)
    lag_interesse(andres, bruker=kari, opprettet=T0 - timedelta(hours=1))  # «Oppdraget er endret …»
    lag_interesse(lag_oppdrag(oppdragsgiver=nora, tidspunkt=TIDSPUNKT), bruker=kari)  # «Venter på svar»
    lagt_ut, hjelper = lagt_ut_av(db, kari.id), hjelper_med(db, kari.id)
    assert sum(1 for r in lagt_ut if r.merker) == 2 and sum(1 for r in hjelper if r.merker) == 1
    assert antall_trenger_handling(db, kari.id) == 3
    assert not db.new and not db.dirty and not db.deleted  # ingenting lagres (AD-3)


def test_hjelperen_trakk_seg_fra_nyeste_rad(db: Session, lag_oppdrag, lag_bruker, sett_na) -> None:
    """FR-17, FR-18, AD-3: den nyeste raden i `tidligere_hjelper` (tidspunkt, så id) avgjør. Bare
    `fjernet`-rader gir ikke merket, og en `fjernet` etter `trakk_seg` tar det bort."""
    sett_na(T0)
    kari, jonas, sofie = lag_bruker(), lag_bruker(), lag_bruker()
    oppdrag = lag_oppdrag(oppdragsgiver=kari, tidspunkt=TIDSPUNKT)

    def rad(bruker, arsak: str, tidspunkt: datetime) -> None:
        db.add(TidligereHjelper(oppdrag_id=oppdrag.id, bruker_id=bruker.id, arsak=arsak, tidspunkt=tidspunkt))
        db.commit()

    rad(sofie, "fjernet", T0 - timedelta(hours=2))
    assert lagt_ut_av(db, kari.id)[0].merker == ()
    rad(jonas, "trakk_seg", T0 - timedelta(hours=1))
    assert lagt_ut_av(db, kari.id)[0].merker == (HJELPEREN_TRAKK_SEG,)
    rad(sofie, "fjernet", T0 - timedelta(hours=1))  # samme tidspunkt, høyere id
    assert lagt_ut_av(db, kari.id)[0].merker == ()
    rad(jonas, "slettet", T0)
    assert lagt_ut_av(db, kari.id)[0].merker == (HJELPEREN_TRAKK_SEG,)


# ======================= over HTTP, med seed =======================


@pytest.fixture
def seed_data(db: Session, sett_na) -> None:
    sett_na(T0)
    seed.last_eksempeldata(db)
    db.commit()


@pytest.fixture
def som(klient: TestClient, db: Session, logg_inn_som, seed_data):
    def _som(navn: str) -> TestClient:
        klient.cookies.clear()
        logg_inn_som(klient, hent_testbruker(db, navn))
        return klient

    return _som


def grupper(html: str) -> list[tuple[str, list[str]]]:
    """(gruppenavn, titlene i rekkefølge) for hver gruppe på siden. Sjekker `h2`, id og `aria-labelledby`."""
    ut = []
    for nokkel, navn, innhold in re.findall(
        r'<section class="gruppe" aria-labelledby="gruppe-([a-z-]+)">\s*'
        r'<h2 class="gruppe__overskrift" id="gruppe-\1">([^<]+)</h2>\s*<ul class="listerader">(.*?)</ul>\s*</section>',
        html, re.S,
    ):
        titler = re.findall(r'<p class="listerad__tittel" id="[^"]+">(?:<a [^>]*>)?([^<]*)', innhold)
        ut.append((navn, [html_lib.unescape(t) for t in titler]))
    assert len(ut) == html.count('<section class="gruppe"')
    return ut


def aktiv_fane(html: str) -> str:
    aktive = [href for href, current, _ in faner(html) if current == "page"]
    assert len(aktive) == 1
    return aktive[0]


# ---------- Kari, lagt ut (matriseraden «Kari, lagt ut», akseptansekriterium 1) ----------


def test_kari_lagt_ut_i_tre_grupper(som) -> None:
    """FR-18, UX-DR23: «Mine oppdrag» åpner «lagt ut» med linja og tallet 3, og tre grupper som h2:
    «Trenger handling» etter tidspunkt, «Pågår» og «Ferdige» med nyeste først. «Bære ved» har
    snarveiene, og merkene står ordrett."""
    html = som("kari").get("/mine-oppdrag").text
    assert aktiv_fane(html) == "/mine-oppdrag?fane=lagt-ut"
    assert "<title>Mine oppdrag: Oppdrag jeg har lagt ut – Nabolagshelten</title>" in html
    assert forklaring(html) == "3 oppdrag trenger at du gjør noe."
    assert menytall(html, "topp") == menytall(html, "bunn") == ("3", ", 3 trenger handling")
    assert grupper(html) == [
        (TRENGER_HANDLING, [BAERE, MAKE, RAKING]),
        (PAGAR, [NETTBRETT]),
        (FERDIGE, [LUFTE, LYSPAERE]),
    ]
    funnet = {r["tittel"]: r for r in lagt_ut_rader(html)}
    assert funnet[BAERE]["merker"] == ["Tidspunktet er passert"]
    assert funnet[MAKE]["merker"] == funnet[RAKING]["merker"] == ["Velg hjelper"]
    assert "Endre tidspunkt" in funnet[BAERE]["blokk"] and "Avbryt oppdrag" in funnet[BAERE]["blokk"]
    assert html.count('class="listerad__handlinger"') == 1
    # Fanene har ingen h2; gruppene er de eneste h2 utenom dialogen til snarveiene.
    assert html.index('<nav class="faner"') < html.index("<h2")
    assert re.findall(r'<h2 class="gruppe__overskrift"[^>]*>([^<]+)</h2>', html) == [TRENGER_HANDLING, PAGAR, FERDIGE]


# ---------- standardfanen (matriseraden «Standardfane», akseptansekriterium 2) ----------


def test_ola_uten_fane_far_hjelper_fanen(som) -> None:
    """UX-DR23: Ola har merke bare i hjelper-fanen, så den åpnes uten `fane`, med `aria-current`,
    `<title>` og «Raking av løv i hagen» med merket under «Trenger handling»."""
    html = som("ola").get("/mine-oppdrag").text
    assert aktiv_fane(html) == "/mine-oppdrag?fane=hjelper"
    assert "<title>Mine oppdrag: Oppdrag jeg hjelper med – Nabolagshelten</title>" in html
    rad = next(r for r in hjelper_rader(html) if r["tittel"] == RAKING)
    assert "Må gjøres: </span>Oppdraget er endret etter at du meldte interesse" in rad["blokk"]
    assert grupper(html)[0] == (TRENGER_HANDLING, [RAKING])


@pytest.mark.parametrize(("navn", "fane"), [("kari", "lagt-ut"), ("amir", "lagt-ut"), ("jonas", "hjelper"),
                                            ("nora", "lagt-ut"), ("sofie", "lagt-ut")])
def test_standardfanen_for_de_andre(som, navn: str, fane: str) -> None:
    """UX-DR23: Kari (merker bare i «lagt ut»), Nora og Sofie (merke i «lagt ut»), og Amir uten merker
    åpner «lagt ut». Jonas har «Er jobben gjort?» bare i hjelper-fanen (story 4.1) og åpner den."""
    assert aktiv_fane(som(navn).get("/mine-oppdrag").text) == f"/mine-oppdrag?fane={fane}"


def test_bruker_med_merker_i_begge_far_lagt_ut(som, db: Session, lag_oppdrag) -> None:
    """UX-DR23: med merker i begge fanene åpnes «lagt ut». Ola får et eget utgått oppdrag."""
    lag_oppdrag(oppdragsgiver=hent_testbruker(db, "ola"), tidspunkt=T0 - timedelta(hours=1), tittel="Olas utgåtte")
    html = som("ola").get("/mine-oppdrag").text
    assert aktiv_fane(html) == "/mine-oppdrag?fane=lagt-ut"
    assert menytall(html, "topp") == ("2", ", 2 trenger handling")


def test_eier_kommer_tilbake_til_lagt_ut_etter_siste_merke(som, db: Session, lag_oppdrag) -> None:
    """FR-7, UX-DR23 (review 3.5): Ola avbryter sitt eneste oppdrag med merke fra «Mine oppdrag». Da har
    bare hjelper-fanen merker, men 303, «Behold oppdraget» og «Tilbake» går til `?fane=lagt-ut`, så han
    ser kvitteringen sammen med raden under «Ferdige»."""
    olas = lag_oppdrag(oppdragsgiver=hent_testbruker(db, "ola"), tidspunkt=T0 - timedelta(hours=1),
                       tittel="Olas utgåtte")
    klient = som("ola")
    assert '<a class="tekstknapp" href="/mine-oppdrag?fane=lagt-ut">Behold oppdraget</a>' in klient.get(
        f"/oppdrag/{olas.id}/avbryt?fra=mine").text
    svar = avbryt(klient, olas.id, fra="mine")
    assert svar.headers["location"] == "/mine-oppdrag?fane=lagt-ut"
    html = klient.get(svar.headers["location"]).text
    assert aktiv_fane(html) == "/mine-oppdrag?fane=lagt-ut"
    assert "<span>Oppdraget er avbrutt.</span>" in html
    assert dict(grupper(html))[FERDIGE] == ["Olas utgåtte"]
    assert aktiv_fane(klient.get("/mine-oppdrag").text) == "/mine-oppdrag?fane=hjelper"
    detaljer = klient.get(f"/oppdrag/{olas.id}").text
    assert '<a class="tekstknapp" href="/mine-oppdrag?fane=lagt-ut">Tilbake</a>' in detaljer


@pytest.mark.parametrize(("sporring", "fane"), [("?fane=lagt-ut", "lagt-ut"), ("?fane=hjelper", "hjelper"),
                                                ("?fane=", "hjelper"), ("?fane=x", "hjelper")])
def test_fane_i_adressen_overstyrer(som, sporring: str, fane: str) -> None:
    """UX-DR23: `?fane=lagt-ut` og `?fane=hjelper` velger alltid fanen. En ukjent verdi gir standardfanen."""
    assert aktiv_fane(som("ola").get(f"/mine-oppdrag{sporring}").text) == f"/mine-oppdrag?fane={fane}"


# ---------- Ola, hjelper (matriseraden «Ola, hjelper») ----------


def test_ola_hjelper_uten_pagar(som) -> None:
    """FR-18: «Trenger handling» med «Raking», «Ferdige» med «Lufte hunden» og «Bære ved» (nyeste først),
    og ingen «Pågår». Menytallet er 1."""
    html = som("ola").get("/mine-oppdrag?fane=hjelper").text
    assert grupper(html) == [(TRENGER_HANDLING, [RAKING]), (FERDIGE, [LUFTE, BAERE])]
    assert [(r["tittel"], r["skjult"]) for r in hjelper_rader(html)] == [
        (RAKING, "Venter på svar"), (LUFTE, "Avbrutt"), (BAERE, "Tidspunktet er passert"),
    ]
    assert ">Pågår</h2>" not in html
    assert menytall(html, "topp") == ("1", ", 1 trenger handling")
    assert forklaring(html) == "1 oppdrag trenger at du gjør noe."


# ---------- «Velg hjelper» (matriseradene «Velg hjelper» og «Velg hjelper, uten») ----------


def test_velg_hjelper_i_raden_og_rett_under_overskriften(som, db: Session, lag_oppdrag, lag_interesse) -> None:
    """FR-18, EXPERIENCE.md § Rader i lister: eget åpent oppdrag med 1 interessert. Merket står i raden og
    i detaljene rett under «1 har meldt interesse», i samme rekkefølge i koden, og ikke foran handlingene."""
    kari = hent_testbruker(db, "kari")
    oppdrag = lag_oppdrag(oppdragsgiver=kari, tittel="Henge opp bilder", tidspunkt=T0 + timedelta(days=3))
    lag_interesse(oppdrag, bruker=hent_testbruker(db, "amir"))
    klient = som("kari")
    rad = next(r for r in lagt_ut_rader(klient.get("/mine-oppdrag").text) if r["tittel"] == "Henge opp bilder")
    assert rad["merker"] == ["Velg hjelper"]
    html = klient.get(f"/oppdrag/{oppdrag.id}").text
    assert re.search(
        r'<h2 class="interesserte__overskrift" id="interesserte-overskrift">1 har meldt interesse</h2>\s*'
        r'<p class="merkelinje interesserte__merke"><span class="handlingsmerke">.*?'
        r'<span class="skjult-tekst">Må gjøres: </span>Velg hjelper<span class="skjult-tekst">\.</span>',
        html, re.S,
    )
    assert html.count('class="handlingsmerke"') == 1 and "handlinger__merker" not in html


@pytest.mark.parametrize("tilfelle", ["ingen-interesserte", "passert", "hjelper-valgt", "avbrutt"])
def test_velg_hjelper_uten(som, db: Session, lag_oppdrag, lag_interesse, tilfelle: str) -> None:
    """FR-18: 0 interesserte, passert, Hjelper valgt og Avbrutt gir ikke «Velg hjelper», verken i raden
    eller i detaljene. Passert gir «Tidspunktet er passert»."""
    kari, amir = hent_testbruker(db, "kari"), hent_testbruker(db, "amir")
    felt: dict = {"tidspunkt": T0 + timedelta(days=3)}
    if tilfelle == "passert":
        felt["tidspunkt"] = T0 - timedelta(hours=1)
    elif tilfelle == "hjelper-valgt":
        felt.update(status="hjelper_valgt", valgt_hjelper_id=amir.id)
    elif tilfelle == "avbrutt":
        felt["status"] = "avbrutt"
    oppdrag = lag_oppdrag(oppdragsgiver=kari, tittel="Testoppdrag", **felt)
    if tilfelle != "ingen-interesserte":
        lag_interesse(oppdrag, bruker=hent_testbruker(db, "jonas"))
    klient = som("kari")
    rad = next(r for r in lagt_ut_rader(klient.get("/mine-oppdrag").text) if r["tittel"] == "Testoppdrag")
    assert rad["merker"] == (["Tidspunktet er passert"] if tilfelle == "passert" else [])
    assert "Må gjøres: </span>Velg hjelper" not in klient.get(f"/oppdrag/{oppdrag.id}").text


# ---------- «Hjelperen trakk seg» (matriseradene om trakk seg, akseptansekriterium 3) ----------


def test_nora_ser_hjelperen_trakk_seg(som, db: Session) -> None:
    """FR-17, FR-18: «Måke trappa» (Åpen, ingen interesserte) har merket og står under «Trenger
    handling». I detaljene står merket der eierens merker står, foran handlingene."""
    klient = som("nora")
    html = klient.get("/mine-oppdrag").text
    assert aktiv_fane(html) == "/mine-oppdrag?fane=lagt-ut"
    assert grupper(html)[0] == (TRENGER_HANDLING, [TRAPPA])
    rad = next(r for r in lagt_ut_rader(html) if r["tittel"] == TRAPPA)
    assert rad["merker"] == ["Hjelperen trakk seg"]
    assert menytall(html, "topp") == ("1", ", 1 trenger handling")
    detaljer = klient.get(rad["href"]).text
    merker = re.search(r'<p class="merkelinje handlinger__merker">(.*?)</p>', detaljer, re.S).group(1)
    assert "Må gjøres: </span>Hjelperen trakk seg" in merker
    assert detaljer.index("handlinger__merker") < detaljer.index('<div class="handlinger">')


def test_trakk_seg_med_ny_interessert_gir_begge_merkene(som, db: Session) -> None:
    """FR-18: med en ny interessert står begge merkene, «Hjelperen trakk seg» først, og menytallet øker
    bare med 1 (matriseraden «Flere merker, én telling»). I detaljene står «Velg hjelper» under
    «1 har meldt interesse» og «Hjelperen trakk seg» foran handlingene."""
    trappa = oppdrag_med_tittel(db, TRAPPA)
    assert meld(som("amir"), trappa.id).status_code == 303
    klient = som("nora")
    html = klient.get("/mine-oppdrag").text
    rad = next(r for r in lagt_ut_rader(html) if r["tittel"] == TRAPPA)
    assert rad["merker"] == ["Hjelperen trakk seg", "Velg hjelper"]
    assert menytall(html, "topp") == ("1", ", 1 trenger handling")
    detaljer = klient.get(f"/oppdrag/{trappa.id}").text
    assert detaljer.index("Hjelperen trakk seg") < detaljer.index('<div class="handlinger">')
    assert detaljer.index("1 har meldt interesse</h2>") < detaljer.index("</span>Velg hjelper<")


def test_trakk_seg_sa_nytt_valg_gir_pagar(som, db: Session) -> None:
    """FR-17, FR-18, akseptansekriterium 3: Nora velger en ny hjelper, merket er borte, og raden står
    under «Pågår»."""
    trappa = oppdrag_med_tittel(db, TRAPPA)
    meld(som("amir"), trappa.id)
    klient = som("nora")
    assert velg(klient, trappa.id, hent_testbruker(db, "amir").id).status_code == 303
    html = klient.get("/mine-oppdrag").text
    rad = next(r for r in lagt_ut_rader(html) if r["tittel"] == TRAPPA)
    assert rad["merker"] == []
    pagar = dict(grupper(html))[PAGAR]
    assert TRAPPA in pagar
    assert TRENGER_HANDLING not in dict(grupper(html))
    assert menytall(html, "topp") == (None, None)


def test_trakk_seg_sa_fjernet_gir_ikke_merket(som, db: Session) -> None:
    """FR-17, FR-18: ny hjelper valgt og så fjernet. Den nyeste raden er `fjernet`, så «Hjelperen trakk
    seg» kommer ikke tilbake."""
    from .test_fjerne_og_trekke_seg import fjern

    trappa = oppdrag_med_tittel(db, TRAPPA)
    meld(som("amir"), trappa.id)
    klient = som("nora")
    velg(klient, trappa.id, hent_testbruker(db, "amir").id)
    assert fjern(klient, trappa.id).status_code == 303
    html = klient.get("/mine-oppdrag").text
    rad = next(r for r in lagt_ut_rader(html) if r["tittel"] == TRAPPA)
    assert rad["merker"] == []
    assert TRAPPA in dict(grupper(html))[PAGAR]


def test_trakk_seg_sa_avbrutt_gir_ferdige(som, db: Session) -> None:
    """FR-7, FR-18: Nora avbryter, merket er borte, og raden står under «Ferdige»."""
    trappa = oppdrag_med_tittel(db, TRAPPA)
    klient = som("nora")
    assert avbryt(klient, trappa.id).status_code == 303
    html = klient.get("/mine-oppdrag").text
    assert next(r for r in lagt_ut_rader(html) if r["tittel"] == TRAPPA)["merker"] == []
    assert dict(grupper(html))[FERDIGE] == [TRAPPA]


def test_trakk_seg_sa_passert_gir_begge_merkene(som, db: Session, sett_na) -> None:
    """FR-18: når tidspunktet passerer etterpå, står «Hjelperen trakk seg» og «Tidspunktet er passert»,
    og raden har snarveiene."""
    trappa = oppdrag_med_tittel(db, TRAPPA)
    klient = som("nora")
    sett_na(trappa.tidspunkt + timedelta(minutes=1))
    html = klient.get("/mine-oppdrag").text
    rad = next(r for r in lagt_ut_rader(html) if r["tittel"] == TRAPPA)
    assert rad["merker"] == ["Hjelperen trakk seg", "Tidspunktet er passert"]
    assert "Endre tidspunkt" in rad["blokk"]


def test_bare_fjernet_gir_ikke_merket(som) -> None:
    """FR-18: «Henge opp gardiner» har bare en `fjernet`-rad (Sofie), og står under «Pågår» uten merke."""
    html = som("nora").get("/mine-oppdrag").text
    assert next(r for r in lagt_ut_rader(html) if r["tittel"] == GARDINER)["merker"] == []
    assert GARDINER in dict(grupper(html))[PAGAR]


# ---------- tom gruppe og tom fane ----------


def test_tom_fane_viser_tomtilstanden_uten_grupper(som) -> None:
    """FR-18, UX-DR21: Kari i hjelper-fanen ser tomtilstanden, uten grupper og uten h2."""
    html = som("kari").get("/mine-oppdrag?fane=hjelper").text
    assert "Du har ikke meldt interesse for noen oppdrag." in html
    assert grupper(html) == [] and '<section class="gruppe"' not in html and "<h2" not in html
    assert aktiv_fane(html) == "/mine-oppdrag?fane=hjelper"


def test_situasjonene_i_gruppene_over_http(som, db: Session) -> None:
    """FR-18: Jonas («Venter på svar» uten merke, «Du er valgt», «Du trakk deg») og Sofie («Ikke valgt»,
    «Du er ikke lenger valgt») får gruppene etter sin egen situasjon. Jonas har «Trenger handling» for
    «Bære ut gammelt kjøleskap» og «Sette opp skriver» (FR-19, FR-20)."""
    html = som("jonas").get("/mine-oppdrag?fane=hjelper").text
    assert grupper(html) == [
        (TRENGER_HANDLING, ["Sette opp skriver", KJOLESKAP]),
        (PAGAR, [MAKE, "Sette sammen bokhylle", RAKING]),
        (FERDIGE, [TRAPPA]),
    ]
    html = som("sofie").get("/mine-oppdrag?fane=hjelper").text
    assert grupper(html) == [(FERDIGE, [GARDINER, "Sette sammen bokhylle"])]


# ---------- menyen (matriseraden «Menyen») ----------


@pytest.mark.parametrize("sti", ["/", "/profil"])
def test_menytallet_pa_andre_sider(som, sti: str) -> None:
    """NFR-11: Kari ser «Mine oppdrag» med 3 og skjult «, 3 trenger handling» på alle sider. Amir har
    ingen merker og ser ikke noe tall."""
    html = som("kari").get(sti).text
    assert menytall(html, "topp") == menytall(html, "bunn") == ("3", ", 3 trenger handling")
    html = som("amir").get(sti).text
    assert menytall(html, "topp") == menytall(html, "bunn") == (None, None)


# ---------- endret tidspunkt (matriseraden «Endret tidspunkt») ----------


def test_endret_tidspunkt_gir_velg_hjelper(som, db: Session) -> None:
    """FR-6, FR-8, FR-18: Kari flytter «Bære ved» fram i tid. «Tidspunktet er passert» blir «Velg hjelper»,
    og menytallet er fortsatt 3. Ola ser «Venter på svar» med merket «Oppdraget er endret …» under
    «Trenger handling» (test_redigere.py sjekker detaljene)."""
    baere = oppdrag_med_tittel(db, BAERE)
    klient = som("kari")
    assert lagre(klient, baere.id, dato="27.11.2026").status_code == 303
    html = klient.get("/mine-oppdrag").text
    assert next(r for r in lagt_ut_rader(html) if r["tittel"] == BAERE)["merker"] == ["Velg hjelper"]
    assert menytall(html, "topp") == ("3", ", 3 trenger handling")
    assert grupper(html)[0] == (TRENGER_HANDLING, [MAKE, BAERE, RAKING])
    html = som("ola").get("/mine-oppdrag").text
    assert aktiv_fane(html) == "/mine-oppdrag?fane=hjelper"
    assert grupper(html)[0] == (TRENGER_HANDLING, [BAERE, RAKING])
    assert menytall(html, "topp") == ("2", ", 2 trenger handling")
