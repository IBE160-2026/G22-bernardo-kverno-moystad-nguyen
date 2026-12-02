"""Markere oppdraget som utført over HTTP: radene i I/O-matrisen i spec 4.1.

FR-6, FR-7, FR-9, FR-16, FR-18, FR-19, NFR-5, NFR-11, NFR-12, AD-2, AD-7, AD-16, AR-28, UX-DR18. Klokka står
fast på tirsdag 24.11.2026 kl. 13:00 norsk tid, og databasen har eksempeldataene fra seed. Sofie eier «Bære
ut gammelt kjøleskap» (mandag 23.11 kl. 15, passert) med Jonas valgt (4.1). Nora eier «Sette sammen
bokhylle» (torsdag 26.11 kl. 14) med Jonas valgt og Sofie interessert (3.3). «Bytte lyspære i taket» (Kari)
er utført med Nora som hjelper, «Lufte hunden mens jeg er bortreist» (Kari) er avbrutt fra Åpen, og «Henge
opp gardiner» (Nora) er Åpen.
"""

from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app import seed
from app.core import tid

from ..core.test_render import les_side
from ..core.test_utlopt_innlogging import logg_inn_pa_401
from .test_avbryte import dialog
from .test_interesse import csrf, feilmelding, hjelper_rader, post, skjemaer
from .test_mine_oppdrag import menytall
from .test_mine_oppdrag import rader as lagt_ut_rader
from .test_redigere import KONFLIKT, hent_testbruker, les, oppdrag_med_tittel
from .test_trenger_handling import aktiv_fane, grupper
from .test_velge import kvittering, numre, telefonboks

T0 = datetime(2026, 11, 24, 12, 0, tzinfo=timezone.utc)
KJOLESKAP = "Bære ut gammelt kjøleskap"
BOKHYLLE = "Sette sammen bokhylle"
LYSPAERE = "Bytte lyspære i taket"
LUFTE = "Lufte hunden mens jeg er bortreist"
GARDINER = "Henge opp gardiner"
KVITTERING = "Oppdraget er markert som utført."
MERKE = '<span class="skjult-tekst">Må gjøres: </span>Er jobben gjort?<span class="skjult-tekst">.</span>'
DATOTEKST = "Du kan markere oppdraget som utført fra torsdag 26. nov."


@pytest.fixture(autouse=True)
def eksempeldata(db: Session, sett_na) -> None:
    sett_na(T0)
    seed.last_eksempeldata(db)
    db.commit()


@pytest.fixture
def som(klient: TestClient, db: Session, logg_inn_som):
    def _som(navn: str) -> TestClient:
        klient.cookies.clear()
        logg_inn_som(klient, hent_testbruker(db, navn))
        return klient

    return _som


def marker(klient: TestClient, oppdrag_id: int, **kw):
    return post(klient, oppdrag_id, "utfort", **kw)


def knapp(oppdrag_id: int) -> str:
    return (f'<a class="knapp knapp--primar" href="/oppdrag/{oppdrag_id}/utfort" '
            'data-dialog="utfort-dialog">Marker som utført</a>')


def tilstand(db: Session, oppdrag_id: int) -> tuple[str, int, int | None]:
    lagret = les(db, oppdrag_id)
    return lagret.status, lagret.versjon, lagret.valgt_hjelper_id


def lokal(ar: int, maned: int, dag: int, time: int, minutt: int = 0) -> datetime:
    return tid.til_utc(datetime(ar, maned, dag, time, minutt))


# ---------- knappen, merket og dialogen (matriseradene «Hjelper på datoen» og «Eier passert») ----------


def test_knappen_og_dialogen_hos_valgt_hjelper(som, db: Session) -> None:
    """FR-19, FR-18, UX-DR18: Jonas ser etter telefonboksen merket «Er jobben gjort?», så «Marker som utført»
    (primær, lenke til bekreftelsessiden med `data-dialog`) og så «Trekk meg fra oppdraget». Dialogen har
    «Marker som utført?», «Det kan ikke angres.», «Gjelder «…».», «Ja, marker som utført» og «Ikke ennå», og
    skjemaet har bare `csrf_token`."""
    kjoleskap = oppdrag_med_tittel(db, KJOLESKAP)
    html = som("jonas").get(f"/oppdrag/{kjoleskap.id}").text
    telefon = html.index('<div class="telefonboks">')
    merke = html.index(MERKE)
    lenke = html.index(knapp(kjoleskap.id))
    trekk = html.index("Trekk meg fra oppdraget</a>")
    assert telefon < merke < lenke < trekk
    assert telefonboks(html)["nummer"] == "410 00 005"
    # Én primærknapp utenom dialogene (EXPERIENCE.md § button-primary).
    assert len(re.findall(r'class="knapp knapp--primar"', re.sub(r"<dialog.*?</dialog>", "", html, flags=re.S))) == 1
    blokk = dialog(html, "utfort-dialog")
    assert html.count('id="utfort-dialog"') == 1
    assert ('aria-labelledby="utfort-dialog-sporsmal" '
            'aria-describedby="utfort-dialog-forklaring utfort-dialog-gjelder"') in blokk
    assert '<h2 class="dialog__sporsmal" id="utfort-dialog-sporsmal" tabindex="-1">Marker som utført?</h2>' in blokk
    assert '<p class="dialog__forklaring" id="utfort-dialog-forklaring">Det kan ikke angres.</p>' in blokk
    assert f'<p class="dialog__gjelder" id="utfort-dialog-gjelder">Gjelder «{KJOLESKAP}».</p>' in blokk
    assert f'<form method="post" action="/oppdrag/{kjoleskap.id}/utfort">' in blokk
    assert re.findall(r'\bname="([^"]+)"', blokk) == ["csrf_token"]
    assert '<button class="knapp knapp--primar" type="submit">Ja, marker som utført</button>' in blokk
    assert '<button class="tekstknapp" type="button" data-lukk-dialog>Ikke ennå</button>' in blokk
    assert "Fjern hjelper" not in html and "Avbryt oppdrag" not in html and "Gi tilbakemelding" not in html


def test_knappen_og_merket_hos_oppdragsgiveren(som, db: Session) -> None:
    """FR-19, FR-18: Sofie ser merket «Er jobben gjort?» sammen med de andre merkene foran handlingene, og
    «Marker som utført» først i handlingene, foran «Fjern hjelper» og «Avbryt oppdrag». Telefonboksen står
    etter. Én dialog for utført, og primærknappen er den eneste utenom dialogene."""
    kjoleskap = oppdrag_med_tittel(db, KJOLESKAP)
    html = som("sofie").get(f"/oppdrag/{kjoleskap.id}").text
    merker = re.search(r'<p class="merkelinje handlinger__merker">(.*?)</p>', html, re.S).group(1)
    assert re.findall(r"Må gjøres: </span>([^<]+)<", merker) == ["Er jobben gjort?"]
    handlinger = re.search(r'<div class="handlinger">(.*?)</div>', html, re.S).group(1)
    assert [t for t in re.findall(r">([^<>]+)</a>", handlinger)] == [
        "Marker som utført", "Fjern hjelper", "Avbryt oppdrag",
    ]
    assert knapp(kjoleskap.id) in handlinger
    assert html.index(MERKE) < html.index(knapp(kjoleskap.id)) < html.index('<div class="telefonboks">')
    assert telefonboks(html)["nummer"] == "410 00 006"
    assert html.count('id="utfort-dialog"') == 1
    assert html.count(MERKE) == 1
    assert len(re.findall(r'class="knapp knapp--primar"', re.sub(r"<dialog.*?</dialog>", "", html, flags=re.S))) == 1


# ---------- datoteksten (matriseraden «Hjelper før datoen», akseptansekriterium 2) ----------


def test_datoteksten_for_valgt_hjelper_for_datoen(som, db: Session) -> None:
    """FR-19, akseptansekriterium 2: Jonas på «Sette sammen bokhylle» (torsdag) ser datoteksten med ukedagen,
    etter telefonboksen og foran «Trekk meg fra oppdraget», og ingen knapp, dialog eller merke."""
    bokhylle = oppdrag_med_tittel(db, BOKHYLLE)
    html = som("jonas").get(f"/oppdrag/{bokhylle.id}").text
    tekst = f'<p class="utfort-fra">{DATOTEKST}</p>'
    assert tekst in html
    assert html.index('<div class="telefonboks">') < html.index(tekst) < html.index("Trekk meg fra oppdraget</a>")
    assert "Marker som utført" not in html and "utfort-dialog" not in html and "Er jobben gjort?" not in html


def test_oppdragsgiveren_ser_ingenting_for_tidspunktet(som, db: Session) -> None:
    """FR-19: Nora på «Sette sammen bokhylle» ser verken knappen, merket eller datoteksten før tidspunktet."""
    bokhylle = oppdrag_med_tittel(db, BOKHYLLE)
    html = som("nora").get(f"/oppdrag/{bokhylle.id}").text
    assert "Marker som utført" not in html and "Er jobben gjort?" not in html and "utfort-fra" not in html
    assert "Fjern hjelper</a>" in html


@pytest.mark.parametrize(("na", "knapp_", "tekst"), [
    (lokal(2026, 11, 25, 23, 59), False, True),  # onsdag 23:59
    (lokal(2026, 11, 26, 0, 0), True, False),  # torsdag 00:00
])
def test_grensen_ved_midnatt_for_valgt_hjelper(
    som, db: Session, sett_na, na: datetime, knapp_: bool, tekst: bool
) -> None:
    """FR-19, AD-9: Jonas ser datoteksten onsdag kl. 23:59 og knappen torsdag kl. 00:00 norsk tid."""
    bokhylle = oppdrag_med_tittel(db, BOKHYLLE)
    sett_na(na)
    html = som("jonas").get(f"/oppdrag/{bokhylle.id}").text
    assert (knapp(bokhylle.id) in html) is knapp_
    assert (DATOTEKST in html) is tekst
    assert "Er jobben gjort?" not in html  # merket først når tidspunktet er passert


@pytest.mark.parametrize(("na", "synlig"), [
    (lokal(2026, 11, 26, 13, 59), False),  # torsdag 13:59
    (lokal(2026, 11, 26, 14, 0), True),  # torsdag 14:00
])
def test_grensen_ved_tidspunktet_for_oppdragsgiveren(som, db: Session, sett_na, na: datetime, synlig: bool) -> None:
    """FR-19, FR-18: Nora ser knappen og merket fra og med tidspunktet, og ikke ett minutt før."""
    bokhylle = oppdrag_med_tittel(db, BOKHYLLE)
    sett_na(na)
    html = som("nora").get(f"/oppdrag/{bokhylle.id}").text
    assert (knapp(bokhylle.id) in html) is synlig
    assert (MERKE in html) is synlig


def test_datoteksten_med_ar_og_maned_uten_punktum(som, db: Session, sett_na) -> None:
    """FR-19: med år eller en måned uten forkortelse slutter setningen med punktum, og aldri med to."""
    bokhylle = oppdrag_med_tittel(db, BOKHYLLE)
    bokhylle.tidspunkt = lokal(2027, 3, 1, 14)  # mandag 1. mars 2027
    db.commit()
    html = som("jonas").get(f"/oppdrag/{bokhylle.id}").text
    assert '<p class="utfort-fra">Du kan markere oppdraget som utført fra mandag 1. mars 2027.</p>' in html


# ---------- bekreftelsessiden (matriseraden «Bekreftelse», AR-28) ----------


@pytest.mark.parametrize(("navn", "meny"), [("jonas", "/"), ("sofie", "/mine-oppdrag")])
def test_bekreftelsessiden(som, db: Session, navn: str, meny: str) -> None:
    """FR-19, AR-28: `<title>` og `h1` «Marker som utført?», «Det kan ikke angres.», «Gjelder «…».», skjemaet
    med bare `csrf_token`, «Ja, marker som utført» og lenken «Ikke ennå» til detaljene. Menyvalget er som i
    detaljene, og ingen telefonnumre."""
    kjoleskap = oppdrag_med_tittel(db, KJOLESKAP)
    svar = som(navn).get(f"/oppdrag/{kjoleskap.id}/utfort")
    assert svar.status_code == 200
    html = svar.text
    assert "<title>Marker som utført? – Nabolagshelten</title>" in html
    assert "<h1>Marker som utført?</h1>" in html
    assert "<p>Det kan ikke angres.</p>" in html
    assert f"<p>Gjelder «{KJOLESKAP}».</p>" in html
    assert f'<form method="post" action="/oppdrag/{kjoleskap.id}/utfort">' in html
    assert skjemaer(html)[-1] == ["csrf_token"]
    assert '<button class="knapp knapp--primar" type="submit">Ja, marker som utført</button>' in html
    assert f'<a class="tekstknapp" href="/oppdrag/{kjoleskap.id}">Ikke ennå</a>' in html
    assert re.search(rf'<a class="meny__valg" href="{meny}" aria-current="true">', html)
    assert numre(html) == []
    assert html.count("autofocus") == 0


@pytest.mark.parametrize(("navn", "tittel"), [
    ("jonas", BOKHYLLE),  # for tidlig for valgt hjelper
    ("nora", BOKHYLLE),  # for tidlig for oppdragsgiveren
    ("sofie", BOKHYLLE),  # interessert, ikke part
    ("ola", KJOLESKAP),  # ikke part
    ("kari", KJOLESKAP),  # ikke part
    ("nora", LYSPAERE),  # Utført
    ("kari", LYSPAERE),  # Utført
    ("kari", LUFTE),  # Avbrutt
    ("nora", GARDINER),  # Åpen
])
def test_bekreftelsessiden_gir_404_nar_det_ikke_er_lov(som, db: Session, navn: str, tittel: str) -> None:
    """FR-9, FR-19: 404 når handlingen ikke er lov akkurat nå (`kan_markere`)."""
    svar = som(navn).get(f"/oppdrag/{oppdrag_med_tittel(db, tittel).id}/utfort")
    assert svar.status_code == 404
    assert "<h1>Fant ikke siden</h1>" in svar.text


@pytest.mark.parametrize("oppdrag_id", [0, 2**31, 999_999])
def test_ugyldig_id_gir_404(som, oppdrag_id: int) -> None:
    klient = som("jonas")
    assert klient.get(f"/oppdrag/{oppdrag_id}/utfort").status_code == 404
    assert marker(klient, oppdrag_id).status_code == 404


# ---------- fullført (matriseraden «Fullført», akseptansekriterium 1) ----------


def test_jonas_markerer_som_utfort(som, db: Session) -> None:
    """FR-19, FR-16, FR-18, akseptansekriterium 1: 303 til detaljene med kvitteringen i fokus, status Utført,
    `versjon` + 1 og Jonas fortsatt valgt. Telefonboksen står, men ingen knapper, merke eller dialog. I hjelper-
    fanen står oppdraget som «Utført» under «Ferdige», og Jonas har ikke lenger tall i menyen. Sofie ser status
    Utført under «Ferdige», også uten tall."""
    kjoleskap = oppdrag_med_tittel(db, KJOLESKAP)
    jonas = hent_testbruker(db, "jonas")
    klient = som("jonas")
    svar = marker(klient, kjoleskap.id)
    assert (svar.status_code, svar.headers["location"]) == (303, f"/oppdrag/{kjoleskap.id}")
    assert tilstand(db, kjoleskap.id) == ("utfort", 3, jonas.id)
    html = klient.get(svar.headers["location"]).text
    assert kvittering(html) == KVITTERING
    etter_h1 = html.split("</h1>", 1)[1].lstrip()
    assert etter_h1.startswith('<div class="melding melding--kvittering" id="kvittering" tabindex="-1" autofocus>')
    assert html.count("autofocus") == 1
    assert "Status: </span>Utført" in html
    assert telefonboks(html)["nummer"] == "410 00 005"
    for borte in ("Marker som utført", "Trekk meg fra oppdraget", "Er jobben gjort?", "<dialog", "utfort-fra",
                  'class="handlinger"', "Gi tilbakemelding"):
        assert borte not in html, borte

    html = klient.get("/mine-oppdrag?fane=hjelper").text
    rad = next(r for r in hjelper_rader(html) if r["tittel"] == KJOLESKAP)
    assert (rad["lenke"], rad["status"], rad["skjult"], rad["synlig"]) == (True, "Utført", "Utført", False)
    assert "Må gjøres" not in rad["blokk"]
    assert KJOLESKAP in dict(grupper(html))["Ferdige"]
    assert menytall(html, "topp") == menytall(html, "bunn") == (None, None)

    html = som("sofie").get("/mine-oppdrag").text
    rad = next(r for r in lagt_ut_rader(html) if r["tittel"] == KJOLESKAP)
    assert (rad["status"], rad["merker"]) == ("Utført", [])
    assert "Hjelper: Jonas Dahl" in rad["blokk"]
    assert KJOLESKAP in dict(grupper(html))["Ferdige"]
    assert menytall(html, "topp") == (None, None)


def test_sofie_markerer_som_utfort(som, db: Session) -> None:
    """FR-19, FR-16: oppdragsgiveren kan også markere. Etterpå står telefonboksen, men «Fjern hjelper» og
    «Avbryt oppdrag» er borte."""
    kjoleskap = oppdrag_med_tittel(db, KJOLESKAP)
    klient = som("sofie")
    svar = marker(klient, kjoleskap.id)
    assert svar.status_code == 303
    html = klient.get(svar.headers["location"]).text
    assert kvittering(html) == KVITTERING
    assert telefonboks(html)["nummer"] == "410 00 006"
    for borte in ("Marker som utført", "Fjern hjelper", "Avbryt oppdrag", "Er jobben gjort?", "<dialog"):
        assert borte not in html, borte


def test_markerer_fra_bekreftelsessiden_uten_js(som, db: Session) -> None:
    """AR-28: skjemaet på bekreftelsessiden sender bare `csrf_token`, og «Tilbake» i detaljene går ikke tilbake
    til bekreftelsessiden (`_SKJEMASTIER`), men til fanen «Oppdrag jeg hjelper med», der raden står."""
    kjoleskap = oppdrag_med_tittel(db, KJOLESKAP)
    klient = som("jonas")
    side = klient.get(f"/oppdrag/{kjoleskap.id}/utfort")
    felt = {a["name"]: a.get("value", "") for t, a in les_side(side.text).tagger
            if t == "input" and a.get("type") == "hidden"}
    assert set(felt) == {"csrf_token"}
    svar = klient.post(f"/oppdrag/{kjoleskap.id}/utfort", data=felt, follow_redirects=False)
    assert svar.status_code == 303
    referer = f"http://testserver/oppdrag/{kjoleskap.id}/utfort"
    html = klient.get(svar.headers["location"], headers={"referer": referer}).text
    assert kvittering(html) == KVITTERING
    tilbake = re.search(r'<a class="tekstknapp" href="([^"]+)">Tilbake</a>', html).group(1)
    assert tilbake == "/mine-oppdrag?fane=hjelper"


# ---------- avvisninger (matriseradene «Ikke part», «Feil status», «For tidlig», NFR-5) ----------


@pytest.mark.parametrize("navn", ["ola", "kari", "nora", "amir"])
def test_ikke_part_gir_404(som, db: Session, navn: str) -> None:
    """FR-9, FR-19: en annen bruker får 404 på «Bære ut gammelt kjøleskap», og ingenting endres."""
    kjoleskap = oppdrag_med_tittel(db, KJOLESKAP)
    for_ = tilstand(db, kjoleskap.id)
    assert marker(som(navn), kjoleskap.id).status_code == 404
    assert tilstand(db, kjoleskap.id) == for_


@pytest.mark.parametrize(("navn", "tittel"), [("jonas", BOKHYLLE), ("nora", BOKHYLLE)])
def test_for_tidlig_gir_konflikt(som, db: Session, navn: str, tittel: str) -> None:
    """FR-19: en part som poster for tidlig (forbi knappen), får «Oppdraget er endret. Last siden på nytt.» til
    detaljene, og ingenting endres."""
    oppdrag = oppdrag_med_tittel(db, tittel)
    for_ = tilstand(db, oppdrag.id)
    klient = som(navn)
    svar = marker(klient, oppdrag.id)
    assert (svar.status_code, svar.headers["location"]) == (303, f"/oppdrag/{oppdrag.id}")
    assert KONFLIKT in feilmelding(klient.get(svar.headers["location"]).text)
    assert tilstand(db, oppdrag.id) == for_


@pytest.mark.parametrize(("navn", "tittel", "forventet"), [
    ("kari", LYSPAERE, "konflikt"),  # Utført, eier
    ("nora", LYSPAERE, "konflikt"),  # Utført, valgt hjelper
    ("ola", LYSPAERE, 404),  # Utført, ikke part
    ("kari", LUFTE, "konflikt"),  # Avbrutt, eier
    ("ola", LUFTE, 404),  # Avbrutt fra Åpen, interessert men ikke part
    ("nora", GARDINER, "konflikt"),  # Åpen, eier
    ("sofie", GARDINER, "konflikt"),  # Åpen, alle kan se det (FR-9)
])
def test_feil_status(som, db: Session, navn: str, tittel: str, forventet) -> None:
    """FR-19: Åpen, Utført eller Avbrutt gir `Konflikt` for parten (og for alle ved Åpen) og 404 for andre.
    Ingenting endres."""
    oppdrag = oppdrag_med_tittel(db, tittel)
    for_ = tilstand(db, oppdrag.id)
    klient = som(navn)
    svar = marker(klient, oppdrag.id)
    if forventet == 404:
        assert svar.status_code == 404
    else:
        assert (svar.status_code, svar.headers["location"]) == (303, f"/oppdrag/{oppdrag.id}")
        assert KONFLIKT in feilmelding(klient.get(svar.headers["location"]).text)
    assert tilstand(db, oppdrag.id) == for_


def test_avbrutt_fra_hjelper_valgt_gir_konflikt(som, db: Session) -> None:
    """FR-7, FR-19: Sofie avbryter, og Jonas (fortsatt part) får `Konflikt` når han markerer fra en gammel side."""
    kjoleskap = oppdrag_med_tittel(db, KJOLESKAP)
    assert post(som("sofie"), kjoleskap.id, "avbryt").status_code == 303
    klient = som("jonas")
    svar = marker(klient, kjoleskap.id)
    assert svar.status_code == 303
    assert KONFLIKT in feilmelding(klient.get(svar.headers["location"]).text)
    assert tilstand(db, kjoleskap.id)[:2] == ("avbrutt", 3)


def test_dobbeltklikk_gir_konflikt(som, db: Session) -> None:
    """NFR-5, §4.0: Jonas markerer to ganger. Den andre gir «Oppdraget er endret. …», og `versjon` er økt én gang."""
    kjoleskap = oppdrag_med_tittel(db, KJOLESKAP)
    klient = som("jonas")
    assert marker(klient, kjoleskap.id).status_code == 303
    svar = marker(klient, kjoleskap.id)
    assert svar.status_code == 303
    assert KONFLIKT in feilmelding(klient.get(svar.headers["location"]).text)
    assert tilstand(db, kjoleskap.id)[:2] == ("utfort", 3)


@pytest.mark.parametrize("forst", ["jonas", "sofie"])
def test_begge_parter_markerer(som, db: Session, forst: str) -> None:
    """NFR-5, §4.0 (matriseraden «Samtidig», sekvensielt her; test_samtidighet.py har trådene): den første
    teller, og den andre får «Oppdraget er endret. Last siden på nytt.»."""
    kjoleskap = oppdrag_med_tittel(db, KJOLESKAP)
    andre = "sofie" if forst == "jonas" else "jonas"
    assert marker(som(forst), kjoleskap.id).status_code == 303
    klient = som(andre)
    svar = marker(klient, kjoleskap.id)
    assert svar.status_code == 303
    assert KONFLIKT in feilmelding(klient.get(svar.headers["location"]).text)
    assert tilstand(db, kjoleskap.id)[:2] == ("utfort", 3)


def test_uten_csrf_gir_403(som, db: Session) -> None:
    kjoleskap = oppdrag_med_tittel(db, KJOLESKAP)
    svar = marker(som("jonas"), kjoleskap.id, med_csrf=False)
    assert svar.status_code == 403
    assert tilstand(db, kjoleskap.id)[:2] == ("hjelper_valgt", 2)


def test_uten_sesjon_gir_401_siden_og_handlingen_etter_innlogging(som, db: Session) -> None:
    """FR-2, FR-3, AD-7: uten sesjon gir POST 401-siden uten skjulte felt med `_` foran, og ingenting endres.
    Innlogging på 401-siden markerer oppdraget."""
    kjoleskap = oppdrag_med_tittel(db, KJOLESKAP)
    klient = som("jonas")
    nokkel = csrf(klient)
    klient.cookies.delete("sesjon")
    svar = klient.post(f"/oppdrag/{kjoleskap.id}/utfort", data={"csrf_token": nokkel}, follow_redirects=False)
    assert svar.status_code == 401
    assert tilstand(db, kjoleskap.id)[:2] == ("hjelper_valgt", 2)
    skjulte = [a["name"] for t, a in les_side(svar.text).tagger if t == "input" and a.get("type") == "hidden"]
    assert [n for n in skjulte if n.startswith("_")] == []
    bruker = next(t for t in seed.TESTBRUKERE if t.epost == "jonas@eksempel.no")
    svar = logg_inn_pa_401(klient, svar.text, bruker.epost, bruker.passord)
    assert (svar.status_code, svar.headers["location"]) == (303, f"/oppdrag/{kjoleskap.id}")
    assert tilstand(db, kjoleskap.id)[:2] == ("utfort", 3)


# ---------- etter Utført (FR-6, FR-7, FR-16) ----------


def test_etter_utfort_kan_det_ikke_redigeres_eller_avbrytes(som, db: Session) -> None:
    """FR-6, FR-7, FR-19: «Rediger» og «Avbryt oppdrag» gir `Konflikt` til detaljene, både GET og POST."""
    kjoleskap = oppdrag_med_tittel(db, KJOLESKAP)
    marker(som("jonas"), kjoleskap.id)
    klient = som("sofie")
    for sti in (f"/oppdrag/{kjoleskap.id}/rediger", f"/oppdrag/{kjoleskap.id}/avbryt"):
        svar = klient.get(sti, follow_redirects=False)
        assert (svar.status_code, svar.headers["location"]) == (303, f"/oppdrag/{kjoleskap.id}"), sti
    svar = post(klient, kjoleskap.id, "avbryt")
    assert KONFLIKT in feilmelding(klient.get(svar.headers["location"]).text)
    assert tilstand(db, kjoleskap.id)[:2] == ("utfort", 3)


def test_etter_utfort_bare_partene_ser_oppdraget_og_numrene(som, db: Session) -> None:
    """FR-9, FR-16, NFR-5: etter Utført får andre 404 på detaljene, og numrene står bare hos partene, hver
    med motpartens nummer."""
    kjoleskap = oppdrag_med_tittel(db, KJOLESKAP)
    marker(som("sofie"), kjoleskap.id)
    assert numre(som("jonas").get(f"/oppdrag/{kjoleskap.id}").text) == ["sofie:41000005", "sofie:410 00 005",
                                                                          "sofie:+4741000005"]
    assert numre(som("sofie").get(f"/oppdrag/{kjoleskap.id}").text) == ["jonas:41000006", "jonas:410 00 006",
                                                                          "jonas:+4741000006"]
    for navn in ("ola", "kari", "nora", "amir"):
        svar = som(navn).get(f"/oppdrag/{kjoleskap.id}")
        assert svar.status_code == 404 and numre(svar.text) == [], navn


# ---------- Mine oppdrag (matriseradene «Mine oppdrag» og «Hjelper, passert») ----------


def test_mine_oppdrag_med_merket_hos_begge(som, db: Session) -> None:
    """FR-18, NFR-11, UX-DR23: «Er jobben gjort?» under «Trenger handling» i begge fanene, telt i menyen. Jonas
    sin rad «Du er valgt» har `aria-describedby` til merkelinja med «Må gjøres: Er jobben gjort?», og «Mine
    oppdrag» åpner hjelper-fanen for ham."""
    kjoleskap = oppdrag_med_tittel(db, KJOLESKAP)
    html = som("jonas").get("/mine-oppdrag").text
    assert aktiv_fane(html) == "/mine-oppdrag?fane=hjelper"
    assert menytall(html, "topp") == menytall(html, "bunn") == ("1", ", 1 trenger handling")
    assert grupper(html)[0] == ("Trenger handling", [KJOLESKAP])
    rad = next(r for r in hjelper_rader(html) if r["tittel"] == KJOLESKAP)
    assert (rad["lenke"], rad["skjult"], rad["synlig"]) == (True, "Du er valgt", True)
    assert rad["beskrevet_av"] == f"rad-{kjoleskap.id}-merker rad-{kjoleskap.id}-tid"
    merkelinje = re.search(rf'<div class="merkelinje" id="rad-{kjoleskap.id}-merker">(.*?)</div>',
                           rad["blokk"], re.S).group(1)
    assert MERKE in merkelinje

    html = som("sofie").get("/mine-oppdrag").text
    assert aktiv_fane(html) == "/mine-oppdrag?fane=lagt-ut"
    assert menytall(html, "topp") == ("1", ", 1 trenger handling")
    assert grupper(html)[0] == ("Trenger handling", [KJOLESKAP])
    rad = next(r for r in lagt_ut_rader(html) if r["tittel"] == KJOLESKAP)
    assert (rad["status"], rad["merker"]) == ("Hjelper valgt", ["Er jobben gjort?"])
    assert rad["beskrevet_av"].startswith(f"{rad['merkelinje_id']} ")
    assert "Hjelper: Jonas Dahl" in rad["blokk"]


def test_merket_kommer_nar_tidspunktet_passerer(som, db: Session, sett_na) -> None:
    """FR-18: «Sette sammen bokhylle» står under «Pågår» hos Nora og Jonas til tidspunktet, og så under
    «Trenger handling» med merket."""
    bokhylle = oppdrag_med_tittel(db, BOKHYLLE)
    assert BOKHYLLE in dict(grupper(som("nora").get("/mine-oppdrag").text))["Pågår"]
    sett_na(bokhylle.tidspunkt)
    html = som("nora").get("/mine-oppdrag").text
    assert BOKHYLLE in dict(grupper(html))["Trenger handling"]
    html = som("jonas").get("/mine-oppdrag?fane=hjelper").text
    assert dict(grupper(html))["Trenger handling"] == [KJOLESKAP, BOKHYLLE]
    assert menytall(html, "topp") == ("2", ", 2 trenger handling")


# ---------- tekst som tekst (NFR-12) og skjemaene (AD-7) ----------


def test_tittel_med_html_escapes(som, db: Session) -> None:
    """NFR-12: en tittel med `<script>` er escapet i dialogen og på bekreftelsessiden."""
    kjoleskap = oppdrag_med_tittel(db, KJOLESKAP)
    kjoleskap.tittel = "<script>alert(1)</script>"
    db.commit()
    klient = som("jonas")
    for sti in (f"/oppdrag/{kjoleskap.id}", f"/oppdrag/{kjoleskap.id}/utfort"):
        html = klient.get(sti).text
        assert "<script>alert(1)" not in html, sti
        assert "Gjelder «&lt;script&gt;alert(1)&lt;/script&gt;»." in html, sti


@pytest.mark.parametrize(("navn", "minst"), [("sofie", 4), ("jonas", 3)])
def test_hvert_skjema_har_unike_navn_uten_understrek(som, db: Session, navn: str, minst: int) -> None:
    """AD-7: hvert `<form>` i detaljene og på bekreftelsessiden har unike feltnavn uten `_` foran, og
    dialogene har unik id."""
    kjoleskap = oppdrag_med_tittel(db, KJOLESKAP)
    klient = som(navn)
    sjekket = 0
    for sti in ("", "/utfort"):
        html = klient.get(f"/oppdrag/{kjoleskap.id}{sti}").text
        for felt in skjemaer(html):
            assert len(felt) == len(set(felt)), (sti, felt)
            assert not any(n.startswith("_") for n in felt), (sti, felt)
            sjekket += 1
        ider = re.findall(r'<dialog class="dialog" id="([^"]+)"', html)
        assert len(ider) == len(set(ider)), ider
    assert sjekket >= minst


def test_tidspunktet_i_seed_er_passert(db: Session) -> None:
    """Matriseraden «Seed»: «Bære ut gammelt kjøleskap» er Hjelper valgt med Jonas, og tidspunktet er passert."""
    kjoleskap = oppdrag_med_tittel(db, KJOLESKAP)
    assert (kjoleskap.status, kjoleskap.valgt_hjelper_id) == ("hjelper_valgt", hent_testbruker(db, "jonas").id)
    assert kjoleskap.tidspunkt < T0 < kjoleskap.tidspunkt + timedelta(days=1)
