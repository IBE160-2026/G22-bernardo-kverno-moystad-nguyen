"""FR-23 og FR-24: brukeren styrer forslagene i «Nytt oppdrag»."""

import asyncio
import json
from threading import Event
from urllib.parse import parse_qs, urlsplit

import pytest
from playwright.sync_api import expect

from app.ki import service
from app.ki.mock import Mock

from .conftest import KARI, fyll_ut_nytt_oppdrag

pytestmark = pytest.mark.e2e


def test_forslag_brukes_per_felt_og_erstattes(page, logg_inn_som_kari, antall_oppdrag):
    logg_inn_som_kari(page)
    assert antall_oppdrag("Min egen tittel") == 0
    page.goto("/oppdrag/ny")
    beskrivelse = page.locator("#beskrivelse")
    tittel = page.locator("#tittel")
    knapp = page.get_by_role("button", name="Få forslag")
    expect(knapp).to_be_visible()
    expect(knapp).to_be_disabled()
    expect(page.get_by_text("Skriv minst 10 tegn for å få forslag.")).to_be_visible()
    expect(page.get_by_text("Forslagene lages i appen.")).to_be_visible()

    beskrivelse.fill("måke snø i innkjørselen")
    tittel.fill("Min egen tittel")
    with page.expect_request("**/oppdrag/forslag") as kall:
        knapp.click()
    assert kall.value.headers["x-fragment"] == "1"
    assert "multipart/form-data" in kall.value.headers["content-type"]
    expect(page.locator("#ki-status")).to_have_text("Forslagene er klare.")
    expect(knapp).to_be_focused()
    expect(tittel).to_have_value("Min egen tittel")

    tittelboks = page.get_by_role("group", name="Forslag til tittel")
    tittelboks.get_by_role("button", name="Ikke bruk").click()
    expect(tittel).to_be_focused()
    expect(tittel).to_have_value("Min egen tittel")
    expect(tittelboks).to_have_count(0)

    kategoriboks = page.get_by_role("group", name="Forslag til kategori")
    kategoriboks.get_by_role("button", name="Bruk", exact=True).click()
    radio = page.locator("#kategori-snomaking")
    expect(radio).to_be_checked()
    expect(radio).to_be_focused()
    expect(beskrivelse).to_have_value("måke snø i innkjørselen")

    # En ny beskrivelse gir nøyaktig én boks per felt og erstatter tidligere forslag.
    beskrivelse.fill("klippe plenen min")
    knapp.click()
    boks = page.get_by_role("group", name="Forslag til beskrivelse")
    expect(boks).to_contain_text("Klippe plenen min.")
    expect(page.locator("[data-ki-felt]")).to_have_count(3)
    boks.get_by_role("button", name="Bruk", exact=True).click()
    expect(beskrivelse).to_have_value("Klippe plenen min.")
    expect(beskrivelse).to_be_focused()
    expect(tittel).to_have_value("Min egen tittel")
    assert antall_oppdrag("Min egen tittel") == 0


def test_venter_med_fokus_og_bruker_beskrivelse_uten_tips(page, logg_inn_som_kari, monkeypatch):
    frigi = Event()
    foreslatt = "Kan noen måke snøen i innkjørselen?"
    tips = "Skriv gjerne hvor stor innkjørselen er."

    class Tipstilbyder(Mock):
        async def foresla(self, beskrivelse):
            assert await asyncio.to_thread(frigi.wait, 5)
            return json.dumps({
                "kategori": "snomaking", "tittel": "Måke snø",
                "beskrivelse": foreslatt, "tips": tips,
            })

    monkeypatch.setitem(service._UTGAVER, "mock", Tipstilbyder())
    logg_inn_som_kari(page)
    page.goto("/oppdrag/ny")
    beskrivelse = page.locator("#beskrivelse")
    beskrivelse.fill("måke snø i innkjørselen")
    page.get_by_role("button", name="Få forslag").click()
    try:
        venter = page.get_by_role("button", name="Lager forslag …")
        expect(venter).to_be_focused()
        expect(venter).to_have_attribute("aria-disabled", "true")
        expect(page.get_by_role("status").filter(has_text="Lager forslag …")).to_have_count(1)
    finally:
        frigi.set()

    boks = page.get_by_role("group", name="Forslag til beskrivelse")
    expect(boks).to_contain_text(tips)
    boks.get_by_role("button", name="Bruk", exact=True).click()
    expect(beskrivelse).to_have_value(foreslatt)


def test_ki_feil_erstatter_boksene_og_tillater_publisering(
    page, logg_inn_som_kari, tilstand, antall_oppdrag,
):
    logg_inn_som_kari(page)
    tittel = "Publisert etter KI-feil"
    fyll_ut_nytt_oppdrag(page, tittel=tittel)
    knapp = page.get_by_role("button", name="Få forslag")
    knapp.click()
    expect(page.locator("[data-ki-felt]")).to_have_count(3)

    tilstand(page, ki="feil")
    knapp.click()
    expect(page.get_by_role("alert").filter(has_text="Vi fikk ikke laget forslag")).to_be_visible()
    expect(page.locator("[data-ki-felt]")).to_have_count(0)
    expect(page.locator("#tittel")).to_have_value(tittel)
    page.get_by_role("button", name="Publiser").click()
    expect(page.get_by_role("heading", level=1)).to_have_text(tittel)
    assert antall_oppdrag(tittel) == 1


def test_ki_med_utlopt_sesjon_lenker_til_nytt_oppdrag(page, logg_inn_som_kari):
    logg_inn_som_kari(page)
    page.goto("/oppdrag/ny")
    tekst = "måke snø i innkjørselen"
    beskrivelse = page.locator("#beskrivelse")
    beskrivelse.fill(tekst)
    page.context.clear_cookies(name="sesjon")
    page.get_by_role("button", name="Få forslag").click()

    varsel = page.get_by_role("alert").filter(has_text="Du må logge inn igjen.")
    expect(varsel).to_be_visible()
    expect(beskrivelse).to_have_value(tekst)
    lenke = varsel.get_by_role("link", name="Logg inn")
    assert parse_qs(urlsplit(lenke.get_attribute("href")).query)["neste"] == ["/oppdrag/ny"]
    lenke.click()
    page.get_by_label("E-post").fill(KARI.epost)
    page.locator("#passord").fill(KARI.passord)
    page.get_by_role("button", name="Logg inn").click()
    expect(page).to_have_url("/oppdrag/ny")


def test_forslag_er_skjult_uten_javascript(browser, browser_context_args, logg_inn_som_kari):
    with browser.new_context(**browser_context_args, java_script_enabled=False) as kontekst:
        side = kontekst.new_page()
        logg_inn_som_kari(side)
        side.goto("/oppdrag/ny")
        expect(side.locator("[data-ki-url] button")).to_be_hidden()
        expect(side.get_by_role("button", name="Publiser")).to_be_visible()
