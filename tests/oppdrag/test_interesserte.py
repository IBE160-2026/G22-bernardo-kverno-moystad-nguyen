"""Se de interesserte over HTTP: radene i I/O-matrisen i spec 3.2.

FR-6, FR-9, FR-13, FR-14, FR-18, NFR-12, AD-3, AD-8, AD-16, UX-DR7, UX-DR9, UX-DR21. Klokka står
fast på tirsdag 24.11.2026 kl. 13:00 norsk tid, og databasen har eksempeldataene fra seed. Kari
eier «Måke snø i innkjørselen» (Nora 20 timer siden med melding, Jonas 3 timer siden), «Raking av
løv i hagen» (endret for 12 timer siden; Ola før endringen, Jonas etter), «Hjelp med nytt
nettbrett» (ingen), «Bære ved opp til tredje etasje» (utgått, Ola) og «Lufte hunden mens jeg er
bortreist» (avbrutt, Ola). Nora har ett fullført oppdrag som hjelper («Bytte lyspære i taket»).
"""

from __future__ import annotations

import html as html_lib
import re
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app import seed

from ..core.test_render import les_side
from .test_interesse import meld, trekk
from .test_mine_oppdrag import rader as lagt_ut_rader
from .test_redigere import hent_testbruker, lagre, oppdrag_med_tittel

T0 = datetime(2026, 11, 24, 12, 0, tzinfo=timezone.utc)
MAKE = "Måke snø i innkjørselen"
RAKING = "Raking av løv i hagen"
NETTBRETT = "Hjelp med nytt nettbrett"
BAERE = "Bære ved opp til tredje etasje"
LUFTE = "Lufte hunden mens jeg er bortreist"
LYSPAERE = "Bytte lyspære i taket"
NORAS_MELDING = "Jeg bor i nabogata og kan komme før jobb."
OLAS_MELDING = "Jeg kan komme lørdag formiddag og har med egen rive."
TOM = "Ingen har meldt interesse ennå. Oppdraget vises for alle som ser på 0571 Oslo."
ENDRET = "Oppdraget er endret etter at du meldte interesse"
MELDT_FOR = "Meldt før endring"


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


def detaljer(klient: TestClient, db: Session, tittel: str) -> str:
    svar = klient.get(f"/oppdrag/{oppdrag_med_tittel(db, tittel).id}")
    assert svar.status_code == 200
    return svar.text


def seksjon(html: str) -> str | None:
    treff = re.search(r'<section class="interesserte" aria-labelledby="([^"]+)">(.*?)</section>', html, re.S)
    if treff is None:
        return None
    assert re.search(rf'<h2 class="interesserte__overskrift" id="{treff.group(1)}">', treff.group(2))
    return treff.group(2)


def interesserte_rader(html: str) -> list[dict]:
    """Radene i lista: navn, id, merkelapp, erfaring, melding og «Se profil»."""
    del_ = seksjon(html)
    assert del_ is not None, "Mangler lista over interesserte"
    ut = []
    for blokk in re.findall(r'<li class="listerad interessert">(.*?)</li>', del_, re.S):
        navn = re.search(r'<h3 class="listerad__tittel interessert__navn" id="([^"]+)">([^<]*)</h3>', blokk)
        erfaring = re.search(r'<p class="brukerkort__erfaring">([^<]*)</p>', blokk)
        melding = re.search(r'<p class="interessert__melding">([^<]*)</p>', blokk)
        profil = re.search(r'<a class="tekstknapp" href="([^"]+)" aria-describedby="([^"]+)">Se profil</a>', blokk)
        ut.append({
            "id": navn.group(1),
            "navn": html_lib.unescape(navn.group(2)),
            "meldt_for": f'<span>{MELDT_FOR}</span>' in blokk,
            "erfaring": html_lib.unescape(erfaring.group(1)) if erfaring else None,
            "melding": html_lib.unescape(melding.group(1)) if melding else None,
            "profil": (profil.group(1), profil.group(2)) if profil else None,
            "blokk": blokk,
        })
    return ut


def overskrift(html: str) -> str:
    return re.search(r'<h2 class="interesserte__overskrift" id="[^"]+">([^<]*)</h2>', html).group(1)


# ---------- lista (FR-14, UX-DR7, UX-DR9) ----------


def test_lista_pa_make_sno(som, db: Session) -> None:
    """FR-14, AD-16, UX-DR7, UX-DR9, akseptansekriterium 1 og 2: `<section aria-labelledby>` med `h2`
    «2 har meldt interesse» etter handlingene. Nora først med erfaring, meldingen i «…» og «Se profil»
    med `aria-describedby` til `h3`-en, så Jonas uten meldingslinje. Raden er ingen lenke og har ingen pil."""
    html = detaljer(som("kari"), db, MAKE)
    assert overskrift(html) == "2 har meldt interesse"
    assert html.index("Avbryt oppdrag</a>") < html.index('<section class="interesserte"')
    nora, jonas = hent_testbruker(db, "nora"), hent_testbruker(db, "jonas")
    rader = interesserte_rader(html)
    assert [(r["navn"], r["erfaring"], r["melding"], r["meldt_for"]) for r in rader] == [
        ("Nora Berg", "1 fullført oppdrag · Ingen vurderinger ennå", f"«{NORAS_MELDING}»", False),
        ("Jonas Dahl", "Ingen fullførte oppdrag ennå · Ingen vurderinger ennå", None, False),
    ]
    for rad, bruker in zip(rader, (nora, jonas)):
        assert rad["id"] == f"interessert-{bruker.id}-navn"
        assert html.count(f'id="{rad["id"]}"') == 1
        assert rad["profil"] == (f"/profil/{bruker.id}", rad["id"])
        assert "listerad__pil" not in rad["blokk"] and "listerad__lenke" not in rad["blokk"]
        hoved, _, handlinger = rad["blokk"].partition('<div class="listerad__handlinger">')
        assert "Se profil" not in hoved and "Se profil" in handlinger
    # Overskriftene: h2 for lista og h3 for hvert navn (skjermleser hopper mellom dem).
    nivaer = [(t, a.get("id")) for t, a in les_side(html).tagger if t in ("h2", "h3")]
    assert ("h2", "interesserte-overskrift") in nivaer
    assert [i for t, i in nivaer if t == "h3"] == [r["id"] for r in rader]
    # Oppdragsgiverblokken og interesseblokken fra 3.1 er ikke på eget oppdrag.
    assert "Lagt ut av" not in html and "Meld interesse" not in html and "Trekk interessen" not in html
    assert html.count("autofocus") == 0


def test_se_profil_gar_til_profilen(som, db: Session) -> None:
    """Akseptansekriterium 1: Kari åpner «Måke snø» fra «Mine oppdrag», og «Se profil» for Nora gir
    profilen hennes."""
    klient = som("kari")
    rad = next(r for r in lagt_ut_rader(klient.get("/mine-oppdrag").text) if r["tittel"] == MAKE)
    html = klient.get(rad["href"]).text
    href, _ = interesserte_rader(html)[0]["profil"]
    profil = klient.get(href)
    assert profil.status_code == 200
    assert "<h1>Nora Berg</h1>" in profil.text


def test_meldt_for_endring_pa_raking(som, db: Session) -> None:
    """FR-6, FR-14, AD-3: Ola meldte interesse før endringen og har den nøytrale merkelappen etter navnet,
    ikke et handlingsmerke. Jonas meldte etter og har den ikke."""
    html = detaljer(som("kari"), db, RAKING)
    assert overskrift(html) == "2 har meldt interesse"
    rader = interesserte_rader(html)
    assert [(r["navn"], r["meldt_for"], r["melding"]) for r in rader] == [
        ("Ola Hansen", True, f"«{OLAS_MELDING}»"), ("Jonas Dahl", False, None),
    ]
    ola = rader[0]["blokk"]
    assert '<span class="merkelapp">' in ola and "handlingsmerke" not in ola and "Må gjøres" not in ola
    assert ola.index("interessert__navn") < ola.index("merkelapp") < ola.index("brukerkort__erfaring")
    assert ENDRET not in html


def test_tomtilstand_uten_interesserte(som, db: Session) -> None:
    """FR-14, UX-DR21: ingen `h2` («0 har meldt interesse» finnes ikke) og ingen liste, bare
    tomtilstanden med postnummer og poststed, etter handlingene."""
    html = detaljer(som("kari"), db, NETTBRETT)
    assert seksjon(html) is None
    assert "har meldt interesse</h2>" not in html and "0 har meldt interesse" not in html
    assert re.search(rf'<div class="tomtilstand interesserte__tom">.*?<p>{TOM}</p>', html, re.S)
    assert html.index("Avbryt oppdrag</a>") < html.index(TOM)
    assert "interessert__navn" not in html


def test_passert_viser_lista_og_snarveiene(som, db: Session) -> None:
    """FR-8, FR-14 (Beslutninger): lista vises også etter tidspunktet, med merket og snarveiene fra 2.5."""
    html = detaljer(som("kari"), db, BAERE)
    assert overskrift(html) == "1 har meldt interesse"
    assert [r["navn"] for r in interesserte_rader(html)] == ["Ola Hansen"]
    assert "Må gjøres: </span>Tidspunktet er passert" in html
    assert "Endre tidspunkt</a>" in html and "Avbryt oppdrag</a>" in html
    # Story 3.3: ingen «Velg …»-knapp etter tidspunktet, men teksten én gang (test_velge.py).
    assert "knapp--sekundar" not in seksjon(html) and "velg-dialog" not in html


def test_ingen_tomtilstand_nar_passert_uten_interesserte(som, db: Session, lag_oppdrag) -> None:
    """FR-8, FR-14: et utgått åpent oppdrag vises ikke for andre, så tomtilstanden («vises for alle …»)
    ville vært usann. Verken lista eller tomtilstanden står; merket og snarveiene forklarer resten."""
    utgatt = lag_oppdrag(oppdragsgiver=hent_testbruker(db, "kari"), tidspunkt=T0 - timedelta(hours=1),
                         tittel="Utgått uten interesserte")
    html = som("kari").get(f"/oppdrag/{utgatt.id}").text
    assert seksjon(html) is None
    assert "Ingen har meldt interesse ennå" not in html and "interesserte__tom" not in html
    assert "Må gjøres: </span>Tidspunktet er passert" in html and "Endre tidspunkt</a>" in html


@pytest.mark.parametrize("tittel", [LUFTE, LYSPAERE])
def test_ingen_liste_nar_ikke_apen(som, db: Session, tittel: str) -> None:
    """FR-14 (Beslutninger): ved Avbrutt og Utført står verken lista eller tomtilstanden."""
    html = detaljer(som("kari"), db, tittel)
    assert seksjon(html) is None
    assert "har meldt interesse" not in html and TOM not in html
    assert "interessert__navn" not in html and "Ola Hansen" not in html


@pytest.mark.parametrize(("navn", "tittel", "andre"), [
    ("ola", RAKING, ["Jonas Dahl"]),
    ("amir", MAKE, ["Nora Berg", "Jonas Dahl", NORAS_MELDING]),
    ("jonas", MAKE, ["Nora Berg", NORAS_MELDING]),
])
def test_andre_ser_ingen_liste(som, db: Session, navn: str, tittel: str, andre: list[str]) -> None:
    """FR-9, FR-14: bare oppdragsgiveren ser lista. Andre ser verken seksjonen eller andres navn og
    meldinger, og interesseblokken fra 3.1 står som før."""
    html = detaljer(som(navn), db, tittel)
    assert seksjon(html) is None and "har meldt interesse</h2>" not in html
    for tekst in andre:
        assert tekst not in html, tekst
    assert "Lagt ut av Kari Nordmann" in html
    assert 'class="interesse"' in html


# ---------- tekst, slettet bruker og personopplysninger (NFR-12, AD-8, AD-16) ----------


def test_melding_vises_som_tekst(som, db: Session, lag_interesse) -> None:
    """NFR-12, AD-11: `<script>` i meldingen står escapet i raden."""
    skadelig = "<script>alert(1)</script>"
    lag_interesse(oppdrag_med_tittel(db, NETTBRETT), bruker=hent_testbruker(db, "amir"), melding=skadelig)
    html = detaljer(som("kari"), db, NETTBRETT)
    assert skadelig not in html
    assert '<p class="interessert__melding">«&lt;script&gt;alert(1)&lt;/script&gt;»</p>' in html
    assert overskrift(html) == "1 har meldt interesse"


def test_slettet_interessert(som, db: Session) -> None:
    """AD-8, FR-14: en slettet interessert vises som «Slettet bruker» uten erfaring og uten «Se profil».
    Meldingen står. Den andre raden er uendret."""
    nora = hent_testbruker(db, "nora")
    nora.slettet_tidspunkt = T0
    db.commit()
    rader = interesserte_rader(detaljer(som("kari"), db, MAKE))
    assert [(r["navn"], r["erfaring"], r["melding"], r["profil"] is None) for r in rader] == [
        ("Slettet bruker", None, f"«{NORAS_MELDING}»", True),
        ("Jonas Dahl", "Ingen fullførte oppdrag ennå · Ingen vurderinger ennå", None, False),
    ]
    assert "listerad__handlinger" not in rader[0]["blokk"]
    assert "Nora Berg" not in rader[0]["blokk"]


def test_ingen_personopplysninger(som, db: Session) -> None:
    """FR-16, AD-16: ingen telefon, e-post eller fødselsdato i detaljene med lista eller i «Mine oppdrag»."""
    klient = som("kari")
    for sti in (f"/oppdrag/{oppdrag_med_tittel(db, MAKE).id}", f"/oppdrag/{oppdrag_med_tittel(db, RAKING).id}",
                "/mine-oppdrag"):
        html = klient.get(sti).text
        for testbruker in seed.TESTBRUKERE:
            assert testbruker.telefon not in html, sti
            assert testbruker.epost not in html, sti
            assert testbruker.fodselsdato.strftime("%d.%m.%Y") not in html, sti
            assert testbruker.fodselsdato.isoformat() not in html, sti


# ---------- radene i «Mine oppdrag» (FR-18, UX-DR9) ----------


def test_antallet_i_radene(som, db: Session) -> None:
    """FR-18, UX-DR9: åpne oppdrag har linja etter tidspunktet, og lenken viser til den. Avbrutt og
    Utført har ingen linje."""
    html = som("kari").get("/mine-oppdrag").text
    funnet = lagt_ut_rader(html)
    linjer = {}
    for rad in funnet:
        oppdrag_id = rad["href"].rsplit("/", 1)[1]
        treff = re.search(rf'<span id="rad-{oppdrag_id}-interesse">([^<]*)</span>', rad["blokk"])
        linjer[rad["tittel"]] = treff.group(1) if treff else None
        if treff:
            assert rad["beskrevet_av"] == f"rad-{oppdrag_id}-merker rad-{oppdrag_id}-tid rad-{oppdrag_id}-interesse"
            assert rad["blokk"].index(f'id="rad-{oppdrag_id}-tid"') < rad["blokk"].index(treff.group(0))
            assert '<p class="listerad__fakta listerad__fakta--interesse">' in rad["blokk"]
        elif rad["tittel"] == LYSPAERE:
            # Story 3.3: «Hjelper: Nora Berg» på det utførte (test_velge.py).
            assert rad["beskrevet_av"] == f"rad-{oppdrag_id}-merker rad-{oppdrag_id}-tid rad-{oppdrag_id}-hjelper"
        else:
            assert rad["beskrevet_av"] == f"rad-{oppdrag_id}-merker rad-{oppdrag_id}-tid"
    assert linjer == {
        LYSPAERE: None,
        BAERE: "1 har meldt interesse",
        MAKE: "2 har meldt interesse",
        RAKING: "2 har meldt interesse",
        NETTBRETT: "Ingen har meldt interesse ennå",
        LUFTE: None,
    }
    # Fra story 3.5: gruppene i rekkefølge, og «Velg hjelper» på de to åpne med interesserte (FR-18).
    assert [(r["tittel"], r["merker"]) for r in funnet] == [
        (BAERE, ["Tidspunktet er passert"]),
        (MAKE, ["Velg hjelper"]),
        (RAKING, ["Velg hjelper"]),
        (NETTBRETT, []),
        (LUFTE, []),
        (LYSPAERE, []),
    ]


def test_ingen_linje_pa_utgatt_rad_uten_interesserte(som, db: Session, lag_oppdrag) -> None:
    """FR-8, FR-18: en åpen rad med «Tidspunktet er passert» og 0 interesserte har ingen linje, og lenken
    viser ikke til en id som ikke finnes. «Bære ved» (passert, 1 interessert) har fortsatt linja."""
    utgatt = lag_oppdrag(oppdragsgiver=hent_testbruker(db, "kari"), tidspunkt=T0 - timedelta(hours=1),
                         tittel="Utgått uten interesserte")
    html = som("kari").get("/mine-oppdrag").text
    funnet = {r["tittel"]: r for r in lagt_ut_rader(html)}
    rad = funnet["Utgått uten interesserte"]
    assert rad["merker"] == ["Tidspunktet er passert"]
    assert rad["beskrevet_av"] == f"rad-{utgatt.id}-merker rad-{utgatt.id}-tid"
    assert f'id="rad-{utgatt.id}-interesse"' not in html
    assert "listerad__fakta--interesse" not in rad["blokk"] and "har meldt interesse" not in rad["blokk"]
    assert "1 har meldt interesse" in funnet[BAERE]["blokk"]


# ---------- merket hos den interesserte (FR-6, FR-18) ----------


def test_merket_i_hjelper_fanen(som, db: Session) -> None:
    """FR-6, FR-18: «Raking» (Venter på svar) har handlingsmerket med skjult «Må gjøres: » etter
    situasjonen. «Bære ved» (passert) og «Lufte hunden» (avbrutt) har det ikke, selv om de endres."""
    for tittel in (BAERE, LUFTE):
        oppdrag = oppdrag_med_tittel(db, tittel)
        oppdrag.vesentlig_endret = T0
    db.commit()
    html = som("ola").get("/mine-oppdrag?fane=hjelper").text
    blokker = dict(
        (html_lib.unescape(t), b) for b, t in
        ((b, re.search(r'id="rad-\d+-tittel">(?:<a [^>]*>)?([^<]*)<', b).group(1))
         for b in re.findall(r'<li class="listerad[^"]*">(.*?)</li>', html, re.S))
    )
    assert set(blokker) == {RAKING, BAERE, LUFTE}
    raking = blokker[RAKING]
    assert (
        f'<span><span class="skjult-tekst">Må gjøres: </span>{ENDRET}<span class="skjult-tekst">.</span></span>'
    ) in raking
    assert raking.index('class="situasjon"') < raking.index("handlingsmerke")
    merkelinje = re.search(r'<div class="merkelinje" id="([^"]+)">(.*?)</div>', raking, re.S)
    assert ENDRET in merkelinje.group(2)
    assert f'aria-describedby="{merkelinje.group(1)} ' in raking
    assert ENDRET not in blokker[BAERE] and ENDRET not in blokker[LUFTE]


def test_merket_i_detaljene(som, db: Session) -> None:
    """FR-6: Ola på «Raking»: «Du har meldt interesse. …», så merket, så «Trekk interessen». Jonas meldte
    etter endringen og ser ikke merket."""
    html = detaljer(som("ola"), db, RAKING)
    tekst = html.index("Du har meldt interesse.")
    merke = html.index(f"Må gjøres: </span>{ENDRET}")
    knapp = html.index(">Trekk interessen</button>")
    assert tekst < merke < knapp
    assert '<p class="interesse__merke">' in html
    html = detaljer(som("jonas"), db, RAKING)
    assert "Du har meldt interesse." in html and ENDRET not in html


def test_merket_forsvinner_etter_trekk_og_ny_melding(som, db: Session) -> None:
    """FR-13, FR-6: ny `opprettet` er etter `vesentlig_endret`, så merket er borte i detaljene og i fanen."""
    raking = oppdrag_med_tittel(db, RAKING)
    klient = som("ola")
    assert trekk(klient, raking.id).status_code == 303
    assert meld(klient, raking.id, "Igjen").status_code == 303
    assert ENDRET not in detaljer(klient, db, RAKING)
    assert ENDRET not in klient.get("/mine-oppdrag?fane=hjelper").text
    rader = interesserte_rader(detaljer(som("kari"), db, RAKING))
    assert [(r["navn"], r["meldt_for"]) for r in rader] == [("Jonas Dahl", False), ("Ola Hansen", False)]


def test_endret_tidspunkt_merker_begge(som, db: Session) -> None:
    """Akseptansekriterium 3, FR-6: Kari endrer tidspunktet på «Måke snø». Både Nora og Jonas får «Meldt
    før endring», og Nora ser merket i hjelper-fanen."""
    make = oppdrag_med_tittel(db, MAKE)
    klient = som("kari")
    assert lagre(klient, make.id, dato="26.11.2026").status_code == 303
    rader = interesserte_rader(detaljer(klient, db, MAKE))
    assert [(r["navn"], r["meldt_for"]) for r in rader] == [("Nora Berg", True), ("Jonas Dahl", True)]
    html = som("nora").get("/mine-oppdrag?fane=hjelper").text
    assert f"Må gjøres: </span>{ENDRET}" in html


def test_endret_tittel_merker_ingen(som, db: Session) -> None:
    """FR-6, AD-3: bare tidspunkt, godtgjørelse og postnummer er vesentlige. En ny tittel gir ingen merker."""
    make = oppdrag_med_tittel(db, MAKE)
    klient = som("kari")
    assert lagre(klient, make.id, tittel="Måke snø i innkjørselen og trappa").status_code == 303
    rader = interesserte_rader(klient.get(f"/oppdrag/{make.id}").text)
    assert [r["meldt_for"] for r in rader] == [False, False]
