"""Slette egen konto: radene i I/O-matrisen i spec 4.5.

FR-4, FR-17, FR-18, FR-20, FR-21, FR-27, NFR-5, NFR-9, AD-2, AD-7, AD-8, AD-17, AR-9, AR-25, UX-DR21,
UX-DR29. Klokka står fast på tirsdag 24.11.2026 kl. 13:00 norsk tid (T0). Amir sletter kontoen.
`situasjonene` bygger alle radene i tabellen i FR-4: Amir som oppdragsgiver (Åpen, Avbrutt, Avbrutt
med hjelper, Hjelper valgt og Utført, med bilder, interesser og `tidligere_hjelper`) og som hjelper
hos Kari (Hjelper valgt, Avbrutt, Utført og en meldt interesse), med tilbakemeldinger han har gitt og
fått. Fra story 7.1 har Amir også samtaler som oppdragsgiver og som hjelper, med meldinger fra begge
parter, og Kari og Ola har en samtale uten Amir, som blir stående (FR-4, FR-28, AD-19).
"""

from __future__ import annotations

import html as html_lib
import re
import secrets
from datetime import date, datetime, timedelta, timezone
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event, func, select, update
from sqlalchemy.orm import Session

from app import admin
from app.core import klokke
from app.core.db import Base
from app.core.feil import FinnesIkke, Konflikt
from app.core.kvittering import FEILMELDING_COOKIE, KVITTERING_COOKIE
from app.core.sesjon import FOR_MANGE_FORSOK, SESJON_COOKIE
from app.identity import service as identity_service
from app.identity.models import Bruker, Innloggingsforsok, Sesjon
from app.identity.service import (
    PASSORD_FEIL_SLETTING,
    SESJON_VARIGHET,
    SKRIV_PASSORD,
    hash_sesjonsnokkel,
    logg_inn,
)
from app.oppdrag import service as oppdrag_service
from app.oppdrag.models import Interesse, Melding, Oppdrag, Oppdragsbilde, Samtale, TidligereHjelper, Tilbakemelding
from app.oppdrag.service import KONFLIKT, behandle_slettet_konto, erfaring, hjelper_med
from app.profil import service as profil_service
from app.profil.service import slett_konto

from ..core.test_render import les_side
from ..core.test_utlopt_innlogging import logg_inn_pa_401
from ..oppdrag.test_interesse import feilmelding, hjelper_rader
from ..oppdrag.test_mine_oppdrag import rader as lagt_ut_rader
from ..oppdrag.test_velge import kvittering, telefonboks

T0 = datetime(2026, 11, 24, 12, 0, tzinfo=timezone.utc)
STI = "/profil/slett"
CSRF = re.compile(r'name="csrf_token" value="([^"]+)"')
AMIR_EPOST = "amir@eksempel.no"
AMIR_TELEFON = "98765432"
AMIR_PASSORD = "amir-passord-1"
KARI_PASSORD = "kari-passord-1"
IKKE_SLETTET = "Noe ble endret mens kontoen ble slettet. Kontoen er ikke slettet. Prøv igjen."


@pytest.fixture(autouse=True)
def _klokke(sett_na) -> None:
    sett_na(T0)


@pytest.fixture
def amir(lag_bruker):
    return lag_bruker(navn="Amir Haddad", epost=AMIR_EPOST, telefon=AMIR_TELEFON, passord=AMIR_PASSORD,
                      postnummer="0572", fodselsdato=date(2005, 2, 14), om_meg="Student på OsloMet.")


@pytest.fixture
def kari(lag_bruker):
    return lag_bruker(navn="Kari Nordmann", epost="kari@eksempel.no", telefon="41234567",
                      passord=KARI_PASSORD)


@pytest.fixture
def ola(lag_bruker):
    return lag_bruker(navn="Ola Hansen", epost="ola@eksempel.no", telefon="41000002")


@pytest.fixture
def som(klient: TestClient, logg_inn_som):
    def _som(bruker) -> TestClient:
        klient.cookies.clear()
        logg_inn_som(klient, bruker)
        return klient

    return _som


def send(klient: TestClient, passord: str = AMIR_PASSORD, *, csrf: str | None = None, **ekstra: str):
    if csrf is None:
        csrf = CSRF.search(klient.get(STI).text).group(1)
    return klient.post(STI, data={"csrf_token": csrf, "passord": passord, **ekstra}, follow_redirects=False)


def alle_rader(db: Session) -> dict[str, list[tuple]]:
    """Alle radene i alle tabellene unntatt postnummerregisteret, sortert på primærnøkkelen."""
    db.expire_all()
    return {
        tabell.name: [tuple(rad) for rad in db.execute(select(tabell).order_by(*tabell.primary_key.columns))]
        for tabell in Base.metadata.sorted_tables
        if tabell.name != "postnummer"
    }


def tekstverdier(db: Session) -> list[str]:
    return [verdi for rader in alle_rader(db).values() for rad in rader for verdi in rad if isinstance(verdi, str)]


def antall(db: Session, modell, *vilkar) -> int:
    db.expire_all()
    return db.scalar(select(func.count()).select_from(modell).where(*vilkar))


def lag_sesjon(db: Session, bruker) -> None:
    """En innlogging på en annen enhet."""
    db.add(Sesjon(nokkel=hash_sesjonsnokkel(secrets.token_urlsafe(32)), bruker_id=bruker.id,
                  opprettet=klokke.na(), utloper=klokke.na() + SESJON_VARIGHET))
    db.commit()


def lag_tidligere(db: Session, oppdrag, bruker, arsak: str) -> None:
    db.add(TidligereHjelper(oppdrag_id=oppdrag.id, bruker_id=bruker.id, arsak=arsak,
                            tidspunkt=klokke.na() - timedelta(days=1)))
    db.commit()


def lag_forsok(db: Session, epost: str) -> None:
    db.add(Innloggingsforsok(epost=epost, tidspunkt=klokke.na() - timedelta(minutes=1)))
    db.commit()


@pytest.fixture
def situasjonene(db, amir, kari, ola, lag_oppdrag, lag_interesse, lag_bilde, lag_tilbakemelding, lag_samtale,
                 lag_melding):
    """Alle radene i tabellen i FR-4 for Amir, og innlogginger og forsøk som skal slettes."""
    i_gar = T0 - timedelta(days=1)
    s = SimpleNamespace(amir=amir, kari=kari, ola=ola)
    # Amir som oppdragsgiver
    s.apen = lag_oppdrag(oppdragsgiver=amir, tittel="Bære sofa")
    lag_bilde(s.apen)
    lag_interesse(s.apen, bruker=ola)
    lag_tidligere(db, s.apen, kari, "trakk_seg")
    s.avbrutt = lag_oppdrag(oppdragsgiver=amir, tittel="Vaske vinduer", status="avbrutt")
    lag_bilde(s.avbrutt)
    lag_interesse(s.avbrutt, bruker=ola)
    s.avbrutt_med_hjelper = lag_oppdrag(oppdragsgiver=amir, tittel="Male gjerdet",
                                        status="avbrutt", valgt_hjelper_id=ola.id)
    s.valgt = lag_oppdrag(oppdragsgiver=amir, tittel="Klippe hekken",
                          status="hjelper_valgt", valgt_hjelper_id=ola.id)
    lag_bilde(s.valgt)
    lag_interesse(s.valgt, bruker=ola)
    lag_interesse(s.valgt, bruker=kari)
    s.utfort = lag_oppdrag(oppdragsgiver=amir, tittel="Rake løv", status="utfort",
                           valgt_hjelper_id=ola.id, tidspunkt=i_gar, kategori="hage")
    lag_bilde(s.utfort)
    s.amir_til_ola = lag_tilbakemelding(s.utfort.id, amir.id, ola.id, vurdering=5, kommentar="Takk, Ola!")
    lag_tilbakemelding(s.utfort.id, ola.id, amir.id, vurdering=4, kommentar="Hyggelig oppdragsgiver.")
    # Amir som hjelper hos Kari
    s.kari_valgt = lag_oppdrag(oppdragsgiver=kari, tittel="Måke snø i innkjørselen",
                               status="hjelper_valgt", valgt_hjelper_id=amir.id)
    lag_interesse(s.kari_valgt, bruker=amir)
    lag_interesse(s.kari_valgt, bruker=ola)
    s.kari_avbrutt = lag_oppdrag(oppdragsgiver=kari, tittel="Sette opp skriver", status="avbrutt",
                                 valgt_hjelper_id=amir.id)
    s.kari_utfort = lag_oppdrag(oppdragsgiver=kari, tittel="Bytte lyspære", status="utfort",
                                valgt_hjelper_id=amir.id, tidspunkt=i_gar)
    s.amir_til_kari = lag_tilbakemelding(s.kari_utfort.id, amir.id, kari.id, vurdering=5,
                                         kommentar="Kari var veldig grei.")
    s.kari_apen = lag_oppdrag(oppdragsgiver=kari, tittel="Lufte hunden")
    lag_interesse(s.kari_apen, bruker=amir, melding="Jeg kan hjelpe.")
    # Samtaler (story 7.1): Amir som hjelper hos Kari og som oppdragsgiver for Ola, på oppdrag som både
    # slettes og beholdes, med meldinger fra begge. Kari og Ola har en samtale uten Amir.
    amir_hos_kari = lag_samtale(s.kari_apen, hjelper=amir)
    lag_melding(amir_hos_kari, amir, "Jeg kan hjelpe.")
    lag_melding(amir_hos_kari, kari, "Så fint, Amir!")
    lag_melding(lag_samtale(s.kari_valgt, hjelper=amir), kari, "Ser deg i morgen.")
    ola_hos_amir = lag_samtale(s.valgt, hjelper=ola)
    lag_melding(ola_hos_amir, amir, "Velkommen, Ola.")
    lag_melding(ola_hos_amir, ola, "Takk!")
    lag_melding(lag_samtale(s.apen, hjelper=ola), ola, "Når passer det?")
    s.kari_og_ola = lag_samtale(s.kari_valgt, hjelper=ola)
    lag_melding(s.kari_og_ola, ola, "Jeg kan ta over hvis Amir ikke kan.")
    # Innlogginger på andre enheter og forsøk
    lag_sesjon(db, amir)
    lag_sesjon(db, amir)
    lag_sesjon(db, kari)
    lag_forsok(db, AMIR_EPOST)
    lag_forsok(db, "kari@eksempel.no")
    s.borte = [s.apen.id, s.avbrutt.id, s.avbrutt_med_hjelper.id]
    return s


def sjekk_fr4(db: Session, s: SimpleNamespace) -> None:
    """Tabellen i FR-4 er utført (AC 1)."""
    db.expire_all()
    amir, ola = s.amir, s.ola
    # Gravsteinen med samme id
    gravstein = db.get(Bruker, amir.id)
    assert (gravstein.navn, gravstein.epost, gravstein.passord_hash, gravstein.telefon, gravstein.postnummer,
            gravstein.fodselsdato, gravstein.om_meg) == (None,) * 7
    assert gravstein.slettet_tidspunkt is not None
    assert gravstein.opprettet is not None
    verdier = tekstverdier(db)
    assert AMIR_EPOST not in verdier
    assert not [v for v in verdier if AMIR_TELEFON in v or AMIR_EPOST in v]
    # Innlogginger og forsøk
    assert antall(db, Sesjon, Sesjon.bruker_id == amir.id) == 0
    assert antall(db, Sesjon, Sesjon.bruker_id == s.kari.id) == 1
    assert antall(db, Innloggingsforsok, Innloggingsforsok.epost == AMIR_EPOST) == 0
    assert antall(db, Innloggingsforsok, Innloggingsforsok.epost == "kari@eksempel.no") == 1
    # Egne Åpne og Avbrutte er borte med interesser, bilder og `tidligere_hjelper`
    borte = s.borte
    assert antall(db, Oppdrag, Oppdrag.id.in_(borte)) == 0
    for modell in (Interesse, Oppdragsbilde, TidligereHjelper):
        assert antall(db, modell, modell.oppdrag_id.in_(borte)) == 0, modell
    # Egne med Hjelper valgt er Avbrutt, med hjelperen, uten bilde
    valgt = db.get(Oppdrag, s.valgt.id)
    assert (valgt.status, valgt.valgt_hjelper_id, valgt.versjon) == ("avbrutt", ola.id, 2)
    assert antall(db, Oppdragsbilde, Oppdragsbilde.oppdrag_id == s.valgt.id) == 0
    # Utførte beholdes uten bilde og teller fortsatt hos Ola
    utfort = db.get(Oppdrag, s.utfort.id)
    assert (utfort.status, utfort.valgt_hjelper_id, utfort.oppdragsgiver_id) == ("utfort", ola.id, amir.id)
    assert antall(db, Oppdragsbilde, Oppdragsbilde.oppdrag_id == s.utfort.id) == 0
    assert erfaring(db, [ola.id])[ola.id].fullforte == 1
    # Amir som valgt hjelper ved Hjelper valgt: Åpen, `tidligere_hjelper` med `slettet`, Olas interesse står
    kari_valgt = db.get(Oppdrag, s.kari_valgt.id)
    assert (kari_valgt.status, kari_valgt.valgt_hjelper_id, kari_valgt.versjon) == ("apen", None, 2)
    assert [(t.bruker_id, t.arsak) for t in db.scalars(
        select(TidligereHjelper).where(TidligereHjelper.oppdrag_id == s.kari_valgt.id))] == [(amir.id, "slettet")]
    assert {i.bruker_id for i in db.scalars(select(Interesse).where(Interesse.oppdrag_id == s.kari_valgt.id))} == {ola.id}
    # Amir som valgt hjelper ved Avbrutt og Utført: uendret
    assert db.get(Oppdrag, s.kari_avbrutt.id).valgt_hjelper_id == amir.id
    assert db.get(Oppdrag, s.kari_utfort.id).status == "utfort"
    # Interessene hans er borte, også hos andre. Interessene til andre på beholdte oppdrag står
    assert antall(db, Interesse, Interesse.bruker_id == amir.id) == 0
    assert antall(db, Interesse, Interesse.oppdrag_id == s.valgt.id) == 2
    # Tilbakemeldinger han har gitt står uendret, de han har fått er borte
    gitt = db.scalars(select(Tilbakemelding).where(Tilbakemelding.giver_id == amir.id).order_by(Tilbakemelding.id))
    assert [(t.id, t.mottaker_id, t.vurdering, t.kommentar) for t in gitt] == [
        (s.amir_til_ola.id, ola.id, 5, "Takk, Ola!"), (s.amir_til_kari.id, s.kari.id, 5, "Kari var veldig grei.")]
    assert antall(db, Tilbakemelding, Tilbakemelding.mottaker_id == amir.id) == 0
    # Samtalene der Amir er part, er borte med alle meldingene, også motpartens (story 7.1, AD-19).
    # Kari og Ola sin samtale står med meldingen.
    db.expire_all()
    igjen = db.execute(select(Samtale.id, Samtale.hjelper_id, Samtale.oppdrag_id)).all()
    assert [tuple(rad) for rad in igjen] == [(s.kari_og_ola.id, ola.id, s.kari_valgt.id)]
    assert [m.tekst for m in db.scalars(select(Melding))] == ["Jeg kan ta over hvis Amir ikke kan."]
    assert antall(db, Melding, Melding.avsender_id == amir.id) == 0


# ---------- vise ----------


def test_vise(klient: TestClient, amir, logg_inn_som) -> None:
    """FR-4, UX-DR21, UX-DR29: teksten fra mockupen, passordfeltet og knappene, og «Profil» aktiv."""
    logg_inn_som(klient, amir)
    svar = klient.get(STI)
    assert svar.status_code == 200
    html = svar.text
    assert "<title>Slett konto – Nabolagshelten</title>" in html
    assert "<h1>Slett konto</h1>" in html
    assert re.search(r'<a class="meny__valg" href="/profil" aria-current="true">', html)
    for tekst in (
        "<p>Når kontoen er slettet, kan du ikke angre.</p>",
        "<h2>Dette slettes</h2>",
        "<li>Navnet, e-posten, passordet, telefonnummeret, postnummeret, fødselsdatoen og «om meg».</li>",
        "<li>Tilbakemeldingene du har fått.</li>",
        "<li>Oppdragene dine som er åpne eller avbrutt, og interessene du har meldt.</li>",
        "<li>Har du valgt en hjelper på et oppdrag, blir oppdraget avbrutt. Er du valgt hjelper, blir oppdraget åpent igjen.</li>",
        # Tillegget fra story 7.1 (FR-4, FR-28, EXPERIENCE.md § Voice and Tone).
        "<li>Samtalene dine slettes, også meldingene fra den andre.</li>",
        "<h2>Dette blir stående</h2>",
        "<li>Tilbakemeldinger du har gitt, blir stående hos den som fikk dem, med navnet «Slettet bruker». Det du skrev i en kommentar, kan likevel vise hvem du er.</li>",
        "<li>Utførte oppdrag blir stående hos den andre, med «Slettet bruker» i stedet for navnet ditt.</li>",
        '<label for="passord">Passord</label>',
        '<p class="hjelpetekst" id="passord-hjelp">Skriv passordet ditt for å bekrefte.</p>',
        '<button class="knapp knapp--primar" type="submit">Slett kontoen min</button>',
        '<a class="tekstknapp" href="/profil">Tilbake til profilen</a>',
        'aria-controls="passord" data-vis-passord hidden>Vis passord</button>',
        '<form class="skjema" method="post" action="/profil/slett" novalidate>',
    ):
        assert tekst in html, tekst
    felt = {a["name"]: a for t, a in les_side(html).tagger if t == "input" and "name" in a}
    assert list(felt) == ["csrf_token", "passord"]
    passord = felt["passord"]
    assert (passord["type"], passord["autocomplete"], passord["aria-describedby"]) == (
        "password", "current-password", "passord-hjelp")
    assert "value" not in passord and "aria-invalid" not in passord
    assert "feiloppsummering" not in html
    assert AMIR_EPOST not in html and AMIR_TELEFON not in html


def test_ikke_innlogget_gir_innloggingssiden(klient: TestClient) -> None:
    svar = klient.get(STI, follow_redirects=False)
    assert svar.status_code == 303
    assert svar.headers["location"].startswith("/logg-inn?neste=")


def test_lenken_nederst_pa_egen_profil(klient: TestClient, amir, kari, logg_inn_som) -> None:
    """FR-4, EXPERIENCE.md § Information Architecture: «Slett konto» er en lenke nederst, bare på egen profil."""
    logg_inn_som(klient, amir)
    html = klient.get("/profil").text
    lenke = '<p class="slett-konto"><a class="tekstknapp" href="/profil/slett">Slett konto</a></p>'
    assert lenke in html
    assert html.index("er ikke verifisert.") < html.index(lenke) < html.index("</main>")
    assert "/profil/slett" not in klient.get(f"/profil/{kari.id}").text


# ---------- feil passord og sperre ----------


def test_feil_passord(klient: TestClient, db, situasjonene, logg_inn_som) -> None:
    """FR-4, FR-2: 422 med feilen i oppsummeringen og ved feltet, tomt felt, og forsøket er lagret.
    Ellers endres ingenting."""
    logg_inn_som(klient, situasjonene.amir)
    for_ = alle_rader(db)
    svar = send(klient, "feil-passord-1")
    assert svar.status_code == 422
    html = svar.text
    assert "<title>Feil: Slett konto – Nabolagshelten</title>" in html
    assert "Skjemaet har 1 feil" in html
    assert f'<li><a href="#passord">{PASSORD_FEIL_SLETTING}</a></li>' in html
    assert re.search(r'<p class="feltfeil" id="passord-feil">.*?<span>' + re.escape(PASSORD_FEIL_SLETTING), html, re.S)
    passord = next(a for t, a in les_side(html).tagger if t == "input" and a.get("name") == "passord")
    assert (passord["aria-invalid"], passord["aria-describedby"]) == ("true", "passord-hjelp passord-feil")
    assert "value" not in passord
    assert "feil-passord-1" not in html
    etter = alle_rader(db)
    for_forsok = for_.pop("innloggingsforsok")
    forsok = [r for r in etter.pop("innloggingsforsok") if r not in for_forsok]
    assert [r[1] for r in forsok] == [AMIR_EPOST]
    assert etter == for_


@pytest.mark.parametrize("passord", ["", "   "])
def test_tomt_felt(klient: TestClient, db, amir, logg_inn_som, passord) -> None:
    """EXPERIENCE.md § Feiltekster ved felt: «Skriv passordet ditt.», og det telles ikke."""
    logg_inn_som(klient, amir)
    for_ = alle_rader(db)
    svar = send(klient, passord)
    assert svar.status_code == 422
    assert f'<li><a href="#passord">{SKRIV_PASSORD}</a></li>' in svar.text
    assert alle_rader(db) == for_


def test_sperret_etter_fem_feil(klient: TestClient, db, amir, logg_inn_som, monkeypatch) -> None:
    """FR-2, beslutning i spec 4.5: fem feil på 15 minutter gir sperreteksten uten bcrypt, også med
    riktig passord, og ingenting slettes. Feil fra innloggingen teller med."""
    logg_inn_som(klient, amir)
    for _ in range(3):
        assert send(klient, "feil-passord-1").status_code == 422
    for _ in range(2):
        logg_inn(db, AMIR_EPOST, "feil-passord-1")
    db.commit()
    assert antall(db, Innloggingsforsok, Innloggingsforsok.epost == AMIR_EPOST) == 5

    def ingen_bcrypt(*_a, **_k):
        raise AssertionError("bcrypt skal ikke kjøres når e-posten er sperret")

    monkeypatch.setattr(identity_service, "sjekk_passord", ingen_bcrypt)
    for_ = alle_rader(db)
    svar = send(klient, AMIR_PASSORD)
    assert svar.status_code == 422
    assert f'<li><a href="#passord">{FOR_MANGE_FORSOK}</a></li>' in svar.text
    assert alle_rader(db) == for_
    assert db.get(Bruker, amir.id).slettet_tidspunkt is None


def test_sperren_slipper_etter_15_minutter(klient: TestClient, db, amir, logg_inn_som, sett_na) -> None:
    logg_inn_som(klient, amir)
    for _ in range(5):
        send(klient, "feil-passord-1")
    sett_na(T0 + timedelta(minutes=16))
    svar = send(klient, AMIR_PASSORD)
    assert svar.status_code == 303
    db.expire_all()
    assert db.get(Bruker, amir.id).slettet_tidspunkt is not None


def test_annen_bruker(klient: TestClient, db, amir, kari, logg_inn_som) -> None:
    """NFR-5: bruker-id-en kommer fra sesjonen. Kari med Amirs passord og id gir 422, og begge kontoene
    er uendret."""
    logg_inn_som(klient, kari)
    for_ = alle_rader(db)
    svar = send(klient, AMIR_PASSORD, bruker_id=str(amir.id))
    assert svar.status_code == 422
    assert PASSORD_FEIL_SLETTING in svar.text
    etter = alle_rader(db)
    assert [r[1] for r in etter.pop("innloggingsforsok")] == ["kari@eksempel.no"]
    for_.pop("innloggingsforsok")
    assert etter == for_


# ---------- riktig passord ----------


@pytest.mark.parametrize("vei", ["side", "admin"])
def test_riktig_passord_utforer_fr4(klient: TestClient, db, sesjonsfabrikk, situasjonene, logg_inn_som,
                                    capsys, vei) -> None:
    """AC 1, FR-4, FR-17, FR-18, FR-27: alle radene i tabellen, via siden og via `app.admin slett-konto`."""
    s = situasjonene
    if vei == "side":
        logg_inn_som(klient, s.amir)
        svar = send(klient)
        assert svar.status_code == 303
        assert svar.headers["location"] == "/logg-inn"
        assert any(c.startswith(f"{SESJON_COOKIE}=") and "Max-Age=0" in c
                   for c in svar.headers.get_list("set-cookie"))
        assert KVITTERING_COOKIE in svar.cookies
        side = klient.get("/logg-inn")
        assert side.status_code == 200
        assert kvittering(side.text) == "Kontoen din er slettet."
    else:
        kode = admin.main(["slett-konto", "  Amir@Eksempel.no "], sesjonsfabrikk=sesjonsfabrikk,
                          spor=lambda _ledetekst: "ja")
        assert kode == 0
        utskrift = capsys.readouterr()
        assert "Kontoen er slettet." in utskrift.out
        assert AMIR_EPOST not in utskrift.out + utskrift.err
        assert "Amir" not in utskrift.out + utskrift.err
    sjekk_fr4(db, s)


def test_slettet_bruker_hos_de_andre(som, db, situasjonene) -> None:
    """FR-4, FR-18, FR-20, FR-21: «Slettet bruker» uten lenke og uten telefon i detaljene, i «Mine
    oppdrag» og i tilbakemeldingene, «Gi tilbakemelding» er borte, og Kari ser «Hjelperen trakk seg»."""
    s = situasjonene
    send(som(s.amir))
    profil_amir = f'href="/profil/{s.amir.id}"'

    kari = som(s.kari)
    # «Mine oppdrag»: «Hjelperen trakk seg», «Hjelper: Slettet bruker» og ingen «Gi tilbakemelding»
    html = kari.get("/mine-oppdrag?fane=lagt-ut").text
    rader = {r["tittel"]: r for r in lagt_ut_rader(html)}
    assert rader[s.kari_valgt.tittel]["merker"] == ["Hjelperen trakk seg", "Velg hjelper"]
    assert rader[s.kari_utfort.tittel]["merker"] == []
    assert re.search(r'id="rad-%d-hjelper">Hjelper: Slettet bruker</span>' % s.kari_utfort.id, html)
    assert "Amir" not in html and profil_amir not in html
    # Detaljene for det utførte: ingen telefon, ingen lenke og ingen «Gi tilbakemelding»
    html = kari.get(f"/oppdrag/{s.kari_utfort.id}").text
    assert telefonboks(html) is None
    assert "/tilbakemelding" not in html and "Gi tilbakemelding" not in html
    assert "Amir" not in html and AMIR_TELEFON not in html and profil_amir not in html
    # Profilen: tilbakemeldingen fra Amir står med «Slettet bruker», uten lenke, og teller i snittet
    html = kari.get("/profil").text
    assert "Fra Slettet bruker" in html and "Kari var veldig grei." in html
    assert "5,0 av 5, 1 vurdering" in html
    assert profil_amir not in html

    ola = som(s.ola)
    # Detaljene for Amirs oppdrag: «Lagt ut av Slettet bruker», uten «Se profil» og uten telefon
    for oppdrag in (s.valgt, s.utfort):
        html = ola.get(f"/oppdrag/{oppdrag.id}").text
        assert "Lagt ut av Slettet bruker" in html, oppdrag.tittel
        assert telefonboks(html) is None
        assert "Se profil" not in html and profil_amir not in html and AMIR_TELEFON not in html
    # «Oppdrag jeg hjelper med»: Avbrutt og Utført uten «Gi tilbakemelding» (ingen 500)
    svar = ola.get("/mine-oppdrag?fane=hjelper")
    assert svar.status_code == 200
    rader = {r["tittel"]: r for r in hjelper_rader(svar.text)}
    assert rader[s.valgt.tittel]["skjult"] == "Avbrutt"
    assert rader[s.utfort.tittel]["skjult"] == "Utført"
    assert "Gi tilbakemelding" not in svar.text
    # Olas profil: tilbakemeldingen fra Amir står, og det utførte oppdraget teller
    html = ola.get("/profil").text
    assert "Fra Slettet bruker" in html and "Takk, Ola!" in html
    assert "1 fullført oppdrag" in html and "Hage <span>(1)</span>" in html
    assert profil_amir not in html


def test_slettet_brukers_profil_gir_410(som, db, situasjonene) -> None:
    """FR-4: direkte lenke til profilen til en slettet bruker gir en forståelig melding."""
    s = situasjonene
    send(som(s.amir))
    svar = som(s.kari).get(f"/profil/{s.amir.id}")
    assert svar.status_code == 410
    assert "<h1>Slettet bruker</h1>" in svar.text
    assert "Denne brukeren har slettet kontoen sin." in svar.text
    assert "<title>Slettet bruker – Nabolagshelten</title>" in svar.text


def test_hjelper_med_for_gravsteinen_gir_ingen_feil(db, situasjonene) -> None:
    """Deferred fra 3.4: `slettet` i `tidligere_hjelper` gir ingen `ValueError` i hjelper-fanen."""
    s = situasjonene
    with db.begin_nested():
        slett_konto(db, s.amir.id)
    rader = {r.id: r.situasjon for r in hjelper_med(db, s.amir.id)}
    assert s.kari_valgt.id not in rader
    assert rader == {s.kari_avbrutt.id: "Avbrutt", s.kari_utfort.id: "Utført"}


def test_kan_ikke_logge_inn_etterpa_og_ny_registrering(klient: TestClient, db, amir, logg_inn_som) -> None:
    """FR-4: kontoen kan ikke logge inn igjen, og e-posten kan registreres på nytt med ny id uten data.
    Det gamle passordet logger ikke inn på den nye kontoen."""
    logg_inn_som(klient, amir)
    send(klient)
    assert not logg_inn(db, AMIR_EPOST, AMIR_PASSORD).vellykket
    db.rollback()
    klient.cookies.clear()
    html = klient.get("/registrer").text
    svar = klient.post("/registrer", data={
        "csrf_token": CSRF.search(html).group(1), "navn": "Amir Ny", "epost": AMIR_EPOST,
        "passord": "nytt-passord-9", "telefon": "41000099", "postnummer": "0571", "fodselsdato": "14.02.2005",
    }, follow_redirects=False)
    assert svar.status_code == 303
    db.expire_all()
    ny = db.scalars(select(Bruker).where(Bruker.epost == AMIR_EPOST)).one()
    assert ny.id != amir.id and ny.slettet_tidspunkt is None
    assert antall(db, Oppdrag, Oppdrag.oppdragsgiver_id == ny.id) == 0
    assert antall(db, Tilbakemelding, Tilbakemelding.mottaker_id == ny.id) == 0
    assert not logg_inn(db, AMIR_EPOST, AMIR_PASSORD).vellykket
    assert logg_inn(db, AMIR_EPOST, "nytt-passord-9").vellykket


def test_alle_innlogginger_avsluttes(klient: TestClient, db, app, amir, logg_inn_som) -> None:
    """FR-4: også innloggingen på en annen enhet er borte."""
    nokkel = logg_inn_som(klient, amir)
    with TestClient(app) as annen:
        logg_inn_som(annen, amir)
        assert annen.get("/profil", follow_redirects=False).status_code == 200
        send(klient)
        assert annen.get("/profil", follow_redirects=False).status_code == 303
    assert antall(db, Sesjon, Sesjon.nokkel == hash_sesjonsnokkel(nokkel)) == 0


# ---------- dobbel innsending, utløpt sesjon og konflikt ----------


def test_dobbel_innsending(klient: TestClient, db, situasjonene, logg_inn_som) -> None:
    """NFR-5: andre innsending har ingen sesjon og får 401-siden. Sluttilstanden er den samme, ingen 500."""
    s = situasjonene
    logg_inn_som(klient, s.amir)
    csrf = CSRF.search(klient.get(STI).text).group(1)
    nokkel = klient.cookies.get(SESJON_COOKIE)
    assert send(klient, csrf=csrf).status_code == 303
    etter_forste = alle_rader(db)
    klient.cookies.set(SESJON_COOKIE, nokkel)  # som nettleseren ved et dobbeltklikk
    andre = send(klient, csrf=csrf)
    assert andre.status_code == 401
    assert "Du må logge inn igjen." in andre.text
    assert alle_rader(db) == etter_forste
    sjekk_fr4(db, s)


def test_alt_slettet_gir_samme_svar(klient: TestClient, db, amir, logg_inn_som, monkeypatch) -> None:
    """Beslutning i spec 4.5: kommer innsendingen etter at kontoen alt er slettet (to samtidige
    forespørsler), får den samme svar som en vellykket sletting."""
    logg_inn_som(klient, amir)

    def alt_slettet(*_a, **_k):
        raise FinnesIkke

    monkeypatch.setattr("app.profil.routes.slett_konto", alt_slettet)
    svar = send(klient)
    assert svar.status_code == 303
    assert svar.headers["location"] == "/logg-inn"
    assert any(c.startswith(f"{SESJON_COOKIE}=") and "Max-Age=0" in c for c in svar.headers.get_list("set-cookie"))
    assert kvittering(klient.get("/logg-inn").text) == "Kontoen din er slettet."


def test_slett_konto_to_ganger_gir_finnes_ikke(db, amir) -> None:
    """AD-8: gravsteinen har `slettet_tidspunkt IS NULL` i `WHERE`, så den andre slettingen får `FinnesIkke`."""
    with db.begin_nested():
        slett_konto(db, amir.id)
    with pytest.raises(FinnesIkke), db.begin_nested():
        slett_konto(db, amir.id)


def test_utlopt_sesjon_sletter_ingenting(klient: TestClient, db, situasjonene, logg_inn_som, sett_na) -> None:
    """AC 2, AD-7: 401-mønsteret fra story 2.6. Passordet blir ikke et skjult felt, så etter innlogging
    på 401-siden mangler det, og ingenting slettes."""
    logg_inn_som(klient, situasjonene.amir)
    csrf = CSRF.search(klient.get(STI).text).group(1)
    sett_na(T0 + timedelta(days=7))
    for_ = alle_rader(db)
    svar = send(klient, csrf=csrf)
    assert svar.status_code == 401
    assert "Du må logge inn igjen." in svar.text
    assert AMIR_PASSORD not in svar.text
    assert alle_rader(db) == for_
    etter_innlogging = logg_inn_pa_401(klient, svar.text, AMIR_EPOST, AMIR_PASSORD)
    assert etter_innlogging.status_code == 422
    assert f'<li><a href="#passord">{SKRIV_PASSORD}</a></li>' in etter_innlogging.text
    db.expire_all()
    assert db.get(Bruker, situasjonene.amir.id).slettet_tidspunkt is None
    assert antall(db, Oppdrag, Oppdrag.oppdragsgiver_id == situasjonene.amir.id) == 5


def test_konflikt_ruller_tilbake(klient: TestClient, db, situasjonene, logg_inn_som, monkeypatch) -> None:
    """Beslutning i spec 4.5: en `Konflikt` midt i slettingen ruller alt tilbake og gir 303 til
    `/profil/slett` med feilmeldingen, uten «Last siden på nytt»."""
    ekte = profil_service.behandle_slettet_konto

    def med_konflikt(db_, bruker_id):
        ekte(db_, bruker_id)
        raise Konflikt(KONFLIKT, "/")

    monkeypatch.setattr(profil_service, "behandle_slettet_konto", med_konflikt)
    logg_inn_som(klient, situasjonene.amir)
    for_ = alle_rader(db)
    svar = send(klient)
    assert svar.status_code == 303
    assert svar.headers["location"] == STI
    assert FEILMELDING_COOKIE in svar.cookies
    assert alle_rader(db) == for_
    side = klient.get(STI)
    assert side.status_code == 200
    assert IKKE_SLETTET in html_lib.unescape(feilmelding(side.text))
    assert "Last siden på nytt" not in side.text


def test_feil_til_slutt_ruller_tilbake_alt(app, db, situasjonene, logg_inn_som, monkeypatch) -> None:
    """AD-8, AD-17: siste steg kaster med vilje etter at hele FR-4-tabellen er utført, og ingen tabell
    er endret (SQLite lokalt, Postgres i CI). Samtalene og meldingene (story 7.1) er med."""
    ekte = profil_service.behandle_slettet_konto

    def kaster_til_slutt(db_, bruker_id):
        ekte(db_, bruker_id)
        raise RuntimeError("feil til slutt med vilje")

    monkeypatch.setattr(profil_service, "behandle_slettet_konto", kaster_til_slutt)
    with TestClient(app, raise_server_exceptions=False) as klient:
        logg_inn_som(klient, situasjonene.amir)
        for_ = alle_rader(db)
        assert len(for_["samtale"]) == 5 and len(for_["melding"]) == 7
        svar = send(klient)
        assert svar.status_code == 500
    assert alle_rader(db) == for_


def test_statusfeil_blir_konflikt(db, amir, kari, lag_oppdrag, monkeypatch) -> None:
    """`FinnesIkke` fra en statusendring betyr at noen endret oppdraget samtidig, og blir `Konflikt`."""
    lag_oppdrag(oppdragsgiver=kari, status="hjelper_valgt", valgt_hjelper_id=amir.id)

    def endret(*_a, **_k):
        raise FinnesIkke

    monkeypatch.setattr(oppdrag_service, "endre_status", endret)
    with pytest.raises(Konflikt), db.begin_nested():
        behandle_slettet_konto(db, amir.id)


def test_tidligere_hjelper_slettet_for_kari_som_trakk_seg(db, amir, kari, ola, lag_oppdrag) -> None:
    """FR-18: Olas hjelper-fane er upåvirket av en rad med `slettet` fra en annen bruker på samme oppdrag."""
    oppdrag = lag_oppdrag(oppdragsgiver=kari, status="hjelper_valgt", valgt_hjelper_id=amir.id)
    lag_tidligere(db, oppdrag, ola, "trakk_seg")
    with db.begin_nested():
        slett_konto(db, amir.id)
    assert [(r.id, r.situasjon) for r in hjelper_med(db, ola.id)] == [(oppdrag.id, "Du trakk deg")]


def test_endret_status_mellom_lesing_og_update_gir_konflikt(db, amir, ola, lag_oppdrag, lag_interesse) -> None:
    """AD-2: velges en hjelper på et av Amirs Åpne oppdrag mellom lesingen og `UPDATE oppdrag`, endres
    ikke alle radene, og det gir `Konflikt`. Oppdraget og interessene står."""
    apen = lag_oppdrag(oppdragsgiver=amir)
    lag_interesse(apen, bruker=ola)
    apen_id = apen.id
    endret = []

    def velg_hjelper_forst(tilstand) -> None:
        if tilstand.is_update and not endret:
            endret.append(True)
            tilstand.session.execute(
                update(Oppdrag).where(Oppdrag.id == apen_id).values(status="hjelper_valgt", valgt_hjelper_id=ola.id)
            )

    event.listen(db, "do_orm_execute", velg_hjelper_forst)
    try:
        with pytest.raises(Konflikt), db.begin_nested():
            behandle_slettet_konto(db, amir.id)
    finally:
        event.remove(db, "do_orm_execute", velg_hjelper_forst)
    assert endret
    assert antall(db, Oppdrag, Oppdrag.id == apen_id) == 1
    assert antall(db, Interesse, Interesse.oppdrag_id == apen_id) == 1


def test_oppdrag_igjen_etter_behandlingen_gir_konflikt(db, amir, lag_oppdrag, monkeypatch) -> None:
    """Et eget Åpent oppdrag som er igjen etter behandlingen (endret av en samtidig forespørsel etter
    lesingene), gir `Konflikt`, så gravsteinen aldri eier et Åpent oppdrag."""
    apen_id = lag_oppdrag(oppdragsgiver=amir).id
    monkeypatch.setattr(oppdrag_service, "_slett_egne_apne_og_avbrutte", lambda *_a: None)
    with pytest.raises(Konflikt), db.begin_nested():
        behandle_slettet_konto(db, amir.id)
    assert antall(db, Oppdrag, Oppdrag.id == apen_id) == 1
