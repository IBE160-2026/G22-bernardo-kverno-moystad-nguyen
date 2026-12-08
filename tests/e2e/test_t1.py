"""T1: universell utforming i ekte nettleser (SM-5, NFR-6, NFR-7, UX-DR5, UX-DR31).

Hver side og tilstand fra Epic 1 og story 2.1–2.5 sjekkes
- med axe ved 360 og 1280 px: ingen brudd med `impact` «serious» eller «critical»,
- for vannrett rulling ved 320 px: `scrollWidth <= clientWidth` på `<html>`.

«Nytt oppdrag» står i to steg under 768 px og på én skjerm fra 768 px (story 2.2).
Ved 320 og 360 px sjekkes derfor steg 1, steg 2 og feil i begge steg, og en egen
test sjekker én skjerm ved 768 px (nettbrett, EXPERIENCE.md § T1).

Story 2.5 la til redigering, «Endre tidspunkt», detaljene for et utgått oppdrag,
bekreftelsesdialogen (åpen, fra detaljene og fra raden), bekreftelsessiden uten JS,
kvitteringen etter avbrudd og feilmeldingen etter en konflikt.

Story 2.7 la til oversikten og detaljene med bilde, «Nytt oppdrag» med bildefeil og
med beholdt bilde, og redigering av et oppdrag med bilde (FR-27, UX-DR33).

Story 2.6 la til 401-siden med skjemaet fra «Nytt oppdrag», etter feil passord og med et
nytt bilde (AD-7). «401» utløses nå av bekreftelsessiden for avbrudd, fordi `/logg-ut`
er offentlig.

Story 3.1 la til skjemaet «Melding til …» med feil, «Du har meldt interesse. …», detaljene
for et utgått oppdrag med interesse, kvitteringen etter «Trekk interessen» og fanen «Oppdrag
jeg hjelper med», med situasjoner og tom (FR-12, FR-13, FR-18, UX-DR23). Skjemaet uten feil
dekkes av «oppdrag-detaljer-andre».

Story 3.2 la til lista over interesserte (med og uten «Meldt før endring») og merket «Oppdraget
er endret etter at du meldte interesse» i detaljene (FR-6, FR-14). Tomtilstanden dekkes av
«oppdrag-detaljer», antallet i radene av «mine-oppdrag» og merket i fanen av
«mine-oppdrag-hjelper».

Story 3.3 la til bekreftelsessiden og dialogen «Velge Jonas Dahl?», detaljene med kvitteringen og
telefonboksen hos oppdragsgiveren og hos valgt hjelper, detaljene for et utgått oppdrag med
interesserte og «Velg et nytt tidspunkt for å kunne velge hjelper.», og «Mine oppdrag» med «Du er
valgt», «Utført», «Ikke valgt» og «Hjelper: Jonas Dahl» (FR-15, FR-16, FR-18).

Story 3.4 la til bekreftelsessiden og dialogen «Fjerne Jonas Dahl som hjelper på «…»?», kvitteringen
etter fjerningen, bekreftelsessiden og dialogen «Trekke deg fra «…»?» og kvitteringen etter at Jonas trakk seg, detaljene
med «Du er ikke lenger valgt til dette oppdraget» (Sofie) og hjelper-fanen med «Du trakk deg» (Jonas)
(FR-12, FR-17, FR-18).

Story 3.5 la til gruppene «Trenger handling», «Pågår» og «Ferdige» som h2 i «mine-oppdrag» (Kari, tre
grupper) og «mine-oppdrag-hjelper» (Ola, to grupper), tallet 3 og 1 i menyen, og «Mine oppdrag» hos
Nora med «Hjelperen trakk seg» (FR-18, NFR-11, UX-DR23). De tomme fanene har ingen grupper.

Story 4.1 la til detaljene med «Er jobben gjort?» og «Marker som utført» hos oppdragsgiveren (Sofie) og hos
valgt hjelper (Jonas), datoteksten «Du kan markere oppdraget som utført fra …» (Jonas på «Sette sammen
bokhylle»), bekreftelsessiden og dialogen «Marker som utført?», og kvitteringen etter markeringen (FR-18,
FR-19).

Story 4.4 la til «Rediger profil», samme side med feil i alle tre feltene og profilen med
kvitteringen «Profilen er oppdatert.» (FR-22). «Rediger profil» på egen profil er nå en lenke.

Story 4.5 la til «Slett konto» (fra lenken nederst på profilen), samme side etter feil passord,
innloggingssiden med kvitteringen «Kontoen din er slettet.» og profilen til en slettet bruker (410)
(FR-4).

Story 7.1 la til «Meldinger» med samtaler og miniatyr (Kari) og tom (Amir), samtalen der det kan
skrives (Kari og Nora på «Måke snø i innkjørselen»), samtalen etter «Send» med fokus på den nye meldingen,
samtalen med feil ved tom melding, samtalen der det ikke kan skrives (Sofie på «Sette sammen bokhylle»),
og detaljene med «Skriv til …» ved hver interessert (FR-28, FR-29, UX-DR34, UX-DR35). Menyen har nå fire
valg på alle sider.

Story 7.2 la til «Meldinger» med uleste (Kari: linja «Du har 2 uleste meldinger.» og «2 nye meldinger»),
«Ny» på de uleste i samtalen, og menyen med tall ved både «Mine oppdrag» og «Meldinger», også i bunnmenyen
ved 320 px (FR-29, NFR-11). Tallet ved «Mine oppdrag» finnes med `MINE_OPPDRAG_TALL`.

Ingen regler slås av, og ingen side utelates. Senere stories legger sine nye
sider og tilstander inn i `SIDER` (Definition of Done).
"""

from __future__ import annotations

from collections.abc import Callable

import re

import pytest
from axe_playwright_python.base import AXE_FILE_PATH
from axe_playwright_python.sync_playwright import Axe
from playwright.sync_api import Page, expect

from tests import bilder

from app.seed import TESTBRUKERE

from .conftest import AMIR, OLA, fyll_ut_nytt_oppdrag, fyll_ut_steg_1, trykk_neste_hvis_synlig

pytestmark = pytest.mark.e2e

ALVORLIGE = frozenset({"serious", "critical"})
BREDDER_AXE = (360, 1280)
HOYDE = 800

# axe.min.js leses som UTF-8 (biblioteket bruker ellers systemets tegnsett på Windows).
axe = Axe.from_file(AXE_FILE_PATH)


# ---------- sidene og tilstandene ----------
# Hver funksjon får `page` og hjelperne og ender på siden som skal sjekkes.


def logg_inn_tom(page: Page, h: dict) -> None:
    page.goto("/logg-inn")
    expect(page.get_by_role("heading", level=1)).to_have_text("Logg inn")


def logg_inn_tom_innsending(page: Page, h: dict) -> None:
    page.goto("/logg-inn")
    page.get_by_role("button", name="Logg inn").click()
    expect(page.locator("#feiloppsummering")).to_be_visible()


def logg_inn_logget_ut(page: Page, h: dict) -> None:
    h["logg_inn_som_kari"](page)
    page.goto("/profil")
    page.get_by_role("button", name="Logg ut").click()
    expect(page.locator("#kvittering")).to_contain_text("Du er logget ut.")


def registrer_tom(page: Page, h: dict) -> None:
    page.goto("/registrer")
    expect(page.get_by_role("heading", level=1)).to_have_text("Registrering")


def registrer_tom_innsending(page: Page, h: dict) -> None:
    page.goto("/registrer")
    page.get_by_role("button", name="Opprett konto").click()
    expect(page.locator("#feiloppsummering")).to_be_visible()


def oversikt(page: Page, h: dict) -> None:
    """Ola i 0571 med fire kort (story 2.3). To av dem har bilde (story 2.7)."""
    h["logg_inn_som"](page, OLA)
    expect(page.locator("#antallslinje")).to_have_text("4 ledige oppdrag i 0571 Oslo")


def oversikt_kategori(page: Page, h: dict) -> None:
    """Ola velger «Hage»: ett kort, og fokus på den valgte lenken."""
    h["logg_inn_som"](page, OLA)
    page.get_by_role("link", name="Hage", exact=True).click()
    expect(page.locator("#antallslinje")).to_have_text("1 ledig oppdrag i Hage i 0571 Oslo")


def oversikt_tom_kategori(page: Page, h: dict) -> None:
    """Kari med «Hage»: hennes eget hageoppdrag vises ikke, så lista er tom."""
    h["logg_inn_som_kari"](page)
    page.goto("/?kategori=hage")
    expect(page.get_by_role("link", name="Vis alle kategorier")).to_be_visible()


def oversikt_tom(page: Page, h: dict) -> None:
    """Et postnummer uten oppdrag, med «Alle» valgt."""
    h["logg_inn_som"](page, OLA)
    page.goto("/?postnummer=0150")
    expect(page.get_by_role("link", name="Velg et annet postnummer")).to_be_visible()


def oversikt_postnummer_feil(page: Page, h: dict) -> None:
    """Ukjent postnummer: feilen ved feltet, og lista står uendret."""
    h["logg_inn_som"](page, OLA)
    page.get_by_label("Postnummer").fill("9999")
    page.get_by_label("Postnummer").press("Enter")
    expect(page.locator("#postnummer-feil")).to_have_text("Finner ikke postnummeret. Sjekk at det har fire siffer.")


def oppdrag_detaljer_andre(page: Page, h: dict) -> None:
    """Ola åpner Noras oppdrag fra kortet: oppdragsgiverblokken «Lagt ut av Nora Berg»."""
    h["logg_inn_som"](page, OLA)
    page.get_by_role("link", name="Mate katten i helgen").click()
    expect(page.get_by_role("heading", level=2, name="Lagt ut av Nora Berg")).to_be_visible()


# Tallet ved «Mine oppdrag». Kari og Ola har også tallet for uleste ved «Meldinger» (story 7.2).
MINE_OPPDRAG_TALL = "a[href='/mine-oppdrag'] .menytall"


def mine_oppdrag(page: Page, h: dict) -> None:
    """Kari med seks lenkerader i tre grupper (story 3.5): «Trenger handling» med «Tidspunktet er
    passert» og to «Velg hjelper», «Pågår» og «Ferdige», tallet 3 i menyen, og antallet interesserte
    på de fire åpne (story 3.2)."""
    h["logg_inn_som_kari"](page)
    page.goto("/mine-oppdrag")
    expect(page.get_by_role("heading", level=1)).to_have_text("Mine oppdrag")
    expect(page.get_by_role("heading", level=2)).to_have_text(["Trenger handling", "Pågår", "Ferdige"])
    expect(page.locator(".listerad")).to_have_count(6)
    expect(page.locator(".listerad__fakta--interesse")).to_have_count(4)
    expect(page.locator(".handlingsmerke")).to_contain_text(["Tidspunktet er passert", "Velg hjelper", "Velg hjelper"])
    expect(page.locator(f"{MINE_OPPDRAG_TALL}:visible")).to_have_text("3")


def min_profil(page: Page, h: dict) -> None:
    h["logg_inn_som_kari"](page)
    page.goto("/profil")
    expect(page.get_by_role("button", name="Logg ut")).to_be_visible()
    expect(page.get_by_role("link", name="Rediger profil")).to_have_attribute("href", "/profil/rediger")
    expect(page.get_by_text("4,0 av 5, 1 vurdering", exact=True)).to_be_visible()


def andres_profil(page: Page, h: dict) -> None:
    h["logg_inn_som_kari"](page)
    page.goto(f"/profil/{h['bruker_id']('ola@eksempel.no')}")
    expect(page.get_by_role("heading", level=1)).to_have_text("Ola Hansen")
    expect(page.get_by_text("Ingen vurderinger ennå", exact=True)).to_be_visible()
    expect(page.get_by_text("Ingen fullførte oppdrag ennå", exact=True)).to_be_visible()


def profil_med_erfaring(page: Page, h: dict) -> None:
    min_profil(page, h)
    page.get_by_role("link", name="Nora Berg", exact=True).click()
    expect(page.get_by_role("heading", level=1)).to_have_text("Nora Berg")
    expect(page.get_by_text("5,0 av 5, 1 vurdering", exact=True)).to_be_visible()
    expect(page.get_by_text("Nora kom presis og byttet lyspæren.")).to_be_visible()
    expect(page.get_by_text("Annet (1)", exact=True)).to_be_visible()


def fant_ikke_siden(page: Page, h: dict) -> None:
    h["logg_inn_som_kari"](page)
    svar = page.goto("/finnes-ikke")
    assert svar is not None and svar.status == 404
    expect(page.get_by_role("heading", level=1)).to_have_text("Fant ikke siden")


def logg_inn_igjen_401(page: Page, h: dict) -> None:
    """Sesjonscookien forsvinner mens bekreftelsessiden for avbrudd er åpen, og «Ja, avbryt
    oppdraget» gir 401-siden (story 2.6: `/logg-ut` er offentlig og gir ikke lenger 401)."""
    _kari_detaljer(page, h, MAKE)
    page.goto(page.get_by_role("link", name="Avbryt oppdrag").get_attribute("href"))
    page.context.clear_cookies(name="sesjon")
    page.get_by_role("button", name="Ja, avbryt oppdraget").click()
    expect(page.get_by_role("heading", level=1)).to_have_text("Du må logge inn igjen.")


def nytt_oppdrag(page: Page, h: dict) -> None:
    """Steg 1 under 768 px, én skjerm fra 768 px."""
    h["logg_inn_som_kari"](page)
    page.get_by_role("link", name="Legg ut oppdrag").click()
    expect(page.get_by_role("heading", level=1)).to_have_text(re.compile(r"^Nytt oppdrag( 1 av 2)?$"))


def nytt_oppdrag_steg_2(page: Page, h: dict) -> None:
    """Steg 2 etter «Neste», med forhåndsvisningen utfylt fra steg 1 (én skjerm fra 768 px)."""
    h["logg_inn_som_kari"](page)
    fyll_ut_steg_1(page)
    trykk_neste_hvis_synlig(page)
    expect(page.get_by_role("button", name="Publiser")).to_be_visible()


def nytt_oppdrag_feil(page: Page, h: dict) -> None:
    """Feil i begge steg: tittelen `ab` slipper gjennom «Neste», og steg 2 er tomt.

    Serveren gir feil i tittel (steg 1) og i dato, klokkeslett og «Hva tilbyr du?»
    (steg 2). I to steg vises steg 1, med feiloppsummeringen i fokus.
    """
    h["logg_inn_som_kari"](page)
    fyll_ut_steg_1(page, tittel="ab")
    trykk_neste_hvis_synlig(page)
    page.get_by_role("button", name="Publiser").click()
    expect(page.locator("#feiloppsummering")).to_contain_text("Skjemaet har 4 feil")


def nytt_oppdrag_neste_feil(page: Page, h: dict) -> None:
    """Feiloppsummeringen og feltfeilene som «Neste» lager i nettleseren (bare beskrivelsen er fylt ut).

    På én skjerm finnes ingen «Neste», og siden sjekkes som det tomme skjemaet.
    """
    h["logg_inn_som_kari"](page)
    page.goto("/oppdrag/ny")
    page.get_by_label("Hva trenger du hjelp til?").fill(
        "Trenger noen som kan måke snø i innkjørselen min i morgen."
    )
    neste = page.get_by_role("button", name="Neste")
    if neste.is_visible():
        neste.click()
        expect(page.locator("#feiloppsummering")).to_contain_text("Skjemaet har 2 feil")
        expect(page.locator("#feiloppsummering")).to_be_focused()


def nytt_oppdrag_feil_steg_2(page: Page, h: dict) -> None:
    """Serverfeil bare i steg 2 («Hva tilbyr du?» mangler): mobil viser steg 2 med oppsummeringen."""
    h["logg_inn_som_kari"](page)
    fyll_ut_steg_1(page)
    trykk_neste_hvis_synlig(page)
    page.get_by_label("Dato").fill("25.11.2026")
    page.get_by_label("Klokkeslett").fill("07:00")
    page.get_by_role("button", name="Publiser").click()
    expect(page.locator("#feiloppsummering")).to_contain_text("Skjemaet har 1 feil")
    expect(page.get_by_role("button", name="Publiser")).to_be_visible()


def oppdrag_detaljer(page: Page, h: dict) -> None:
    """Publisert gjennom skjemaet, med kvitteringen «Oppdraget er lagt ut.» og tomtilstanden for
    interesserte (story 3.2)."""
    h["logg_inn_som_kari"](page)
    fyll_ut_nytt_oppdrag(page)
    page.get_by_role("button", name="Publiser").click()
    expect(page.locator("#kvittering")).to_contain_text("Oppdraget er lagt ut.")
    expect(page.get_by_text("Ingen har meldt interesse ennå.")).to_be_visible()


def mine_oppdrag_tom(page: Page, h: dict) -> None:
    """Ola har ikke lagt ut noen oppdrag (seed). Uten `fane` åpner han hjelper-fanen (story 3.5)."""
    h["logg_inn_som"](page, OLA)
    page.goto("/mine-oppdrag?fane=lagt-ut")
    expect(page.get_by_text("Du har ikke lagt ut noen oppdrag.")).to_be_visible()
    expect(page.get_by_role("heading", level=2)).to_have_count(0)


MAKE = "Måke snø i innkjørselen"
BAERE = "Bære ved opp til tredje etasje"


def _kari_detaljer(page: Page, h: dict, tittel: str) -> None:
    h["logg_inn_som_kari"](page)
    page.goto("/mine-oppdrag")
    page.get_by_role("link", name=tittel, exact=True).click()
    expect(page.get_by_role("heading", level=1)).to_have_text(tittel)


def rediger_oppdrag(page: Page, h: dict) -> None:
    """Story 2.5: «Rediger» i detaljene gir skjemaet med de lagrede verdiene."""
    _kari_detaljer(page, h, MAKE)
    page.get_by_role("link", name="Rediger", exact=True).click()
    expect(page.get_by_role("heading", level=1)).to_have_text(f"Rediger «{MAKE}»")


def rediger_oppdrag_feil(page: Page, h: dict) -> None:
    """Tom tittel og beløp «abc»: feiloppsummeringen med to feil."""
    rediger_oppdrag(page, h)
    page.get_by_label("Tittel").fill("")
    page.get_by_label("Beløp i kr").fill("abc")
    page.get_by_role("button", name="Lagre endringer").click()
    expect(page.locator("#feiloppsummering")).to_contain_text("Skjemaet har 2 feil")


def endre_tidspunkt(page: Page, h: dict) -> None:
    """«Endre tidspunkt» i raden under «Mine oppdrag» gir skjemaet med fokus i «Dato»."""
    h["logg_inn_som_kari"](page)
    page.goto("/mine-oppdrag")
    page.get_by_role("link", name="Endre tidspunkt").click()
    expect(page.get_by_label("Dato")).to_be_focused()


def oppdrag_detaljer_passert(page: Page, h: dict) -> None:
    """Merket «Tidspunktet er passert», «Endre tidspunkt» (primær) og «Avbryt oppdrag»."""
    _kari_detaljer(page, h, BAERE)
    expect(page.get_by_role("link", name="Endre tidspunkt")).to_be_visible()


def avbryt_dialog_detaljer(page: Page, h: dict) -> None:
    """Dialogen «Avbryte «…»?» åpen over detaljene."""
    _kari_detaljer(page, h, MAKE)
    page.get_by_role("link", name="Avbryt oppdrag").click()
    expect(page.get_by_role("dialog", name=f"Avbryte «{MAKE}»?")).to_be_visible()


def avbryt_dialog_rad(page: Page, h: dict) -> None:
    """Dialogen åpnet fra snarveien i raden under «Mine oppdrag»."""
    h["logg_inn_som_kari"](page)
    page.goto("/mine-oppdrag")
    page.get_by_role("link", name="Avbryt oppdrag").click()
    expect(page.get_by_role("dialog", name=f"Avbryte «{BAERE}»?")).to_be_visible()


def avbryt_bekreftelse(page: Page, h: dict) -> None:
    """Bekreftelsessiden uten JS (GET), åpnet direkte fra lenken."""
    _kari_detaljer(page, h, MAKE)
    page.goto(page.get_by_role("link", name="Avbryt oppdrag").get_attribute("href"))
    expect(page.get_by_role("heading", level=1)).to_have_text(f"Avbryte «{MAKE}»?")


def oppdrag_avbrutt(page: Page, h: dict) -> None:
    """«Ja, avbryt oppdraget» i dialogen: detaljene med kvitteringen og status Avbrutt."""
    avbryt_dialog_detaljer(page, h)
    page.get_by_role("button", name="Ja, avbryt oppdraget").click()
    expect(page.locator("#kvittering")).to_contain_text("Oppdraget er avbrutt.")


def konflikt(page: Page, h: dict) -> None:
    """To faner: avbrutt i den andre, så «Ja, avbryt oppdraget» i den første gir feilmeldingen."""
    avbryt_dialog_detaljer(page, h)
    fane_2 = page.context.new_page()
    try:
        fane_2.goto(page.url)
        fane_2.get_by_role("link", name="Avbryt oppdrag").click()
        fane_2.get_by_role("button", name="Ja, avbryt oppdraget").click()
        expect(fane_2.locator("#kvittering")).to_contain_text("Oppdraget er avbrutt.")
    finally:
        fane_2.close()
    page.get_by_role("button", name="Ja, avbryt oppdraget").click()
    expect(page.locator("#feilmelding")).to_contain_text("Oppdraget er endret. Last siden på nytt.")


# ---------- bilde (story 2.7, FR-27, UX-DR33) ----------


def oversikt_med_bilde(page: Page, h: dict) -> None:
    """Ola i 0571: alle fire kortene har miniatyren øverst (alle eksempeloppdrag har bilde, 2026-12-08),
    og bildene er lastet."""
    h["logg_inn_som"](page, OLA)
    bildene = page.locator("img.kort__bilde")
    expect(bildene).to_have_count(4)
    for nummer in range(4):
        bildene.nth(nummer).scroll_into_view_if_needed()
        expect(bildene.nth(nummer)).to_have_js_property("complete", True)


def oppdrag_detaljer_med_bilde(page: Page, h: dict) -> None:
    """Ola åpner «Mate katten i helgen»: bildet under tittelen, med bildeteksten som alt."""
    h["logg_inn_som"](page, OLA)
    page.get_by_role("link", name="Mate katten i helgen").click()
    expect(page.get_by_role("img", name="Matskål og vannskål på kjøkkengulvet")).to_be_visible()


def _velg_bilde(page: Page, data: bytes, navn: str) -> None:
    page.locator("#bilde").set_input_files(files=[{"name": navn, "mimeType": "image/jpeg", "buffer": data}])


def nytt_oppdrag_bildefeil(page: Page, h: dict) -> None:
    """En tekstfil som heter `bilde.jpg`: serveren gir «Velg et bilde i JPEG, PNG eller WebP.»
    ved bildet, og mobil viser steg 1."""
    h["logg_inn_som_kari"](page)
    fyll_ut_steg_1(page)
    _velg_bilde(page, bilder.TEKST, "bilde.jpg")
    page.get_by_label("Hva viser bildet?").fill("Snø i innkjørselen")
    trykk_neste_hvis_synlig(page)
    page.get_by_label("Dato").fill("25.11.2026")
    page.get_by_label("Klokkeslett").fill("07:00")
    page.get_by_label("Uten betaling").check()
    page.get_by_role("button", name="Publiser").click()
    expect(page.locator("#bilde-feil")).to_contain_text("Velg et bilde i JPEG, PNG eller WebP.")
    expect(page.locator("#bilde")).to_be_visible()


def nytt_oppdrag_beholdt_bilde(page: Page, h: dict) -> None:
    """Gyldig bilde uten bildetekst: feilen ved «Hva viser bildet?», og bildet beholdes som
    miniatyr med «Fjern bildet»."""
    h["logg_inn_som_kari"](page)
    fyll_ut_steg_1(page)
    _velg_bilde(page, bilder.jpeg(800, 600), "bilde.jpg")
    trykk_neste_hvis_synlig(page)
    page.get_by_label("Dato").fill("25.11.2026")
    page.get_by_label("Klokkeslett").fill("07:00")
    page.get_by_label("Uten betaling").check()
    page.get_by_role("button", name="Publiser").click()
    expect(page.locator("#bildetekst-feil")).to_contain_text("Skriv hva bildet viser.")
    expect(page.get_by_label("Fjern bildet")).to_be_visible()
    expect(page.locator("img.beholdt-bilde__miniatyr")).to_have_js_property("complete", True)


def rediger_oppdrag_med_bilde(page: Page, h: dict) -> None:
    """«Rediger» på «Måke snø»: det lagrede bildet med «Bytt bilde» og «Fjern bildet»."""
    rediger_oppdrag(page, h)
    expect(page.get_by_label("Bytt bilde")).to_be_visible()
    expect(page.get_by_label("Fjern bildet")).to_be_visible()
    expect(page.get_by_label("Hva viser bildet?")).to_have_value("Snødekt innkjørsel med en spade")


# ---------- utløpt innlogging (story 2.6, AD-7) ----------


def logg_inn_igjen_nytt_oppdrag(page: Page, h: dict) -> None:
    """«Publiser» etter at sesjonscookien er fjernet: 401-siden med skjemaet som skjulte felt."""
    h["logg_inn_som_kari"](page)
    fyll_ut_nytt_oppdrag(page)
    page.context.clear_cookies(name="sesjon")
    page.get_by_role("button", name="Publiser").click()
    expect(page.get_by_role("heading", level=1)).to_have_text("Du må logge inn igjen.")
    expect(page.get_by_label("E-post")).to_be_focused()


def logg_inn_igjen_feil_passord(page: Page, h: dict) -> None:
    """Feil passord på 401-siden: feiloppsummeringen i fokus og «Skriv passordet på nytt.»."""
    logg_inn_igjen_nytt_oppdrag(page, h)
    page.get_by_label("E-post").fill("kari@eksempel.no")
    page.locator("#innlogging-passord").fill("feil-passord")
    page.get_by_role("button", name="Logg inn").click()
    expect(page.locator("#feiloppsummering")).to_contain_text("Feil e-post eller passord.")
    expect(page.locator("#feiloppsummering")).to_be_focused()


def logg_inn_igjen_nytt_bilde(page: Page, h: dict) -> None:
    """Et nytt bilde kan ikke bli et skjult felt: «Velg bildet på nytt etter innlogging.»."""
    h["logg_inn_som_kari"](page)
    fyll_ut_steg_1(page)
    _velg_bilde(page, bilder.jpeg(800, 600), "bilde.jpg")
    page.get_by_label("Hva viser bildet?").fill("Snø i innkjørselen")
    trykk_neste_hvis_synlig(page)
    page.get_by_label("Dato").fill("25.11.2026")
    page.get_by_label("Klokkeslett").fill("07:00")
    page.get_by_label("Uten betaling").check()
    page.context.clear_cookies(name="sesjon")
    page.get_by_role("button", name="Publiser").click()
    expect(page.get_by_text("Velg bildet på nytt etter innlogging.")).to_be_visible()


# ---------- interesse og «Mine oppdrag» med faner (story 3.1, FR-12, FR-13, FR-18) ----------

SOFA = "Flytte sofa ned i kjelleren"
RAKING = "Raking av løv i hagen"


def _amir_sofa(page: Page, h: dict) -> None:
    h["logg_inn_som"](page, AMIR)
    page.get_by_role("link", name=SOFA).click()
    expect(page.get_by_role("heading", level=1)).to_have_text(SOFA)


def meld_interesse_feil(page: Page, h: dict) -> None:
    """501 tegn i «Melding til Nora Berg (valgfritt)»: 422 med feiloppsummeringen og feltfeilen."""
    _amir_sofa(page, h)
    page.get_by_label("Melding til Nora Berg (valgfritt)").fill("a" * 501)
    page.get_by_role("button", name="Meld interesse").click()
    expect(page.locator("#melding-feil")).to_contain_text("Teksten kan ha høyst 500 tegn. Nå har den 501.")


def har_meldt_interesse(page: Page, h: dict) -> None:
    """«Meld interesse» gir teksten i fokus og «Trekk interessen»."""
    _amir_sofa(page, h)
    page.get_by_label("Melding til Nora Berg (valgfritt)").fill("Jeg kan komme etter jobb.")
    page.get_by_role("button", name="Meld interesse").click()
    expect(page.locator("#interesse")).to_be_focused()
    expect(page.get_by_role("button", name="Trekk interessen")).to_be_visible()


def _ola_hjelper(page: Page, h: dict) -> None:
    h["logg_inn_som"](page, OLA)
    page.goto("/mine-oppdrag?fane=hjelper")
    expect(page.get_by_role("link", name="Oppdrag jeg hjelper med (3)")).to_be_visible()


def interesse_passert(page: Page, h: dict) -> None:
    """Ola åpner «Bære ved» fra hjelper-fanen: «Tidspunktet er passert.» uten skjema."""
    _ola_hjelper(page, h)
    page.get_by_role("link", name=BAERE, exact=True).click()
    expect(page.get_by_text("Tidspunktet er passert.", exact=True)).to_be_visible()


def interesse_trukket(page: Page, h: dict) -> None:
    """«Trekk interessen» på «Raking»: kvitteringen og skjemaet tilbake."""
    _ola_hjelper(page, h)
    page.get_by_role("link", name=RAKING, exact=True).click()
    page.get_by_role("button", name="Trekk interessen").click()
    expect(page.locator("#kvittering")).to_contain_text("Interessen din er trukket.")


def mine_oppdrag_hjelper(page: Page, h: dict) -> None:
    """Ola: tre rader med «Tidspunktet er passert», «Venter på svar» og «Avbrutt», og merket «Oppdraget
    er endret etter at du meldte interesse» på «Raking» (story 3.2), i gruppene «Trenger handling» og
    «Ferdige» med tallet 1 i menyen (story 3.5)."""
    _ola_hjelper(page, h)
    expect(page.get_by_role("heading", level=2)).to_have_text(["Trenger handling", "Ferdige"])
    expect(page.locator(".listerad")).to_have_count(3)
    expect(page.locator(".situasjon")).to_have_count(2)
    expect(page.locator(".handlingsmerke")).to_have_count(1)
    expect(page.locator(f"{MINE_OPPDRAG_TALL}:visible")).to_have_text("1")


def mine_oppdrag_trakk_seg(page: Page, h: dict) -> None:
    """Nora åpner «Mine oppdrag» (story 3.5): «Måke trappa før helgen» under «Trenger handling» med
    «Hjelperen trakk seg», og tallet 1 i menyen."""
    h["logg_inn_som"](page, NORA)
    page.goto("/mine-oppdrag")
    expect(page.get_by_role("heading", level=2)).to_have_text(["Trenger handling", "Pågår"])
    rad = page.locator(".listerad").filter(has_text=TRAPPA)
    expect(rad.locator(".handlingsmerke")).to_contain_text("Hjelperen trakk seg")
    expect(page.locator(f"{MINE_OPPDRAG_TALL}:visible")).to_have_text("1")


def oppdrag_detaljer_trakk_seg(page: Page, h: dict) -> None:
    """Nora i detaljene til «Måke trappa før helgen» med merket «Hjelperen trakk seg» foran handlingene,
    og ingen interesserte (story 3.5, FR-17, FR-18)."""
    h["logg_inn_som"](page, NORA)
    page.goto("/mine-oppdrag")
    page.get_by_role("link", name=TRAPPA, exact=True).click()
    expect(page.get_by_role("heading", level=1)).to_have_text(TRAPPA)
    expect(page.locator(".handlinger__merker .handlingsmerke")).to_contain_text("Hjelperen trakk seg")


def mine_oppdrag_hjelper_tom(page: Page, h: dict) -> None:
    """Kari har ikke meldt interesse for noen oppdrag."""
    h["logg_inn_som_kari"](page)
    page.goto("/mine-oppdrag?fane=hjelper")
    expect(page.get_by_text("Du har ikke meldt interesse for noen oppdrag.")).to_be_visible()


# ---------- interesserte (story 3.2, FR-6, FR-14) ----------

ENDRET = "Oppdraget er endret etter at du meldte interesse"


def oppdrag_detaljer_interesserte(page: Page, h: dict) -> None:
    """Kari på «Måke snø»: «2 har meldt interesse» med Nora (melding) og Jonas, og «Se profil»."""
    _kari_detaljer(page, h, MAKE)
    expect(page.get_by_role("heading", level=2, name="2 har meldt interesse")).to_be_visible()
    # Story 3.5 (FR-18): merket «Velg hjelper» rett under overskriften.
    expect(page.locator(".interesserte__merke .handlingsmerke")).to_contain_text("Velg hjelper")
    expect(page.get_by_role("heading", level=3)).to_have_count(2)
    expect(page.get_by_role("link", name="Se profil")).to_have_count(2)


def oppdrag_detaljer_meldt_for_endring(page: Page, h: dict) -> None:
    """Kari på «Raking»: Ola med merkelappen «Meldt før endring», så Jonas."""
    _kari_detaljer(page, h, RAKING)
    expect(page.locator(".merkelapp")).to_have_count(1)
    expect(page.locator(".merkelapp")).to_contain_text("Meldt før endring")


def har_meldt_interesse_endret(page: Page, h: dict) -> None:
    """Ola åpner «Raking» fra hjelper-fanen: teksten, merket og «Trekk interessen»."""
    _ola_hjelper(page, h)
    page.get_by_role("link", name=RAKING, exact=True).click()
    expect(page.locator(".interesse .handlingsmerke")).to_contain_text(ENDRET)
    expect(page.get_by_role("button", name="Trekk interessen")).to_be_visible()


# ---------- velge hjelper og telefonboksen (story 3.3, FR-15, FR-16) ----------

JONAS = next(t for t in TESTBRUKERE if t.epost == "jonas@eksempel.no")
BOKHYLLE = "Sette sammen bokhylle"
NORA = next(t for t in TESTBRUKERE if t.epost == "nora@eksempel.no")
SOFIE = next(t for t in TESTBRUKERE if t.epost == "sofie@eksempel.no")


def velg_hjelper_bekreft(page: Page, h: dict) -> None:
    """Bekreftelsessiden uten JS (GET), åpnet direkte fra lenken «Velg Jonas Dahl»."""
    _kari_detaljer(page, h, MAKE)
    page.goto(page.get_by_role("link", name="Velg Jonas Dahl").get_attribute("href"))
    expect(page.get_by_role("heading", level=1)).to_have_text("Velge Jonas Dahl?")


def velg_hjelper_dialog(page: Page, h: dict) -> None:
    """Dialogen «Velge Jonas Dahl?» åpen over detaljene."""
    _kari_detaljer(page, h, MAKE)
    page.get_by_role("link", name="Velg Jonas Dahl").click()
    expect(page.get_by_role("dialog", name="Velge Jonas Dahl?")).to_be_visible()


def hjelper_valgt_eier(page: Page, h: dict) -> None:
    """«Ja, velg Jonas Dahl»: kvittering, status Hjelper valgt og telefonboksen med Jonas sitt nummer."""
    velg_hjelper_dialog(page, h)
    page.get_by_role("button", name="Ja, velg Jonas Dahl").click()
    expect(page.locator("#kvittering")).to_contain_text("Du har valgt Jonas Dahl. Avtal detaljene direkte.")
    expect(page.locator(".telefonboks")).to_contain_text("410 00 006")


def hjelper_valgt_hjelper(page: Page, h: dict) -> None:
    """Jonas åpner «Sette sammen bokhylle» fra hjelper-fanen: «Lagt ut av Nora Berg» og telefonboksen."""
    h["logg_inn_som"](page, JONAS)
    page.goto("/mine-oppdrag?fane=hjelper")
    page.get_by_role("link", name=BOKHYLLE, exact=True).click()
    expect(page.get_by_role("heading", level=2, name="Lagt ut av Nora Berg")).to_be_visible()
    expect(page.locator(".telefonboks")).to_contain_text("410 00 004")


def oppdrag_detaljer_passert_med_interesserte(page: Page, h: dict) -> None:
    """Kari på «Bære ved»: lista med Ola, uten «Velg …», og teksten under overskriften."""
    _kari_detaljer(page, h, BAERE)
    expect(page.get_by_text("Velg et nytt tidspunkt for å kunne velge hjelper.")).to_be_visible()
    expect(page.get_by_role("link", name=re.compile(r"^Velg "))).to_have_count(0)


def mine_oppdrag_hjelper_valgt(page: Page, h: dict) -> None:
    """Jonas i «Oppdrag jeg hjelper med»: «Du er valgt» på «Sette sammen bokhylle» (lenkerad), og
    «Måke snø» og «Raking» med «Venter på svar» (seed)."""
    h["logg_inn_som"](page, JONAS)
    page.goto("/mine-oppdrag?fane=hjelper")
    rad = page.locator(".listerad").filter(has_text=BOKHYLLE)
    expect(rad.locator(".situasjon")).to_contain_text("Du er valgt")
    expect(page.get_by_role("link", name=BOKHYLLE, exact=True)).to_be_visible()


def mine_oppdrag_med_hjelper(page: Page, h: dict) -> None:
    """Nora i «Oppdrag jeg har lagt ut»: «Hjelper: Jonas Dahl» på «Sette sammen bokhylle»."""
    h["logg_inn_som"](page, NORA)
    page.goto("/mine-oppdrag")
    expect(page.locator(".listerad").filter(has_text=BOKHYLLE)).to_contain_text("Hjelper: Jonas Dahl")


def mine_oppdrag_hjelper_utfort_og_ikke_valgt(page: Page, h: dict) -> None:
    """Nora i hjelper-fanen ser «Bytte lyspære i taket» som «Utført», og Sofie ser «Sette sammen
    bokhylle» som «Ikke valgt» (seed). Siden som sjekkes, er Sofies."""
    h["logg_inn_som"](page, NORA)
    page.goto("/mine-oppdrag?fane=hjelper")
    expect(page.locator(".listerad").filter(has_text="Bytte lyspære i taket")).to_contain_text("Utført")
    page.context.clear_cookies()
    h["logg_inn_som"](page, SOFIE)
    page.goto("/mine-oppdrag?fane=hjelper")
    expect(page.locator(".listerad").filter(has_text=BOKHYLLE).locator(".situasjon")).to_contain_text("Ikke valgt")


# ---------- fjerne hjelper og trekke seg (story 3.4, FR-12, FR-17, FR-18) ----------

GARDINER = "Henge opp gardiner"
TRAPPA = "Måke trappa før helgen"
FJERNE_SPORSMAL = f"Fjerne Jonas Dahl som hjelper på «{BOKHYLLE}»?"
TREKKE_SPORSMAL = f"Trekke deg fra «{BOKHYLLE}»?"


def _nora_bokhylle(page: Page, h: dict) -> None:
    h["logg_inn_som"](page, NORA)
    page.goto("/mine-oppdrag")
    page.get_by_role("link", name=BOKHYLLE, exact=True).click()
    expect(page.get_by_role("heading", level=1)).to_have_text(BOKHYLLE)


def _jonas_bokhylle(page: Page, h: dict) -> None:
    h["logg_inn_som"](page, JONAS)
    page.goto("/mine-oppdrag?fane=hjelper")
    page.get_by_role("link", name=BOKHYLLE, exact=True).click()
    expect(page.get_by_role("heading", level=1)).to_have_text(BOKHYLLE)


def fjern_hjelper_bekreft(page: Page, h: dict) -> None:
    """Bekreftelsessiden uten JS (GET), åpnet direkte fra lenken «Fjern hjelper»."""
    _nora_bokhylle(page, h)
    page.goto(page.get_by_role("link", name="Fjern hjelper").get_attribute("href"))
    expect(page.get_by_role("heading", level=1)).to_have_text(FJERNE_SPORSMAL)


def fjern_hjelper_dialog(page: Page, h: dict) -> None:
    """Dialogen «Fjerne Jonas Dahl som hjelper på «…»?» åpen over detaljene."""
    _nora_bokhylle(page, h)
    page.get_by_role("link", name="Fjern hjelper").click()
    expect(page.get_by_role("dialog", name=FJERNE_SPORSMAL)).to_be_visible()


def hjelper_fjernet(page: Page, h: dict) -> None:
    """«Ja, fjern Jonas Dahl»: kvitteringen, status Åpen og lista med Sofie, uten telefonboks."""
    fjern_hjelper_dialog(page, h)
    page.get_by_role("button", name="Ja, fjern Jonas Dahl").click()
    expect(page.locator("#kvittering")).to_contain_text("Jonas Dahl er fjernet. Oppdraget er åpent igjen.")
    expect(page.get_by_role("link", name="Velg Sofie Lie")).to_be_visible()


def trekk_meg_bekreft(page: Page, h: dict) -> None:
    """Bekreftelsessiden uten JS (GET), åpnet direkte fra lenken «Trekk meg fra oppdraget»."""
    _jonas_bokhylle(page, h)
    page.goto(page.get_by_role("link", name="Trekk meg fra oppdraget").get_attribute("href"))
    expect(page.get_by_role("heading", level=1)).to_have_text(TREKKE_SPORSMAL)


def trekk_meg_dialog(page: Page, h: dict) -> None:
    """Dialogen «Trekke deg fra «…»?» åpen over detaljene hos Jonas."""
    _jonas_bokhylle(page, h)
    page.get_by_role("link", name="Trekk meg fra oppdraget").click()
    expect(page.get_by_role("dialog", name=TREKKE_SPORSMAL)).to_be_visible()


def trukket_seg(page: Page, h: dict) -> None:
    """«Ja, trekk meg»: kvitteringen og skjemaet «Meld interesse»."""
    trekk_meg_dialog(page, h)
    page.get_by_role("button", name="Ja, trekk meg").click()
    expect(page.locator("#kvittering")).to_contain_text("Du har trukket deg fra oppdraget.")
    expect(page.get_by_role("button", name="Meld interesse")).to_be_visible()


def ikke_lenger_valgt(page: Page, h: dict) -> None:
    """Sofie åpner «Henge opp gardiner» fra hjelper-fanen: «Du er ikke lenger valgt til dette oppdraget»."""
    h["logg_inn_som"](page, SOFIE)
    page.goto("/mine-oppdrag?fane=hjelper")
    page.get_by_role("link", name=GARDINER, exact=True).click()
    expect(page.get_by_text("Du er ikke lenger valgt til dette oppdraget", exact=True)).to_be_visible()


def mine_oppdrag_hjelper_tidligere(page: Page, h: dict) -> None:
    """Jonas i «Oppdrag jeg hjelper med»: «Måke trappa før helgen» som lenkerad med «Du trakk deg»."""
    h["logg_inn_som"](page, JONAS)
    page.goto("/mine-oppdrag?fane=hjelper")
    rad = page.locator(".listerad").filter(has_text=TRAPPA)
    expect(rad.locator(".situasjon")).to_contain_text("Du trakk deg")
    expect(page.get_by_role("link", name=TRAPPA, exact=True)).to_be_visible()


# ---------- markere som utført (story 4.1, FR-18, FR-19) ----------

KJOLESKAP = "Bære ut gammelt kjøleskap"


def _kjoleskap(page: Page, h: dict, bruker, fane: str) -> None:
    h["logg_inn_som"](page, bruker)
    page.goto(f"/mine-oppdrag{fane}")
    page.get_by_role("link", name=KJOLESKAP, exact=True).click()
    expect(page.get_by_role("heading", level=1)).to_have_text(KJOLESKAP)


def utfort_eier(page: Page, h: dict) -> None:
    """Sofie på «Bære ut gammelt kjøleskap»: «Er jobben gjort?» og «Marker som utført» først i handlingene."""
    _kjoleskap(page, h, SOFIE, "")
    expect(page.locator(".handlinger__merker")).to_contain_text("Er jobben gjort?")
    expect(page.get_by_role("link", name="Marker som utført")).to_be_visible()


def utfort_hjelper(page: Page, h: dict) -> None:
    """Jonas på «Bære ut gammelt kjøleskap»: telefonboksen, merket og «Marker som utført»."""
    _kjoleskap(page, h, JONAS, "?fane=hjelper")
    expect(page.locator(".handlinger__merker")).to_contain_text("Er jobben gjort?")
    expect(page.get_by_role("link", name="Marker som utført")).to_be_visible()


def utfort_dato(page: Page, h: dict) -> None:
    """Jonas på «Sette sammen bokhylle»: datoteksten i stedet for knappen."""
    _jonas_bokhylle(page, h)
    expect(page.locator(".utfort-fra")).to_contain_text("Du kan markere oppdraget som utført fra ")
    expect(page.get_by_role("link", name="Marker som utført")).to_have_count(0)


def utfort_bekreft(page: Page, h: dict) -> None:
    """Bekreftelsessiden uten JS (GET), åpnet direkte fra lenken «Marker som utført»."""
    _kjoleskap(page, h, JONAS, "?fane=hjelper")
    page.goto(page.get_by_role("link", name="Marker som utført").get_attribute("href"))
    expect(page.get_by_role("heading", level=1)).to_have_text("Marker som utført?")


def utfort_dialog(page: Page, h: dict) -> None:
    """Dialogen «Marker som utført?» åpen over detaljene hos Sofie."""
    _kjoleskap(page, h, SOFIE, "")
    page.get_by_role("link", name="Marker som utført").click()
    expect(page.get_by_role("dialog", name="Marker som utført?")).to_be_visible()


def markert_utfort(page: Page, h: dict) -> None:
    """«Ja, marker som utført»: kvitteringen, status Utført og telefonboksen."""
    utfort_dialog(page, h)
    page.get_by_role("button", name="Ja, marker som utført").click()
    expect(page.locator("#kvittering")).to_contain_text("Oppdraget er markert som utført.")
    expect(page.locator(".statusmerke")).to_contain_text("Utført")


def tilbakemelding_skjema(page: Page, h: dict) -> None:
    """FR-20, UX-DR17: Jonas kan gi Sofie tilbakemelding på et utført oppdrag."""
    h["logg_inn_som"](page, JONAS)
    page.goto("/mine-oppdrag?fane=hjelper")
    page.get_by_role("link", name="Sette opp skriver", exact=True).click()
    expect(page.get_by_role("group", name="Hvordan gikk det med Sofie Lie?")).to_be_visible()


def tilbakemelding_feltfeil(page: Page, h: dict) -> None:
    """FR-20, UX-DR22: oppsummeringen lenker til både radiogruppen og kommentaren."""
    tilbakemelding_skjema(page, h)
    page.get_by_label("Kommentar (valgfritt)").fill("a" * 501)
    page.get_by_role("button", name="Send", exact=True).click()
    expect(page.get_by_role("link", name="Velg antall stjerner.")).to_be_visible()
    expect(page.get_by_role("link", name="Teksten kan ha høyst 500 tegn. Nå har den 501.")).to_be_visible()


def tilbakemelding_gitt(page: Page, h: dict) -> None:
    """FR-20: Kari ser sin gitte tilbakemelding til Nora."""
    h["logg_inn_som_kari"](page)
    page.goto("/mine-oppdrag")
    page.get_by_role("link", name="Bytte lyspære i taket", exact=True).click()
    expect(page.get_by_role("heading", name="Din tilbakemelding til Nora Berg")).to_be_visible()


def rediger_profil(page: Page, h: dict) -> None:
    """FR-22: Kari åpner «Rediger profil» fra profilen, med egne opplysninger som tekst."""
    h["logg_inn_som_kari"](page)
    page.goto("/profil")
    page.get_by_role("link", name="Rediger profil").click()
    expect(page.get_by_role("heading", level=1)).to_have_text("Rediger profil")
    expect(page.get_by_label("Postnummer")).to_have_value("0571")


def rediger_profil_feil(page: Page, h: dict) -> None:
    """FR-22, NFR-10: alle tre feltene med feil, oppsummeringen og feilene ved feltene."""
    rediger_profil(page, h)
    page.get_by_label("Om meg (valgfritt)").fill("a" * 501)
    page.get_by_label("Postnummer").fill("9999")
    page.get_by_label("Telefonnummer").fill("12")
    page.get_by_role("button", name="Lagre endringer").click()
    expect(page.locator("#feiloppsummering")).to_be_visible()
    expect(page.get_by_role("link", name="Teksten kan ha høyst 500 tegn. Nå har den 501.")).to_be_visible()
    expect(page.locator("#postnummer-feil")).to_have_text("Finner ikke postnummeret. Sjekk at det har fire siffer.")
    expect(page.locator("#telefon-feil")).to_contain_text("Skriv et telefonnummer med åtte siffer")


def profil_oppdatert(page: Page, h: dict) -> None:
    """FR-22: «Lagre endringer» gir profilen med kvitteringen, «Om meg» og nytt poststed."""
    rediger_profil(page, h)
    page.get_by_label("Om meg (valgfritt)").fill("Pensjonist som liker å hjelpe.")
    page.get_by_label("Postnummer").fill("5003")
    page.get_by_role("button", name="Lagre endringer").click()
    expect(page.locator("#kvittering")).to_contain_text("Profilen er oppdatert.")
    expect(page.get_by_role("heading", level=2, name="Om meg")).to_be_visible()
    expect(page.get_by_text("5003 Bergen", exact=True)).to_be_visible()


def nytt_oppdrag_med_forslag(page: Page, h: dict) -> None:
    h["logg_inn_som_kari"](page)
    page.goto("/oppdrag/ny")
    page.locator("#beskrivelse").fill("måke snø i innkjørselen")
    page.get_by_role("button", name="Få forslag").click()
    expect(page.get_by_role("group", name="Forslag til beskrivelse")).to_be_visible()


def nytt_oppdrag_med_ki_feil(page: Page, h: dict) -> None:
    h["logg_inn_som_kari"](page)
    h["tilstand"](page, ki="feil")
    page.goto("/oppdrag/ny")
    page.locator("#beskrivelse").fill("måke snø i innkjørselen")
    page.get_by_role("button", name="Få forslag").click()
    expect(page.get_by_role("alert").filter(has_text="Vi fikk ikke laget forslag akkurat nå.")).to_be_visible()
def slett_konto(page: Page, h: dict) -> None:
    """FR-4: Amir åpner «Slett konto» fra lenken nederst på profilen."""
    h["logg_inn_som"](page, AMIR)
    page.goto("/profil")
    page.get_by_role("link", name="Slett konto", exact=True).click()
    expect(page.get_by_role("heading", level=1)).to_have_text("Slett konto")
    expect(page.locator("#passord")).to_have_attribute("autocomplete", "current-password")


def slett_konto_feil(page: Page, h: dict) -> None:
    """FR-4: feil passord gir feilen i oppsummeringen og ved feltet, og feltet er tomt."""
    slett_konto(page, h)
    page.locator("#passord").fill("feil-passord-1")
    page.get_by_role("button", name="Slett kontoen min").click()
    expect(page.locator("#feiloppsummering")).to_be_focused()
    expect(page.locator("#passord-feil")).to_have_text("Passordet er feil. Kontoen er ikke slettet.")
    expect(page.locator("#passord")).to_have_value("")


# ---------- meldinger (story 7.1 og 7.2, FR-28, FR-29, NFR-11, UX-DR34, UX-DR35) ----------


def meldinger_med_samtaler(page: Page, h: dict) -> None:
    """FR-29: Kari åpner «Meldinger» fra menyen: samtalene med miniatyr på «Måke snø i innkjørselen»."""
    h["logg_inn_som_kari"](page)
    page.goto("/")
    page.get_by_role("link", name="Meldinger").first.click()
    expect(page.get_by_role("heading", level=1)).to_have_text("Meldinger")
    expect(page.locator(".samtale-rad__bilde").first).to_be_visible()


def meldinger_med_uleste(page: Page, h: dict) -> None:
    """FR-29, UX-DR34 (story 7.2): Kari har 2 uleste fra Nora etter seed. Linja «Du har 2 uleste meldinger.»
    står under h1, og samtalen med Nora står først med «2 nye meldinger»."""
    meldinger_med_samtaler(page, h)
    expect(page.locator(".handlingslinje")).to_have_text("Du har 2 uleste meldinger.")
    forste = page.locator(".samtale-rad").first
    expect(forste).to_contain_text(MAKE)
    expect(forste.locator(".handlingsmerke")).to_have_text("Ulest: 2 nye meldinger.")
    expect(page.locator(".samtale-rad .handlingsmerke")).to_have_count(1)


def meny_med_to_tall(page: Page, h: dict) -> None:
    """NFR-11, FR-29 (story 7.2): Kari har tall ved både «Mine oppdrag» (3) og «Meldinger» (2). Den synlige
    menyen (bunnmenyen under 768 px, ellers topplinjen) viser begge, og «Meldinger» heter «Meldinger, 2
    uleste»."""
    h["logg_inn_som_kari"](page)
    page.goto("/")
    expect(page.locator(".menytall:visible")).to_have_text(["3", "2"])
    lenke = page.locator(".meny__valg[href='/meldinger']:visible")
    expect(lenke).to_have_accessible_name(re.compile(r"^Meldinger\s?, 2 uleste$"))


def meldinger_tom(page: Page, h: dict) -> None:
    """FR-29: Amir har ingen samtaler: tomtilstanden med «Se ledige oppdrag»."""
    h["logg_inn_som"](page, AMIR)
    page.goto("/meldinger")
    expect(page.get_by_text("Du har ingen samtaler ennå.", exact=False)).to_be_visible()


def _samtale_kari_nora(page: Page, h: dict) -> None:
    meldinger_med_samtaler(page, h)
    page.locator(".samtale-rad", has_text="Nora Berg").filter(has_text=MAKE).get_by_role("link").click()
    expect(page.get_by_text("Samtale med Nora Berg", exact=True)).to_be_visible()


def samtale_kan_skrive(page: Page, h: dict) -> None:
    """FR-28, UX-DR35: Kari og Nora på «Måke snø i innkjørselen», med meldingene og skrivefeltet. De to
    uleste fra Nora har «Ny» (story 7.2, FR-29), og tallet ved «Meldinger» er borte."""
    _samtale_kari_nora(page, h)
    expect(page.get_by_label("Ny melding til Nora Berg")).to_be_visible()
    expect(page.locator(".samtale-melding .handlingsmerke")).to_have_text(["Ny.", "Ny."])
    expect(page.locator(".meny__valg[href='/meldinger'] .menytall")).to_have_count(0)


def samtale_sendt(page: Page, h: dict) -> None:
    """FR-28: etter «Send» står den nye meldingen nederst med «Du» og har fokus."""
    _samtale_kari_nora(page, h)
    page.get_by_label("Ny melding til Nora Berg").fill("Kan du komme kl. 7?\nDet er glatt i bakken.")
    page.get_by_role("button", name="Send").click()
    expect(page.locator(".samtale-melding").last).to_be_focused()
    expect(page.locator(".samtale-melding").last).to_contain_text("Det er glatt i bakken.")


def samtale_feil(page: Page, h: dict) -> None:
    """FR-28, UX-DR23: «Send» med tomt felt gir «Skriv en melding.» ved feltet."""
    _samtale_kari_nora(page, h)
    page.get_by_role("button", name="Send").click()
    expect(page.locator("#tekst-feil")).to_contain_text("Skriv en melding.")


def samtale_kan_ikke_skrive(page: Page, h: dict) -> None:
    """FR-28, AD-19: Sofie leser samtalen om «Sette sammen bokhylle», der Nora valgte Jonas: grunnen står i
    stedet for skrivefeltet."""
    h["logg_inn_som"](page, SOFIE)
    page.goto("/meldinger")
    page.locator(".samtale-rad").filter(has_text=BOKHYLLE).get_by_role("link").click()
    expect(page.get_by_text("Nora Berg valgte en annen hjelper.", exact=True)).to_be_visible()


def detaljer_skriv_til(page: Page, h: dict) -> None:
    """FR-28: Kari på «Måke snø»: «Skriv til Nora Berg» og «Skriv til Jonas Dahl» ved hver interessert."""
    _kari_detaljer(page, h, MAKE)
    expect(page.get_by_role("link", name="Skriv til Nora Berg")).to_be_visible()
    expect(page.get_by_role("link", name="Skriv til Jonas Dahl")).to_be_visible()


def konto_slettet(page: Page, h: dict) -> None:
    """FR-4: riktig passord gir innloggingssiden med kvitteringen."""
    slett_konto(page, h)
    page.locator("#passord").fill(AMIR.passord)
    page.get_by_role("button", name="Slett kontoen min").click()
    expect(page.get_by_role("heading", level=1)).to_have_text("Logg inn")
    expect(page.locator("#kvittering")).to_contain_text("Kontoen din er slettet.")


def slettet_bruker(page: Page, h: dict) -> None:
    """FR-4: Kari åpner en direkte lenke til profilen til Amir, som har slettet kontoen."""
    amir_id = h["bruker_id"](AMIR.epost)
    konto_slettet(page, h)
    h["logg_inn_som_kari"](page)
    page.goto(f"/profil/{amir_id}")
    expect(page.get_by_role("heading", level=1)).to_have_text("Slettet bruker")
    expect(page.get_by_text("Denne brukeren har slettet kontoen sin.")).to_be_visible()


SIDER: dict[str, Callable[[Page, dict], None]] = {
    "nytt-oppdrag-med-forslag": nytt_oppdrag_med_forslag,
    "nytt-oppdrag-med-ki-feil": nytt_oppdrag_med_ki_feil,
    "logg-inn": logg_inn_tom,
    "logg-inn-tom-innsending": logg_inn_tom_innsending,
    "logg-inn-logget-ut": logg_inn_logget_ut,
    "registrer": registrer_tom,
    "registrer-tom-innsending": registrer_tom_innsending,
    "oversikt": oversikt,
    "mine-oppdrag": mine_oppdrag,
    "profil": min_profil,
    "profil-andre": andres_profil,
    "profil-erfaring": profil_med_erfaring,
    "404": fant_ikke_siden,
    "401": logg_inn_igjen_401,
    # Story 2.1
    "nytt-oppdrag": nytt_oppdrag,
    "nytt-oppdrag-feil": nytt_oppdrag_feil,
    "oppdrag-detaljer": oppdrag_detaljer,
    "mine-oppdrag-tom": mine_oppdrag_tom,
    # Story 2.2
    "nytt-oppdrag-steg-2": nytt_oppdrag_steg_2,
    "nytt-oppdrag-neste-feil": nytt_oppdrag_neste_feil,
    "nytt-oppdrag-feil-steg-2": nytt_oppdrag_feil_steg_2,
    # Story 2.3
    "oversikt-kategori": oversikt_kategori,
    "oversikt-tom-kategori": oversikt_tom_kategori,
    "oversikt-tom": oversikt_tom,
    "oversikt-postnummer-feil": oversikt_postnummer_feil,
    "oppdrag-detaljer-andre": oppdrag_detaljer_andre,
    # Story 2.5
    "rediger-oppdrag": rediger_oppdrag,
    "rediger-oppdrag-feil": rediger_oppdrag_feil,
    "endre-tidspunkt": endre_tidspunkt,
    "oppdrag-detaljer-passert": oppdrag_detaljer_passert,
    "avbryt-dialog-detaljer": avbryt_dialog_detaljer,
    "avbryt-dialog-rad": avbryt_dialog_rad,
    "avbryt-bekreftelse": avbryt_bekreftelse,
    "oppdrag-avbrutt": oppdrag_avbrutt,
    "konflikt": konflikt,
    # Story 2.7
    "oversikt-med-bilde": oversikt_med_bilde,
    "oppdrag-detaljer-med-bilde": oppdrag_detaljer_med_bilde,
    "nytt-oppdrag-bildefeil": nytt_oppdrag_bildefeil,
    "nytt-oppdrag-beholdt-bilde": nytt_oppdrag_beholdt_bilde,
    "rediger-oppdrag-med-bilde": rediger_oppdrag_med_bilde,
    # Story 2.6
    "401-nytt-oppdrag": logg_inn_igjen_nytt_oppdrag,
    "401-feil-passord": logg_inn_igjen_feil_passord,
    "401-nytt-bilde": logg_inn_igjen_nytt_bilde,
    # Story 3.1
    "meld-interesse-feil": meld_interesse_feil,
    "har-meldt-interesse": har_meldt_interesse,
    "interesse-passert": interesse_passert,
    "interesse-trukket": interesse_trukket,
    "mine-oppdrag-hjelper": mine_oppdrag_hjelper,
    "mine-oppdrag-hjelper-tom": mine_oppdrag_hjelper_tom,
    # Story 3.2
    "oppdrag-detaljer-interesserte": oppdrag_detaljer_interesserte,
    "oppdrag-detaljer-meldt-for-endring": oppdrag_detaljer_meldt_for_endring,
    "har-meldt-interesse-endret": har_meldt_interesse_endret,
    # Story 3.3
    "velg-hjelper-bekreft": velg_hjelper_bekreft,
    "velg-hjelper-dialog": velg_hjelper_dialog,
    "hjelper-valgt-eier": hjelper_valgt_eier,
    "hjelper-valgt-hjelper": hjelper_valgt_hjelper,
    "oppdrag-detaljer-passert-med-interesserte": oppdrag_detaljer_passert_med_interesserte,
    "mine-oppdrag-hjelper-valgt": mine_oppdrag_hjelper_valgt,
    "mine-oppdrag-med-hjelper": mine_oppdrag_med_hjelper,
    "mine-oppdrag-hjelper-utfort-og-ikke-valgt": mine_oppdrag_hjelper_utfort_og_ikke_valgt,
    # Story 3.4
    "fjern-hjelper-bekreft": fjern_hjelper_bekreft,
    "fjern-hjelper-dialog": fjern_hjelper_dialog,
    "hjelper-fjernet": hjelper_fjernet,
    "trekk-meg-bekreft": trekk_meg_bekreft,
    "trekk-meg-dialog": trekk_meg_dialog,
    "trukket-seg": trukket_seg,
    "ikke-lenger-valgt": ikke_lenger_valgt,
    "mine-oppdrag-hjelper-tidligere": mine_oppdrag_hjelper_tidligere,
    # Story 3.5 (også «mine-oppdrag», «mine-oppdrag-hjelper» og de tomme fanene, med gruppene)
    "mine-oppdrag-trakk-seg": mine_oppdrag_trakk_seg,
    "oppdrag-detaljer-trakk-seg": oppdrag_detaljer_trakk_seg,
    # Story 4.1
    "utfort-eier": utfort_eier,
    "utfort-hjelper": utfort_hjelper,
    "utfort-dato": utfort_dato,
    "utfort-bekreft": utfort_bekreft,
    "utfort-dialog": utfort_dialog,
    "markert-utfort": markert_utfort,
    # Story 4.2
    "tilbakemelding-skjema": tilbakemelding_skjema,
    "tilbakemelding-feltfeil": tilbakemelding_feltfeil,
    "tilbakemelding-gitt": tilbakemelding_gitt,
    # Story 4.4
    "rediger-profil": rediger_profil,
    "rediger-profil-feil": rediger_profil_feil,
    "profil-oppdatert": profil_oppdatert,
    # Story 4.5
    "slett-konto": slett_konto,
    "slett-konto-feil": slett_konto_feil,
    "konto-slettet": konto_slettet,
    "slettet-bruker": slettet_bruker,
    # Story 7.1
    "meldinger": meldinger_med_samtaler,
    "meldinger-tom": meldinger_tom,
    # Story 7.2
    "meldinger-uleste": meldinger_med_uleste,
    "meny-to-tall": meny_med_to_tall,
    "samtale": samtale_kan_skrive,
    "samtale-sendt": samtale_sendt,
    "samtale-feil": samtale_feil,
    "samtale-kan-ikke-skrive": samtale_kan_ikke_skrive,
    "oppdrag-detaljer-skriv-til": detaljer_skriv_til,
}

# «Nytt oppdrag» på én skjerm ved 768 px (nettbrett): de samme tilstandene som i to steg.
SIDER_EN_SKJERM = ("nytt-oppdrag", "nytt-oppdrag-steg-2", "nytt-oppdrag-feil")


@pytest.fixture
def hjelpere(logg_inn_som_kari, logg_inn_som, bruker_id, tilstand) -> dict:
    return {
        "logg_inn_som_kari": logg_inn_som_kari, "logg_inn_som": logg_inn_som,
        "bruker_id": bruker_id, "tilstand": tilstand,
    }


def alvorlige_brudd(page: Page) -> list[str]:
    """axe-brudd med impact «serious» eller «critical», én linje per element."""
    resultat = axe.run(page)
    linjer = []
    for brudd in resultat.response["violations"]:
        if brudd.get("impact") not in ALVORLIGE:
            continue
        for node in brudd["nodes"]:
            selektor = " ".join(str(del_) for del_ in node["target"])
            linjer.append(f"{brudd['id']} ({brudd['impact']}): {selektor} – {brudd['help']}")
    return linjer


RULLING = "() => [document.documentElement.scrollWidth, document.documentElement.clientWidth]"

# Ved feil: de innerste elementene som går forbi høyrekanten, så feilmeldingen sier hva som stikker ut.
FOR_BREDE = r"""() => {
  const kant = document.documentElement.clientWidth;
  const brede = [...document.querySelectorAll("body *")].filter((el) => el.getBoundingClientRect().right > kant + 0.5);
  return brede
    .filter((el) => !brede.some((annet) => annet !== el && el.contains(annet)))
    .slice(0, 5)
    .map((el) => `${el.tagName.toLowerCase()}${el.className ? "." + [...el.classList].join(".") : ""}`
      + ` (høyre ${el.getBoundingClientRect().right.toFixed(1)} px): «${(el.textContent || "").trim().slice(0, 40)}»`);
}"""


def test_tilbakemelding_vises_pa_profilen(page: Page, hjelpere: dict) -> None:
    """FR-20, FR-21: en ny tilbakemelding oppdaterer mottakerens profil."""
    sti = f"/profil/{hjelpere['bruker_id']('sofie@eksempel.no')}"
    hjelpere["logg_inn_som"](page, JONAS)
    page.goto(sti)
    expect(page.get_by_text("Ingen vurderinger ennå", exact=True)).to_be_visible()
    page.goto("/mine-oppdrag?fane=hjelper")
    page.get_by_role("link", name="Sette opp skriver", exact=True).click()
    page.get_by_role("radio", name="4 av 5 stjerner", exact=True).check()
    page.get_by_label("Kommentar (valgfritt)").fill("Godt samarbeid om skriveren.")
    page.get_by_role("button", name="Send", exact=True).click()
    expect(page.locator("#kvittering")).to_be_visible()
    page.goto(sti)
    snitt = page.get_by_text("4,0 av 5, 1 vurdering", exact=True)
    expect(snitt).to_be_visible()
    expect(snitt).to_have_css("font-weight", "700")
    stjernerad = page.locator(".profilstjerner").first
    expect(stjernerad).to_have_css("column-gap", "4px")
    stjerner = stjernerad.locator("svg")
    expect(stjerner).to_have_count(5)
    stiler = stjerner.evaluate_all(
        "(stjerner) => stjerner.map((stjerne) => {"
        "const stil = getComputedStyle(stjerne); return [stil.fill, stil.stroke];"
        "})"
    )
    fyll, strek = stiler[0]
    assert fyll == strek and fyll != "none"
    assert stiler[:4] == [[fyll, strek]] * 4
    assert stiler[4][0] == "none"
    assert stiler[4][1] != strek
    expect(page.get_by_text("Godt samarbeid om skriveren.", exact=True)).to_be_visible()
    expect(page.get_by_role("link", name="Jonas Dahl", exact=True)).to_be_visible()


def test_axe_og_rulling_fanger_bevisst_brudd(page: Page) -> None:
    """Kanari for akseptansekriterium 3: sjekkene i T1 kan faktisk feile."""
    page.set_viewport_size({"width": 320, "height": 640})
    page.set_content(
        '<!doctype html><html lang="nb"><head><title>Kanari</title></head><body><main>'
        '<h1>Kanari</h1><input type="text"><div style="width: 400px">bred</div>'
        "</main></body></html>"
    )
    brudd = alvorlige_brudd(page)
    assert any(linje.startswith("label (critical)") for linje in brudd), brudd
    scroll, klient = page.evaluate(RULLING)
    assert scroll > klient, (scroll, klient)
    brede = page.evaluate(FOR_BREDE)
    assert len(brede) == 1 and brede[0].startswith("div (høyre 4"), brede


@pytest.mark.parametrize("bredde", BREDDER_AXE, ids=lambda b: f"{b}px")
@pytest.mark.parametrize("side", list(SIDER))
def test_axe_ingen_alvorlige_brudd(page: Page, hjelpere: dict, side: str, bredde: int) -> None:
    """NFR-6, SM-5: ingen brudd «serious» eller «critical» ved 360 og 1280 px."""
    page.set_viewport_size({"width": bredde, "height": HOYDE})
    SIDER[side](page, hjelpere)
    brudd = alvorlige_brudd(page)
    assert not brudd, f"axe fant brudd på «{side}» ved {bredde} px:\n" + "\n".join(brudd)


@pytest.mark.parametrize("side", SIDER_EN_SKJERM)
def test_nytt_oppdrag_pa_en_skjerm_ved_768(page: Page, hjelpere: dict, side: str) -> None:
    """NFR-6, UX-DR16, SM-5: fra 768 px står «Nytt oppdrag» på én skjerm, uten brudd i axe."""
    page.set_viewport_size({"width": 768, "height": HOYDE})
    SIDER[side](page, hjelpere)
    expect(page.get_by_role("heading", level=1)).to_have_text("Nytt oppdrag")
    expect(page.get_by_role("heading", level=2, name="Når og hvor?")).to_be_visible()
    expect(page.get_by_role("button", name="Neste")).to_be_hidden()
    brudd = alvorlige_brudd(page)
    assert not brudd, f"axe fant brudd på «{side}» på én skjerm ved 768 px:\n" + "\n".join(brudd)


@pytest.mark.parametrize("side", list(SIDER))
def test_ingen_vannrett_rulling_ved_320(page: Page, hjelpere: dict, side: str) -> None:
    """NFR-7, UX-DR31: ingen vannrett rulling ved 320 px."""
    page.set_viewport_size({"width": 320, "height": 640})
    SIDER[side](page, hjelpere)
    scroll, klient = page.evaluate(RULLING)
    assert scroll <= klient, (
        f"Vannrett rulling på «{side}» ved 320 px: scrollWidth {scroll} > clientWidth {klient}; "
        f"{page.evaluate(FOR_BREDE)}"
    )


@pytest.mark.parametrize(
    "side",
    [
        "oppdrag-detaljer",
        "oppdrag-detaljer-med-bilde",
        "tilbakemelding-skjema",
        "tilbakemelding-feltfeil",
        "nytt-oppdrag-steg-2",
        "mine-oppdrag-med-hjelper",
        "oversikt",
    ],
)
def test_stor_tekst_og_tekstavstand_ved_320(page: Page, hjelpere: dict, side: str) -> None:
    """NFR-6, NFR-7 (story 6.1, T4): logo, kvittering, feiloppsummering, status- og kategorimerker brytes
    ved 200 % tekst og tekstavstand etter WCAG 1.4.12, uten vannrett rulling ved 320 px. «oversikt»
    dekker kategorifilteret, der «Bærehjelp/flytting» må kunne brytes (T4, tilleggsrunde 8.12.2026)."""
    page.set_viewport_size({"width": 320, "height": 640})
    SIDER[side](page, hjelpere)
    page.add_style_tag(content="html { font-size: 200%; }")
    scroll, klient = page.evaluate(RULLING)
    assert scroll <= klient, f"«{side}» med 200 % tekst: scrollWidth {scroll} > clientWidth {klient}; {page.evaluate(FOR_BREDE)}"

    page.add_style_tag(content="""
        * { line-height: 1.5 !important; letter-spacing: .12em !important; word-spacing: .16em !important; }
        p { margin-bottom: 2em !important; }
    """)
    scroll, klient = page.evaluate(RULLING)
    assert scroll <= klient, (
        f"«{side}» med 200 % tekst og tekstavstand: scrollWidth {scroll} > clientWidth {klient}; "
        f"{page.evaluate(FOR_BREDE)}"
    )

    page.get_by_role("link", name="Hopp til innholdet").focus()
    scroll, klient = page.evaluate(RULLING)
    assert scroll <= klient, (
        f"«{side}» med fokus på «Hopp til innholdet»: scrollWidth {scroll} > clientWidth {klient}; "
        f"{page.evaluate(FOR_BREDE)}"
    )


KOLONNER_I_BUNNMENYEN = (
    "() => getComputedStyle(document.querySelector('.meny--bunn .meny__liste'))"
    ".gridTemplateColumns.split(' ').length"
)


def test_bunnmenyen_far_to_rader_ved_stor_tekst(page: Page, hjelpere: dict) -> None:
    """NFR-6, NFR-7 (T4, 8.12.2026): ved 320 px har bunnmenyen fire valg på én rad med vanlig tekst,
    men to rader med to valg ved 200 % tekst, så menyordene ikke brytes midt i."""
    page.set_viewport_size({"width": 320, "height": 640})
    oversikt(page, hjelpere)
    assert page.evaluate(KOLONNER_I_BUNNMENYEN) == 4
    page.add_style_tag(content="html { font-size: 200%; }")
    assert page.evaluate(KOLONNER_I_BUNNMENYEN) == 2
    scroll, klient = page.evaluate(RULLING)
    assert scroll <= klient, f"scrollWidth {scroll} > clientWidth {klient}; {page.evaluate(FOR_BREDE)}"


def test_kategorifilteret_brytes_etter_skrastreken(page: Page, hjelpere: dict) -> None:
    """NFR-6, NFR-7 (T4, 8.12.2026): ved 320 px og 200 % tekst brytes «Bærehjelp/flytting» ved
    skråstreken, ikke midt i et ord. Om skråstreken havner før eller etter bruddet, avhenger av
    skrifttypen, så begge godtas."""
    page.set_viewport_size({"width": 320, "height": 640})
    oversikt(page, hjelpere)
    page.add_style_tag(content="html { font-size: 200%; }")
    linjer = page.locator("a.kategoriknapp--filter", has_text="flytting").evaluate(
        """(lenke) => {
            const tekst = [...lenke.querySelectorAll('span')].at(-1);
            const omrade = document.createRange();
            omrade.selectNodeContents(tekst);
            const stykker = [];
            const gange = document.createTreeWalker(tekst, NodeFilter.SHOW_TEXT);
            let node, linje = '', topp = null;
            while ((node = gange.nextNode())) {
                for (let i = 0; i < node.length; i++) {
                    omrade.setStart(node, i); omrade.setEnd(node, i + 1);
                    const y = Math.round(omrade.getBoundingClientRect().top);
                    if (topp !== null && y !== topp) { stykker.push(linje); linje = ''; }
                    topp = y; linje += node.data[i];
                }
            }
            stykker.push(linje);
            return stykker;
        }"""
    )
    assert linjer in (["Bærehjelp/", "flytting"], ["Bærehjelp", "/flytting"]), linjer
