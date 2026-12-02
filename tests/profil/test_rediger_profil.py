"""«Rediger profil» over HTTP og reglene i `oppdater_profil` (FR-22, NFR-5, NFR-10, NFR-12, AR-24)."""

from __future__ import annotations

import re
from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.core import domene, klokke
from app.core.feil import FinnesIkke, RegelBrudd
from app.identity.models import Bruker
from app.identity.service import (
    POSTNUMMER_UKJENT,
    SKRIV_POSTNUMMER,
    SKRIV_TELEFON,
    TELEFON_FORMAT,
    hent_egne_opplysninger,
    oppdater_profil,
)
from app.oppdrag.models import Oppdrag

from ..conftest import STANDARD_PASSORD
from ..core.test_render import les_side
from ..core.test_utlopt_innlogging import logg_inn_pa_401
from ..oppdrag.test_velge import kvittering

CSRF = re.compile(r'name="csrf_token" value="([^"]+)"')
STI = "/profil/rediger"
FOR_LANG_501 = "Teksten kan ha høyst 500 tegn. Nå har den 501."


@pytest.fixture
def kari(lag_bruker):
    return lag_bruker(
        navn="Kari Nordmann",
        epost="kari@eksempel.no",
        telefon="41234567",
        postnummer="0571",
        fodselsdato=date(1954, 5, 3),
    )


@pytest.fixture
def amir(lag_bruker):
    return lag_bruker(
        navn="Amir Haddad",
        epost="amir@eksempel.no",
        telefon="98765432",
        postnummer="0572",
        fodselsdato=date(2005, 2, 14),
        om_meg="Amir sin tekst",
    )


def send(klient: TestClient, **felt: str):
    felt.setdefault("csrf_token", CSRF.search(klient.get(STI).text).group(1))
    return klient.post(STI, data=felt, follow_redirects=False)


def brukerrader(db) -> dict[int, tuple]:
    db.expire_all()
    return {
        b.id: (b.navn, b.epost, b.passord_hash, b.telefon, b.postnummer, b.fodselsdato, b.om_meg,
               b.slettet_tidspunkt)
        for b in db.scalars(select(Bruker))
    }


def oppdragsrader(db) -> dict[int, tuple]:
    db.expire_all()
    return {
        o.id: (o.tittel, o.postnummer, o.status, o.versjon, o.oppdragsgiver_id, o.valgt_hjelper_id)
        for o in db.scalars(select(Oppdrag))
    }


def tekstfelt(html: str) -> dict[str, dict]:
    """Feltene i skjemaet på siden, etter `name`."""
    return {a["name"]: {"tag": t, **a} for t, a in les_side(html).tagger
            if t in ("input", "textarea") and "name" in a}


# ---------- vise ----------


def test_vise(klient: TestClient, kari, logg_inn_som) -> None:
    """FR-22, UX-DR12, UX-DR13: navn, e-post og fødselsdato som tekst, og tre forhåndsutfylte felt."""
    kari.om_meg = "Jeg liker hagearbeid."
    logg_inn_som(klient, kari)
    svar = klient.get(STI)
    assert svar.status_code == 200
    html = svar.text
    assert "<title>Rediger profil – Nabolagshelten</title>" in html
    assert "<h1>Rediger profil</h1>" in html
    assert re.search(r'<a class="meny__valg" href="/profil" aria-current="true">', html)
    assert "<dt>Navn</dt>" in html and "<dd>Kari Nordmann</dd>" in html
    assert "<dt>E-post</dt>" in html and "<dd>kari@eksempel.no</dd>" in html
    assert "<dt>Fødselsdato</dt>" in html and "<dd>03.05.1954</dd>" in html
    felt = tekstfelt(html)
    assert list(felt) == ["csrf_token", "om_meg", "postnummer", "telefon"]
    assert not [navn for navn in felt if navn.startswith("_")]
    om_meg = felt["om_meg"]
    assert (om_meg["tag"], om_meg["autocomplete"], om_meg["data-maks"]) == ("textarea", "off", "500")
    assert "required" not in om_meg
    assert (om_meg["data-teller"], om_meg["data-varsel"]) == ("om_meg-teller", "om_meg-varsel")
    assert om_meg["aria-describedby"] == "om_meg-teller"
    assert ">Jeg liker hagearbeid.</textarea>" in html
    assert '<p class="teller" id="om_meg-teller">21 av 500 tegn</p>' in html
    assert '<label for="om_meg">Om meg (valgfritt)</label>' in html
    postnummer = felt["postnummer"]
    assert (postnummer["autocomplete"], postnummer["value"], postnummer["data-poststed"]) == (
        "postal-code", "0571", "postnummer-sted")
    assert postnummer["data-postnumre"] == "/static/postnumre.json"
    assert postnummer["aria-describedby"] == "postnummer-sted"
    assert '<span id="postnummer-sted" aria-live="polite">Oslo</span>' in html
    telefon = felt["telefon"]
    assert (telefon["type"], telefon["autocomplete"], telefon["value"]) == ("tel", "tel", "41234567")
    assert "aria-describedby" not in telefon
    assert '<button class="knapp knapp--primar" type="submit">Lagre endringer</button>' in html
    assert 'name="navn"' not in html and 'name="epost"' not in html and 'name="fodselsdato"' not in html


def test_ikke_innlogget_gir_innloggingssiden(klient: TestClient) -> None:
    svar = klient.get(STI, follow_redirects=False)
    assert svar.status_code == 303
    assert svar.headers["location"].startswith("/logg-inn?neste=")


def test_lenken_fra_min_profil(klient: TestClient, kari, logg_inn_som) -> None:
    logg_inn_som(klient, kari)
    html = klient.get("/profil").text
    assert '<a class="knapp knapp--sekundar" href="/profil/rediger">Rediger profil</a>' in html


# ---------- lagre ----------


def test_lagre_gyldig(klient: TestClient, db, kari, amir, lag_bruker, lag_oppdrag, lag_interesse,
                      logg_inn_som) -> None:
    """FR-22: kvittering, «om meg» og «5003 Bergen» på profilen. Postnummeret gjelder straks i
    oversikten og i «Nytt oppdrag», eksisterende oppdrag beholder sitt, og motparten ser straks
    det nye nummeret. Alle andre brukerrader og alle oppdrag er uendret (NFR-5)."""
    med_amir = lag_oppdrag(oppdragsgiver=kari, status="hjelper_valgt", valgt_hjelper_id=amir.id)
    lag_interesse(med_amir, bruker=amir)
    i_bergen = lag_oppdrag(oppdragsgiver=lag_bruker(), postnummer="5003", tittel="Bære sofa i Bergen")
    lag_oppdrag(oppdragsgiver=lag_bruker(), tittel="Måke snø i Oslo")
    brukere_for, oppdrag_for = brukerrader(db), oppdragsrader(db)

    logg_inn_som(klient, kari)
    svar = send(klient, om_meg="Pensjonist som liker å hjelpe.", postnummer="5003",
                telefon="+47 912 34 567")
    assert (svar.status_code, svar.headers["location"]) == (303, "/profil")
    html = klient.get("/profil").text
    assert kvittering(html) == "Profilen er oppdatert."
    assert "<h2>Om meg</h2>" in html
    assert "Pensjonist som liker å hjelpe." in html
    assert "<span>5003 Bergen</span>" in html

    brukere_etter = brukerrader(db)
    forventet = brukere_for[kari.id][:3] + ("91234567", "5003") + brukere_for[kari.id][5:6] + (
        "Pensjonist som liker å hjelpe.", None)
    assert brukere_etter.pop(kari.id) == forventet
    brukere_for.pop(kari.id)
    assert brukere_etter == brukere_for
    assert oppdragsrader(db) == oppdrag_for  # også postnummeret på Karis eget oppdrag

    oversikt = klient.get("/").text
    assert re.search(r'id="antallslinje">1 ledig oppdrag i 5003 Bergen<', oversikt)
    assert i_bergen.tittel in oversikt and "Måke snø i Oslo" not in oversikt
    assert tekstfelt(klient.get("/oppdrag/ny").text)["postnummer"]["value"] == "5003"

    klient.cookies.clear()
    logg_inn_som(klient, amir)
    detaljer = klient.get(f"/oppdrag/{med_amir.id}").text
    assert 'href="tel:+4791234567"' in detaljer
    assert "41234567" not in detaljer


@pytest.mark.parametrize("status", ["hjelper_valgt", "utfort"])
def test_ny_telefon_for_valgt_hjelper_vises_straks_for_oppdragsgiveren(
    klient: TestClient, kari, amir, lag_oppdrag, lag_interesse, logg_inn_som, sett_na, status
) -> None:
    """FR-16, FR-22: valgt hjelper bytter nummer, og oppdragsgiveren ser det nye straks."""
    oppdrag = lag_oppdrag(oppdragsgiver=kari, status=status, valgt_hjelper_id=amir.id,
                          tidspunkt=klokke.na() - timedelta(hours=1))
    lag_interesse(oppdrag, bruker=amir)
    logg_inn_som(klient, amir)
    assert send(klient, om_meg="", postnummer="0572", telefon="912 34 567").status_code == 303
    klient.cookies.clear()
    logg_inn_som(klient, kari)
    detaljer = klient.get(f"/oppdrag/{oppdrag.id}").text
    assert 'href="tel:+4791234567"' in detaljer
    assert "98765432" not in detaljer and "987 65 432" not in detaljer


def test_tom_om_meg_lagres_som_null(klient: TestClient, db, kari, logg_inn_som) -> None:
    """FR-22: «om meg» med bare mellomrom blir NULL, og overskriften «Om meg» vises ikke."""
    kari.om_meg = "Gammel tekst"
    db.commit()
    logg_inn_som(klient, kari)
    svar = send(klient, om_meg="  \r\n  ", postnummer="0571", telefon="41234567")
    assert svar.status_code == 303
    db.refresh(kari)
    assert kari.om_meg is None
    html = klient.get("/profil").text
    assert "Om meg" not in html and "Gammel tekst" not in html


@pytest.mark.parametrize(("om_meg", "postnummer", "telefon", "feil"), [
    ("Hei", "", "41234567", [SKRIV_POSTNUMMER]),
    ("Hei", "9999", "41234567", [POSTNUMMER_UKJENT]),
    ("Hei", "0571", "", [SKRIV_TELEFON]),
    ("Hei", "0571", "1234", [TELEFON_FORMAT]),
    ("a" * 501, "0571", "41234567", [FOR_LANG_501]),
    ("a" * 501, "abcd", "12", [FOR_LANG_501, POSTNUMMER_UKJENT, TELEFON_FORMAT]),
])
def test_ugyldig_gir_422_og_lagrer_ingenting(klient: TestClient, db, kari, amir, logg_inn_som,
                                             om_meg, postnummer, telefon, feil) -> None:
    """FR-22, NFR-10: alle feilene ved feltene og i oppsummeringen, verdiene beholdt, databasen uendret."""
    for_ = brukerrader(db)
    logg_inn_som(klient, kari)
    svar = send(klient, om_meg=om_meg, postnummer=postnummer, telefon=telefon)
    assert svar.status_code == 422
    html = svar.text
    assert "<title>Feil: Rediger profil – Nabolagshelten</title>" in html
    assert f"Skjemaet har {len(feil)} feil" in html
    for melding in feil:
        assert html.count(melding) == 2  # i oppsummeringen og ved feltet
    felt = tekstfelt(html)
    assert f">{om_meg}</textarea>" in html
    assert felt["postnummer"]["value"] == postnummer
    assert felt["telefon"]["value"] == telefon
    assert "<dd>kari@eksempel.no</dd>" in html
    assert "amir@eksempel.no" not in html and "98765432" not in html
    standard = {"om_meg": ["om_meg-teller"], "postnummer": ["postnummer-sted"], "telefon": []}
    for navn, ider in standard.items():
        har_feil = f'href="#{navn}"' in html
        assert ("aria-invalid" in felt[navn]) == har_feil
        forventet = " ".join(ider + ([f"{navn}-feil"] if har_feil else []))
        assert felt[navn].get("aria-describedby", "") == forventet, navn
    assert brukerrader(db) == for_


def test_ekstra_felt_ignoreres(klient: TestClient, db, kari, amir, logg_inn_som) -> None:
    """FR-22, NFR-5: navn, e-post, fødselsdato og bruker-id fra skjemaet endrer ingenting."""
    for_ = brukerrader(db)
    logg_inn_som(klient, kari)
    svar = send(klient, om_meg="Ny tekst", postnummer="0572", telefon="41234567",
                navn="Hackeren", epost="ny@eksempel.no", fodselsdato="01.01.2000",
                bruker_id=str(amir.id), passord_hash="x", slettet_tidspunkt="2026-01-01")
    assert svar.status_code == 303
    etter = brukerrader(db)
    assert etter[amir.id] == for_[amir.id]
    navn, epost, passord_hash, _, _, fodselsdato, _, slettet = etter[kari.id]
    assert (navn, epost, passord_hash, fodselsdato, slettet) == (
        "Kari Nordmann", "kari@eksempel.no", for_[kari.id][2], date(1954, 5, 3), None)
    assert etter[kari.id][4] == "0572" and etter[kari.id][6] == "Ny tekst"


def test_fritekst_vises_som_tekst(klient: TestClient, db, kari, logg_inn_som) -> None:
    """NFR-12: `<script>` i «om meg» lagres som skrevet og escapes på profilen og i feltet."""
    farlig = "<script>alert(1)</script>"
    logg_inn_som(klient, kari)
    assert send(klient, om_meg=farlig, postnummer="0571", telefon="41234567").status_code == 303
    db.refresh(kari)
    assert kari.om_meg == farlig
    for sti in ("/profil", STI):
        html = klient.get(sti).text
        assert farlig not in html
        assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html


def test_dobbel_innsending(klient: TestClient, db, kari, logg_inn_som) -> None:
    """Samme POST to ganger gir samme sluttilstand og ingen 500."""
    logg_inn_som(klient, kari)
    nokkel = CSRF.search(klient.get(STI).text).group(1)
    felt = {"csrf_token": nokkel, "om_meg": "To ganger", "postnummer": "5003", "telefon": "912 34 567"}
    forste = klient.post(STI, data=felt, follow_redirects=False)
    andre = klient.post(STI, data=felt, follow_redirects=False)
    assert (forste.status_code, andre.status_code) == (303, 303)
    db.refresh(kari)
    assert (kari.om_meg, kari.postnummer, kari.telefon) == ("To ganger", "5003", "91234567")


def test_utlopt_innlogging_lagrer_ingenting(klient: TestClient, db, kari, logg_inn_som) -> None:
    """Story 2.6: utløpt sesjon gir 401-siden og ingen lagring. Innlogging der sender skjemaet."""
    logg_inn_som(klient, kari)
    nokkel = CSRF.search(klient.get(STI).text).group(1)
    for_ = brukerrader(db)
    klient.cookies.delete("sesjon")
    svar = klient.post(STI, data={"csrf_token": nokkel, "om_meg": "Etter 401", "postnummer": "5003",
                                  "telefon": "91234567"}, follow_redirects=False)
    assert svar.status_code == 401
    assert "Du må logge inn igjen." in svar.text
    assert brukerrader(db) == for_
    svar = logg_inn_pa_401(klient, svar.text, "kari@eksempel.no", STANDARD_PASSORD)
    assert (svar.status_code, svar.headers["location"]) == (303, "/profil")
    db.refresh(kari)
    assert (kari.om_meg, kari.postnummer, kari.telefon) == ("Etter 401", "5003", "91234567")


# ---------- reglene i service ----------


def test_service_normaliserer(db, kari) -> None:
    """FR-22: «om meg» trimmes og NFC-normaliseres med LF, og telefon og postnummer som ved registrering."""
    oppdater_profil(db, kari.id, om_meg="  én\r\nlinje  ", postnummer=" 5003 ", telefon="0047 912 34 567")
    db.commit()
    db.refresh(kari)
    assert (kari.om_meg, kari.postnummer, kari.telefon) == ("én\nlinje", "5003", "91234567")


def test_service_fjerner_nul_i_om_meg(db, kari) -> None:
    """AD-10: NUL fjernes, fordi Postgres avviser det."""
    oppdater_profil(db, kari.id, om_meg="a\x00b", postnummer="0571", telefon="41234567")
    db.commit()
    db.refresh(kari)
    assert kari.om_meg == "ab"


def test_service_500_tegn_er_lov_og_crlf_teller_som_ett(db, kari) -> None:
    """FR-22, AD-10: 500 tegn etter normalisering godtas. CRLF teller som ett tegn, som telleren."""
    tekst = "a" * 249 + "\r\n" + "b" * 250
    assert domene.antall_tegn(tekst) == 500
    oppdater_profil(db, kari.id, om_meg=tekst, postnummer="0571", telefon="41234567")
    db.commit()
    db.refresh(kari)
    assert len(kari.om_meg) == 500


def test_service_samler_alle_feil_i_feltrekkefolge(db, kari) -> None:
    with pytest.raises(RegelBrudd) as brudd:
        oppdater_profil(db, kari.id, om_meg="x" * 512, postnummer="", telefon="+47 12")
    assert brudd.value.feil == [
        ("om_meg", "Teksten kan ha høyst 500 tegn. Nå har den 512."),
        ("postnummer", SKRIV_POSTNUMMER),
        ("telefon", TELEFON_FORMAT),
    ]


@pytest.mark.parametrize("postnummer", ["9999", "571", "05711", "abcd", "05 71", "0571\x00"])
def test_service_ukjent_postnummer(db, kari, postnummer) -> None:
    with pytest.raises(RegelBrudd) as brudd:
        oppdater_profil(db, kari.id, om_meg=None, postnummer=postnummer, telefon="41234567")
    assert brudd.value.feil == [("postnummer", POSTNUMMER_UKJENT)]


def test_service_telefon_trenger_ikke_vaere_unik(db, kari, amir) -> None:
    """Beslutning i specen: samme nummer som en annen bruker er lov, som ved registrering."""
    oppdater_profil(db, kari.id, om_meg=None, postnummer="0571", telefon=amir.telefon)
    db.commit()
    db.refresh(kari)
    assert kari.telefon == amir.telefon


def test_service_slettet_bruker(db, lag_bruker) -> None:
    slettet = lag_bruker(slettet_tidspunkt=klokke.na() - timedelta(days=1))
    assert hent_egne_opplysninger(db, slettet.id) is None
    with pytest.raises(FinnesIkke):
        oppdater_profil(db, slettet.id, om_meg="x", postnummer="0571", telefon="41234567")


def test_hent_egne_opplysninger(db, kari) -> None:
    egne = hent_egne_opplysninger(db, kari.id)
    assert egne is not None
    assert (egne.navn, egne.epost, egne.fodselsdato_tekst, egne.telefon, egne.postnummer,
            egne.om_meg) == (
        "Kari Nordmann", "kari@eksempel.no", "03.05.1954", "41234567", "0571", "")
