"""Profilsidene og personopplysninger i HTML (FR-21, AD-16, AR-24, NFR-5)."""

from __future__ import annotations

import re
from datetime import date, datetime, timedelta, timezone

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core import klokke
from app.core.sesjon import alle_ruter
from app.oppdrag.models import Tilbakemelding
from app.profil import service as profil_service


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
    )


def test_min_profil(klient: TestClient, kari, logg_inn_som) -> None:
    """FR-21: navn som h1, postnummer med poststed, knappen «Logg ut» og lenken «Rediger profil» (FR-22)."""
    logg_inn_som(klient, kari)
    svar = klient.get("/profil")
    assert svar.status_code == 200
    assert "<title>Min profil – Nabolagshelten</title>" in svar.text
    assert "<h1>Kari Nordmann</h1>" in svar.text
    assert "<span>0571 Oslo</span>" in svar.text
    skjema = re.search(r'<form[^>]*action="/logg-ut"[^>]*>(.*?)</form>', svar.text, re.S)
    assert skjema and 'method="post"' in skjema.group(0)
    assert 'name="csrf_token"' in skjema.group(1)
    assert '<a class="knapp knapp--sekundar" href="/profil/rediger">Rediger profil</a>' in skjema.group(1)
    assert "disabled" not in skjema.group(1)
    assert '<button class="knapp knapp--sekundar" type="submit">Logg ut</button>' in skjema.group(1)


def test_andres_profil(klient: TestClient, kari, amir, logg_inn_som) -> None:
    """FR-21: navn og postnummer med poststed, ingen aktiv meny."""
    logg_inn_som(klient, kari)
    svar = klient.get(f"/profil/{amir.id}")
    assert svar.status_code == 200
    assert "<title>Amir Haddad – profil – Nabolagshelten</title>" in svar.text
    assert "<h1>Amir Haddad</h1>" in svar.text
    assert "<span>0572 Oslo</span>" in svar.text
    assert "aria-current" not in svar.text
    assert "Logg ut" not in svar.text
    assert "Rediger profil" not in svar.text
    assert "Ingen vurderinger ennå" in svar.text
    assert "Ingen fullførte oppdrag ennå" in svar.text
    assert "Om meg" not in svar.text
    assert "Fullførte oppdrag og tilbakemeldinger er registrert av brukere i Nabolagshelten og er ikke verifisert." in svar.text


def test_profil_med_tilbakemeldinger(klient, kari, amir, db, lag_bruker, lag_oppdrag,
                                    lag_tilbakemelding, logg_inn_som) -> None:
    """FR-21, AR-24: begge roller, stabil rekkefølge, giverlenke, dato og trygg fritekst."""
    amir.om_meg = "<i>Om Amir</i>"
    db.commit()
    slettet = lag_bruker(navn="Tidligere giver", slettet_tidspunkt=klokke.na())
    nyere = datetime(2026, 11, 13, 23, 30, tzinfo=timezone.utc)
    eldre = nyere - timedelta(days=1)
    oppdrag = lag_oppdrag(oppdragsgiver=kari, status="utfort", valgt_hjelper_id=amir.id)
    lag_tilbakemelding(oppdrag.id, kari.id, amir.id, vurdering=4,
                       kommentar="<b>Eldste</b>", opprettet=eldre)
    oppdrag = lag_oppdrag(oppdragsgiver=amir, status="utfort", valgt_hjelper_id=kari.id)
    lag_tilbakemelding(oppdrag.id, kari.id, amir.id, vurdering=5,
                       kommentar="Ved samme tidspunkt, først lagret", opprettet=nyere)
    oppdrag = lag_oppdrag(oppdragsgiver=slettet, status="utfort", valgt_hjelper_id=amir.id,
                          kategori="hage")
    lag_tilbakemelding(oppdrag.id, slettet.id, amir.id, vurdering=5,
                       kommentar="Ved samme tidspunkt, sist lagret", opprettet=nyere)
    logg_inn_som(klient, kari)
    svar = klient.get(f"/profil/{amir.id}")
    assert svar.status_code == 200
    html = svar.text
    assert "&lt;i&gt;Om Amir&lt;/i&gt;" in html
    assert "<i>Om Amir</i>" not in html
    assert "2 fullførte oppdrag" in html
    assert "Snømåking <span>(1)</span>" in html
    assert "Hage <span>(1)</span>" in html
    assert "4,7 av 5, 3 vurderinger" in html
    assert "4 av 5 stjerner" in html
    assert html.index("sist lagret") < html.index("først lagret") < html.index("&lt;b&gt;Eldste&lt;/b&gt;")
    assert "<b>Eldste</b>" not in html
    assert f'<a href="/profil/{kari.id}">Kari Nordmann</a>' in html
    assert f'href="/profil/{slettet.id}"' not in html
    assert "Fra Slettet bruker" in html
    assert "Tidligere giver" not in html
    assert re.search(r"14\. nov\.(?: 2026)? · Amir Haddad var hjelper", html)
    assert re.search(r"14\. nov\.(?: 2026)? · Amir Haddad var oppdragsgiver", html)


@pytest.mark.parametrize(("firere", "femmere", "snitt", "fylte"), [
    (3, 2, "4,4", 4), (1, 9, "4,9", 5), (1, 1, "4,5", 5),
    (11, 9, "4,5", 5),
])
def test_snitt_og_fylte_stjerner(klient, kari, amir, lag_oppdrag, lag_tilbakemelding,
                                logg_inn_som, firere, femmere, snitt, fylte) -> None:
    for vurdering in [4] * firere + [5] * femmere:
        oppdrag = lag_oppdrag(oppdragsgiver=kari, status="utfort", valgt_hjelper_id=amir.id)
        lag_tilbakemelding(oppdrag.id, kari.id, amir.id, vurdering=vurdering)
    logg_inn_som(klient, kari)
    svar = klient.get(f"/profil/{amir.id}")
    assert svar.status_code == 200
    stjerner = re.search(r'<span class="profilstjerner" aria-hidden="true">(.*?)</span>', svar.text, re.S)
    assert stjerner and stjerner.group(1).count('<svg class="stjerne') == 5
    assert stjerner.group(1).count('stjerne--fylt') == fylte
    assert f"{snitt} av 5, {firere + femmere} vurderinger" in svar.text


def test_profilsnitt_og_liste_bruker_samme_rader(
    klient, kari, amir, lag_oppdrag, lag_tilbakemelding, logg_inn_som, monkeypatch,
) -> None:
    """FR-21: snittet følger listen når en ny vurdering blir synlig etter aggregeringen."""
    forste = lag_oppdrag(oppdragsgiver=kari, status="utfort", valgt_hjelper_id=amir.id)
    andre = lag_oppdrag(oppdragsgiver=kari, status="utfort", valgt_hjelper_id=amir.id)
    lag_tilbakemelding(forste.id, kari.id, amir.id, vurdering=2)
    opprinnelig_erfaring = profil_service.erfaring

    def erfaring_med_ny_vurdering(db, bruker_ids):
        resultat = opprinnelig_erfaring(db, bruker_ids)
        assert resultat[amir.id].antall_vurderinger == 1
        db.add(Tilbakemelding(
            oppdrag_id=andre.id, giver_id=kari.id, mottaker_id=amir.id,
            vurdering=5, kommentar="Ny vurdering fra Kari.", opprettet=klokke.na(),
        ))
        db.flush()
        return resultat

    monkeypatch.setattr(profil_service, "erfaring", erfaring_med_ny_vurdering)
    logg_inn_som(klient, kari)
    svar = klient.get(f"/profil/{amir.id}")
    assert svar.status_code == 200
    assert "Ny vurdering fra Kari." in svar.text
    assert "3,5 av 5, 2 vurderinger" in svar.text


def test_egen_id_sendes_til_min_profil(klient: TestClient, kari, logg_inn_som) -> None:
    logg_inn_som(klient, kari)
    svar = klient.get(f"/profil/{kari.id}", follow_redirects=False)
    assert svar.status_code == 303
    assert svar.headers["location"] == "/profil"


def test_ukjent_id_gir_404(klient: TestClient, kari, logg_inn_som) -> None:
    logg_inn_som(klient, kari)
    svar = klient.get("/profil/999999")
    assert svar.status_code == 404
    assert "<h1>Fant ikke siden</h1>" in svar.text


def test_slettet_bruker_gir_410(klient: TestClient, kari, lag_bruker, logg_inn_som) -> None:
    """FR-4, story 4.5: en forståelig melding med lenke til oversikten, og ingen opplysninger."""
    slettet = lag_bruker(navn="Borte", slettet_tidspunkt=datetime(2026, 11, 1, tzinfo=timezone.utc))
    logg_inn_som(klient, kari)
    svar = klient.get(f"/profil/{slettet.id}")
    assert svar.status_code == 410
    assert "<title>Slettet bruker – Nabolagshelten</title>" in svar.text
    assert "<h1>Slettet bruker</h1>" in svar.text
    assert "<p>Denne brukeren har slettet kontoen sin.</p>" in svar.text
    assert '<a class="tekstknapp" href="/">Til oversikten</a>' in svar.text
    assert "aria-current" not in svar.text
    assert "Borte" not in svar.text


@pytest.mark.parametrize("bruker_id", ["0", "2147483648", "99999999999999999999"])
def test_id_utenfor_gyldig_omrade_gir_404(klient: TestClient, kari, logg_inn_som, bruker_id) -> None:
    """Store tall gir 404, ikke OverflowError og 500."""
    logg_inn_som(klient, kari)
    svar = klient.get(f"/profil/{bruker_id}")
    assert svar.status_code == 404
    assert "<h1>Fant ikke siden</h1>" in svar.text


def test_id_som_ikke_er_tall_gir_404(klient: TestClient, kari, logg_inn_som) -> None:
    logg_inn_som(klient, kari)
    assert klient.get("/profil/abc").status_code == 404


MANEDER = ("januar", "februar", "mars", "april", "mai", "juni", "juli", "august",
           "september", "oktober", "november", "desember")


def personopplysninger(*brukere) -> list[str]:
    """Telefon, e-post og fødselsdato i de skrivemåtene en mal kunne brukt."""
    funn = []
    for b in brukere:
        t, d = b.telefon, b.fodselsdato
        maned = MANEDER[d.month - 1]
        funn += [
            b.epost,
            b.epost.split("@")[0] + "&#64;",  # e-post med escapet @
            t,
            f"+47{t}",
            f"+47 {t}",
            f"{t[:3]} {t[3:5]} {t[5:]}",
            f"{t[:2]} {t[2:4]} {t[4:6]} {t[6:]}",
            d.isoformat(),
            d.strftime("%d.%m.%Y"),
            f"{d.day}.{d.month}.{d.year}",
            f"{d.day}. {maned} {d.year}",
            f"{d.day}. {maned[:3]}. {d.year}",
        ]
    return funn


def test_ar24_ingen_get_rute_viser_telefon_epost_eller_fodselsdato(
    app: FastAPI, klient: TestClient, kari, amir, logg_inn_som, lag_oppdrag, lag_bilde,
    lag_interesse, lag_tilbakemelding, lag_samtale, lag_melding,
) -> None:
    """AR-24, AD-16: alle GET-ruter rendret for innlogget bruker, også `/profil/{annen id}`
    og detaljene for et oppdrag Amir har lagt ut (story 2.1). Redigering og bekreftelsessiden
    for avbrudd (story 2.5) rendres for et oppdrag Kari eier, fordi andre får 404. Amirs
    oppdrag har bilde, så også bilderutene (story 2.7) gir 200. Kari har meldt interesse for
    Amirs oppdrag, så detaljene viser «Du har meldt interesse. …», og hjelper-fanen i «Mine
    oppdrag» sjekkes også (story 3.1). Bekreftelsessiden «Velge …?» (story 3.3) rendres for et
    oppdrag Kari eier der Amir har meldt interesse, med `?hjelper=`. Bekreftelsessidene «Fjerne …
    som hjelper på «…»?» og «Trekke deg fra «…»?» (story 3.4, FR-17) rendres for et oppdrag Kari eier
    med Amir valgt, og for et oppdrag Amir eier med Kari valgt. Bekreftelsessiden «Marker som utført?»
    (story 4.1, FR-19) rendres for et oppdrag Kari eier med Amir valgt og tidspunktet passert. Ingen
    side viser et telefonnummer:
    detaljene for oppdragene med valgt hjelper rendres ikke her (FR-16, se testen under).
    «Rediger profil» (story 4.4, FR-22) er den eneste siden som viser egne opplysninger: den har
    Karis e-post, telefon og fødselsdato, men ingenting av Amirs. «Slett konto» (`profil.slett`,
    story 4.5, FR-4) rendres også, og viser ingen av dem. «Meldinger» og samtalen (story 7.1, FR-28,
    FR-29) rendres for Karis samtale med Amir om oppdraget med Amir valgt, og viser bare navnet."""
    amirs_oppdrag = lag_oppdrag(oppdragsgiver=amir)
    lag_bilde(amirs_oppdrag)
    lag_interesse(amirs_oppdrag, bruker=kari, melding="Jeg kan hjelpe.")
    karis_oppdrag = lag_oppdrag(oppdragsgiver=kari)
    lag_interesse(karis_oppdrag, bruker=amir, melding="Jeg kan også hjelpe.")
    karis_med_amir = lag_oppdrag(oppdragsgiver=kari, status="hjelper_valgt", valgt_hjelper_id=amir.id)
    amirs_med_kari = lag_oppdrag(oppdragsgiver=amir, status="hjelper_valgt", valgt_hjelper_id=kari.id)
    karis_passert = lag_oppdrag(oppdragsgiver=kari, status="hjelper_valgt", valgt_hjelper_id=amir.id,
                                tidspunkt=klokke.na() - timedelta(hours=1))
    karis_utforte = lag_oppdrag(oppdragsgiver=kari, status="utfort", valgt_hjelper_id=amir.id,
                               tidspunkt=klokke.na() - timedelta(hours=1))
    lag_tilbakemelding(karis_utforte.id, kari.id, amir.id, kommentar="Takk for hjelpen.")
    samtale = lag_samtale(karis_med_amir, hjelper=amir)
    lag_melding(samtale, amir, "Jeg kommer i morgen.")
    id_for_rute = {
        "oppdrag.samtale": samtale.id,
        "oppdrag.utfort": karis_passert.id,
        "oppdrag.fjern_hjelper": karis_med_amir.id,
        "oppdrag.trekk_meg": amirs_med_kari.id,
        "oppdrag.detaljer": amirs_oppdrag.id,
        "oppdrag.bilde": amirs_oppdrag.id,
        "oppdrag.bilde_liten": amirs_oppdrag.id,
        "oppdrag.rediger": karis_oppdrag.id,
        "oppdrag.avbryt": karis_oppdrag.id,
        "oppdrag.velg": karis_oppdrag.id,
    }
    sporring_for_rute = {"oppdrag.velg": f"?hjelper={amir.id}"}
    logg_inn_som(klient, kari)
    sider = 0
    for rute in alle_ruter(app.routes):
        if "GET" not in (getattr(rute, "methods", None) or set()):
            continue
        verdi_ = id_for_rute.get(rute.name, amir.id)
        sti = rute.path_format.format(**{navn: str(verdi_) for navn in rute.param_convertors})
        sti += sporring_for_rute.get(rute.name, "")
        svar = klient.get(sti)
        assert svar.status_code == 200, (sti, svar.status_code)
        if rute.name == "profil.vis":
            assert "Takk for hjelpen." in svar.text
            assert f'<a href="/profil/{kari.id}">Kari Nordmann</a>' in svar.text
        if rute.name == "profil.rediger":
            # Eneste unntak (FR-16, FR-22, AR-24): egne opplysninger, aldri andres.
            assert "<dd>kari@eksempel.no</dd>" in svar.text
            assert 'value="41234567"' in svar.text
            assert "<dd>03.05.1954</dd>" in svar.text
            for verdi in personopplysninger(amir):
                assert verdi not in svar.text, (sti, verdi)
        else:
            for verdi in personopplysninger(kari, amir):
                assert verdi not in svar.text, (sti, verdi)
        sider += 1
    for sti in ("/mine-oppdrag?fane=hjelper", f"/oppdrag/{karis_oppdrag.id}",
                f"/oppdrag/{amirs_oppdrag.id}?fokus=interesse"):
        svar = klient.get(sti)
        assert svar.status_code == 200, sti
        for verdi in personopplysninger(kari, amir):
            assert verdi not in svar.text, (sti, verdi)
    assert "Du har meldt interesse" in svar.text
    assert "profil.slett" in {rute.name for rute in alle_ruter(app.routes)}
    assert sider >= 8


@pytest.mark.parametrize("status", ["hjelper_valgt", "utfort"])
def test_fr16_telefonnummeret_bare_for_partene(
    app: FastAPI, klient: TestClient, kari, amir, lag_bruker, logg_inn_som, lag_oppdrag, lag_interesse, status,
    lag_samtale,
) -> None:
    """FR-16, AD-16, story 3.3: ved Hjelper valgt og Utført står motpartens nummer i HTML bare til
    oppdragsgiveren (Kari) og valgt hjelper (Amir), og bare i detaljene for det oppdraget. Ingen
    andre GET-ruter, verken for partene eller for Ola (interessert, ikke valgt), har et av numrene,
    og ingen side har eget nummer, e-post eller fødselsdato. Bekreftelsessidene for å fjerne hjelper
    og trekke seg (story 3.4) og for å markere som utført (story 4.1) har heller ingen numre.
    «Rediger profil» (story 4.4) har bare seerens egne opplysninger. Samtalen (story 7.1, FR-28) har
    heller ingen numre, verken for partene eller for Ola i hans egen samtale.
    Tidspunktet er passert, så begge parter kan markere."""
    ola = lag_bruker(navn="Ola Hansen", telefon="45678901")
    oppdrag = lag_oppdrag(oppdragsgiver=kari, status=status, valgt_hjelper_id=amir.id,
                          tidspunkt=klokke.na() - timedelta(hours=1))
    lag_interesse(oppdrag, bruker=amir)
    lag_interesse(oppdrag, bruker=ola)
    samtale_med = {amir.id: lag_samtale(oppdrag, hjelper=amir).id, ola.id: lag_samtale(oppdrag, hjelper=ola).id}
    samtale_med[kari.id] = samtale_med[amir.id]
    detaljer = f"/oppdrag/{oppdrag.id}"
    alle = personopplysninger(kari, amir, ola)
    for seer, motpart in ((kari, amir), (amir, kari), (ola, None)):
        klient.cookies.clear()
        logg_inn_som(klient, seer)
        svar = klient.get(detaljer)
        if motpart is None:
            assert svar.status_code == 404  # FR-9: Ola er ikke part
        else:
            assert svar.status_code == 200
            t = motpart.telefon
            assert f'href="tel:+47{t}"' in svar.text
            assert f">{t[:3]} {t[3:5]} {t[5:]}</a>" in svar.text
        tillatt = {f"+47{motpart.telefon}", f"{motpart.telefon[:3]} {motpart.telefon[3:5]} {motpart.telefon[5:]}",
                   motpart.telefon} if motpart else set()
        for verdi in alle:
            if verdi not in tillatt:
                assert verdi not in svar.text, (seer.navn, detaljer, verdi)
        if status == "hjelper_valgt" and motpart is not None:
            # Bekreftelsessidene for å fjerne hjelper og trekke seg (story 3.4) viser ingen numre.
            for bekreft in (f"{detaljer}/fjern-hjelper" if seer is kari else f"{detaljer}/trekk-meg",
                            f"{detaljer}/utfort"):
                side = klient.get(bekreft)
                assert side.status_code == 200, bekreft
                for verdi in alle:
                    assert verdi not in side.text, (seer.navn, bekreft, verdi)
        for rute in alle_ruter(app.routes):
            if "GET" not in (getattr(rute, "methods", None) or set()) or rute.name in (
                "oppdrag.detaljer", "oppdrag.velg", "oppdrag.rediger", "oppdrag.avbryt",
                "oppdrag.bilde", "oppdrag.bilde_liten", "oppdrag.fjern_hjelper", "oppdrag.trekk_meg",
                "oppdrag.utfort",
            ):
                continue
            verdi_ = amir.id if seer is not amir else kari.id
            if rute.name == "oppdrag.samtale":
                verdi_ = samtale_med[seer.id]
            sti = rute.path_format.format(**{navn: str(verdi_) for navn in rute.param_convertors})
            # «Rediger profil» (story 4.4) viser egne opplysninger, men aldri de andres numre.
            sjekk = (personopplysninger(*(b for b in (kari, amir, ola) if b is not seer))
                     if rute.name == "profil.rediger" else alle)
            for ekstra in ("", "?fane=hjelper") if rute.name == "oppdrag.mine" else ("",):
                side = klient.get(sti + ekstra)
                assert side.status_code == 200, (sti, side.status_code)
                for verdi in sjekk:
                    assert verdi not in side.text, (seer.navn, sti + ekstra, verdi)
