"""Tilbakemelding over HTTP (FR-18, FR-20, NFR-5, NFR-12, AD-7, UX-DR22)."""

import pytest
from sqlalchemy import select

from app import seed
from app.oppdrag import routes
from app.oppdrag.models import Tilbakemelding
from app.oppdrag.service import gi_tilbakemelding

from ..core.test_render import les_side
from ..core.test_utlopt_innlogging import logg_inn_pa_401
from .test_interesse import csrf, feilmelding, hjelper_rader, post
from .test_mine_oppdrag import menytall, rader as lagt_ut_rader
from .test_redigere import KONFLIKT, hent_testbruker, oppdrag_med_tittel
from .test_trenger_handling import grupper
from .test_utfort import BOKHYLLE, LUFTE, LYSPAERE, eksempeldata, som  # noqa: F401  (fiksturer)
from .test_velge import kvittering

SKRIVER = "Sette opp skriver"


def rader(db, oppdrag_id):
    return db.scalars(select(Tilbakemelding).where(Tilbakemelding.oppdrag_id == oppdrag_id)).all()


def send(klient, oppdrag_id, **felt):
    return post(klient, oppdrag_id, "tilbakemelding", **felt)


def test_skjemaet_og_en_rad_per_part(som, db):
    """FR-18, FR-20, AD-7, UX-DR17: feltnavn, stjerner, kvittering, mottaker og gruppene."""
    oppdrag = oppdrag_med_tittel(db, SKRIVER)
    klient = som("jonas")
    html = klient.get(f"/oppdrag/{oppdrag.id}").text
    assert "Hvordan gikk det med Sofie Lie?" in html
    assert "Kommentaren vises i Sofie Lies profil." in html
    assert "0 av 500 tegn" in html
    elementer = [a for t, a in les_side(html).tagger if t == "input" and a.get("name") == "vurdering"]
    assert [a["value"] for a in elementer] == list("12345")
    assert all("checked" not in a for a in elementer)
    assert {a["name"] for t, a in les_side(html).tagger if t in ("input", "textarea") and "name" in a} == {
        "csrf_token", "vurdering", "kommentar",
    }
    mine = klient.get("/mine-oppdrag?fane=hjelper").text
    assert SKRIVER in dict(grupper(mine))["Trenger handling"]
    assert menytall(mine, "topp")[0] == "2"
    assert "Gi tilbakemelding" in next(rad["blokk"] for rad in hjelper_rader(mine) if rad["tittel"] == SKRIVER)
    svar = send(klient, oppdrag.id, vurdering="5", kommentar="<script>alert(1)</script>", mottaker="1")
    assert (svar.status_code, svar.headers["location"]) == (303, f"/oppdrag/{oppdrag.id}")
    html = klient.get(svar.headers["location"]).text
    assert kvittering(html) == "Takk! Tilbakemeldingen er lagt til i Sofie Lies profil."
    assert "Din tilbakemelding til Sofie Lie" in html
    assert "Hvordan gikk det" not in html
    assert "«&lt;script&gt;alert(1)&lt;/script&gt;»" in html
    assert "Fra Jonas Dahl · 24. nov. · Sofie Lie var oppdragsgiver" in html
    (rad,) = rader(db, oppdrag.id)
    assert (rad.giver_id, rad.mottaker_id, rad.vurdering, rad.kommentar) == (
        hent_testbruker(db, "jonas").id, oppdrag.oppdragsgiver_id, 5, "<script>alert(1)</script>",
    )
    mine = klient.get("/mine-oppdrag?fane=hjelper").text
    assert SKRIVER in dict(grupper(mine))["Ferdige"]
    assert menytall(mine, "topp")[0] == "1"
    assert "Gi tilbakemelding" not in next(rad["blokk"] for rad in hjelper_rader(mine) if rad["tittel"] == SKRIVER)
    assert send(klient, oppdrag.id, vurdering="4").status_code == 303
    assert KONFLIKT in feilmelding(klient.get(svar.headers["location"]).text)
    assert len(rader(db, oppdrag.id)) == 1
    klient = som("sofie")
    mine = klient.get("/mine-oppdrag?fane=lagt-ut").text
    assert SKRIVER in dict(grupper(mine))["Trenger handling"]
    assert menytall(mine, "topp")[0] == "2"
    assert next(rad["merker"] for rad in lagt_ut_rader(mine) if rad["tittel"] == SKRIVER) == ["Gi tilbakemelding"]
    assert send(klient, oppdrag.id, vurdering="4", kommentar="  ").status_code == 303
    html = klient.get(svar.headers["location"]).text
    assert "Din tilbakemelding til Jonas Dahl" in html
    assert "Jonas Dahl var hjelper" in html
    tilbakemelding = html.split('aria-labelledby="gitt-tilbakemelding"', 1)[1].split("</section>", 1)[0]
    assert tilbakemelding.count("<p") == 2  # vurdering og metalinje
    assert [rad.kommentar for rad in rader(db, oppdrag.id) if rad.vurdering == 4] == [None]
    mine = klient.get("/mine-oppdrag?fane=lagt-ut").text
    assert SKRIVER in dict(grupper(mine))["Ferdige"]
    assert menytall(mine, "topp")[0] == "1"
    assert next(rad["merker"] for rad in lagt_ut_rader(mine) if rad["tittel"] == SKRIVER) == []


@pytest.mark.parametrize("vurdering,kommentar", [
    ("", "behold meg"), ("0", "behold meg"), ("6", "behold meg"), ("x", "behold meg"),
    ("4", "a" * 501), ("", "a" * 501),
])
def test_feltfeil_beholder_skjemaet(som, db, vurdering, kommentar):
    oppdrag = oppdrag_med_tittel(db, SKRIVER)
    svar = send(som("jonas"), oppdrag.id, vurdering=vurdering, kommentar=kommentar)
    assert svar.status_code == 422
    assert svar.text.count("Velg antall stjerner.") == (2 if vurdering != "4" else 0)
    assert svar.text.count("Teksten kan ha høyst 500 tegn. Nå har den 501.") == (2 if len(kommentar) == 501 else 0)
    assert kommentar in svar.text
    assert ('value="4" checked' in svar.text) == (vurdering == "4")
    assert not rader(db, oppdrag.id)


@pytest.mark.parametrize("navn,tittel,status", [
    ("kari", SKRIVER, 404), ("jonas", BOKHYLLE, 303),
    ("kari", LUFTE, 303), ("kari", "Måke snø i innkjørselen", 303),
])
@pytest.mark.parametrize("vurdering", ["4", ""])
def test_avvist_status_eller_part(som, db, navn, tittel, status, vurdering):
    oppdrag = oppdrag_med_tittel(db, tittel)
    klient = som(navn)
    svar = send(klient, oppdrag.id, vurdering=vurdering)
    assert svar.status_code == status
    if status == 303:
        assert KONFLIKT in feilmelding(klient.get(svar.headers["location"]).text)
    assert not rader(db, oppdrag.id)


@pytest.mark.parametrize("vurdering", ["4", ""])
def test_slettet_motpart(som, db, vurdering):
    oppdrag = oppdrag_med_tittel(db, SKRIVER)
    hent_testbruker(db, "sofie").slettet_tidspunkt = oppdrag.tidspunkt
    db.commit()
    klient = som("jonas")
    assert "Hvordan gikk det" not in klient.get(f"/oppdrag/{oppdrag.id}").text
    assert SKRIVER in dict(grupper(klient.get("/mine-oppdrag?fane=hjelper").text))["Ferdige"]
    svar = send(klient, oppdrag.id, vurdering=vurdering)
    assert svar.status_code == 303
    assert KONFLIKT in feilmelding(klient.get(svar.headers["location"]).text)
    assert not rader(db, oppdrag.id)


def test_feltfeil_etter_at_tilbakemelding_er_gitt(som, db):
    oppdrag = oppdrag_med_tittel(db, SKRIVER)
    klient = som("jonas")
    assert send(klient, oppdrag.id, vurdering="4").status_code == 303

    svar = send(klient, oppdrag.id, vurdering="", kommentar="Fra en gammel fane")

    assert svar.status_code == 303
    assert KONFLIKT in feilmelding(klient.get(svar.headers["location"]).text)
    (rad,) = rader(db, oppdrag.id)
    assert (rad.vurdering, rad.kommentar) == (4, None)


def test_skjema_forsvinner_for_feltfeil_vises(som, db, monkeypatch):
    oppdrag = oppdrag_med_tittel(db, SKRIVER)
    vis_detaljer = routes._vis_detaljer

    def vis_etter_ny_innsending(request, sesjon, oppdrag_id, innlogget, **felt):
        if felt.get("tilbakemeldingsfeil"):
            with sesjon.begin():
                gi_tilbakemelding(
                    sesjon, oppdrag_id, giver_id=innlogget.bruker_id, vurdering=5, kommentar=None
                )
        return vis_detaljer(request, sesjon, oppdrag_id, innlogget, **felt)

    monkeypatch.setattr(routes, "_vis_detaljer", vis_etter_ny_innsending)
    klient = som("jonas")

    svar = send(klient, oppdrag.id, vurdering="")

    assert svar.status_code == 303
    assert KONFLIKT in feilmelding(klient.get(svar.headers["location"]).text)
    (rad,) = rader(db, oppdrag.id)
    assert rad.vurdering == 5


@pytest.mark.parametrize(("navn", "maal"), [("jonas", "/"), ("sofie", "/mine-oppdrag?fane=lagt-ut")])
def test_tilbake_fra_post_stien_for_tilbakemelding(som, db, navn, maal):
    oppdrag = oppdrag_med_tittel(db, SKRIVER)
    sti = f"/oppdrag/{oppdrag.id}"
    svar = som(navn).get(sti, headers={"referer": f"http://testserver{sti}/tilbakemelding"})
    assert svar.status_code == 200
    assert f'<a class="tekstknapp" href="{maal}">Tilbake</a>' in svar.text


def test_utlopt_innlogging_og_manglende_csrf(som, db):
    oppdrag = oppdrag_med_tittel(db, SKRIVER)
    klient = som("jonas")
    sti = f"/oppdrag/{oppdrag.id}/tilbakemelding"
    assert klient.post(sti, data={"vurdering": "4"}).status_code == 403
    nokkel = csrf(klient)
    klient.cookies.delete("sesjon")
    svar = klient.post(sti, data={"csrf_token": nokkel, "vurdering": "4", "kommentar": "Bra"})
    assert svar.status_code == 401
    assert not rader(db, oppdrag.id)
    bruker = next(t for t in seed.TESTBRUKERE if t.epost == "jonas@eksempel.no")
    svar = logg_inn_pa_401(klient, svar.text, bruker.epost, bruker.passord)
    assert (svar.status_code, svar.headers["location"]) == (303, f"/oppdrag/{oppdrag.id}")
    (rad,) = rader(db, oppdrag.id)
    assert (rad.vurdering, rad.kommentar) == (4, "Bra")


def test_seed_viser_egen_gitt_tilbakemelding(som, db):
    lyspaere = oppdrag_med_tittel(db, LYSPAERE)
    for giver, mottaker, stjerner in [("kari", "Nora Berg", 5), ("nora", "Kari Nordmann", 4)]:
        html = som(giver).get(f"/oppdrag/{lyspaere.id}").text
        assert f"Din tilbakemelding til {mottaker}" in html
        assert f"{stjerner} av 5 stjerner" in html
        assert "Hvordan gikk det" not in html
