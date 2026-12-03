"""FR-23–FR-25: fragment, sesjon, kvote og leverandørens innsyn."""

import asyncio
import json
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier

import pytest
from sqlalchemy import delete, event, func, select
from starlette.requests import Request

from app.core import klokke
from app.core.db import lag_sesjonsfabrikk
from app.identity.models import Bruker
from app.ki import service
from app.ki.models import KiBruk
from app.ki.mock import Mock
from app.oppdrag.models import Interesse, Melding, Oppdrag, Oppdragsbilde, Samtale
from app.oppdrag.routes import _registrer_ki_bruk

STI = "/oppdrag/forslag"
FRAGMENT = {"X-Fragment": "1"}


def _token(klient, sti="/oppdrag/ny"):
    return re.search(r'name="csrf_token" value="([^"]+)"', klient.get(sti).text)[1]


def _send(klient, token, tekst="måke snø i innkjørselen", **ekstra):
    return klient.post(
        STI, headers=FRAGMENT,
        data={"csrf_token": token, "beskrivelse": tekst, **ekstra},
        follow_redirects=False,
    )


def test_validerer_for_kvote_og_sjekker_csrf(klient, lag_bruker, logg_inn_som, db):
    logg_inn_som(klient, lag_bruker())
    token = _token(klient)
    svar = _send(klient, token, " kort ")
    assert svar.status_code == 200
    assert 'role="alert"' in svar.text
    assert _send(klient, "ugyldig").status_code == 403
    assert db.scalar(select(func.count()).select_from(KiBruk)) == 0


def test_redigering_har_ikke_forslagskontroll(klient, lag_oppdrag, lag_bruker, logg_inn_som):
    bruker = lag_bruker()
    oppdrag = lag_oppdrag(oppdragsgiver=bruker)
    logg_inn_som(klient, bruker)
    svar = klient.get(f"/oppdrag/{oppdrag.id}/rediger")
    assert svar.status_code == 200
    assert "Få forslag" not in svar.text
    assert "js/ki.js" not in svar.text


def test_401_fragment(klient, lag_bruker, logg_inn_som, sett_na):
    logg_inn_som(klient, lag_bruker())
    token = _token(klient)
    sett_na(klokke.na() + timedelta(days=100))
    svar = _send(klient, token)
    assert svar.status_code == 401
    assert "Du må logge inn igjen." in svar.text


def test_kvote_ryddes_og_er_per_bruker(klient, lag_bruker, logg_inn_som, db):
    bruker = lag_bruker()
    logg_inn_som(klient, bruker)
    token = _token(klient)
    na = klokke.na()
    db.add_all([KiBruk(bruker_id=bruker.id, tidspunkt=na) for _ in range(19)])
    db.add(KiBruk(bruker_id=bruker.id, tidspunkt=na - timedelta(minutes=61)))
    db.commit()

    assert 'data-ki-felt="kategori"' in _send(klient, token).text
    svar = _send(klient, token)
    assert svar.status_code == 200
    assert "mange forslag den siste timen" in svar.text
    assert db.scalar(select(func.count()).select_from(KiBruk)) == 20

    logg_inn_som(klient, lag_bruker())
    assert 'data-ki-felt="kategori"' in _send(klient, _token(klient)).text


def test_leverandor_far_bare_beskrivelsen_og_fragmentet_escaper(
    app, klient, lag_bruker, logg_inn_som, sesjonsfabrikk,
):
    logg_inn_som(klient, lag_bruker())
    assert "Forslagene lages i appen. Teksten sendes ikke ut." in klient.get("/oppdrag/ny").text

    kvotesesjon = None
    kvote_committet = False

    def identifiser_kvotesesjon(sesjon):
        nonlocal kvotesesjon
        if any(isinstance(rad, KiBruk) for rad in sesjon.new):
            kvotesesjon = sesjon

    def noter_commit(sesjon):
        nonlocal kvote_committet
        if sesjon is kvotesesjon:
            kvote_committet = True

    class Dobbel(Mock):
        def sender_eksternt(self):
            return True

        async def foresla(self, beskrivelse):
            assert kvote_committet
            assert kvotesesjon is not None and not kvotesesjon.in_transaction()
            assert beskrivelse == "Jeg trenger hjelp"
            return json.dumps({
                "kategori": "hage",
                "tittel": "<b>Hjelp</b>",
                "beskrivelse": "<script>ikke kjør</script>",
                "tips": "<b>Frivillig tips</b>",
            })

    app.state.ki_utgave = Dobbel()
    assert (
        "Teksten i beskrivelsen sendes til en ekstern KI-tjeneste for å lage forslag."
        in klient.get("/oppdrag/ny").text
    )
    token = _token(klient)
    event.listen(sesjonsfabrikk, "before_commit", identifiser_kvotesesjon)
    event.listen(sesjonsfabrikk, "after_commit", noter_commit)
    try:
        svar = _send(klient, token, "  Jeg trenger hjelp  ", tittel="Skal ikke sendes")
    finally:
        event.remove(sesjonsfabrikk, "before_commit", identifiser_kvotesesjon)
        event.remove(sesjonsfabrikk, "after_commit", noter_commit)
    assert svar.status_code == 200
    assert "&lt;script&gt;ikke kjør&lt;/script&gt;" in svar.text
    assert "&lt;b&gt;Frivillig tips&lt;/b&gt;" in svar.text
    assert "<script>" not in svar.text


def test_forslag_endrer_ikke_oppdrag(klient, lag_bruker, lag_oppdrag, logg_inn_som, db):
    """R12, FR-23, FR-24: forslaget lagrer eller endrer aldri et oppdrag."""
    bruker = lag_bruker()
    lag_oppdrag(oppdragsgiver=bruker)
    lag_oppdrag()
    logg_inn_som(klient, bruker)

    def oppdragsrader():
        db.expire_all()
        rader = db.execute(select(Oppdrag.__table__).order_by(Oppdrag.id)).mappings()
        return [dict(rad) for rad in rader]

    def antall_rader():
        return {
            modell.__tablename__: db.scalar(select(func.count()).select_from(modell))
            for modell in (Oppdragsbilde, Interesse, Samtale, Melding)
        }

    for_forslag = oppdragsrader()
    antall_for = antall_rader()
    svar = _send(
        klient, _token(klient), "Klippe hekken og rake løv i hagen.",
        tittel="Ny tittel", kategori="hage", postnummer="5006",
    )
    assert svar.status_code == 200
    assert 'data-ki-felt="kategori"' in svar.text
    assert oppdragsrader() == for_forslag
    assert antall_rader() == antall_for
    assert len(for_forslag) == 2


def test_samtidige_kvoteforsok_deler_siste_plass_i_postgres(motor, app, monkeypatch):
    if motor.dialect.name != "postgresql":
        pytest.skip("Tester brukerradlås i PostgreSQL")

    fabrikken = lag_sesjonsfabrikk(motor)
    monkeypatch.setattr(app.state, "sesjonsfabrikk", fabrikken)
    with fabrikken.begin() as db:
        bruker = Bruker(navn="Samtidig kvotetest", opprettet=klokke.na())
        db.add(bruker)
        db.flush()
        bruker_id = bruker.id
        db.add_all([KiBruk(bruker_id=bruker_id, tidspunkt=klokke.na()) for _ in range(19)])

    start = Barrier(2)

    def be_om_forslag():
        start.wait(timeout=5)
        request = Request({"type": "http", "app": app})
        return _registrer_ki_bruk(request, bruker_id)

    try:
        with ThreadPoolExecutor(max_workers=2) as traader:
            kall = [traader.submit(be_om_forslag) for _ in range(2)]
            assert sorted(fremtid.result(timeout=10) for fremtid in kall) == [False, True]
    finally:
        with fabrikken.begin() as db:
            db.execute(delete(KiBruk).where(KiBruk.bruker_id == bruker_id))
            db.execute(delete(Bruker).where(Bruker.id == bruker_id))


@pytest.mark.parametrize("variant", ["json", "kategori", "lengde", "tidsfrist"])
def test_leverandorfeil_gir_samme_feilfragment(
    app, klient, lag_bruker, logg_inn_som, monkeypatch, variant,
):
    logg_inn_som(klient, lag_bruker())
    token = _token(klient)
    app.state.ki_utgave = "feil"
    feil = _send(klient, token)

    class Ugyldig(Mock):
        async def foresla(self, beskrivelse):
            gyldig = {"kategori": "hage", "tittel": "Hjelp i hagen", "beskrivelse": "Jeg trenger hjelp."}
            if variant == "tidsfrist":
                await asyncio.sleep(0.05)
            if variant == "json":
                return "ugyldig JSON"
            if variant == "kategori":
                gyldig["kategori"] = "ukjent"
            if variant == "lengde":
                gyldig["tittel"] = "ab"
            return json.dumps(gyldig)

    monkeypatch.setattr(service, "FRIST_SEKUNDER", 0.01)
    app.state.ki_utgave = Ugyldig()
    ugyldig = _send(klient, token)
    assert feil.status_code == ugyldig.status_code == 200
    assert feil.text == ugyldig.text
    assert 'role="alert"' in feil.text
