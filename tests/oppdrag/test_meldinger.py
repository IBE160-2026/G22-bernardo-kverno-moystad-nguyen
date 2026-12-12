"""Samtaler og «Meldinger» over HTTP: radene i I/O-matrisen i spec 7.1 og 7.2.

FR-9, FR-12, FR-13, FR-28, FR-29, NFR-5, NFR-11, NFR-12, AD-2, AD-19, AR-28, UX-DR3, UX-DR34,
UX-DR35. Klokka står fast på tirsdag 24.11.2026 kl. 13:00 norsk tid, og databasen har eksempeldataene
fra seed. Kari og Nora har skrevet sammen om «Måke snø i innkjørselen» (med bilde), Jonas har en samtale
uten meldinger der, Ola har en samtale om det avbrutte «Lufte hunden mens jeg er bortreist», og Amir har
ingen samtaler. Fra story 7.2 har Kari 2 uleste fra Nora og Ola 1 («Takk, Ola!»).
"""

from __future__ import annotations

import re
from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app import seed
from app.oppdrag.meldinger import samtale_id_for
from app.oppdrag.models import Melding, Oppdrag, Samtale

from ..core.test_render import les_side
from .test_grunnsider import menyvalg
from .test_interesse import feilmelding, meld
from .test_redigere import CSRF, KONFLIKT, hent_testbruker, oppdrag_med_tittel

T0 = datetime(2026, 11, 24, 12, 0, tzinfo=timezone.utc)
MAKE = "Måke snø i innkjørselen"
LUFTE = "Lufte hunden mens jeg er bortreist"
SOFA = "Flytte sofa ned i kjelleren"
SKJEMA_ID = re.compile(r'name="skjema_id" value="([^"]+)"')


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


def samtale(db: Session, tittel: str, hjelper: str) -> int:
    samtale_id = samtale_id_for(db, oppdrag_med_tittel(db, tittel).id, hent_testbruker(db, hjelper).id)
    assert samtale_id is not None
    return samtale_id


def send(klient: TestClient, samtale_id: int, tekst: str, *, skjema_id: str | None = None):
    side = klient.get(f"/meldinger/{samtale_id}").text
    csrf = CSRF.search(side) or CSRF.search(klient.get("/profil").text)
    if skjema_id is None:
        skjema_id = SKJEMA_ID.search(side).group(1)
    return klient.post(f"/meldinger/{samtale_id}", data={
        "csrf_token": csrf.group(1), "skjema_id": skjema_id, "tekst": tekst,
    }, follow_redirects=False)


def meldinger_i(db: Session, samtale_id: int) -> list[str]:
    db.expire_all()
    return list(db.scalars(select(Melding.tekst).where(Melding.samtale_id == samtale_id).order_by(Melding.id)))


def meldingene(html: str) -> list[tuple[str, str]]:
    """(avsender, tekst) for hver melding i samtalen, i rekkefølge."""
    return [(a, t) for a, t in re.findall(
        r'<span class="samtale-melding__avsender">(.*?)</span>.*?<p class="samtale-melding__tekst">(.*?)</p>',
        html, re.S)]


# ---------- samtalen starter ved «Meld interesse» (FR-12, FR-28, AD-19) ----------


def test_amir_melder_interesse_og_far_samtale_med_meldingen(som, db: Session) -> None:
    """FR-12, FR-28, AD-19: meldingen ved interessen blir første melding i samtalen med Nora, og samtalen
    står i «Meldinger» med «Du: …». Ny interesse etter trekk gir samme samtale."""
    klient = som("amir")
    sofa = oppdrag_med_tittel(db, SOFA)
    assert meld(klient, sofa.id, "Jeg har tralle.").status_code == 303
    samtale_id = samtale(db, SOFA, "amir")
    assert meldinger_i(db, samtale_id) == ["Jeg har tralle."]
    html = klient.get("/meldinger").text
    assert f'href="/meldinger/{samtale_id}"' in html
    assert '<p class="samtale-rad__siste">Du: Jeg har tralle.</p>' in html
    assert '<p class="samtale-rad__motpart">Nora Berg</p>' in html


def test_uten_melding_lages_samtalen_uten_meldinger(som, db: Session) -> None:
    """FR-28, AD-19: uten melding står «Ingen meldinger ennå.» i lista og i samtalen."""
    klient = som("amir")
    assert meld(klient, oppdrag_med_tittel(db, SOFA).id).status_code == 303
    samtale_id = samtale(db, SOFA, "amir")
    assert meldinger_i(db, samtale_id) == []
    assert '<p class="samtale-rad__siste">Ingen meldinger ennå.</p>' in klient.get("/meldinger").text
    assert '<p class="samtale__tom">Ingen meldinger ennå.</p>' in klient.get(f"/meldinger/{samtale_id}").text


# ---------- «Meldinger» (FR-29, UX-DR34) ----------


def test_lista_for_kari(som, db: Session) -> None:
    """FR-29, FR-27, UX-DR3: «Meldinger» er aktiv med `aria-current="page"`. Hver rad har tittelen som
    lenke i `h2` med `aria-describedby` til linjene, og miniatyren (`alt=""`, 72 × 72, lazy) til
    oppdraget i hver rad, fordi alle eksempeloppdragene har bilde (2026-12-08)."""
    html = som("kari").get("/meldinger").text
    assert "<title>Meldinger – Nabolagshelten</title>" in html
    assert "<h1>Meldinger</h1>" in html
    for variant in ("topp", "bunn"):
        assert ("/meldinger", "page", "Meldinger") in menyvalg(html, variant)
    make = samtale(db, MAKE, "nora")
    assert re.search(
        rf'<h2 class="listerad__tittel samtale-rad__tittel"><a class="listerad__lenke" href="/meldinger/{make}" '
        rf'aria-describedby="samtale-{make}-linjer">{MAKE}</a></h2>', html)
    bilder = re.findall(r"<img [^>]*>", html)
    rader = db.scalar(
        select(func.count()).select_from(Samtale).join(Oppdrag)
        .where(Oppdrag.oppdragsgiver_id == hent_testbruker(db, "kari").id))
    assert html.count('class="listerad listerad--lenke samtale-rad"') == rader == len(bilder)
    for img in bilder:
        bilde = les_side(img).tagger[0][1]
        assert (bilde["alt"], bilde["width"], bilde["height"], bilde["loading"]) == ("", "72", "72", "lazy")
        assert re.fullmatch(r"/oppdrag/\d+/bilde/liten\?v=\d+-\d+", bilde["src"])
    assert any(b.count(f"/oppdrag/{oppdrag_med_tittel(db, MAKE).id}/bilde/liten") for b in bilder)


def rekkefolge(html: str) -> list[int]:
    return [int(i) for i in re.findall(r'<a class="listerad__lenke" href="/meldinger/(\d+)"', html)]


def test_lista_har_uleste_forst_og_ellers_nyeste_melding_forst(som, db: Session) -> None:
    """FR-29: en ny melding flytter samtalen øverst blant samtalene uten uleste. Samtalen med Nora har
    uleste og står først til Kari har åpnet den (story 7.2)."""
    klient = som("kari")
    raking_jonas = samtale(db, "Raking av løv i hagen", "jonas")
    make_nora = samtale(db, MAKE, "nora")
    assert send(klient, raking_jonas, "Hei Jonas").status_code == 303
    assert rekkefolge(klient.get("/meldinger").text)[:2] == [make_nora, raking_jonas]
    klient.get(f"/meldinger/{make_nora}")
    assert rekkefolge(klient.get("/meldinger").text)[0] == raking_jonas


def test_tomtilstanden_for_amir(som) -> None:
    """FR-29, UX-DR34: Amir har ingen samtaler: teksten fra EXPERIENCE.md og «Se ledige oppdrag»."""
    html = som("amir").get("/meldinger").text
    assert ("<p>Du har ingen samtaler ennå. En samtale starter når noen melder interesse for et oppdrag ditt, "
            "eller når du melder interesse for et oppdrag.</p>") in html
    assert '<a class="tekstknapp tomtilstand__lenke" href="/">Se ledige oppdrag</a>' in html
    assert "samtale-rad" not in html


def uleste_i_menyen(html: str, variant: str) -> tuple[str | None, str | None]:
    """(synlig tall, skjult tekst) ved «Meldinger» i menyen «topp» eller «bunn» (story 7.2)."""
    lenke = re.search(rf'<nav class="meny meny--{variant}".*?(<a [^>]*href="/meldinger"[^>]*>.*?</a>)', html, re.S)
    tall = re.search(r'<span class="menytall" aria-hidden="true">([^<]*)</span>', lenke.group(1))
    skjult = re.search(r'<span class="skjult-tekst">([^<]*)</span>', lenke.group(1))
    return (tall.group(1) if tall else None, skjult.group(1) if skjult else None)


def antall_ny(html: str) -> int:
    """Antall «Ny»-merker i samtalen (story 7.2, UX-DR35)."""
    return len(re.findall(r'<span class="handlingsmerke">.*?<span>Ny<span class="skjult-tekst">\.</span></span>',
                          html, re.S))


def lest_til(db: Session, samtale_id: int) -> tuple[int | None, int | None]:
    db.expire_all()
    rad = db.execute(select(Samtale.giver_lest_til, Samtale.hjelper_lest_til).where(Samtale.id == samtale_id)).one()
    return tuple(rad)


# ---------- uleste (story 7.2, FR-29, NFR-11, AD-19, UX-DR34, UX-DR35) ----------


@pytest.mark.parametrize("sti", ["/", "/mine-oppdrag", "/meldinger", "/profil"])
def test_tallet_ved_meldinger_etter_seed(som, sti: str) -> None:
    """FR-29, NFR-11, AC 1 og 2: Kari ser 2 med navnet «Meldinger, 2 uleste» i begge menyene på hver side,
    Ola ser 1, og Amir (ingen samtaler) har intet tall og ingen skjult tekst."""
    html = som("kari").get(sti).text
    for variant in ("topp", "bunn"):
        assert uleste_i_menyen(html, variant) == ("2", ", 2 uleste"), variant
        assert ("/meldinger", "page" if sti == "/meldinger" else None, "Meldinger") in menyvalg(html, variant)
    html = som("ola").get(sti).text
    assert uleste_i_menyen(html, "topp") == uleste_i_menyen(html, "bunn") == ("1", ", 1 ulest")
    html = som("amir").get(sti).text
    assert uleste_i_menyen(html, "topp") == uleste_i_menyen(html, "bunn") == (None, None)
    assert "uleste" not in html


def test_lista_med_uleste_for_kari(som, db: Session) -> None:
    """FR-29, UX-DR34, matrisen «To uleste»: samtalen med Nora står først med «2 nye meldinger» (skjult
    «Ulest: » foran) blant linjene lenken beskrives av, og linja «Du har 2 uleste meldinger.» står under h1.
    Bare den raden har merket."""
    html = som("kari").get("/meldinger").text
    make_nora = samtale(db, MAKE, "nora")
    assert rekkefolge(html)[0] == make_nora
    assert re.search(r'<h1>Meldinger</h1>\s*<p class="handlingslinje">.*?<span>Du har 2 uleste meldinger\.</span>',
                     html, re.S)
    linjer = re.search(rf'<div class="samtale-rad__linjer" id="samtale-{make_nora}-linjer">(.*?)</div>', html, re.S)
    assert ('<span class="skjult-tekst">Ulest: </span>2 nye meldinger<span class="skjult-tekst">.</span>'
            in linjer.group(1))
    assert html.count("Ulest: ") == 1
    assert f'aria-describedby="samtale-{make_nora}-linjer"' in html


def test_ola_har_en_ulest_melding(som, db: Session) -> None:
    """FR-29, EXPERIENCE.md: entall i linja og merket, «Du har 1 ulest melding.» og «1 ny melding»."""
    html = som("ola").get("/meldinger").text
    assert "<span>Du har 1 ulest melding.</span>" in html
    assert '<span class="skjult-tekst">Ulest: </span>1 ny melding<span' in html
    assert rekkefolge(html)[0] == samtale(db, "Raking av løv i hagen", "ola")


def test_a_apne_samtalen_gir_ny_og_nullstiller_tallet(som, db: Session) -> None:
    """FR-29, AD-19, UX-DR35, matrisen «Åpne samtalen» og AC 3: de 2 uleste fra Nora har «Ny» etter avsender
    og tidspunkt, menyen på samme side har ikke tallet, neste lasting har ingen «Ny», og lista har verken
    linja eller merket. Kari sine egne meldinger får aldri «Ny»."""
    klient = som("kari")
    make_nora = samtale(db, MAKE, "nora")
    html = klient.get(f"/meldinger/{make_nora}").text
    assert antall_ny(html) == 2
    nye = re.findall(r'<p class="samtale-melding__meta"><span class="samtale-melding__avsender">([^<]*)</span> '
                     r'<span class="samtale-melding__tid">[^<]*</span> <span class="handlingsmerke">', html)
    assert nye == ["Nora Berg", "Nora Berg"]
    assert uleste_i_menyen(html, "topp") == uleste_i_menyen(html, "bunn") == (None, None)
    assert antall_ny(klient.get(f"/meldinger/{make_nora}").text) == 0
    liste = klient.get("/meldinger").text
    assert "uleste" not in liste and "Ulest: " not in liste and "nye meldinger" not in liste
    giver, _ = lest_til(db, make_nora)
    db.expire_all()
    assert giver == db.scalar(select(func.max(Melding.id)).where(Melding.samtale_id == make_nora))


def test_egen_melding_teller_for_motparten(som, db: Session) -> None:
    """FR-29, matrisen «Egen melding»: det Kari sender, teller ikke for Kari, men gir 1 ulest for Nora,
    som får «Ny» på den når hun åpner samtalen."""
    klient = som("kari")
    make_nora = samtale(db, MAKE, "nora")
    assert send(klient, make_nora, "Takk, da sees vi!").status_code == 303
    html = klient.get("/").text
    assert uleste_i_menyen(html, "topp") == (None, None)
    klient = som("nora")
    assert uleste_i_menyen(klient.get("/").text, "topp") == ("1", ", 1 ulest")
    html = klient.get(f"/meldinger/{make_nora}").text
    assert antall_ny(html) == 1 and "Takk, da sees vi!" in html


def test_meldinger_lista_endrer_ikke_lest_status(som, db: Session) -> None:
    """AD-19, spec 7.2 § Never: bare GET av samtalen endrer lest-status, ikke lista, detaljene eller andre
    sider."""
    make_nora = samtale(db, MAKE, "nora")
    for_ = lest_til(db, make_nora)
    klient = som("kari")
    for sti in ("/meldinger", "/", "/mine-oppdrag", f"/oppdrag/{oppdrag_med_tittel(db, MAKE).id}"):
        assert klient.get(sti).status_code == 200, sti
    assert lest_til(db, make_nora) == for_


def test_422_etter_send_endrer_ikke_lest_status(som, db: Session) -> None:
    """AD-19, spec 7.2 § Never: 422-visningen etter «Send» endrer ikke lest-status og viser ingen «Ny»."""
    klient = som("kari")
    make_nora = samtale(db, MAKE, "nora")
    for_ = lest_til(db, make_nora)
    csrf = CSRF.search(klient.get("/profil").text).group(1)
    svar = klient.post(f"/meldinger/{make_nora}", data={
        "csrf_token": csrf, "skjema_id": "a" * 22, "tekst": "  ",
    }, follow_redirects=False)
    assert svar.status_code == 422
    assert antall_ny(svar.text) == 0
    assert uleste_i_menyen(svar.text, "topp") == ("2", ", 2 uleste")
    assert lest_til(db, make_nora) == for_


def test_tredje_bruker_endrer_ikke_lest_status(som, db: Session) -> None:
    """FR-28, AD-19, matrisen «Tredje bruker»: Amir får 404 på samtalen mellom Kari og Nora, og lest-status
    er uendret, så Kari har fortsatt 2 uleste."""
    make_nora = samtale(db, MAKE, "nora")
    for_ = lest_til(db, make_nora)
    assert som("amir").get(f"/meldinger/{make_nora}").status_code == 404
    assert lest_til(db, make_nora) == for_
    assert uleste_i_menyen(som("kari").get("/").text, "topp") == ("2", ", 2 uleste")


def test_feilside_har_ikke_tallet(som) -> None:
    """NFR-11, matrisen «feilside»: 404-siden har intet tall og ingen skjult tekst ved «Meldinger»."""
    svar = som("kari").get("/finnes-ikke")
    assert svar.status_code == 404
    assert uleste_i_menyen(svar.text, "topp") == uleste_i_menyen(svar.text, "bunn") == (None, None)


def test_miniatyren_ikke_uten_innsyn(som, db: Session, lag_bilde) -> None:
    """FR-9, FR-27: Sofie ble ikke valgt på «Sette sammen bokhylle» og ser ikke detaljene, så lista har ingen
    `<img>` for den samtalen, heller ikke når oppdraget har bilde. «Se oppdraget» mangler i samtalen."""
    bokhylle = oppdrag_med_tittel(db, "Sette sammen bokhylle")
    lag_bilde(bokhylle)
    klient = som("sofie")
    html = klient.get("/meldinger").text
    assert f"/oppdrag/{bokhylle.id}/bilde" not in html
    side = klient.get(f"/meldinger/{samtale(db, 'Sette sammen bokhylle', 'sofie')}").text
    assert "Se oppdraget" not in side
    assert klient.get(f"/oppdrag/{bokhylle.id}").status_code == 404


# ---------- samtalen (FR-28, UX-DR35) ----------


def test_samtalen_for_kari_med_nora(som, db: Session) -> None:
    """FR-28, UX-DR3, UX-DR35: tittelen «… – samtale med Nora Berg», «Meldinger» med `aria-current="true"`,
    meldingene eldste først med «Du» og fullt navn, egne meldinger merket, og skjemaet med label, hjelpetekst,
    teller og `skjema_id`."""
    samtale_id = samtale(db, MAKE, "nora")
    html = som("kari").get(f"/meldinger/{samtale_id}").text
    assert f"<title>{MAKE} – samtale med Nora Berg – Nabolagshelten</title>" in html
    assert f"<h1>{MAKE}</h1>" in html
    assert '<p class="samtale__med">Samtale med Nora Berg</p>' in html
    for variant in ("topp", "bunn"):
        assert ("/meldinger", "true", "Meldinger") in menyvalg(html, variant)
    assert 'aria-current="page"' not in html
    assert [a for a, _ in meldingene(html)][:2] == ["Nora Berg", "Du"]
    assert meldingene(html)[0][1] == "Jeg bor i nabogata og kan komme før jobb."
    assert html.count("samtale-melding--egen") >= 1
    for tekst in (
        f'<a class="tekstknapp" href="/oppdrag/{oppdrag_med_tittel(db, MAKE).id}">Se oppdraget</a>',
        '<a class="tekstknapp" href="#tekst">Skriv en melding</a>',
        '<label for="tekst">Ny melding til Nora Berg</label>',
        '<p class="hjelpetekst" id="tekst-hjelp">Ikke del adresse eller telefonnummer før hjelperen er valgt.</p>',
        '<p class="teller" id="tekst-teller">0 av 1000 tegn</p>',
        '<button class="knapp knapp--primar" type="submit">Send</button>',
        f'<a class="tekstknapp" href="/meldinger/{samtale_id}">Se etter nye meldinger</a>',
    ):
        assert tekst in html, tekst
    felt = {a["name"]: a for t, a in les_side(html).tagger if t in ("input", "textarea") and "name" in a}
    assert list(felt) == ["csrf_token", "skjema_id", "tekst"]
    assert felt["tekst"]["aria-describedby"] == "tekst-hjelp tekst-teller"
    assert felt["tekst"]["data-maks"] == "1000"
    assert "aria-invalid" not in felt["tekst"]
    assert "autofocus" not in html


def test_send_gir_303_og_fokus_pa_den_nye_meldingen(som, db: Session) -> None:
    """FR-28, AR-28: «Send» gir 303 til `?fokus=ny`. Den nye meldingen står nederst med «Du», `tabindex="-1"`
    og `autofocus`, uten kvittering. `oppdrag.versjon` er uendret."""
    samtale_id = samtale(db, MAKE, "nora")
    versjon = oppdrag_med_tittel(db, MAKE).versjon
    klient = som("kari")
    svar = send(klient, samtale_id, "  Fint, kan du komme kl. 7?\r\nDet er glatt.  ")
    assert svar.status_code == 303
    assert svar.headers["location"] == f"/meldinger/{samtale_id}?fokus=ny"
    assert meldinger_i(db, samtale_id)[-1] == "Fint, kan du komme kl. 7?\nDet er glatt."
    html = klient.get(svar.headers["location"]).text
    assert meldingene(html)[-1] == ("Du", "Fint, kan du komme kl. 7?\nDet er glatt.")
    ny = db.scalar(select(func.max(Melding.id)).where(Melding.samtale_id == samtale_id))
    assert re.search(rf'<li class="samtale-melding samtale-melding--egen" id="melding-{ny}" tabindex="-1" autofocus>',
                     html)
    assert html.count("autofocus") == 1
    assert 'class="melding melding--kvittering"' not in html
    assert oppdrag_med_tittel(db, MAKE).versjon == versjon


def test_hjelperen_kan_svare(som, db: Session) -> None:
    """FR-28: Nora svarer Kari, og Kari ser meldingen med «Nora Berg» som avsender."""
    samtale_id = samtale(db, MAKE, "nora")
    assert send(som("nora"), samtale_id, "Ja, kl. 7 passer.").status_code == 303
    assert meldingene(som("kari").get(f"/meldinger/{samtale_id}").text)[-1] == ("Nora Berg", "Ja, kl. 7 passer.")


def test_dobbel_innsending_gir_en_melding(som, db: Session) -> None:
    """NFR-5, AD-2: samme `skjema_id` to ganger gir én melding, og begge svarene går til samtalen."""
    samtale_id = samtale(db, MAKE, "nora")
    klient = som("kari")
    noekkel = "dobbel-innsending-0001"
    forste = send(klient, samtale_id, "Hei igjen", skjema_id=noekkel)
    andre = send(klient, samtale_id, "Hei igjen", skjema_id=noekkel)
    assert (forste.status_code, andre.status_code) == (303, 303)
    assert andre.headers["location"] == f"/meldinger/{samtale_id}?fokus=ny"
    assert meldinger_i(db, samtale_id).count("Hei igjen") == 1


@pytest.mark.parametrize(
    ("tekst", "feil", "antall"),
    [("   ", "Skriv en melding.", 0), ("a" * 1001, "Teksten kan ha høyst 1000 tegn. Nå har den 1001.", 1001)],
)
def test_tom_eller_for_lang_gir_422_med_teksten_beholdt(som, db: Session, tekst, feil, antall) -> None:
    """FR-28, AR-28, UX-DR23: 422 med «Feil: » i tittelen, feilen ved feltet, `aria-invalid`, teksten og
    samme `skjema_id` beholdt, og ingen ny melding."""
    samtale_id = samtale(db, MAKE, "nora")
    for_ = meldinger_i(db, samtale_id)
    klient = som("kari")
    svar = send(klient, samtale_id, tekst, skjema_id="beholdt-skjema-id-01")
    assert svar.status_code == 422
    html = svar.text
    assert f"<title>Feil: {MAKE} – samtale med Nora Berg – Nabolagshelten</title>" in html
    assert feil in html
    assert f">{tekst}</textarea>" in html
    felt = next(a for t, a in les_side(html).tagger if t == "textarea")
    assert felt["aria-invalid"] == "true"
    assert felt["aria-describedby"] == "tekst-hjelp tekst-teller tekst-feil"
    assert 'name="skjema_id" value="beholdt-skjema-id-01"' in html
    assert f'<p class="teller" id="tekst-teller">{antall} av 1000 tegn</p>' in html
    assert meldinger_i(db, samtale_id) == for_


def test_ugyldig_skjema_id_gir_400(som, db: Session) -> None:
    """AD-2: `skjema_id` som mangler eller har feil form, gir 400 og ingen melding."""
    samtale_id = samtale(db, MAKE, "nora")
    for_ = meldinger_i(db, samtale_id)
    klient = som("kari")
    for noekkel in ("", "kort", "<script>alert(1)</script>xxxxxxxx"):
        assert send(klient, samtale_id, "Hei", skjema_id=noekkel).status_code == 400
    assert meldinger_i(db, samtale_id) == for_


def test_uten_csrf_gir_403(som, db: Session) -> None:
    """AR-28: POST uten CSRF-token gir 403."""
    samtale_id = samtale(db, MAKE, "nora")
    svar = som("kari").post(f"/meldinger/{samtale_id}", data={"skjema_id": "a" * 20, "tekst": "Hei"},
                            follow_redirects=False)
    assert svar.status_code == 403


# ---------- kan ikke skrive (AD-19) ----------


def test_avbrutt_kan_leses_men_ikke_skrives(som, db: Session) -> None:
    """FR-28, AD-19: Ola leser samtalen om det avbrutte oppdraget. Grunnen står i stedet for skjemaet, og
    «Skriv en melding» mangler. En POST gir 303 tilbake med «Oppdraget er endret. Last siden på nytt.»."""
    samtale_id = samtale(db, LUFTE, "ola")
    klient = som("ola")
    html = klient.get(f"/meldinger/{samtale_id}").text
    assert '<p class="samtale__grunn">Oppdraget er avbrutt.</p>' in html
    assert "<textarea" not in html and "Skriv en melding" not in html
    assert meldingene(html)
    for_ = meldinger_i(db, samtale_id)
    svar = klient.post(f"/meldinger/{samtale_id}", data={
        "csrf_token": CSRF.search(klient.get("/profil").text).group(1), "skjema_id": "a" * 20, "tekst": "Hei",
    }, follow_redirects=False)
    assert svar.status_code == 303
    assert svar.headers["location"] == f"/meldinger/{samtale_id}"
    assert KONFLIKT in feilmelding(klient.get(svar.headers["location"]).text)
    assert meldinger_i(db, samtale_id) == for_


@pytest.mark.parametrize(
    ("tittel", "hjelper", "seer", "grunn"),
    [
        ("Sette sammen bokhylle", "sofie", "sofie", "Nora Berg valgte en annen hjelper."),
        ("Sette sammen bokhylle", "sofie", "nora", "Du valgte en annen hjelper."),
        ("Henge opp gardiner", "sofie", "sofie", "Du er ikke lenger hjelper på dette oppdraget."),
        ("Henge opp gardiner", "sofie", "nora", "Sofie Lie er ikke lenger hjelper på oppdraget."),
    ],
)
def test_grunnen_for_hver_situasjon(som, db: Session, tittel, hjelper, seer, grunn) -> None:
    """FR-28, AD-19, EXPERIENCE.md § Voice and Tone: grunnen står for begge parter."""
    html = som(seer).get(f"/meldinger/{samtale(db, tittel, hjelper)}").text
    assert f'<p class="samtale__grunn">{grunn}</p>' in html
    assert "<textarea" not in html


def test_trukket_interesse(som, db: Session) -> None:
    """FR-13, AD-19: Ola trekker interessen for «Raking av løv i hagen» og ser «Du har trukket interessen. Meld
    interesse igjen for å skrive.». Kari ser «Ola Hansen har trukket interessen.». Ny interesse gir samme
    samtale og skjemaet tilbake."""
    from .test_interesse import trekk

    raking = oppdrag_med_tittel(db, "Raking av løv i hagen")
    samtale_id = samtale(db, "Raking av løv i hagen", "ola")
    klient = som("ola")
    assert trekk(klient, raking.id).status_code == 303
    assert ("Du har trukket interessen. Meld interesse igjen for å skrive."
            in klient.get(f"/meldinger/{samtale_id}").text)
    assert "Ola Hansen har trukket interessen." in som("kari").get(f"/meldinger/{samtale_id}").text
    klient = som("ola")
    assert meld(klient, raking.id).status_code == 303
    assert samtale(db, "Raking av løv i hagen", "ola") == samtale_id
    assert "<textarea" in klient.get(f"/meldinger/{samtale_id}").text


# ---------- tilgang (FR-28) ----------


@pytest.mark.parametrize("seer", ["amir", "jonas", "ola"])
def test_andre_far_404_pa_get_og_post(som, db: Session, seer: str) -> None:
    """FR-28: samtalen mellom Kari og Nora gir 404 til alle andre, også Jonas, som er interessert i samme
    oppdrag. POST lagrer ingenting."""
    samtale_id = samtale(db, MAKE, "nora")
    for_ = meldinger_i(db, samtale_id)
    klient = som(seer)
    assert klient.get(f"/meldinger/{samtale_id}").status_code == 404
    svar = klient.post(f"/meldinger/{samtale_id}", data={
        "csrf_token": CSRF.search(klient.get("/profil").text).group(1), "skjema_id": "a" * 20, "tekst": "Hei",
    }, follow_redirects=False)
    assert svar.status_code == 404
    assert meldinger_i(db, samtale_id) == for_


def test_samtale_url_er_ruta(app) -> None:
    """FR-28: `samtale_url` (brukt i `Konflikt` og `Duplikat`) er samme sti som ruta `oppdrag.samtale`."""
    from app.oppdrag.meldinger import samtale_url

    for n in (1, 42):
        assert samtale_url(n) == app.url_path_for("oppdrag.samtale", samtale_id=n)


@pytest.mark.parametrize("samtale_id", ["999999", "0", "-1", "abc", "99999999999999999999"])
def test_ugyldig_id_gir_404(som, samtale_id: str) -> None:
    """FR-28: samtale som ikke finnes eller ugyldig id gir 404."""
    assert som("kari").get(f"/meldinger/{samtale_id}").status_code == 404


def test_uten_innlogging_til_innlogging(klient: TestClient) -> None:
    """AR-28: «Meldinger» og en samtale krever innlogging."""
    for sti in ("/meldinger", "/meldinger/1"):
        svar = klient.get(sti, follow_redirects=False)
        assert svar.status_code == 303, sti
        assert svar.headers["location"] == f"/logg-inn?neste={sti}"
        assert "Jeg bor i nabogata" not in svar.text


# ---------- brukertekst som tekst (NFR-12) ----------


def test_html_i_meldingen_vises_som_tekst(som, db: Session) -> None:
    """NFR-12: `<script>` i meldingen står escapet i samtalen og i lista, aldri som tagg."""
    samtale_id = samtale(db, MAKE, "nora")
    klient = som("kari")
    assert send(klient, samtale_id, '<script>alert("x")</script>').status_code == 303
    for html in (klient.get(f"/meldinger/{samtale_id}").text, klient.get("/meldinger").text):
        assert "<script>alert" not in html
        assert "&lt;script&gt;alert(&#34;x&#34;)&lt;/script&gt;" in html


def test_html_i_tittelen_vises_som_tekst(som, db: Session, lag_oppdrag, lag_interesse, lag_samtale) -> None:
    """NFR-12: `<script>` i oppdragets tittel står escapet i lista, i samtalen og i sidetittelen."""
    kari = hent_testbruker(db, "kari")
    oppdrag = lag_oppdrag(oppdragsgiver=kari, tittel="<script>alert(1)</script> Måke")
    amir = hent_testbruker(db, "amir")
    lag_interesse(oppdrag, bruker=amir)
    samtale_id = lag_samtale(oppdrag, hjelper=amir).id
    klient = som("amir")
    for html in (klient.get("/meldinger").text, klient.get(f"/meldinger/{samtale_id}").text):
        assert "<script>alert(1)" not in html
        assert "&lt;script&gt;alert(1)&lt;/script&gt; Måke" in html


def test_meldingsteksten_logges_ikke(som, db: Session, caplog) -> None:
    """NFR-12, spec 7.1 § Never: teksten havner aldri i loggen."""
    samtale_id = samtale(db, MAKE, "nora")
    with caplog.at_level("DEBUG"):
        assert send(som("kari"), samtale_id, "Hemmelig-tekst-123").status_code == 303
        assert send(som("kari"), samtale_id, "Hemmelig-tekst-456" * 100).status_code == 422
    assert "Hemmelig-tekst" not in caplog.text


# ---------- lenker i detaljene (FR-28, UX-DR35) ----------


def test_kari_ser_skriv_til_ved_hver_interessert(som, db: Session) -> None:
    """FR-28: «Skriv til Nora Berg» og «Skriv til Jonas Dahl» ved hver interessert, med `aria-describedby`
    til navnet, og til riktig samtale."""
    html = som("kari").get(f"/oppdrag/{oppdrag_med_tittel(db, MAKE).id}").text
    for navn, hjelper in (("Nora Berg", "nora"), ("Jonas Dahl", "jonas")):
        assert re.search(
            rf'<a class="tekstknapp" href="/meldinger/{samtale(db, MAKE, hjelper)}" aria-describedby="[^"]+">'
            rf"Skriv til {navn}</a>", html), navn


def test_hjelperen_ser_skriv_til_oppdragsgiveren(som, db: Session) -> None:
    """FR-28: Nora ser «Skriv til Kari Nordmann» under interessen, og Amir etter ny interesse."""
    html = som("nora").get(f"/oppdrag/{oppdrag_med_tittel(db, MAKE).id}").text
    assert f'<a class="tekstknapp" href="/meldinger/{samtale(db, MAKE, "nora")}">Skriv til Kari Nordmann</a>' in html
    klient = som("amir")
    sofa = oppdrag_med_tittel(db, SOFA)
    assert "Skriv til" not in klient.get(f"/oppdrag/{sofa.id}").text
    meld(klient, sofa.id, "Hei")
    assert "Skriv til Nora Berg" in klient.get(f"/oppdrag/{sofa.id}").text


def test_valgt_hjelper_og_oppdragsgiver_ved_telefonboksen(som, db: Session) -> None:
    """FR-16, FR-28: på «Sette sammen bokhylle» står lenken ved telefonboksen for både Nora og Jonas."""
    bokhylle = oppdrag_med_tittel(db, "Sette sammen bokhylle")
    samtale_id = samtale(db, "Sette sammen bokhylle", "jonas")
    assert (f'<p class="samtalelenke"><a class="tekstknapp" href="/meldinger/{samtale_id}">Skriv til Jonas Dahl</a>'
            in som("nora").get(f"/oppdrag/{bokhylle.id}").text)
    assert (f'<a class="tekstknapp" href="/meldinger/{samtale_id}">Skriv til Nora Berg</a>'
            in som("jonas").get(f"/oppdrag/{bokhylle.id}").text)


def test_se_samtalen_med_nar_det_ikke_kan_skrives(som, db: Session) -> None:
    """FR-17, FR-28: Jonas trakk seg fra «Måke trappa før helgen» og ser «Se samtalen med Nora Berg» i
    detaljene. På det avbrutte «Lufte hunden mens jeg er bortreist» har Kari ingen «Skriv til», og Ola ser
    ikke detaljene (FR-9), men samtalen ligger under «Meldinger»."""
    trappa = "Måke trappa før helgen"
    html = som("jonas").get(f"/oppdrag/{oppdrag_med_tittel(db, trappa).id}").text
    assert (f'<a class="tekstknapp" href="/meldinger/{samtale(db, trappa, "jonas")}">Se samtalen med Nora Berg</a>'
            in html)
    assert "Skriv til" not in som("kari").get(f"/oppdrag/{oppdrag_med_tittel(db, LUFTE).id}").text
    klient = som("ola")
    assert klient.get(f"/oppdrag/{oppdrag_med_tittel(db, LUFTE).id}").status_code == 404
    assert f'href="/meldinger/{samtale(db, LUFTE, "ola")}"' in klient.get("/meldinger").text


def test_valgt_hjelper_pa_avbrutt_far_lenken_nederst(som, db: Session, lag_oppdrag, lag_samtale) -> None:
    """FR-7, FR-28: Amir var valgt hjelper på et oppdrag Kari avbrøt. Uten telefonboks og interesseblokk
    står «Se samtalen med Kari Nordmann» nederst (`samtalelenke--slutt`)."""
    amir = hent_testbruker(db, "amir")
    oppdrag = lag_oppdrag(oppdragsgiver=hent_testbruker(db, "kari"), status="avbrutt", valgt_hjelper_id=amir.id)
    samtale_id = lag_samtale(oppdrag, hjelper=amir).id
    html = som("amir").get(f"/oppdrag/{oppdrag.id}").text
    assert (f'<p class="samtalelenke samtalelenke--slutt"><a class="tekstknapp" href="/meldinger/{samtale_id}">'
            "Se samtalen med Kari Nordmann</a>") in html


def test_interessert_etter_tidspunktet_far_lenken_i_interesseblokken(som, db: Session) -> None:
    """FR-12, FR-28: tidspunktet for «Bære ved opp til tredje etasje» er passert, og Ola har interesse. Under
    «Tidspunktet er passert.» står «Skriv til Kari Nordmann» til hans samtale."""
    baere = "Bære ved opp til tredje etasje"
    samtale_id = samtale(db, baere, "ola")
    html = som("ola").get(f"/oppdrag/{oppdrag_med_tittel(db, baere).id}").text
    assert ('<div class="interesse">\n    <p class="interesse__tekst">Tidspunktet er passert.</p>\n'
            f'    <p class="samtalelenke"><a class="tekstknapp" href="/meldinger/{samtale_id}">'
            "Skriv til Kari Nordmann</a>") in html
