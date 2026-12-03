"""Fjerne hjelper eller trekke seg over HTTP: radene i I/O-matrisen i spec 3.4.

FR-7, FR-9, FR-12, FR-16, FR-17, FR-18, NFR-5, NFR-12, AD-2, AD-7, AD-16, AR-28, UX-DR18. Klokka står
fast på tirsdag 24.11.2026 kl. 13:00 norsk tid, og databasen har eksempeldataene fra seed. Nora eier
«Sette sammen bokhylle» med Jonas valgt og Sofie interessert (3.3). Sofie er fjernet fra Noras «Henge
opp gardiner», og Jonas har trukket seg fra Noras «Måke trappa før helgen», begge Åpne (3.4). «Bytte
lyspære i taket» (Kari) er utført med Nora som hjelper, og «Lufte hunden mens jeg er bortreist» (Kari)
er avbrutt fra Åpen, med Ola interessert.
"""

from __future__ import annotations

import re
from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import seed
from app.oppdrag.models import TidligereHjelper

from ..core.test_render import les_side
from ..core.test_utlopt_innlogging import logg_inn_pa_401
from .test_avbryte import dialog
from .test_interesse import csrf, feilmelding, hjelper_rader, meld, post, skjemaer
from .test_interesserte import interesserte_rader
from .test_mine_oppdrag import rader as lagt_ut_rader
from .test_oversikt import kort
from .test_redigere import KONFLIKT, hent_testbruker, les, oppdrag_med_tittel
from .test_velge import interesse_ider, kvittering, numre, telefonboks, velg

T0 = datetime(2026, 11, 24, 12, 0, tzinfo=timezone.utc)
BOKHYLLE = "Sette sammen bokhylle"
GARDINER = "Henge opp gardiner"
TRAPPA = "Måke trappa før helgen"
LYSPAERE = "Bytte lyspære i taket"
LUFTE = "Lufte hunden mens jeg er bortreist"
FORKLARING = "Oppdraget blir åpent igjen, og telefonnumrene skjules."
IKKE_LENGER = "Du er ikke lenger valgt til dette oppdraget"
FJERNET = "Jonas Dahl er fjernet. Oppdraget er åpent igjen."
TRUKKET = "Du har trukket deg fra oppdraget."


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


def fjern(klient: TestClient, oppdrag_id: int, **kw):
    return post(klient, oppdrag_id, "fjern-hjelper", **kw)


def trekk_meg(klient: TestClient, oppdrag_id: int, **kw):
    return post(klient, oppdrag_id, "trekk-meg", **kw)


def tidligere(db: Session, oppdrag_id: int) -> list[tuple[int, str, datetime]]:
    db.expire_all()
    return [
        tuple(r)
        for r in db.execute(
            select(TidligereHjelper.bruker_id, TidligereHjelper.arsak, TidligereHjelper.tidspunkt)
            .where(TidligereHjelper.oppdrag_id == oppdrag_id)
            .order_by(TidligereHjelper.id)
        )
    ]


# ---------- knappene og dialogene (FR-17, UX-DR18) ----------


def test_knappene_og_dialogen_hos_eieren(som, db: Session) -> None:
    """FR-17, UX-DR18: i handlingene for Nora, før telefonboksen, står «Fjern hjelper» (sekundær, lenke til
    bekreftelsessiden med `data-dialog`) og så «Avbryt oppdrag». Dialogen har spørsmålet med fullt navn og
    tittel, forklaringen, «Ja, fjern Jonas Dahl» og «Nei, behold Jonas Dahl», uten «Gjelder»."""
    bokhylle = oppdrag_med_tittel(db, BOKHYLLE)
    html = som("nora").get(f"/oppdrag/{bokhylle.id}").text
    knapp = (f'<a class="knapp knapp--sekundar" href="/oppdrag/{bokhylle.id}/fjern-hjelper" '
             'data-dialog="fjern-hjelper-dialog">Fjern hjelper</a>')
    handlinger = re.search(r'<div class="handlinger">(.*?)</div>', html, re.S).group(1)
    assert knapp in handlinger
    assert handlinger.index(knapp) < handlinger.index("Avbryt oppdrag</a>")
    assert html.index(knapp) < html.index('<div class="telefonboks">')
    blokk = dialog(html, "fjern-hjelper-dialog")
    assert html.count('id="fjern-hjelper-dialog"') == 1
    assert 'aria-labelledby="fjern-hjelper-dialog-sporsmal" aria-describedby="fjern-hjelper-dialog-forklaring"' in blokk
    assert ('<h2 class="dialog__sporsmal" id="fjern-hjelper-dialog-sporsmal" tabindex="-1">'
            f"Fjerne Jonas Dahl som hjelper på «{BOKHYLLE}»?</h2>") in blokk
    assert f'<p class="dialog__forklaring" id="fjern-hjelper-dialog-forklaring">{FORKLARING}</p>' in blokk
    assert "dialog__gjelder" not in blokk
    assert f'<form method="post" action="/oppdrag/{bokhylle.id}/fjern-hjelper">' in blokk
    assert re.findall(r'\bname="([^"]+)"', blokk) == ["csrf_token"]
    assert '<button class="knapp knapp--primar" type="submit">Ja, fjern Jonas Dahl</button>' in blokk
    assert '<button class="tekstknapp" type="button" data-lukk-dialog>Nei, behold Jonas Dahl</button>' in blokk
    assert "Trekk meg fra oppdraget" not in html
    assert html.count("autofocus") == 0


def test_knappen_og_dialogen_hos_valgt_hjelper(som, db: Session) -> None:
    """FR-17, UX-DR18: etter telefonboksen ser Jonas «Trekk meg fra oppdraget» (`tekstknapp`, lenke til
    bekreftelsessiden med `data-dialog`). Dialogen har «Trekke deg fra «…»?», forklaringen, «Ja, trekk
    meg» og «Nei, jeg blir»."""
    bokhylle = oppdrag_med_tittel(db, BOKHYLLE)
    html = som("jonas").get(f"/oppdrag/{bokhylle.id}").text
    lenke = (f'<a class="tekstknapp" href="/oppdrag/{bokhylle.id}/trekk-meg" '
             'data-dialog="trekk-meg-dialog">Trekk meg fra oppdraget</a>')
    assert lenke in html
    assert html.index('<div class="telefonboks">') < html.index(lenke)
    blokk = dialog(html, "trekk-meg-dialog")
    assert ('<h2 class="dialog__sporsmal" id="trekk-meg-dialog-sporsmal" tabindex="-1">'
            f"Trekke deg fra «{BOKHYLLE}»?</h2>") in blokk
    assert f'<p class="dialog__forklaring" id="trekk-meg-dialog-forklaring">{FORKLARING}</p>' in blokk
    assert f'<form method="post" action="/oppdrag/{bokhylle.id}/trekk-meg">' in blokk
    assert re.findall(r'\bname="([^"]+)"', blokk) == ["csrf_token"]
    assert '<button class="knapp knapp--primar" type="submit">Ja, trekk meg</button>' in blokk
    assert '<button class="tekstknapp" type="button" data-lukk-dialog>Nei, jeg blir</button>' in blokk
    assert "Fjern hjelper" not in html and "Avbryt oppdrag" not in html


@pytest.mark.parametrize(("navn", "tittel", "status"), [
    ("nora", LYSPAERE, 200),  # Utført, Nora er hjelper
    ("nora", GARDINER, 200),  # Åpen, eier
    ("nora", TRAPPA, 200),  # Åpen, eier
    ("jonas", LYSPAERE, 404),  # Utført, Jonas er ikke part (FR-9)
    ("jonas", GARDINER, 200),  # Åpen, andres oppdrag
    ("jonas", TRAPPA, 200),  # Åpen, trakk seg
])
def test_ingen_knapper_ved_utfort_og_apen(som, db: Session, navn: str, tittel: str, status: int) -> None:
    """FR-17, FR-9: bare ved Hjelper valgt. Ved Utført og Åpen står verken «Fjern hjelper» eller «Trekk meg
    fra oppdraget», og den som ikke er part, får 404 ved Utført."""
    svar = som(navn).get(f"/oppdrag/{oppdrag_med_tittel(db, tittel).id}")
    assert svar.status_code == status
    assert "Fjern hjelper" not in svar.text and "Trekk meg fra oppdraget" not in svar.text


# ---------- bekreftelsessidene (AR-28) ----------


def test_bekreftelsessiden_for_fjerne(som, db: Session) -> None:
    """FR-17, AR-28: `<title>` er spørsmålet med « – Nabolagshelten», `h1` spørsmålet, forklaringen, skjemaet
    med bare `csrf_token`, «Ja, fjern Jonas Dahl» og lenken «Nei, behold Jonas Dahl» til detaljene."""
    bokhylle = oppdrag_med_tittel(db, BOKHYLLE)
    svar = som("nora").get(f"/oppdrag/{bokhylle.id}/fjern-hjelper")
    assert svar.status_code == 200
    html = svar.text
    sporsmal = f"Fjerne Jonas Dahl som hjelper på «{BOKHYLLE}»?"
    assert f"<title>{sporsmal} – Nabolagshelten</title>" in html
    assert f"<h1>{sporsmal}</h1>" in html
    assert f"<p>{FORKLARING}</p>" in html
    assert f'<form method="post" action="/oppdrag/{bokhylle.id}/fjern-hjelper">' in html
    assert skjemaer(html)[-1] == ["csrf_token"]
    assert '<button class="knapp knapp--primar" type="submit">Ja, fjern Jonas Dahl</button>' in html
    assert f'<a class="tekstknapp" href="/oppdrag/{bokhylle.id}">Nei, behold Jonas Dahl</a>' in html
    assert numre(html) == []
    assert html.count("autofocus") == 0


def test_bekreftelsessiden_for_trekke_seg(som, db: Session) -> None:
    """FR-17, AR-28: «Trekke deg fra «…»?», forklaringen, «Ja, trekk meg» og «Nei, jeg blir». Menyvalget er
    «Oppdrag», som i detaljene for andres oppdrag."""
    bokhylle = oppdrag_med_tittel(db, BOKHYLLE)
    svar = som("jonas").get(f"/oppdrag/{bokhylle.id}/trekk-meg")
    assert svar.status_code == 200
    html = svar.text
    sporsmal = f"Trekke deg fra «{BOKHYLLE}»?"
    assert f"<title>{sporsmal} – Nabolagshelten</title>" in html
    assert f"<h1>{sporsmal}</h1>" in html
    assert f"<p>{FORKLARING}</p>" in html
    assert skjemaer(html)[-1] == ["csrf_token"]
    assert f'<form method="post" action="/oppdrag/{bokhylle.id}/trekk-meg">' in html
    assert '<button class="knapp knapp--primar" type="submit">Ja, trekk meg</button>' in html
    assert f'<a class="tekstknapp" href="/oppdrag/{bokhylle.id}">Nei, jeg blir</a>' in html
    assert re.search(r'<a class="meny__valg" href="/" aria-current="true">', html)
    assert numre(html) == []


@pytest.mark.parametrize(("handling", "navn", "tittel"), [
    ("fjern-hjelper", "jonas", BOKHYLLE),
    ("fjern-hjelper", "sofie", BOKHYLLE),
    ("fjern-hjelper", "kari", BOKHYLLE),
    ("fjern-hjelper", "nora", GARDINER),
    ("fjern-hjelper", "kari", LYSPAERE),
    ("fjern-hjelper", "kari", LUFTE),
    ("trekk-meg", "nora", BOKHYLLE),
    ("trekk-meg", "sofie", BOKHYLLE),
    ("trekk-meg", "kari", BOKHYLLE),
    ("trekk-meg", "jonas", TRAPPA),
    ("trekk-meg", "nora", LYSPAERE),
])
def test_bekreftelsessidene_gir_404_for_andre_og_ved_annen_status(
    som, db: Session, handling: str, navn: str, tittel: str
) -> None:
    """FR-9, FR-17: 404 for andre enn den rette parten, og ved annen status enn Hjelper valgt."""
    oppdrag = oppdrag_med_tittel(db, tittel)
    svar = som(navn).get(f"/oppdrag/{oppdrag.id}/{handling}")
    assert svar.status_code == 404
    assert "<h1>Fant ikke siden</h1>" in svar.text


@pytest.mark.parametrize("handling", ["fjern-hjelper", "trekk-meg"])
@pytest.mark.parametrize("oppdrag_id", [0, 2**31, 999_999])
def test_ugyldig_id_gir_404(som, handling: str, oppdrag_id: int) -> None:
    klient = som("nora")
    assert klient.get(f"/oppdrag/{oppdrag_id}/{handling}").status_code == 404
    assert post(klient, oppdrag_id, handling).status_code == 404


# ---------- fjerne (FR-17, AD-2) ----------


def test_nora_fjerner_jonas(som, db: Session) -> None:
    """FR-17, FR-16, akseptansekriterium 1: 303 til detaljene med «Jonas Dahl er fjernet. Oppdraget er åpent
    igjen.» i fokus. Status `apen`, `valgt_hjelper_id` `NULL`, `versjon` + 1, én rad (`fjernet`, Jonas,
    `klokke.na()`), Jonas sin interesse er slettet og Sofie sin står. Lista viser Sofie med «Velg Sofie Lie»,
    ingen telefonboks, og oppdraget er i oversikten igjen for Amir (0572)."""
    bokhylle = oppdrag_med_tittel(db, BOKHYLLE)
    jonas, sofie = hent_testbruker(db, "jonas"), hent_testbruker(db, "sofie")
    klient = som("nora")
    svar = fjern(klient, bokhylle.id)
    assert (svar.status_code, svar.headers["location"]) == (303, f"/oppdrag/{bokhylle.id}")
    lagret = les(db, bokhylle.id)
    assert (lagret.status, lagret.valgt_hjelper_id, lagret.versjon) == ("apen", None, 3)
    assert tidligere(db, bokhylle.id) == [(jonas.id, "fjernet", T0)]
    assert interesse_ider(db, bokhylle.id) == {sofie.id}
    html = klient.get(svar.headers["location"]).text
    assert kvittering(html) == FJERNET
    etter_h1 = html.split("</h1>", 1)[1].lstrip()
    assert etter_h1.startswith('<div class="melding melding--kvittering" id="kvittering" tabindex="-1" autofocus>')
    assert html.count("autofocus") == 1
    assert "Status: </span>Åpen" in html
    assert telefonboks(html) is None and numre(html) == []
    assert [r["navn"] for r in interesserte_rader(html)] == ["Sofie Lie"]
    assert "Velg Sofie Lie</a>" in html
    assert "Fjern hjelper" not in html
    assert BOKHYLLE in kort(som("amir").get("/").text)


def test_nora_fjerner_fra_bekreftelsessiden_uten_js(som, db: Session) -> None:
    """AR-28: skjemaet på bekreftelsessiden sender bare `csrf_token`, og «Tilbake» i detaljene går ikke
    tilbake til bekreftelsessiden (`_SKJEMASTIER`)."""
    bokhylle = oppdrag_med_tittel(db, BOKHYLLE)
    klient = som("nora")
    side = klient.get(f"/oppdrag/{bokhylle.id}/fjern-hjelper")
    felt = {a["name"]: a.get("value", "") for t, a in les_side(side.text).tagger
            if t == "input" and a.get("type") == "hidden"}
    assert set(felt) == {"csrf_token"}
    svar = klient.post(f"/oppdrag/{bokhylle.id}/fjern-hjelper", data=felt, follow_redirects=False)
    assert svar.status_code == 303
    referer = f"http://testserver/oppdrag/{bokhylle.id}/fjern-hjelper"
    html = klient.get(svar.headers["location"], headers={"referer": referer}).text
    assert kvittering(html) == FJERNET
    assert '<a class="tekstknapp" href="/mine-oppdrag?fane=lagt-ut">Tilbake</a>' in html


def test_raden_viser_antallet_etter_fjerning(som, db: Session) -> None:
    """FR-18: Noras rad for «Sette sammen bokhylle» viser «1 har meldt interesse» i stedet for «Hjelper: …»."""
    bokhylle = oppdrag_med_tittel(db, BOKHYLLE)
    klient = som("nora")
    fjern(klient, bokhylle.id)
    rad = next(r for r in lagt_ut_rader(klient.get("/mine-oppdrag").text) if r["tittel"] == BOKHYLLE)
    assert f'<span id="rad-{bokhylle.id}-interesse">1 har meldt interesse</span>' in rad["blokk"]
    assert "Hjelper:" not in rad["blokk"]


def test_jonas_ser_at_han_er_fjernet(som, db: Session) -> None:
    """Akseptansekriterium 1: etter fjerningen ser Jonas «Du er ikke lenger valgt» i hjelper-fanen (lenkerad,
    status Åpen), og detaljene viser «Du er ikke lenger valgt til dette oppdraget» uten skjema."""
    bokhylle = oppdrag_med_tittel(db, BOKHYLLE)
    fjern(som("nora"), bokhylle.id)
    klient = som("jonas")
    rad = next(r for r in hjelper_rader(klient.get("/mine-oppdrag?fane=hjelper").text) if r["tittel"] == BOKHYLLE)
    assert (rad["lenke"], rad["skjult"], rad["synlig"], rad["href"]) == (
        True, "Du er ikke lenger valgt", True, f"/oppdrag/{bokhylle.id}",
    )
    html = klient.get(rad["href"]).text
    assert f'<p class="interesse__tekst">{IKKE_LENGER}</p>' in html
    assert "Meld interesse" not in html and "Trekk meg fra oppdraget" not in html
    assert telefonboks(html) is None and numre(html) == []


# ---------- trekke seg (FR-17, FR-12) ----------


def test_jonas_trekker_seg(som, db: Session) -> None:
    """FR-17: 303 til detaljene med «Du har trukket deg fra oppdraget.» i fokus, det samme i databasen med
    `trakk_seg`, og Jonas ser skjemaet «Meld interesse» igjen, uten telefonboks."""
    bokhylle = oppdrag_med_tittel(db, BOKHYLLE)
    jonas, sofie = hent_testbruker(db, "jonas"), hent_testbruker(db, "sofie")
    klient = som("jonas")
    svar = trekk_meg(klient, bokhylle.id)
    assert (svar.status_code, svar.headers["location"]) == (303, f"/oppdrag/{bokhylle.id}")
    lagret = les(db, bokhylle.id)
    assert (lagret.status, lagret.valgt_hjelper_id, lagret.versjon) == ("apen", None, 3)
    assert tidligere(db, bokhylle.id) == [(jonas.id, "trakk_seg", T0)]
    assert interesse_ider(db, bokhylle.id) == {sofie.id}
    html = klient.get(svar.headers["location"]).text
    assert kvittering(html) == TRUKKET
    assert html.count("autofocus") == 1
    assert '<button class="knapp knapp--primar" type="submit">Meld interesse</button>' in html
    assert telefonboks(html) is None and numre(html) == []


def test_jonas_trekker_seg_fra_bekreftelsessiden_uten_js(som, db: Session) -> None:
    """AR-28: skjemaet på bekreftelsessiden sender bare `csrf_token`, og «Tilbake» i detaljene går ikke
    tilbake til bekreftelsessiden (`_SKJEMASTIER`), men til fanen «Oppdrag jeg hjelper med» (story 4.1)."""
    bokhylle = oppdrag_med_tittel(db, BOKHYLLE)
    klient = som("jonas")
    side = klient.get(f"/oppdrag/{bokhylle.id}/trekk-meg")
    felt = {a["name"]: a.get("value", "") for t, a in les_side(side.text).tagger
            if t == "input" and a.get("type") == "hidden"}
    assert set(felt) == {"csrf_token"}
    svar = klient.post(f"/oppdrag/{bokhylle.id}/trekk-meg", data=felt, follow_redirects=False)
    assert svar.status_code == 303
    referer = f"http://testserver/oppdrag/{bokhylle.id}/trekk-meg"
    html = klient.get(svar.headers["location"], headers={"referer": referer}).text
    assert kvittering(html) == TRUKKET
    tilbake = re.search(r'<a class="tekstknapp" href="([^"]+)">Tilbake</a>', html).group(1)
    assert "/trekk-meg" not in tilbake
    assert tilbake == "/mine-oppdrag?fane=hjelper"


def test_jonas_trekker_seg_og_melder_interesse_pa_nytt(som, db: Session) -> None:
    """Akseptansekriterium 2: hjelper-fanen viser først «Du trakk deg» og, etter en ny interesse, «Venter på
    svar» (FR-12, FR-18)."""
    bokhylle = oppdrag_med_tittel(db, BOKHYLLE)
    klient = som("jonas")
    trekk_meg(klient, bokhylle.id)
    rad = next(r for r in hjelper_rader(klient.get("/mine-oppdrag?fane=hjelper").text) if r["tittel"] == BOKHYLLE)
    assert (rad["lenke"], rad["skjult"]) == (True, "Du trakk deg")
    assert meld(klient, bokhylle.id, "Jeg kan likevel.").status_code == 303
    rad = next(r for r in hjelper_rader(klient.get("/mine-oppdrag?fane=hjelper").text) if r["tittel"] == BOKHYLLE)
    assert (rad["lenke"], rad["skjult"]) == (True, "Venter på svar")


# ---------- seed: fjernet og trakk seg (FR-12, FR-18) ----------


def test_fjernet_ser_detaljene(som, db: Session) -> None:
    """FR-12: Sofie på «Henge opp gardiner» ser «Du er ikke lenger valgt til dette oppdraget» etter «Lagt ut av
    Nora Berg», uten skjema og knapper. Under teksten står «Se samtalen med Nora Berg» (story 7.1, FR-28)."""
    gardiner = oppdrag_med_tittel(db, GARDINER)
    html = som("sofie").get(f"/oppdrag/{gardiner.id}").text
    tekst = f'<div class="interesse">\n    <p class="interesse__tekst">{IKKE_LENGER}</p>\n    <p class="samtalelenke">'
    assert tekst in html
    assert re.search(
        r'<p class="samtalelenke"><a class="tekstknapp" href="/meldinger/\d+">Se samtalen med Nora Berg</a>', html
    )
    assert html.index("Lagt ut av Nora Berg") < html.index(IKKE_LENGER)
    assert "Meld interesse" not in html and "Trekk interessen" not in html and "<textarea" not in html
    assert skjemaer(html) == []


def test_fjernet_melder_direkte_gir_konflikt(som, db: Session) -> None:
    """FR-12, AD-2: Sofie poster «Meld interesse» forbi skjemaet. «Oppdraget er endret. …», ingen interesse,
    og `versjon` er uendret."""
    gardiner = oppdrag_med_tittel(db, GARDINER)
    versjon = gardiner.versjon
    klient = som("sofie")
    svar = meld(klient, gardiner.id, "Jeg vil gjerne igjen.")
    assert (svar.status_code, svar.headers["location"]) == (303, f"/oppdrag/{gardiner.id}")
    assert KONFLIKT in feilmelding(klient.get(svar.headers["location"]).text)
    assert interesse_ider(db, gardiner.id) == set()
    assert les(db, gardiner.id).versjon == versjon


def test_trakk_seg_kan_melde_interesse(som, db: Session) -> None:
    """FR-12: Jonas på «Måke trappa» ser skjemaet, meldingen lagres, og hjelper-fanen viser «Venter på svar»."""
    trappa = oppdrag_med_tittel(db, TRAPPA)
    jonas = hent_testbruker(db, "jonas")
    klient = som("jonas")
    html = klient.get(f"/oppdrag/{trappa.id}").text
    assert "Melding til Nora Berg (valgfritt)" in html and IKKE_LENGER not in html
    assert meld(klient, trappa.id, "Jeg kan komme likevel.").status_code == 303
    assert interesse_ider(db, trappa.id) == {jonas.id}
    rad = next(r for r in hjelper_rader(klient.get("/mine-oppdrag?fane=hjelper").text) if r["tittel"] == TRAPPA)
    assert rad["skjult"] == "Venter på svar"


def test_hjelper_fanen_for_sofie_og_jonas(som, db: Session) -> None:
    """FR-18, FR-9: Sofie ser «Henge opp gardiner» som lenkerad med «Du er ikke lenger valgt» (person med
    kryss), og Jonas «Måke trappa» som lenkerad med «Du trakk deg» (person med pil). Velger Nora en annen
    på «Henge opp gardiner», blir Sofies rad en ikke-lenkerad."""
    gardiner, trappa = oppdrag_med_tittel(db, GARDINER), oppdrag_med_tittel(db, TRAPPA)
    html = som("sofie").get("/mine-oppdrag?fane=hjelper").text
    rad = next(r for r in hjelper_rader(html) if r["tittel"] == GARDINER)
    assert (rad["lenke"], rad["skjult"], rad["synlig"], rad["tid"], rad["pil"], rad["href"]) == (
        True, "Du er ikke lenger valgt", True, True, True, f"/oppdrag/{gardiner.id}",
    )
    assert '<path d="M16 15.5l4.5 4.5M20.5 15.5 16 20"/>' in rad["blokk"]
    assert "Oppdrag jeg hjelper med (2)" in html  # «Sette sammen bokhylle» (Ikke valgt) og «Henge opp gardiner»
    rad = next(r for r in hjelper_rader(som("jonas").get("/mine-oppdrag?fane=hjelper").text) if r["tittel"] == TRAPPA)
    assert (rad["lenke"], rad["skjult"], rad["synlig"], rad["href"]) == (
        True, "Du trakk deg", True, f"/oppdrag/{trappa.id}",
    )
    assert '<path d="M15 17.75h6M18.5 15.25l2.5 2.5-2.5 2.5"/>' in rad["blokk"]

    amir = hent_testbruker(db, "amir")
    assert meld(som("amir"), gardiner.id).status_code == 303
    assert velg(som("nora"), gardiner.id, amir.id).status_code == 303
    rad = next(r for r in hjelper_rader(som("sofie").get("/mine-oppdrag?fane=hjelper").text) if r["tittel"] == GARDINER)
    assert (rad["lenke"], rad["skjult"], rad["tid"], rad["pil"], rad["href"]) == (
        False, "Du er ikke lenger valgt", False, False, None,
    )
    assert "<a " not in rad["blokk"]


# ---------- avvisninger (FR-9, FR-17, NFR-5) ----------


@pytest.mark.parametrize("navn", ["sofie", "kari"])
@pytest.mark.parametrize("handling", ["fjern-hjelper", "trekk-meg"])
def test_feil_part_gir_404(som, db: Session, navn: str, handling: str) -> None:
    """FR-9, FR-17: Sofie og Kari får 404 på «Sette sammen bokhylle», og ingenting endres."""
    bokhylle = oppdrag_med_tittel(db, BOKHYLLE)
    assert post(som(navn), bokhylle.id, handling).status_code == 404
    lagret = les(db, bokhylle.id)
    assert (lagret.status, lagret.versjon, tidligere(db, bokhylle.id)) == ("hjelper_valgt", 2, [])


@pytest.mark.parametrize(("handling", "navn", "tittel", "forventet"), [
    ("fjern-hjelper", "nora", GARDINER, "konflikt"),
    ("trekk-meg", "sofie", GARDINER, "konflikt"),
    ("fjern-hjelper", "kari", GARDINER, 404),
    ("trekk-meg", "kari", GARDINER, 404),
    ("fjern-hjelper", "kari", LYSPAERE, "konflikt"),
    ("trekk-meg", "nora", LYSPAERE, "konflikt"),
    ("fjern-hjelper", "ola", LYSPAERE, 404),
    ("trekk-meg", "ola", LYSPAERE, 404),
    ("fjern-hjelper", "kari", LUFTE, "konflikt"),
    ("trekk-meg", "ola", LUFTE, 404),
])
def test_feil_status(som, db: Session, handling: str, navn: str, tittel: str, forventet) -> None:
    """FR-17: Åpen, Utført eller Avbrutt gir `Konflikt` for parten (303 med «Oppdraget er endret. …») og 404
    for andre. Ingenting endres."""
    oppdrag = oppdrag_med_tittel(db, tittel)
    for_ = (oppdrag.status, oppdrag.versjon, tidligere(db, oppdrag.id))
    klient = som(navn)
    svar = post(klient, oppdrag.id, handling)
    if forventet == 404:
        assert svar.status_code == 404
    else:
        assert (svar.status_code, svar.headers["location"]) == (303, f"/oppdrag/{oppdrag.id}")
        assert KONFLIKT in feilmelding(klient.get(svar.headers["location"]).text)
    lagret = les(db, oppdrag.id)
    assert (lagret.status, lagret.versjon, tidligere(db, oppdrag.id)) == for_


def test_dobbeltklikk_gir_konflikt_og_en_rad(som, db: Session) -> None:
    """NFR-5, §4.0: Nora fjerner to ganger. Den andre gir «Oppdraget er endret. …», og det finnes nøyaktig
    én rad."""
    bokhylle = oppdrag_med_tittel(db, BOKHYLLE)
    klient = som("nora")
    assert fjern(klient, bokhylle.id).status_code == 303
    svar = fjern(klient, bokhylle.id)
    assert svar.status_code == 303
    assert KONFLIKT in feilmelding(klient.get(svar.headers["location"]).text)
    assert len(tidligere(db, bokhylle.id)) == 1
    assert les(db, bokhylle.id).versjon == 3


@pytest.mark.parametrize("forst", ["nora", "jonas"])
def test_to_faner_fjerne_og_trekke_seg(som, db: Session, forst: str) -> None:
    """NFR-5, §4.0: Nora fjerner og Jonas trekker seg (eller omvendt). Den første teller, og den andre får
    «Oppdraget er endret. …». Nøyaktig én rad."""
    bokhylle = oppdrag_med_tittel(db, BOKHYLLE)
    handlinger = {"nora": fjern, "jonas": trekk_meg}
    andre = "jonas" if forst == "nora" else "nora"
    assert handlinger[forst](som(forst), bokhylle.id).status_code == 303
    klient = som(andre)
    svar = handlinger[andre](klient, bokhylle.id)
    assert svar.status_code == 303
    assert KONFLIKT in feilmelding(klient.get(svar.headers["location"]).text)
    assert [r[1] for r in tidligere(db, bokhylle.id)] == ["fjernet" if forst == "nora" else "trakk_seg"]


@pytest.mark.parametrize(("handling", "navn"), [("fjern-hjelper", "nora"), ("trekk-meg", "jonas")])
def test_uten_csrf_gir_403(som, db: Session, handling: str, navn: str) -> None:
    bokhylle = oppdrag_med_tittel(db, BOKHYLLE)
    svar = post(som(navn), bokhylle.id, handling, med_csrf=False)
    assert svar.status_code == 403
    assert (les(db, bokhylle.id).versjon, tidligere(db, bokhylle.id)) == (2, [])


@pytest.mark.parametrize(("handling", "navn", "arsak"), [
    ("fjern-hjelper", "nora", "fjernet"), ("trekk-meg", "jonas", "trakk_seg"),
])
def test_uten_sesjon_gir_401_siden_og_handlingen_etter_innlogging(
    som, db: Session, handling: str, navn: str, arsak: str
) -> None:
    """FR-2, FR-3, AD-7: uten sesjon gir POST 401-siden uten skjulte felt med `_` foran, og ingenting endres.
    Innlogging på 401-siden utfører handlingen."""
    bokhylle = oppdrag_med_tittel(db, BOKHYLLE)
    klient = som(navn)
    nokkel = csrf(klient)
    klient.cookies.delete("sesjon")
    svar = klient.post(f"/oppdrag/{bokhylle.id}/{handling}", data={"csrf_token": nokkel}, follow_redirects=False)
    assert svar.status_code == 401
    assert (les(db, bokhylle.id).versjon, tidligere(db, bokhylle.id)) == (2, [])
    skjulte = [a["name"] for t, a in les_side(svar.text).tagger if t == "input" and a.get("type") == "hidden"]
    assert [n for n in skjulte if n.startswith("_")] == []
    bruker = next(t for t in seed.TESTBRUKERE if t.epost == f"{navn}@eksempel.no")
    svar = logg_inn_pa_401(klient, svar.text, bruker.epost, bruker.passord)
    assert (svar.status_code, svar.headers["location"]) == (303, f"/oppdrag/{bokhylle.id}")
    assert [r[1] for r in tidligere(db, bokhylle.id)] == [arsak]


def test_avbrudd_fra_hjelper_valgt_er_som_i_3_3(som, db: Session) -> None:
    """FR-7: Nora avbryter «Sette sammen bokhylle». `valgt_hjelper_id` beholdes, og ingen rad skrives."""
    bokhylle = oppdrag_med_tittel(db, BOKHYLLE)
    jonas = hent_testbruker(db, "jonas")
    assert post(som("nora"), bokhylle.id, "avbryt").status_code == 303
    lagret = les(db, bokhylle.id)
    assert (lagret.status, lagret.valgt_hjelper_id, tidligere(db, bokhylle.id)) == ("avbrutt", jonas.id, [])


# ---------- tekst som tekst (NFR-12) og skjemaene (AD-7) ----------


def test_navn_og_tittel_med_html_escapes(som, db: Session) -> None:
    """NFR-12: et navn og en tittel med `<script>` er escapet i dialogene, bekreftelsessidene og
    kvitteringen. Navnet kan ha `{`, og malen fylles inn én gang."""
    bokhylle = oppdrag_med_tittel(db, BOKHYLLE)
    bokhylle.tittel = "<script>alert(1)</script>"
    jonas = hent_testbruker(db, "jonas")
    jonas.navn = "<b>Jonas</b> {navn}"
    db.commit()
    trygt = "&lt;script&gt;alert(1)&lt;/script&gt;"
    navn = "&lt;b&gt;Jonas&lt;/b&gt; {navn}"
    klient = som("nora")
    for sti in (f"/oppdrag/{bokhylle.id}", f"/oppdrag/{bokhylle.id}/fjern-hjelper"):
        html = klient.get(sti).text
        assert "<script>alert(1)" not in html and "<b>Jonas</b>" not in html, sti
        assert f"Fjerne {navn} som hjelper på «{trygt}»?" in html, sti
        assert f"Ja, fjern {navn}" in html and f"Nei, behold {navn}" in html, sti
    klient = som("jonas")
    for sti in (f"/oppdrag/{bokhylle.id}", f"/oppdrag/{bokhylle.id}/trekk-meg"):
        html = klient.get(sti).text
        assert "<script>alert(1)" not in html, sti
        assert f"Trekke deg fra «{trygt}»?" in html, sti


def test_kvitteringen_med_html_i_navnet(som, db: Session) -> None:
    """NFR-12: kvitteringen «{navn} er fjernet. …» viser navnet som tekst."""
    bokhylle = oppdrag_med_tittel(db, BOKHYLLE)
    jonas = hent_testbruker(db, "jonas")
    jonas.navn = "<b>Jonas</b> {navn}"
    db.commit()
    klient = som("nora")
    svar = fjern(klient, bokhylle.id)
    html = klient.get(svar.headers["location"]).text
    assert "<b>Jonas</b>" not in html
    assert kvittering(html) == "<b>Jonas</b> {navn} er fjernet. Oppdraget er åpent igjen."
    assert "Jonas" not in svar.headers["location"]


@pytest.mark.parametrize(("navn", "sider", "minst"), [
    ("nora", ["", "/fjern-hjelper"], 3),  # fjern- og avbryt-dialogen, og bekreftelsessiden
    ("jonas", ["", "/trekk-meg"], 2),  # trekk-meg-dialogen og bekreftelsessiden
])
def test_hvert_skjema_har_unike_navn_uten_understrek(
    som, db: Session, navn: str, sider: list[str], minst: int
) -> None:
    """AD-7: hvert `<form>` på detaljene og bekreftelsessidene har unike feltnavn uten `_` foran. Dialogene
    har unik id."""
    bokhylle = oppdrag_med_tittel(db, BOKHYLLE)
    klient = som(navn)
    sjekket = 0
    for sti in sider:
        html = klient.get(f"/oppdrag/{bokhylle.id}{sti}").text
        for felt in skjemaer(html):
            assert len(felt) == len(set(felt)), (sti, felt)
            assert not any(n.startswith("_") for n in felt), (sti, felt)
            sjekket += 1
        ider = re.findall(r'<dialog class="dialog" id="([^"]+)"', html)
        assert len(ider) == len(set(ider)), ider
    assert sjekket >= minst
