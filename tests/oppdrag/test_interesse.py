"""Melde og trekke interesse, og fanene i «Mine oppdrag», over HTTP: radene i I/O-matrisen i spec 3.1.

FR-8, FR-9, FR-12, FR-13, FR-18, NFR-5, NFR-12, AD-2, AD-3, AD-7, AD-16, AR-28, UX-DR23,
UX-DR25. Klokka står fast på tirsdag 24.11.2026 kl. 13:00 norsk tid, og databasen har
eksempeldataene fra seed. Ola har interesse for «Raking av løv i hagen» (åpen), «Bære ved
opp til tredje etasje» (utgått) og «Lufte hunden mens jeg er bortreist» (avbrutt), men ikke
for «Mate katten i helgen» (Nora, 0571). Amir har ingen interesser og ser «Flytte sofa ned i
kjelleren» (Nora Berg, 0572).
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
from app.oppdrag.models import Interesse, Oppdrag

from ..core.test_render import les_side
from ..core.test_utlopt_innlogging import logg_inn_pa_401
from .test_grunnsider import menyvalg
from .test_redigere import CSRF, KONFLIKT, hent_testbruker, les, oppdrag_med_tittel

T0 = datetime(2026, 11, 24, 12, 0, tzinfo=timezone.utc)
PASSERT = "Tidspunktet er passert."
RAKING = "Raking av løv i hagen"
BAERE = "Bære ved opp til tredje etasje"
LUFTE = "Lufte hunden mens jeg er bortreist"
KATTEN = "Mate katten i helgen"
SOFA = "Flytte sofa ned i kjelleren"
MAKE = "Måke snø i innkjørselen"
MELDT_SOFA = "Du har meldt interesse. Under Mine oppdrag ser du om Nora Berg har valgt deg."
FOR_LANG = "Teksten kan ha høyst 500 tegn. Nå har den 501."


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


def csrf(klient: TestClient) -> str:
    return CSRF.search(klient.get("/profil").text).group(1)


def post(klient: TestClient, oppdrag_id: int, handling: str, *, med_csrf: bool = True, **data: str):
    if med_csrf:
        data["csrf_token"] = csrf(klient)
    return klient.post(f"/oppdrag/{oppdrag_id}/{handling}", data=data, follow_redirects=False)


def meld(klient: TestClient, oppdrag_id: int, melding: str = "", **kw):
    return post(klient, oppdrag_id, "interesse", melding=melding, **kw)


def trekk(klient: TestClient, oppdrag_id: int, **kw):
    return post(klient, oppdrag_id, "trekk-interesse", **kw)


def interesser(db: Session, oppdrag_id: int) -> list[Interesse]:
    db.expire_all()
    return list(db.scalars(select(Interesse).where(Interesse.oppdrag_id == oppdrag_id)).all())


def skjemaer(html: str) -> list[list[str]]:
    """Feltnavnene i hvert `<form>`, i rekkefølge."""
    return [re.findall(r'\bname="([^"]+)"', innhold) for innhold in re.findall(r"<form\b.*?</form>", html, re.S)]


def feilmelding(html: str) -> str | None:
    treff = re.search(r'<div class="melding melding--feil" id="feilmelding"[^>]*>(.*?)</div>', html, re.S)
    return treff.group(1) if treff else None


# ---------- skjemaet (FR-12, UX-DR25) ----------


def test_skjemaet_etter_oppdragsgiverblokken(som, db: Session) -> None:
    """FR-12, AD-7, AD-10: «Melding til Nora Berg (valgfritt)», tekstfeltet med teller og «Meld
    interesse» (primær) etter «Lagt ut av Nora Berg». Skjemaet har bare `csrf_token` og `melding`."""
    katten = oppdrag_med_tittel(db, KATTEN)
    html = som("ola").get(f"/oppdrag/{katten.id}").text
    assert '<form class="interesse" method="post" action="/oppdrag/{}/interesse" novalidate>'.format(katten.id) in html
    assert '<label for="melding">Melding til Nora Berg (valgfritt)</label>' in html
    felt = next(a for t, a in les_side(html).tagger if t == "textarea")
    assert (felt["id"], felt["name"], felt["autocomplete"], felt["data-maks"]) == ("melding", "melding", "off", "500")
    assert "maxlength" not in felt and "aria-invalid" not in felt
    assert felt["aria-describedby"] == "melding-teller"
    assert (felt["data-teller"], felt["data-varsel"]) == ("melding-teller", "melding-varsel")
    assert '<p class="teller" id="melding-teller">0 av 500 tegn</p>' in html
    assert '<p class="skjult-tekst" id="melding-varsel" aria-live="polite"></p>' in html
    assert '<button class="knapp knapp--primar" type="submit">Meld interesse</button>' in html
    assert html.index("Lagt ut av Nora Berg") < html.index('<form class="interesse"')
    assert skjemaer(html) == [["csrf_token", "melding"]]
    assert "Trekk interessen" not in html and PASSERT not in html
    assert "autofocus" not in html


def test_eier_ser_ingen_interesseblokk(som, db: Session) -> None:
    """FR-12: uendret fra 2.5 for oppdragsgiveren: ingen skjema og ingen tekst om interesse.
    Lista over interesserte fra 3.2 er ikke interesseblokken."""
    html = som("kari").get(f"/oppdrag/{oppdrag_med_tittel(db, MAKE).id}").text
    assert not re.search(r'class="interesse["_ ]', html) and "Meld interesse" not in html
    assert "<textarea" not in html and "Trekk interessen" not in html
    assert "Du har meldt interesse" not in html


# ---------- melde (FR-12) ----------


def test_amir_melder_interesse(som, db: Session) -> None:
    """FR-12, AD-2: 303 til `?fokus=interesse`, én rad med trimmet melding og `opprettet` = nå,
    `versjon` + 1. Detaljene viser teksten i fokus og «Trekk interessen», ikke skjemaet."""
    sofa = oppdrag_med_tittel(db, SOFA)
    for_ = sofa.versjon
    klient = som("amir")
    svar = meld(klient, sofa.id, "  Jeg kan komme etter jobb.  ")
    assert svar.status_code == 303
    assert svar.headers["location"] == f"/oppdrag/{sofa.id}?fokus=interesse"
    (rad,) = interesser(db, sofa.id)
    assert (rad.bruker_id, rad.melding, rad.opprettet) == (
        hent_testbruker(db, "amir").id, "Jeg kan komme etter jobb.", T0,
    )
    assert les(db, sofa.id).versjon == for_ + 1

    html = klient.get(svar.headers["location"], headers={"referer": f"http://testserver/oppdrag/{sofa.id}"}).text
    assert (
        f'<p class="interesse__tekst" id="interesse" tabindex="-1" autofocus>{MELDT_SOFA}</p>'
    ) in html
    assert html.count("autofocus") == 1
    assert '<button class="tekstknapp" type="submit">Trekk interessen</button>' in html
    assert f'action="/oppdrag/{sofa.id}/trekk-interesse"' in html
    assert "<textarea" not in html and "Meld interesse" not in html
    assert skjemaer(html) == [["csrf_token"]]
    # «Tilbake» går ikke til siden selv, men til oversikten (adressen med samme sti).
    assert '<a class="tekstknapp" href="/">Tilbake</a>' in html


@pytest.mark.parametrize("handling", ["interesse", "trekk-interesse"])
def test_tilbake_fra_post_stien_gar_til_oversikten(som, db: Session, handling: str) -> None:
    """Referer er POST-stien (nytt forsøk etter 422, innlogging på 401-siden): den regnes som
    siden selv, og «Tilbake» går til oversikten, ikke til «Mine oppdrag», for en som ikke er eier."""
    sofa = oppdrag_med_tittel(db, SOFA)
    html = som("amir").get(
        f"/oppdrag/{sofa.id}", headers={"referer": f"http://testserver/oppdrag/{sofa.id}/{handling}"}
    ).text
    assert '<a class="tekstknapp" href="/">Tilbake</a>' in html


def test_fokus_interesse_ignoreres_uten_interesse(som, db: Session) -> None:
    katten = oppdrag_med_tittel(db, KATTEN)
    html = som("ola").get(f"/oppdrag/{katten.id}?fokus=interesse").text
    assert "autofocus" not in html and "<textarea" in html
    html = som("ola").get(f"/oppdrag/{oppdrag_med_tittel(db, RAKING).id}?fokus=noe-annet").text
    assert "Du har meldt interesse" in html and "autofocus" not in html


@pytest.mark.parametrize("melding", ["", "   \r\n  "])
def test_uten_melding_lagres_null(som, db: Session, melding: str) -> None:
    sofa = oppdrag_med_tittel(db, SOFA)
    assert meld(som("amir"), sofa.id, melding).status_code == 303
    (rad,) = interesser(db, sofa.id)
    assert rad.melding is None


def test_for_lang_melding_gir_422_pa_detaljene(som, db: Session) -> None:
    """FR-12, NFR-10, AD-10: 501 tegn etter trim og NFC gir feiloppsummeringen og feltfeilen, meldingen
    beholdes, `<title>` har «Feil: », og ingenting lagres. 500 tegn godtas."""
    sofa = oppdrag_med_tittel(db, SOFA)
    klient = som("amir")
    melding = "  " + "a" * 500 + "é "
    svar = meld(klient, sofa.id, melding)
    assert svar.status_code == 422
    html = svar.text
    assert f"<title>Feil: {SOFA} – Nabolagshelten</title>" in html
    assert re.search(r'id="feiloppsummering" tabindex="-1" autofocus>', html)
    assert f'<li><a href="#melding">{FOR_LANG}</a></li>' in html
    assert re.search(rf'<p class="feltfeil" id="melding-feil">.*?<span>{FOR_LANG}</span>', html, re.S)
    felt = next(a for t, a in les_side(html).tagger if t == "textarea")
    assert felt["aria-invalid"] == "true"
    assert felt["aria-describedby"] == "melding-teller melding-feil"
    assert f">{melding}</textarea>" in html
    assert '<p class="teller" id="melding-teller">501 av 500 tegn</p>' in html
    assert html.count("autofocus") == 1
    assert interesser(db, sofa.id) == [] and les(db, sofa.id).versjon == 1  # uendret fra seed

    assert meld(klient, sofa.id, "a" * 499 + "é").status_code == 303
    assert len(interesser(db, sofa.id)) == 1


def test_html_i_meldingen_og_tittelen_vises_som_tekst(som, db: Session, lag_oppdrag, lag_interesse) -> None:
    """NFR-12, AD-11: `<script>` i meldingen (422) og i tittelen står som tekst."""
    skadelig = "<script>alert(1)</script>"
    sofa = oppdrag_med_tittel(db, SOFA)
    html = meld(som("amir"), sofa.id, skadelig + "a" * 500).text
    assert skadelig not in html
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" + "a" * 500 + "</textarea>" in html
    oppdrag = lag_oppdrag(oppdragsgiver=hent_testbruker(db, "nora"), tittel=skadelig)
    lag_interesse(oppdrag, bruker=hent_testbruker(db, "ola"))
    html = som("ola").get("/mine-oppdrag?fane=hjelper").text
    assert skadelig not in html and "&lt;script&gt;alert(1)&lt;/script&gt;" in html


def test_eget_oppdrag_gir_konflikt(som, db: Session) -> None:
    """FR-12: Kari på sitt eget oppdrag: 303 til detaljene med «Oppdraget er endret. …», ingen rad."""
    make = oppdrag_med_tittel(db, MAKE)
    klient = som("kari")
    svar = meld(klient, make.id)
    assert (svar.status_code, svar.headers["location"]) == (303, f"/oppdrag/{make.id}")
    melding = feilmelding(klient.get(svar.headers["location"]).text)
    assert KONFLIKT in melding and "Last siden på nytt</a>" in melding
    # Bare Nora og Jonas fra seed (story 3.2), og `versjon` er uendret.
    assert len(interesser(db, make.id)) == 2 and les(db, make.id).versjon == 1
    assert all(r.bruker_id != hent_testbruker(db, "kari").id for r in interesser(db, make.id))


def test_to_ganger_gir_en_rad_og_konflikt(som, db: Session) -> None:
    """FR-12, NFR-5: dobbeltklikk uten JS eller to faner. Den andre gir `Konflikt`, og første melding står."""
    katten = oppdrag_med_tittel(db, KATTEN)
    for_ = katten.versjon
    klient = som("ola")
    assert meld(klient, katten.id, "Første").status_code == 303
    svar = meld(klient, katten.id, "Andre")
    assert (svar.status_code, svar.headers["location"]) == (303, f"/oppdrag/{katten.id}")
    assert KONFLIKT in feilmelding(klient.get(svar.headers["location"]).text)
    assert [r.melding for r in interesser(db, katten.id)] == ["Første"]
    assert les(db, katten.id).versjon == for_ + 1


@pytest.fixture
def ikke_apne(db: Session, lag_oppdrag) -> list[int]:
    """«Lufte hunden» (avbrutt, Ola har interesse), «Bytte lyspære i taket» (utført, Nora valgt)
    og et oppdrag med Hjelper valgt der Ola ikke er part."""
    valgt = lag_oppdrag(oppdragsgiver=hent_testbruker(db, "kari"), status="hjelper_valgt",
                        valgt_hjelper_id=hent_testbruker(db, "amir").id, tittel="Valgt Amir")
    return [oppdrag_med_tittel(db, LUFTE).id, oppdrag_med_tittel(db, "Bytte lyspære i taket").id, valgt.id]


@pytest.mark.parametrize("handling", ["interesse", "trekk-interesse"])
def test_ikke_apen_gir_samme_404(som, db: Session, ikke_apne: list[int], handling: str) -> None:
    """FR-9: samme 404 som `/oppdrag/999999`, og ingenting endres."""
    klient = som("ola")
    fasit = klient.get("/oppdrag/999999")
    assert fasit.status_code == 404
    for oppdrag_id in ikke_apne:
        for_ = (les(db, oppdrag_id).versjon, len(interesser(db, oppdrag_id)))
        svar = post(klient, oppdrag_id, handling, melding="Hei")
        assert svar.status_code == 404, oppdrag_id
        assert "<h1>Fant ikke siden</h1>" in svar.text
        assert (les(db, oppdrag_id).versjon, len(interesser(db, oppdrag_id))) == for_


def test_utgatt_gir_tidspunktet_er_passert(som, db: Session, lag_oppdrag) -> None:
    """FR-8, FR-12: «Bære ved» og et oppdrag med tidspunkt lik nå gir 303 med «Tidspunktet er
    passert.», uten «Last siden på nytt», og ingenting endres."""
    na = lag_oppdrag(oppdragsgiver=hent_testbruker(db, "nora"), tidspunkt=T0, tittel="Akkurat nå")
    klient = som("amir")
    for oppdrag in (oppdrag_med_tittel(db, BAERE), na):
        svar = meld(klient, oppdrag.id, "Hei")
        assert (svar.status_code, svar.headers["location"]) == (303, f"/oppdrag/{oppdrag.id}")
        side = klient.get(svar.headers["location"]).text
        melding = feilmelding(side)
        assert f"<span>{PASSERT}</span>" in melding and "Last siden på nytt" not in melding
        assert re.search(r'id="feilmelding" tabindex="-1" autofocus>', side)
        assert all(r.bruker_id != hent_testbruker(db, "amir").id for r in interesser(db, oppdrag.id))
        assert les(db, oppdrag.id).versjon == 1  # uendret fra seed


@pytest.mark.parametrize("oppdrag_id", [999_999, 0, 2**31])
@pytest.mark.parametrize("handling", ["interesse", "trekk-interesse"])
def test_ugyldig_id_gir_404(som, oppdrag_id: int, handling: str) -> None:
    assert post(som("ola"), oppdrag_id, handling).status_code == 404


@pytest.mark.parametrize("handling", ["interesse", "trekk-interesse"])
def test_uten_csrf_gir_403(som, db: Session, handling: str) -> None:
    """NFR-12, AD-5: uten `csrf_token` avvises POST med 403, og ingenting endres."""
    raking = oppdrag_med_tittel(db, RAKING)
    svar = post(som("ola"), raking.id, handling, med_csrf=False, melding="Hei")
    assert svar.status_code == 403
    # Ola og Jonas fra seed (story 3.2), og `versjon` er uendret.
    assert len(interesser(db, raking.id)) == 2 and les(db, raking.id).versjon == 1


def test_utlopt_innlogging_beholder_meldingen(som, db: Session) -> None:
    """FR-2, FR-3, AD-7 (invariant 2.6): uten sesjon gir «Meld interesse» 401-siden med `melding` som
    skjult felt. Innlogging på 401-siden lagrer interessen med meldingen."""
    sofa = oppdrag_med_tittel(db, SOFA)
    klient = som("amir")
    nokkel = csrf(klient)
    klient.cookies.delete("sesjon")
    svar = klient.post(f"/oppdrag/{sofa.id}/interesse", data={"csrf_token": nokkel, "melding": "Æ & <ø>"},
                       follow_redirects=False)
    assert svar.status_code == 401
    assert interesser(db, sofa.id) == []
    skjulte = [(a["name"], a.get("value")) for t, a in les_side(svar.text).tagger
               if t == "input" and a.get("type") == "hidden"]
    assert ("melding", "Æ & <ø>") in skjulte
    assert [n for n, _ in skjulte if n.startswith("_")] == []  # bare 401-siden har `_innlogging_*`
    amir = next(t for t in seed.TESTBRUKERE if t.navn == "Amir Haddad")
    svar = logg_inn_pa_401(klient, svar.text, amir.epost, amir.passord)
    assert (svar.status_code, svar.headers["location"]) == (303, f"/oppdrag/{sofa.id}?fokus=interesse")
    (rad,) = interesser(db, sofa.id)
    assert rad.melding == "Æ & <ø>"


# ---------- trekke (FR-13) ----------


def test_ola_trekker_interessen(som, db: Session) -> None:
    """FR-13: 303 til detaljene med «Interessen din er trukket.» i fokus. Raden er slettet, `versjon`
    + 1, og skjemaet er tilbake, tomt. Etterpå kan Ola melde interesse på nytt, med ny `opprettet`."""
    raking = oppdrag_med_tittel(db, RAKING)
    for_ = raking.versjon
    klient = som("ola")
    svar = trekk(klient, raking.id)
    assert (svar.status_code, svar.headers["location"]) == (303, f"/oppdrag/{raking.id}")
    ola = hent_testbruker(db, "ola").id
    # Jonas sin interesse fra seed (story 3.2) står.
    assert [r.bruker_id for r in interesser(db, raking.id)] == [hent_testbruker(db, "jonas").id]
    assert les(db, raking.id).versjon == for_ + 1
    html = klient.get(svar.headers["location"]).text
    assert re.search(r'id="kvittering" tabindex="-1" autofocus>', html)
    assert "<span>Interessen din er trukket.</span>" in html
    assert html.count("autofocus") == 1
    assert '<label for="melding">Melding til Kari Nordmann (valgfritt)</label>' in html
    assert '></textarea>' in html and '<p class="teller" id="melding-teller">0 av 500 tegn</p>' in html

    assert meld(klient, raking.id, "Igjen").status_code == 303
    (rad,) = [r for r in interesser(db, raking.id) if r.bruker_id == ola]
    assert (rad.melding, rad.opprettet) == ("Igjen", T0)


def test_trekke_uten_interesse_gir_konflikt(som, db: Session) -> None:
    """FR-13, NFR-5: Ola trykker to ganger, og Amir har ingen interesse: `Konflikt`, og alt rulles
    tilbake, også `versjon`."""
    raking = oppdrag_med_tittel(db, RAKING)
    klient = som("ola")
    assert trekk(klient, raking.id).status_code == 303
    versjon = les(db, raking.id).versjon
    svar = trekk(klient, raking.id)
    assert svar.status_code == 303
    assert KONFLIKT in feilmelding(klient.get(svar.headers["location"]).text)
    assert les(db, raking.id).versjon == versjon
    katten = oppdrag_med_tittel(db, KATTEN)
    assert trekk(som("amir"), katten.id).status_code == 303
    assert les(db, katten.id).versjon == 1  # uendret fra seed


def test_trekke_etter_tidspunktet_beholder_interessen(som, db: Session) -> None:
    """FR-13: Ola på «Bære ved» (fra en side lastet før tidspunktet): «Tidspunktet er passert.», og
    interessen beholdes."""
    baere = oppdrag_med_tittel(db, BAERE)
    klient = som("ola")
    svar = trekk(klient, baere.id)
    assert (svar.status_code, svar.headers["location"]) == (303, f"/oppdrag/{baere.id}")
    melding = feilmelding(klient.get(svar.headers["location"]).text)
    assert f"<span>{PASSERT}</span>" in melding and "Last siden på nytt" not in melding
    assert len(interesser(db, baere.id)) == 1 and les(db, baere.id).versjon == 1  # uendret fra seed


@pytest.mark.parametrize("navn", ["ola", "amir"])
def test_utgatt_viser_bare_tidspunktet_er_passert(som, db: Session, navn: str) -> None:
    """FR-8, FR-13: den interesserte (Ola) og en annen (Amir) ser «Tidspunktet er passert.» etter
    oppdragsgiverblokken, uten skjema og knapper."""
    html = som(navn).get(f"/oppdrag/{oppdrag_med_tittel(db, BAERE).id}").text
    assert f'<p class="interesse__tekst">{PASSERT}</p>' in html
    assert html.index("Lagt ut av Kari Nordmann") < html.index(PASSERT)
    assert skjemaer(html) == []
    assert "Meld interesse" not in html and "Trekk interessen" not in html


# ---------- fanene og hjelper-fanen (FR-18, UX-DR23) ----------


def faner(html: str) -> list[tuple[str, str | None, str]]:
    nav = re.search(r'<nav class="faner" aria-label="Mine oppdrag">(.*?)</nav>', html, re.S)
    assert nav, "Mangler fanene"
    return [
        (href, current, html_lib.unescape(tekst))
        for href, current, tekst in re.findall(
            r'<a class="faner__fane" href="([^"]+)"(?: aria-current="([^"]+)")?>([^<]*)</a>', nav.group(1)
        )
    ]


def test_fanene_i_hjelper_fanen(som) -> None:
    """UX-DR23: etter h1 og linja, lenker med fullt navn og antall. Den aktive har `aria-current="page"`,
    menyvalget «Mine oppdrag» har `"true"`, og `<title>` følger fanen."""
    html = som("ola").get("/mine-oppdrag?fane=hjelper").text
    assert faner(html) == [
        ("/mine-oppdrag?fane=lagt-ut", "", "Oppdrag jeg har lagt ut (0)"),
        ("/mine-oppdrag?fane=hjelper", "page", "Oppdrag jeg hjelper med (3)"),
    ]
    assert "<title>Mine oppdrag: Oppdrag jeg hjelper med – Nabolagshelten</title>" in html
    for variant in ("topp", "bunn"):
        assert [(h, c) for h, c, _ in menyvalg(html, variant) if c] == [("/mine-oppdrag", "true")]
    assert html.count('aria-current="page"') == 1
    assert html.index("<h1>Mine oppdrag</h1>") < html.index('<nav class="faner"')
    assert "role=" not in re.search(r'<nav class="faner".*?</nav>', html, re.S).group(0)


@pytest.mark.parametrize("sporring", ["", "?fane=", "?fane=x", "?fane=lagt-ut", "?fane=HJELPER"])
def test_standardfanen_er_lagt_ut(som, sporring: str) -> None:
    html = som("kari").get(f"/mine-oppdrag{sporring}").text
    assert [(h, c) for h, c, _ in faner(html)] == [
        ("/mine-oppdrag?fane=lagt-ut", "page"), ("/mine-oppdrag?fane=hjelper", ""),
    ]
    assert "<title>Mine oppdrag: Oppdrag jeg har lagt ut – Nabolagshelten</title>" in html
    assert html.count('class="listerad listerad--lenke"') == 6


def hjelper_rader(html: str) -> list[dict]:
    ut = []
    for klasse, blokk in re.findall(r'<li class="(listerad(?: listerad--lenke)?)">(.*?)</li>', html, re.S):
        lenke = re.search(r'<a class="listerad__lenke" href="([^"]+)" aria-describedby="([^"]+)">([^<]*)</a>', blokk)
        tittel = lenke.group(3) if lenke else re.search(r'<p class="listerad__tittel" id="[^"]+">([^<]*)</p>', blokk).group(1)
        ut.append({
            "lenke": klasse == "listerad listerad--lenke",
            "href": lenke.group(1) if lenke else None,
            "beskrevet_av": lenke.group(2) if lenke else None,
            "tittel": html_lib.unescape(tittel),
            "status": re.search(r'Status: </span>([^<]+)<span class="skjult-tekst">\.</span>', blokk).group(1),
            "skjult": re.search(r'Din situasjon: (?:</span>)?([^<.]+)', blokk).group(1),
            "synlig": bool(re.search(r'<span class="situasjon">', blokk)),
            "tid": bool(re.search(r'class="listerad__tid"', blokk)),
            "pil": "listerad__pil" in blokk,
            "blokk": blokk,
        })
    return ut


def test_situasjonene_i_hjelper_fanen(som, db: Session) -> None:
    """FR-18, UX-DR10: én rad per oppdrag. «Bære ved» og «Raking» er lenkerader med situasjon, ikon og
    tidspunkt; «Lufte hunden» er en ikke-lenkerad med bare tittel og «Avbrutt», uten pil og tidspunkt.
    Alle har skjult «Din situasjon: …». Lenken har aria-describedby til merkelinja og tidspunktet.
    Fra story 3.5 står «Raking» (med merket) under «Trenger handling», og «Lufte hunden» og «Bære ved»
    under «Ferdige», nyeste tidspunkt først."""
    html = som("ola").get("/mine-oppdrag?fane=hjelper").text
    rader = hjelper_rader(html)
    assert [(r["tittel"], r["status"], r["skjult"], r["synlig"], r["lenke"], r["tid"], r["pil"]) for r in rader] == [
        (RAKING, "Åpen", "Venter på svar", True, True, True, True),
        (LUFTE, "Avbrutt", "Avbrutt", False, False, False, False),
        (BAERE, "Åpen", "Tidspunktet er passert", True, True, True, True),
    ]
    raking, lufte, baere = rader
    for rad in (raking, baere):
        oppdrag_id = rad["href"].rsplit("/", 1)[1]
        assert rad["href"] == f"/oppdrag/{oppdrag_med_tittel(db, rad['tittel']).id}"
        assert rad["beskrevet_av"] == f"rad-{oppdrag_id}-merker rad-{oppdrag_id}-tid"
        assert (
            f'<span><span class="skjult-tekst">Din situasjon: </span>{rad["skjult"]}'
            '<span class="skjult-tekst">.</span></span>'
        ) in rad["blokk"]
        assert rad["blokk"].index("statusmerke") < rad["blokk"].index('class="situasjon"')
    assert '<span class="skjult-tekst">Din situasjon: Avbrutt.</span>' in lufte["blokk"]
    assert "<a " not in lufte["blokk"]
    # Timeglass for «Venter på svar», klokke for «Tidspunktet er passert».
    assert '<path d="M7 3h10M7 21h10"/>' in raking["blokk"]
    # Bare «Raking» har et merke (story 3.2, FR-6): interessen er eldre enn endringen.
    assert ["handlingsmerke" in r["blokk"] for r in rader] == [True, False, False]
    assert "listerad__handlinger" not in html


def test_ikke_valgt_i_hjelper_fanen(som, db: Session) -> None:
    """FR-18, FR-9: en annen er valgt hjelper. Raden er en ikke-lenkerad uten `<a` for tittelen,
    med synlig «Ikke valgt» (statusen er «Hjelper valgt», så situasjonen vises)."""
    make = oppdrag_med_tittel(db, MAKE)
    make.status = "hjelper_valgt"
    make.valgt_hjelper_id = hent_testbruker(db, "amir").id
    db.add(Interesse(oppdrag_id=make.id, bruker_id=hent_testbruker(db, "ola").id, opprettet=T0))
    db.commit()
    rader = [r for r in hjelper_rader(som("ola").get("/mine-oppdrag?fane=hjelper").text) if r["tittel"] == MAKE]
    assert [(r["skjult"], r["synlig"], r["lenke"], r["tid"], r["pil"]) for r in rader] == [
        ("Ikke valgt", True, False, False, False),
    ]
    assert "<a " not in rader[0]["blokk"]


def test_tom_hjelper_fane(som) -> None:
    """FR-18, UX-DR21: Kari har ikke meldt interesse: tomtilstanden og lenken «Se ledige oppdrag» til `/`."""
    html = som("kari").get("/mine-oppdrag?fane=hjelper").text
    assert "Du har ikke meldt interesse for noen oppdrag." in html
    assert '<a class="tekstknapp tomtilstand__lenke" href="/">Se ledige oppdrag</a>' in html
    assert "listerad" not in html
    assert ("/mine-oppdrag?fane=hjelper", "page", "Oppdrag jeg hjelper med (0)") in faner(html)


def test_amir_melder_og_trekker_fra_fanen(som, db: Session) -> None:
    """Akseptansekriterium 1: «Oppdrag jeg hjelper med (1)» med «Venter på svar», så «(0)» og tomtilstanden."""
    sofa = oppdrag_med_tittel(db, SOFA)
    klient = som("amir")
    meld(klient, sofa.id, "Jeg kan komme etter jobb.")
    html = klient.get("/mine-oppdrag?fane=hjelper").text
    assert ("/mine-oppdrag?fane=hjelper", "page", "Oppdrag jeg hjelper med (1)") in faner(html)
    assert [(r["tittel"], r["skjult"]) for r in hjelper_rader(html)] == [(SOFA, "Venter på svar")]
    trekk(klient, sofa.id)
    html = klient.get("/mine-oppdrag?fane=hjelper").text
    assert ("/mine-oppdrag?fane=hjelper", "page", "Oppdrag jeg hjelper med (0)") in faner(html)
    assert "Du har ikke meldt interesse for noen oppdrag." in html


def test_ingen_personopplysninger_i_hjelper_fanen_og_detaljene(som, db: Session) -> None:
    """FR-16, AD-16: ingen telefon, e-post eller fødselsdato i hjelper-fanen eller i detaljene med interesse."""
    klient = som("ola")
    for sti in ("/mine-oppdrag?fane=hjelper", f"/oppdrag/{oppdrag_med_tittel(db, RAKING).id}",
                f"/oppdrag/{oppdrag_med_tittel(db, BAERE).id}", f"/oppdrag/{oppdrag_med_tittel(db, KATTEN).id}"):
        html = klient.get(sti).text
        for testbruker in seed.TESTBRUKERE:
            assert testbruker.telefon not in html, sti
            assert testbruker.epost not in html, sti
            assert testbruker.fodselsdato.strftime("%d.%m.%Y") not in html, sti


@pytest.mark.parametrize("navn", ["ola", "kari", "amir"])
def test_hvert_skjema_har_unike_navn_uten_understrek(som, db: Session, navn: str) -> None:
    """AD-7: ingen `<form>` på detaljene eller i «Mine oppdrag» har gjentatte feltnavn eller navn som
    begynner med `_`, så 401-siden aldri mister verdier (gjelder også 3.3–3.5)."""
    klient = som(navn)
    sider = ["/mine-oppdrag", "/mine-oppdrag?fane=hjelper"]
    sider += [f"/oppdrag/{o.id}" for o in db.scalars(select(Oppdrag)).all()]
    sjekket = 0
    for sti in sider:
        svar = klient.get(sti)
        if svar.status_code != 200:
            continue
        for navn_ in skjemaer(svar.text):
            assert len(navn_) == len(set(navn_)), (sti, navn_)
            assert not any(n.startswith("_") for n in navn_), (sti, navn_)
            sjekket += 1
    assert sjekket > 0


# ---------- invariantene fra 2.3 og 2.7 (T-6) ----------


def test_oversikten_og_oppdragsgiverblokken_er_uendret(som, db: Session) -> None:
    """Invariant 2.3: Ola ser fortsatt fire kort, også «Raking» som han har interesse for, og «Lagt ut av
    Nora Berg» med erfaringen på «Mate katten i helgen»."""
    klient = som("ola")
    html = klient.get("/").text
    assert "4 ledige oppdrag i 0571 Oslo" in html and RAKING in html
    html = klient.get(f"/oppdrag/{oppdrag_med_tittel(db, KATTEN).id}").text
    assert "Lagt ut av Nora Berg" in html and "1 fullført oppdrag · Ingen vurderinger ennå" in html


def test_bildet_far_ny_versjon_etter_melding_og_trekking(som, db: Session) -> None:
    """Invariant 2.7, AD-18: bildet på «Mate katten i helgen» vises etter melding og trekking, med ny `?v=`
    fordi `versjon` øker."""
    katten = oppdrag_med_tittel(db, KATTEN)
    klient = som("ola")

    def bilde_v() -> str:
        html = klient.get(f"/oppdrag/{katten.id}").text
        return re.search(rf'src="/oppdrag/{katten.id}/bilde\?v=([^"]+)"', html).group(1)

    versjoner = [bilde_v()]
    meld(klient, katten.id)
    versjoner.append(bilde_v())
    trekk(klient, katten.id)
    versjoner.append(bilde_v())
    assert len(set(versjoner)) == 3
    assert klient.get(f"/oppdrag/{katten.id}/bilde").status_code == 200
