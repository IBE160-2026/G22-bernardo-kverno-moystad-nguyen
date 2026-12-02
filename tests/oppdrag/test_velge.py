"""Velge hjelper og dele telefonnummer over HTTP: radene i I/O-matrisen i spec 3.3.

FR-7, FR-9, FR-15, FR-16, FR-18, NFR-5, NFR-12, AD-2, AD-7, AD-16, AR-28, UX-DR18. Klokka står fast
på tirsdag 24.11.2026 kl. 13:00 norsk tid, og databasen har eksempeldataene fra seed. Kari (41000001)
eier «Måke snø i innkjørselen», der Nora (41000004) og Jonas (41000006) har meldt interesse, og det
utgåtte «Bære ved opp til tredje etasje» (Ola interessert). Nora eier «Sette sammen bokhylle» med
Jonas valgt og Sofie interessert. «Bytte lyspære i taket» (Kari) er utført med Nora som hjelper, uten
interesse. Amir og Ola er ikke interessert i «Måke snø».
"""

from __future__ import annotations

import html as html_lib
import re
from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import seed
from app.core.kvittering import KVITTERING_COOKIE
from app.oppdrag.models import Interesse

from ..core.test_render import les_side
from ..core.test_utlopt_innlogging import logg_inn_pa_401
from .test_avbryte import dialog
from .test_interesse import csrf, feilmelding, hjelper_rader, post, skjemaer
from .test_interesserte import interesserte_rader, seksjon
from .test_mine_oppdrag import rader as lagt_ut_rader
from .test_oversikt import kort
from .test_redigere import KONFLIKT, hent_testbruker, les, oppdrag_med_tittel

T0 = datetime(2026, 11, 24, 12, 0, tzinfo=timezone.utc)
MAKE = "Måke snø i innkjørselen"
BAERE = "Bære ved opp til tredje etasje"
LUFTE = "Lufte hunden mens jeg er bortreist"
LYSPAERE = "Bytte lyspære i taket"
BOKHYLLE = "Sette sammen bokhylle"
PASSERT = "Tidspunktet er passert."
AVTAL = "Avtal detaljene direkte."
NYTT_TIDSPUNKT = "Velg et nytt tidspunkt for å kunne velge hjelper."
TELEFON = {"kari": "41000001", "ola": "41000002", "amir": "41000003", "nora": "41000004",
           "sofie": "41000005", "jonas": "41000006"}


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


def velg(klient: TestClient, oppdrag_id: int, hjelper: object = None, *, med_csrf: bool = True):
    data = {} if hjelper is None else {"hjelper": str(hjelper)}
    return post(klient, oppdrag_id, "velg", med_csrf=med_csrf, **data)


def kvittering(html: str) -> str | None:
    treff = re.search(r'<div class="melding melding--kvittering" id="kvittering"[^>]*>.*?<span>([^<]*)</span>',
                      html, re.S)
    return html_lib.unescape(treff.group(1)) if treff else None


def telefonboks(html: str) -> dict | None:
    treff = re.search(r'<div class="telefonboks">(.*?)</div>', html, re.S)
    if treff is None:
        return None
    blokk = treff.group(1)
    navn = re.search(r'<p class="telefonboks__navn" id="telefonboks-navn">([^<]*)</p>', blokk)
    lenke = re.search(r'<a class="telefonboks__lenke" href="([^"]+)" aria-describedby="telefonboks-navn">([^<]*)</a>',
                      blokk)
    assert navn and lenke, blokk
    return {
        "navn": html_lib.unescape(navn.group(1)),
        "href": lenke.group(1),
        "nummer": lenke.group(2),
        "tekst": f'<p class="telefonboks__tekst">{AVTAL}</p>' in blokk,
    }


def numre(html: str) -> list[str]:
    """Testbrukernes telefonnumre i HTML, i skrivemåtene en mal kunne brukt."""
    funn = []
    for navn, t in TELEFON.items():
        for verdi in (t, f"{t[:3]} {t[3:5]} {t[5:]}", f"+47{t}"):
            if verdi in html:
                funn.append(f"{navn}:{verdi}")
    return funn


def interesse_ider(db: Session, oppdrag_id: int) -> set[int]:
    db.expire_all()
    return set(db.scalars(select(Interesse.bruker_id).where(Interesse.oppdrag_id == oppdrag_id)))


# ---------- knappene og dialogene (FR-15, UX-DR18) ----------


def test_knappene_og_en_dialog_per_rad(som, db: Session) -> None:
    """FR-15, UX-DR7, UX-DR18: hver rad har «Velg Nora Berg» / «Velg Jonas Dahl» (sekundær) etter «Se
    profil», som lenke til bekreftelsessiden med `data-dialog`, og én dialog per rad med unik id."""
    make = oppdrag_med_tittel(db, MAKE)
    html = som("kari").get(f"/oppdrag/{make.id}").text
    rader = interesserte_rader(html)
    assert [r["navn"] for r in rader] == ["Nora Berg", "Jonas Dahl"]
    for rad, navn in zip(rader, ("nora", "jonas")):
        bruker = hent_testbruker(db, navn)
        dialog_id = f"velg-dialog-{bruker.id}"
        knapp = (f'<a class="knapp knapp--sekundar" href="/oppdrag/{make.id}/velg?hjelper={bruker.id}" '
                 f'data-dialog="{dialog_id}">Velg {rad["navn"]}</a>')
        _, _, handlinger = rad["blokk"].partition('<div class="listerad__handlinger">')
        assert knapp in handlinger
        assert handlinger.index("Se profil") < handlinger.index(knapp)
        blokk = dialog(html, dialog_id)
        assert html.count(f'id="{dialog_id}"') == 1
        assert (f'aria-labelledby="{dialog_id}-sporsmal" '
                f'aria-describedby="{dialog_id}-forklaring {dialog_id}-gjelder"') in blokk
        assert (f'<h2 class="dialog__sporsmal" id="{dialog_id}-sporsmal" tabindex="-1">'
                f'Velge {rad["navn"]}?</h2>') in blokk
        assert (f'<p class="dialog__forklaring" id="{dialog_id}-forklaring">'
                "Dere får se hverandres telefonnummer.</p>") in blokk
        assert f'<p class="dialog__gjelder" id="{dialog_id}-gjelder">Gjelder «{MAKE}».</p>' in blokk
        assert f'<form method="post" action="/oppdrag/{make.id}/velg">' in blokk
        assert re.findall(r'\bname="([^"]+)"', blokk) == ["csrf_token", "hjelper"]
        assert f'<input type="hidden" name="hjelper" value="{bruker.id}">' in blokk
        assert f'<button class="knapp knapp--primar" type="submit">Ja, velg {rad["navn"]}</button>' in blokk
        assert '<button class="tekstknapp" type="button" data-lukk-dialog>Ikke ennå</button>' in blokk
    assert NYTT_TIDSPUNKT not in html
    assert html.count("autofocus") == 0
    assert numre(html) == []  # FR-16: ingen telefonnummer før valget


def test_bekreftelsessiden(som, db: Session) -> None:
    """FR-15, AR-28: `h1` «Velge Jonas Dahl?», teksten, «Gjelder «…».», skjemaet med `csrf_token` og
    `hjelper`, «Ja, velg Jonas Dahl» og lenken «Ikke ennå» til detaljene. Ingen telefonnummer."""
    make = oppdrag_med_tittel(db, MAKE)
    jonas = hent_testbruker(db, "jonas")
    svar = som("kari").get(f"/oppdrag/{make.id}/velg?hjelper={jonas.id}")
    assert svar.status_code == 200
    html = svar.text
    assert "<title>Velge Jonas Dahl? – Nabolagshelten</title>" in html
    assert "<h1>Velge Jonas Dahl?</h1>" in html
    assert "<p>Dere får se hverandres telefonnummer.</p>" in html
    assert f"<p>Gjelder «{MAKE}».</p>" in html
    assert skjemaer(html)[-1] == ["csrf_token", "hjelper"]
    assert f'<form method="post" action="/oppdrag/{make.id}/velg">' in html
    assert f'<input type="hidden" name="hjelper" value="{jonas.id}">' in html
    assert '<button class="knapp knapp--primar" type="submit">Ja, velg Jonas Dahl</button>' in html
    assert f'<a class="tekstknapp" href="/oppdrag/{make.id}">Ikke ennå</a>' in html
    assert numre(html) == []
    assert html.count("autofocus") == 0


@pytest.mark.parametrize("tilfelle", ["annen-bruker", "ikke-apen", "uten-interesse", "mangler", "tekst",
                                      "tomt", "null", "for-stort", "finnes-ikke"])
def test_bekreftelsessiden_ugyldig_gir_404(som, db: Session, tilfelle: str) -> None:
    """FR-9, FR-15: annen bruker, status som ikke er Åpen, `hjelper` uten interesse, manglende eller
    ugyldig `hjelper` og et oppdrag som ikke finnes gir samme 404 som `/oppdrag/999999`."""
    make = oppdrag_med_tittel(db, MAKE)
    jonas = hent_testbruker(db, "jonas")
    klient = som("ola" if tilfelle == "annen-bruker" else "kari")
    sti = {
        "annen-bruker": f"/oppdrag/{make.id}/velg?hjelper={jonas.id}",
        "ikke-apen": f"/oppdrag/{oppdrag_med_tittel(db, LYSPAERE).id}/velg?hjelper={hent_testbruker(db, 'nora').id}",
        "uten-interesse": f"/oppdrag/{make.id}/velg?hjelper={hent_testbruker(db, 'amir').id}",
        "mangler": f"/oppdrag/{make.id}/velg",
        "tekst": f"/oppdrag/{make.id}/velg?hjelper=jonas",
        "tomt": f"/oppdrag/{make.id}/velg?hjelper=",
        "null": f"/oppdrag/{make.id}/velg?hjelper=0",
        "for-stort": f"/oppdrag/{make.id}/velg?hjelper={2**31}",
        "finnes-ikke": f"/oppdrag/999999/velg?hjelper={jonas.id}",
    }[tilfelle]
    svar = klient.get(sti)
    assert svar.status_code == 404
    assert "<h1>Fant ikke siden</h1>" in svar.text
    assert "Velge" not in svar.text


# ---------- velge (FR-15, AD-2) ----------


def test_kari_velger_jonas(som, db: Session) -> None:
    """FR-15, FR-16, akseptansekriterium 1: 303 til detaljene, kvitteringen «Du har valgt Jonas Dahl.
    Avtal detaljene direkte.» i fokus, status `hjelper_valgt` med Jonas og `versjon` + 1. Interessene
    til Jonas og Nora står, telefonboksen viser «410 00 006», og oppdraget er borte fra oversikten for
    Ola (0571)."""
    make = oppdrag_med_tittel(db, MAKE)
    nora, jonas = hent_testbruker(db, "nora"), hent_testbruker(db, "jonas")
    klient = som("kari")
    svar = velg(klient, make.id, jonas.id)
    assert (svar.status_code, svar.headers["location"]) == (303, f"/oppdrag/{make.id}")
    lagret = les(db, make.id)
    assert (lagret.status, lagret.valgt_hjelper_id, lagret.versjon) == ("hjelper_valgt", jonas.id, 2)
    assert interesse_ider(db, make.id) == {nora.id, jonas.id}
    html = klient.get(svar.headers["location"]).text
    assert kvittering(html) == "Du har valgt Jonas Dahl. Avtal detaljene direkte."
    etter_h1 = html.split("</h1>", 1)[1].lstrip()
    assert etter_h1.startswith('<div class="melding melding--kvittering" id="kvittering" tabindex="-1" autofocus>')
    assert html.count("autofocus") == 1
    assert "Status: </span>Hjelper valgt" in html
    assert telefonboks(html) == {"navn": "Jonas Dahl", "href": "tel:+4741000006", "nummer": "410 00 006",
                                 "tekst": True}
    assert MAKE not in kort(som("ola").get("/").text)


def test_kari_velger_fra_bekreftelsessiden_uten_js(som, db: Session) -> None:
    """AR-28: skjemaet på bekreftelsessiden sender `csrf_token` og `hjelper`, og «Tilbake» i detaljene
    går ikke tilbake til bekreftelsessiden (`_SKJEMASTIER`)."""
    make = oppdrag_med_tittel(db, MAKE)
    nora = hent_testbruker(db, "nora")
    klient = som("kari")
    side = klient.get(f"/oppdrag/{make.id}/velg?hjelper={nora.id}")
    felt = {a["name"]: a.get("value", "") for t, a in les_side(side.text).tagger
            if t == "input" and a.get("type") == "hidden"}
    assert set(felt) == {"csrf_token", "hjelper"}
    svar = klient.post(f"/oppdrag/{make.id}/velg", data=felt, follow_redirects=False)
    assert svar.status_code == 303
    referer = f"http://testserver/oppdrag/{make.id}/velg?hjelper={nora.id}"
    html = klient.get(svar.headers["location"], headers={"referer": referer}).text
    assert kvittering(html) == "Du har valgt Nora Berg. Avtal detaljene direkte."
    assert '<a class="tekstknapp" href="/mine-oppdrag?fane=lagt-ut">Tilbake</a>' in html
    assert les(db, make.id).valgt_hjelper_id == nora.id


def test_ikke_eier_gir_404(som, db: Session) -> None:
    """FR-9, FR-15: Ola får samme 404 som for et oppdrag som ikke finnes, og ingenting endres."""
    make = oppdrag_med_tittel(db, MAKE)
    svar = velg(som("ola"), make.id, hent_testbruker(db, "jonas").id)
    assert svar.status_code == 404
    lagret = les(db, make.id)
    assert (lagret.status, lagret.valgt_hjelper_id, lagret.versjon) == ("apen", None, 1)


@pytest.mark.parametrize("hjelper", ["amir", 999_999])
def test_ikke_interessert_gir_konflikt_og_rulles_tilbake(som, db: Session, hjelper) -> None:
    """FR-15, AD-2: Amir (ikke interessert) eller en ukjent id gir «Oppdraget er endret. Last siden på
    nytt.» med knappen, og alt rulles tilbake (status Åpen, `versjon` uendret)."""
    make = oppdrag_med_tittel(db, MAKE)
    hjelper_id = hent_testbruker(db, hjelper).id if isinstance(hjelper, str) else hjelper
    klient = som("kari")
    svar = velg(klient, make.id, hjelper_id)
    assert (svar.status_code, svar.headers["location"]) == (303, f"/oppdrag/{make.id}")
    html = klient.get(svar.headers["location"]).text
    assert KONFLIKT in feilmelding(html)
    assert "Last siden på nytt</a>" in html
    lagret = les(db, make.id)
    assert (lagret.status, lagret.valgt_hjelper_id, lagret.versjon) == ("apen", None, 1)


@pytest.mark.parametrize("verdi", [None, "", "  ", "abc", "1.5", "-3", "0", str(2**31), "9" * 30, "١٢"])
def test_ugyldig_felt_gir_404(som, db: Session, verdi) -> None:
    """FR-15: `hjelper` som mangler, er tomt, ikke er et heltall, eller er 0 eller 2³¹ gir 404 før
    databasen, og ingenting endres."""
    make = oppdrag_med_tittel(db, MAKE)
    svar = velg(som("kari"), make.id, verdi)
    assert svar.status_code == 404
    assert les(db, make.id).versjon == 1


@pytest.mark.parametrize("oppdrag_id", [0, 2**31, 999_999])
def test_ugyldig_oppdrag_id_gir_404(som, db: Session, oppdrag_id: int) -> None:
    svar = velg(som("kari"), oppdrag_id, hent_testbruker(db, "jonas").id)
    assert svar.status_code == 404


def test_dobbeltklikk_eller_to_faner(som, db: Session) -> None:
    """NFR-5, §4.0: Kari velger Jonas og så Nora. Den andre gir «Oppdraget er endret. …», og Jonas er
    fortsatt valgt med `versjon` 2."""
    make = oppdrag_med_tittel(db, MAKE)
    klient = som("kari")
    assert velg(klient, make.id, hent_testbruker(db, "jonas").id).status_code == 303
    svar = velg(klient, make.id, hent_testbruker(db, "nora").id)
    assert svar.status_code == 303
    assert KONFLIKT in feilmelding(klient.get(svar.headers["location"]).text)
    lagret = les(db, make.id)
    assert (lagret.valgt_hjelper_id, lagret.versjon) == (hent_testbruker(db, "jonas").id, 2)


def test_passert_viser_teksten_og_post_gir_tidspunktet_er_passert(som, db: Session) -> None:
    """FR-8, FR-15: på «Bære ved» står lista uten «Velg …», med «Velg et nytt tidspunkt for å kunne velge
    hjelper.» én gang rett under overskriften. POST gir «Tidspunktet er passert.» uten «Last siden på
    nytt», og ingenting endres."""
    baere = oppdrag_med_tittel(db, BAERE)
    klient = som("kari")
    html = klient.get(f"/oppdrag/{baere.id}").text
    del_ = seksjon(html)
    assert html.count(NYTT_TIDSPUNKT) == 1
    assert re.search(rf'</h2>\s*<p class="interesserte__passert">{NYTT_TIDSPUNKT}</p>\s*<ul class="listerader">',
                     del_)
    assert "Velg Ola" not in html and "velg-dialog" not in html
    ola = hent_testbruker(db, "ola")
    assert klient.get(f"/oppdrag/{baere.id}/velg?hjelper={ola.id}").status_code == 200
    svar = velg(klient, baere.id, ola.id)
    assert svar.status_code == 303
    melding = feilmelding(klient.get(svar.headers["location"]).text)
    assert PASSERT in melding and "Last siden på nytt" not in melding
    lagret = les(db, baere.id)
    assert (lagret.status, lagret.valgt_hjelper_id, lagret.versjon) == ("apen", None, 1)


def test_uten_csrf_gir_403(som, db: Session) -> None:
    make = oppdrag_med_tittel(db, MAKE)
    svar = velg(som("kari"), make.id, hent_testbruker(db, "jonas").id, med_csrf=False)
    assert svar.status_code == 403
    assert les(db, make.id).versjon == 1


def test_uten_sesjon_gir_401_siden_og_valget_etter_innlogging(som, db: Session) -> None:
    """FR-2, FR-3, AD-7: uten sesjon gir «Ja, velg Jonas Dahl» 401-siden med `hjelper` som skjult felt,
    og ingenting endres. Innlogging som Kari på 401-siden velger Jonas."""
    make = oppdrag_med_tittel(db, MAKE)
    jonas = hent_testbruker(db, "jonas")
    klient = som("kari")
    nokkel = csrf(klient)
    klient.cookies.delete("sesjon")
    svar = klient.post(f"/oppdrag/{make.id}/velg", data={"csrf_token": nokkel, "hjelper": str(jonas.id)},
                       follow_redirects=False)
    assert svar.status_code == 401
    assert les(db, make.id).versjon == 1
    skjulte = [(a["name"], a.get("value")) for t, a in les_side(svar.text).tagger
               if t == "input" and a.get("type") == "hidden"]
    assert ("hjelper", str(jonas.id)) in skjulte
    assert [n for n, _ in skjulte if n.startswith("_")] == []
    kari = next(t for t in seed.TESTBRUKERE if t.navn == "Kari Nordmann")
    svar = logg_inn_pa_401(klient, svar.text, kari.epost, kari.passord)
    assert (svar.status_code, svar.headers["location"]) == (303, f"/oppdrag/{make.id}")
    assert les(db, make.id).valgt_hjelper_id == jonas.id


# ---------- telefonboksen (FR-16, AD-16) ----------


def test_telefonboks_hos_eieren_etter_handlingene(som, db: Session) -> None:
    """FR-16, FR-7: etter valget står «Avbryt oppdrag» og så telefonboksen med «Jonas Dahl», lenken
    «410 00 006» (`tel:+4741000006`) og «Avtal detaljene direkte.». Ingen liste over interesserte, ingen
    «Rediger», og bare Jonas sitt nummer i HTML."""
    make = oppdrag_med_tittel(db, MAKE)
    klient = som("kari")
    velg(klient, make.id, hent_testbruker(db, "jonas").id)
    html = klient.get(f"/oppdrag/{make.id}").text
    assert telefonboks(html)["nummer"] == "410 00 006"
    assert html.index("Avbryt oppdrag</a>") < html.index('<div class="telefonboks">')
    assert seksjon(html) is None and "har meldt interesse" not in html
    assert "Rediger</a>" not in html and "Velg " not in html
    # Bare Jonas sitt nummer, og bare i lenken (`41000006` er en del av `tel:+4741000006`).
    assert numre(html) == ["jonas:41000006", "jonas:410 00 006", "jonas:+4741000006"]
    assert html.count("41000006") == 1


def test_telefonboks_hos_valgt_hjelper(som, db: Session) -> None:
    """FR-16, akseptansekriterium 2: Jonas på «Sette sammen bokhylle» ser «Lagt ut av Nora Berg» som før,
    og etter den telefonboksen med «Nora Berg» og «410 00 004». Ingen interesseblokk."""
    bokhylle = oppdrag_med_tittel(db, BOKHYLLE)
    html = som("jonas").get(f"/oppdrag/{bokhylle.id}").text
    assert '<h2 class="oppdragsgiver__overskrift" id="oppdragsgiver-overskrift">Lagt ut av Nora Berg</h2>' in html
    assert html.index("Lagt ut av Nora Berg") < html.index('<div class="telefonboks">')
    assert telefonboks(html) == {"navn": "Nora Berg", "href": "tel:+4741000004", "nummer": "410 00 004",
                                 "tekst": True}
    assert "Meld interesse" not in html and "Trekk interessen" not in html and "Avbryt oppdrag" not in html
    assert numre(html) == ["nora:41000004", "nora:410 00 004", "nora:+4741000004"]
    assert html.count("41000004") == 1


def test_jonas_ser_karis_nummer_etter_valget(som, db: Session) -> None:
    """Akseptansekriterium 2: etter valget står «Måke snø» i Jonas sin hjelper-fane som lenkerad med «Du
    er valgt», og detaljene viser Kari og «410 00 001». Nora ser «Ikke valgt» uten lenke."""
    make = oppdrag_med_tittel(db, MAKE)
    velg(som("kari"), make.id, hent_testbruker(db, "jonas").id)
    klient = som("jonas")
    rad = next(r for r in hjelper_rader(klient.get("/mine-oppdrag?fane=hjelper").text) if r["tittel"] == MAKE)
    assert (rad["lenke"], rad["skjult"], rad["synlig"], rad["href"]) == (True, "Du er valgt", True, f"/oppdrag/{make.id}")
    boks = telefonboks(klient.get(rad["href"]).text)
    assert (boks["navn"], boks["nummer"]) == ("Kari Nordmann", "410 00 001")
    rad = next(r for r in hjelper_rader(som("nora").get("/mine-oppdrag?fane=hjelper").text) if r["tittel"] == MAKE)
    assert (rad["lenke"], rad["skjult"], rad["synlig"], rad["href"]) == (False, "Ikke valgt", True, None)


@pytest.mark.parametrize("navn", ["sofie", "amir"])
def test_andre_far_404_og_ingen_nummer(som, db: Session, navn: str) -> None:
    """FR-9, FR-16: Sofie (Ikke valgt) og Amir får 404 på «Sette sammen bokhylle», og ingen side i «Mine
    oppdrag» eller oversikten har et telefonnummer."""
    bokhylle = oppdrag_med_tittel(db, BOKHYLLE)
    klient = som(navn)
    svar = klient.get(f"/oppdrag/{bokhylle.id}")
    assert svar.status_code == 404
    assert numre(svar.text) == []
    for sti in ("/", "/mine-oppdrag", "/mine-oppdrag?fane=hjelper"):
        assert numre(klient.get(sti).text) == [], sti


def test_utfort_viser_telefonboksen_til_begge(som, db: Session) -> None:
    """FR-16: «Bytte lyspære i taket» (Utført). Kari ser Nora og «410 00 004», og Nora ser Kari og
    «410 00 001»."""
    lyspaere = oppdrag_med_tittel(db, LYSPAERE)
    boks = telefonboks(som("kari").get(f"/oppdrag/{lyspaere.id}").text)
    assert (boks["navn"], boks["nummer"], boks["href"]) == ("Nora Berg", "410 00 004", "tel:+4741000004")
    boks = telefonboks(som("nora").get(f"/oppdrag/{lyspaere.id}").text)
    assert (boks["navn"], boks["nummer"], boks["href"]) == ("Kari Nordmann", "410 00 001", "tel:+4741000001")


def test_avbrutt_fra_hjelper_valgt_skjuler_numrene(som, db: Session) -> None:
    """FR-7, FR-16: Kari avbryter etter valget. Status `avbrutt`, `valgt_hjelper_id` beholdt, ingen
    telefonboks. Jonas åpner detaljene uten telefonnummer og ser «Avbrutt» som lenkerad."""
    make = oppdrag_med_tittel(db, MAKE)
    jonas = hent_testbruker(db, "jonas")
    klient = som("kari")
    velg(klient, make.id, jonas.id)
    html = klient.get(f"/oppdrag/{make.id}").text
    assert f'href="/oppdrag/{make.id}/avbryt" data-dialog="avbryt-dialog">Avbryt oppdrag</a>' in html
    svar = post(klient, make.id, "avbryt")
    assert svar.status_code == 303
    lagret = les(db, make.id)
    assert (lagret.status, lagret.valgt_hjelper_id) == ("avbrutt", jonas.id)
    html = klient.get(f"/oppdrag/{make.id}").text
    assert telefonboks(html) is None and numre(html) == []
    klient = som("jonas")
    svar = klient.get(f"/oppdrag/{make.id}")
    assert svar.status_code == 200
    assert telefonboks(svar.text) is None and numre(svar.text) == []
    rad = next(r for r in hjelper_rader(klient.get("/mine-oppdrag?fane=hjelper").text) if r["tittel"] == MAKE)
    assert (rad["lenke"], rad["skjult"], rad["synlig"], rad["status"]) == (True, "Avbrutt", False, "Avbrutt")


def test_avbryt_ved_hjelper_valgt_har_bekreftelsessiden_og_en_dialog(som, db: Session) -> None:
    """FR-7, AR-28: etter valget har detaljene nøyaktig én avbryt-dialog, og bekreftelsessiden
    `/oppdrag/{id}/avbryt` gir 200 med «Avbryte «Måke snø i innkjørselen»?» og skjemaet."""
    make = oppdrag_med_tittel(db, MAKE)
    klient = som("kari")
    velg(klient, make.id, hent_testbruker(db, "jonas").id)
    html = klient.get(f"/oppdrag/{make.id}").text
    assert html.count('<dialog class="dialog" id="avbryt-dialog"') == 1
    assert "velg-dialog" not in html
    svar = klient.get(f"/oppdrag/{make.id}/avbryt")
    assert svar.status_code == 200
    assert f"<h1>Avbryte «{MAKE}»?</h1>" in svar.text
    assert f'<form method="post" action="/oppdrag/{make.id}/avbryt">' in svar.text
    assert skjemaer(svar.text)[-1] == ["csrf_token"]
    assert '<button class="knapp knapp--primar" type="submit">Ja, avbryt oppdraget</button>' in svar.text


def test_slettet_motpart_gir_ingen_telefonboks(som, db: Session) -> None:
    """FR-16, AD-8: med `slettet_tidspunkt` på Jonas ser Nora ingen telefonboks og ingen telefonnummer på
    «Sette sammen bokhylle»."""
    bokhylle = oppdrag_med_tittel(db, BOKHYLLE)
    jonas = hent_testbruker(db, "jonas")
    jonas.slettet_tidspunkt = T0
    db.commit()
    html = som("nora").get(f"/oppdrag/{bokhylle.id}").text
    assert telefonboks(html) is None and numre(html) == []


# ---------- «Mine oppdrag» (FR-18) ----------


def test_hjelper_fanen_for_jonas_sofie_og_nora(som, db: Session) -> None:
    """FR-18: Jonas ser «Sette sammen bokhylle» som lenkerad med «Du er valgt» (person med hake). Sofie ser
    den som ikke-lenkerad med «Ikke valgt». Nora ser «Bytte lyspære i taket» som lenkerad med bare
    statusmerket «Utført» og skjult «Din situasjon: Utført.»."""
    bokhylle = oppdrag_med_tittel(db, BOKHYLLE)
    rad = next(r for r in hjelper_rader(som("jonas").get("/mine-oppdrag?fane=hjelper").text)
               if r["tittel"] == BOKHYLLE)
    assert (rad["lenke"], rad["skjult"], rad["synlig"], rad["tid"], rad["pil"], rad["href"]) == (
        True, "Du er valgt", True, True, True, f"/oppdrag/{bokhylle.id}",
    )
    assert '<path d="M15 18l2 2 4-4.5"/>' in rad["blokk"]
    assert rad["beskrevet_av"] == f"rad-{bokhylle.id}-merker rad-{bokhylle.id}-tid"
    rad = next(r for r in hjelper_rader(som("sofie").get("/mine-oppdrag?fane=hjelper").text)
               if r["tittel"] == BOKHYLLE)
    assert (rad["lenke"], rad["skjult"], rad["synlig"], rad["tid"], rad["pil"]) == (
        False, "Ikke valgt", True, False, False,
    )
    html = som("nora").get("/mine-oppdrag?fane=hjelper").text
    rad = next(r for r in hjelper_rader(html) if r["tittel"] == LYSPAERE)
    assert (rad["lenke"], rad["skjult"], rad["synlig"], rad["status"]) == (True, "Utført", False, "Utført")
    assert '<span class="skjult-tekst">Din situasjon: Utført.</span>' in rad["blokk"]
    assert "Oppdrag jeg hjelper med (2)" in html  # «Måke snø» (interesse) og «Bytte lyspære» (valgt)


def test_raden_viser_hjelperen(som, db: Session) -> None:
    """FR-18: etter valget viser Karis rad for «Måke snø» «Hjelper: Jonas Dahl» i stedet for «N har meldt
    interesse», og lenken viser til linja. «Bytte lyspære» viser «Hjelper: Nora Berg», og det avbrutte
    oppdraget ingenting. Nora ser «Hjelper: Jonas Dahl» på «Sette sammen bokhylle»."""
    make = oppdrag_med_tittel(db, MAKE)
    klient = som("kari")
    velg(klient, make.id, hent_testbruker(db, "jonas").id)
    linjer = {}
    for rad in lagt_ut_rader(klient.get("/mine-oppdrag").text):
        oppdrag_id = rad["href"].rsplit("/", 1)[1]
        hjelper = re.search(rf'<span id="rad-{oppdrag_id}-hjelper">([^<]*)</span>', rad["blokk"])
        interesse = re.search(rf'<span id="rad-{oppdrag_id}-interesse">([^<]*)</span>', rad["blokk"])
        linjer[rad["tittel"]] = (hjelper.group(1) if hjelper else None, interesse.group(1) if interesse else None)
        if hjelper:
            assert rad["beskrevet_av"].endswith(f" rad-{oppdrag_id}-hjelper")
            assert '<p class="listerad__fakta listerad__fakta--hjelper">' in rad["blokk"]
    assert linjer[MAKE] == ("Hjelper: Jonas Dahl", None)
    assert linjer[LYSPAERE] == ("Hjelper: Nora Berg", None)
    assert linjer[LUFTE] == (None, None)
    nora = {r["tittel"]: r["blokk"] for r in lagt_ut_rader(som("nora").get("/mine-oppdrag").text)}
    assert "Hjelper: Jonas Dahl" in nora[BOKHYLLE]


# ---------- tekst som tekst (NFR-12) ----------


def test_navn_og_tittel_med_html_escapes(som, db: Session) -> None:
    """NFR-12: et navn og en tittel med `<script>` er escapet i knappen, dialogen, bekreftelsessiden,
    kvitteringen og telefonboksen. Navnet kan ha `{`, og malen fylles inn én gang."""
    make = oppdrag_med_tittel(db, MAKE)
    make.tittel = "<script>alert(1)</script>"
    jonas = hent_testbruker(db, "jonas")
    jonas.navn = "<b>Jonas</b> {navn}"
    db.commit()
    klient = som("kari")
    html = klient.get(f"/oppdrag/{make.id}").text
    assert "<script>alert(1)" not in html and "<b>Jonas</b>" not in html
    assert "Velg &lt;b&gt;Jonas&lt;/b&gt; {navn}</a>" in html
    assert "Velge &lt;b&gt;Jonas&lt;/b&gt; {navn}?</h2>" in html
    assert "Gjelder «&lt;script&gt;alert(1)&lt;/script&gt;».</p>" in html
    side = klient.get(f"/oppdrag/{make.id}/velg?hjelper={jonas.id}").text
    assert "<b>Jonas</b>" not in side and "<script>alert(1)" not in side
    svar = velg(klient, make.id, jonas.id)
    html = klient.get(svar.headers["location"]).text
    assert "<b>Jonas</b>" not in html
    assert kvittering(html) == "Du har valgt <b>Jonas</b> {navn}. Avtal detaljene direkte."
    assert telefonboks(html)["navn"] == "<b>Jonas</b> {navn}"


def test_kvitteringen_ligger_signert_i_cookien(som, db: Session) -> None:
    """FR-15, NFR-12: navnet hentes ved valget og ligger i den signerte cookien, ikke i URL-en."""
    make = oppdrag_med_tittel(db, MAKE)
    svar = velg(som("kari"), make.id, hent_testbruker(db, "jonas").id)
    assert f"{KVITTERING_COOKIE}=" in svar.headers["set-cookie"]
    assert "Jonas" not in svar.headers["location"]


# ---------- skjemaene (AD-7) ----------


def test_hvert_skjema_har_unike_navn_uten_understrek(som, db: Session) -> None:
    """AD-7: hvert `<form>` på detaljene og på bekreftelsessiden har unike feltnavn uten `_` foran, så
    401-siden aldri mister verdier. Dialogenes skjulte felt er bare `hjelper`."""
    make = oppdrag_med_tittel(db, MAKE)
    klient = som("kari")
    sider = [f"/oppdrag/{make.id}"] + [
        f"/oppdrag/{make.id}/velg?hjelper={hent_testbruker(db, n).id}" for n in ("nora", "jonas")
    ]
    sjekket = 0
    for sti in sider:
        for navn in skjemaer(klient.get(sti).text):
            assert len(navn) == len(set(navn)), (sti, navn)
            assert not any(n.startswith("_") for n in navn), (sti, navn)
            sjekket += 1
    assert sjekket >= 5  # avbryt-dialogen, to velg-dialoger og to bekreftelsessider


# ---------- invariantene fra 2.5, 3.1 og 3.2 (T-6) ----------


def test_tallene_for_kari_og_ola_er_som_i_3_2(som, db: Session) -> None:
    """Invariant 3.1/3.2: Kari har seks oppdrag, og Ola tre interesser med de samme situasjonene og
    merket. Amir har ingen interesser. Fra story 3.5 er Karis menytall 3 («Velg hjelper» to ganger og
    «Tidspunktet er passert») og Olas 1, og Olas rader står i gruppene (FR-18, NFR-11)."""
    from .test_mine_oppdrag import menytall

    html = som("kari").get("/mine-oppdrag").text
    assert "Oppdrag jeg har lagt ut (6)" in html and menytall(html, "topp") == ("3", ", 3 trenger handling")
    html = som("ola").get("/mine-oppdrag?fane=hjelper").text
    assert [(r["tittel"], r["skjult"]) for r in hjelper_rader(html)] == [
        ("Raking av løv i hagen", "Venter på svar"),
        (LUFTE, "Avbrutt"),
        (BAERE, "Tidspunktet er passert"),
    ]
    assert html.count("Må gjøres: </span>Oppdraget er endret etter at du meldte interesse") == 1
    assert menytall(html, "topp") == ("1", ", 1 trenger handling")
    assert "Oppdrag jeg hjelper med (0)" in som("amir").get("/mine-oppdrag").text


def test_avbrudd_fra_apen_er_uendret(som, db: Session) -> None:
    """Invariant 2.5: avbrudd fra Åpen gir «Oppdraget er avbrutt.», og et nytt avbrudd gir `Konflikt`."""
    make = oppdrag_med_tittel(db, MAKE)
    klient = som("kari")
    svar = post(klient, make.id, "avbryt")
    assert kvittering(klient.get(svar.headers["location"]).text) == "Oppdraget er avbrutt."
    assert les(db, make.id).valgt_hjelper_id is None
    svar = post(klient, make.id, "avbryt")
    assert KONFLIKT in feilmelding(klient.get(svar.headers["location"]).text)
