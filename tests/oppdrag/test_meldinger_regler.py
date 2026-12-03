"""Reglene for samtaler og meldinger direkte mot `app/oppdrag/meldinger.py` (story 7.1 og 7.2).

FR-4, FR-9, FR-12, FR-13, FR-28, FR-29, NFR-5, AD-2, AD-10, AD-19. Samtalen lages ved første «Meld
interesse» og gjenbrukes, `samtale_for` gir den bare til partene, `kan_skrive` følger rekkefølgen i
beslutningen i spec 7.1, `send_melding` sjekker tilgang og `kan_skrive` før feltreglene og avviser
dobbel innsending, og `samtaler_for` sorterer, kutter og viser miniatyren bare med innsyn (FR-9).
Story 7.2: `antall_uleste`, `marker_lest`, «Ny» i `meldinger_i`, uleste først i `samtaler_for` og
menykroken `service.menytall`.
"""

from __future__ import annotations

import ast
from datetime import timedelta
from pathlib import Path

import pytest
from sqlalchemy import event, func, select, update
from sqlalchemy.orm import Session

from app.core import klokke
from app.core.domene import Menytall
from app.core.feil import Duplikat, FinnesIkke, Konflikt, RegelBrudd
from app.oppdrag import meldinger
from app.oppdrag.meldinger import (
    ANNEN_HJELPER,
    AVBRUTT,
    IKKE_LENGER_HJELPER,
    INGEN_MELDINGER,
    KONFLIKT,
    SKRIV_EN_MELDING,
    TRUKKET,
    antall_uleste,
    finn_eller_lag_samtale,
    grunntekst,
    kan_skrive,
    kort_tekst,
    marker_lest,
    melding_for_lang,
    meldinger_i,
    samtale_for,
    samtale_id_for,
    samtalelenker,
    samtaler_for,
    send_melding,
    slett_samtaler_for,
)
from app.oppdrag.models import Melding, Oppdrag, Samtale, TidligereHjelper
from app.oppdrag.service import antall_trenger_handling, meld_interesse, menytall, trekk_interesse

ROT = Path(__file__).resolve().parents[2]


@pytest.fixture
def kari(lag_bruker):
    return lag_bruker(navn="Kari Nordmann")


@pytest.fixture
def amir(lag_bruker):
    return lag_bruker(navn="Amir Haddad")


@pytest.fixture
def ola(lag_bruker):
    return lag_bruker(navn="Ola Hansen")


def skjema() -> str:
    return meldinger.ny_skjema_id()


def tekster(db: Session, samtale_id: int) -> list[tuple[int, str, str | None]]:
    db.expire_all()
    return [
        (m.avsender_id, m.tekst, m.skjema_id)
        for m in db.scalars(select(Melding).where(Melding.samtale_id == samtale_id).order_by(Melding.id))
    ]


def antall_meldinger(db: Session) -> int:
    db.expire_all()
    return db.scalar(select(func.count()).select_from(Melding))


# ---------- opprettelse ved «Meld interesse» (FR-12, FR-13, AD-19) ----------


def test_meld_interesse_lager_samtale_med_meldingen_som_forste_melding(db, kari, amir, lag_oppdrag) -> None:
    """FR-12, FR-28, AD-19: Amir melder interesse med «Kan jeg ta det lørdag?»: én samtale og meldingen
    fra Amir, uten `skjema_id`. Samtalen er mellom Kari (oppdragsgiveren) og Amir."""
    oppdrag = lag_oppdrag(oppdragsgiver=kari)
    with db.begin_nested():
        meld_interesse(db, oppdrag.id, bruker_id=amir.id, melding="  Kan jeg ta det lørdag?  ")
    samtale_id = samtale_id_for(db, oppdrag.id, amir.id)
    assert samtale_id is not None
    assert tekster(db, samtale_id) == [(amir.id, "Kan jeg ta det lørdag?", None)]
    assert samtale_for(db, samtale_id, kari.id).oppdragsgiver_id == kari.id


def test_uten_melding_og_ny_interesse_gjenbruker_samtalen(db, kari, amir, lag_oppdrag) -> None:
    """FR-13, AD-19: uten melding lages samtalen uten meldinger. Trukket interesse sletter ikke samtalen,
    og en ny interesse bruker samme samtale, med den nye meldingen etter de gamle."""
    oppdrag = lag_oppdrag(oppdragsgiver=kari)
    with db.begin_nested():
        meld_interesse(db, oppdrag.id, bruker_id=amir.id, melding="   ")
    samtale_id = samtale_id_for(db, oppdrag.id, amir.id)
    assert tekster(db, samtale_id) == []
    with db.begin_nested():
        send_melding(db, samtale_id, avsender_id=kari.id, tekst="Hei!", skjema_id=skjema())
    with db.begin_nested():
        trekk_interesse(db, oppdrag.id, bruker_id=amir.id)
    assert samtale_id_for(db, oppdrag.id, amir.id) == samtale_id
    with db.begin_nested():
        meld_interesse(db, oppdrag.id, bruker_id=amir.id, melding="Jeg kan likevel.")
    assert samtale_id_for(db, oppdrag.id, amir.id) == samtale_id
    assert [t for _, t, _ in tekster(db, samtale_id)] == ["Hei!", "Jeg kan likevel."]
    assert db.scalar(select(func.count()).select_from(Samtale)) == 1


def test_finn_eller_lag_samtale_er_idempotent(db, kari, amir, lag_oppdrag) -> None:
    """AD-19: én samtale per oppdrag og hjelper (`uq_samtale_oppdrag_id_hjelper_id`)."""
    oppdrag = lag_oppdrag(oppdragsgiver=kari)
    with db.begin_nested():
        forste = finn_eller_lag_samtale(db, oppdrag.id, amir.id)
        andre = finn_eller_lag_samtale(db, oppdrag.id, amir.id)
    assert forste == andre


def test_avvist_interesse_lager_ingen_samtale(db, kari, amir, lag_oppdrag) -> None:
    """AD-19: ingen samtale uten interesse. En interesse som avvises (eget oppdrag), lager ingenting."""
    oppdrag = lag_oppdrag(oppdragsgiver=kari)
    with pytest.raises(Konflikt), db.begin_nested():
        meld_interesse(db, oppdrag.id, bruker_id=kari.id, melding="Hei")
    assert db.scalar(select(func.count()).select_from(Samtale)) == 0


# ---------- tilgang (FR-28) ----------


def test_samtale_for_bare_til_partene(db, kari, amir, ola, lag_oppdrag, lag_interesse, lag_samtale) -> None:
    """FR-28, AD-19: Kari og Amir får samtalen. Ola, som også er interessert, og en fremmed får
    `FinnesIkke`, som for en samtale som ikke finnes."""
    oppdrag = lag_oppdrag(oppdragsgiver=kari)
    lag_interesse(oppdrag, bruker=amir)
    lag_interesse(oppdrag, bruker=ola)
    samtale = lag_samtale(oppdrag, hjelper=amir)
    lag_samtale(oppdrag, hjelper=ola)
    assert samtale_for(db, samtale.id, kari.id).er_hjelper is False
    info = samtale_for(db, samtale.id, amir.id)
    assert (info.er_hjelper, info.motpart_id) == (True, kari.id)
    for seer in (ola.id, 999_999):
        with pytest.raises(FinnesIkke):
            samtale_for(db, samtale.id, seer)
    with pytest.raises(FinnesIkke):
        samtale_for(db, samtale.id + 100, kari.id)


# ---------- kan skrive (AD-19, beslutningen i spec 7.1) ----------


def _tidligere(db: Session, oppdrag: Oppdrag, bruker, arsak: str) -> None:
    db.add(TidligereHjelper(oppdrag_id=oppdrag.id, bruker_id=bruker.id, arsak=arsak, tidspunkt=klokke.na()))
    db.commit()


@pytest.mark.parametrize(
    ("status", "valgt", "interesse", "tidligere", "passert", "forventet"),
    [
        ("apen", False, True, None, False, (True, None)),
        ("apen", False, True, None, True, (True, None)),  # også etter tidspunktet
        ("apen", False, True, "trakk_seg", False, (True, None)),  # meldte interesse på nytt
        ("apen", False, False, None, False, (False, TRUKKET)),
        ("apen", False, False, "fjernet", False, (False, IKKE_LENGER_HJELPER)),
        ("apen", False, False, "trakk_seg", False, (False, IKKE_LENGER_HJELPER)),
        ("hjelper_valgt", True, True, None, False, (True, None)),
        ("utfort", True, False, None, True, (True, None)),
        ("hjelper_valgt", False, True, None, False, (False, ANNEN_HJELPER)),
        ("utfort", False, True, None, True, (False, ANNEN_HJELPER)),
        ("hjelper_valgt", False, False, "fjernet", False, (False, IKKE_LENGER_HJELPER)),
        ("avbrutt", True, True, None, False, (False, AVBRUTT)),
        ("avbrutt", False, True, None, False, (False, AVBRUTT)),
    ],
)
def test_kan_skrive(
    db, kari, amir, ola, lag_oppdrag, lag_interesse, lag_samtale, status, valgt, interesse, tidligere, passert,
    forventet,
) -> None:
    """AD-19, FR-28: rekkefølgen i beslutningen i spec 7.1, for begge parter."""
    tidspunkt = klokke.na() + (timedelta(hours=-1) if passert else timedelta(days=1))
    oppdrag = lag_oppdrag(oppdragsgiver=kari, status=status, tidspunkt=tidspunkt,
                          valgt_hjelper_id=amir.id if valgt else (ola.id if status != "apen" else None))
    if interesse:
        lag_interesse(oppdrag, bruker=amir)
    if tidligere:
        _tidligere(db, oppdrag, amir, tidligere)
    samtale = lag_samtale(oppdrag, hjelper=amir)
    for seer in (kari, amir):
        assert kan_skrive(db, samtale_for(db, samtale.id, seer.id)) == forventet


def test_grunntekstene() -> None:
    """EXPERIENCE.md § Voice and Tone, FR-28: grunnen til hjelperen og til oppdragsgiveren, med fullt navn."""
    til_hjelper = {g: grunntekst(g, er_hjelper=True, motpart="Kari Nordmann")
                   for g in (TRUKKET, ANNEN_HJELPER, IKKE_LENGER_HJELPER, AVBRUTT)}
    assert til_hjelper == {
        TRUKKET: "Du har trukket interessen. Meld interesse igjen for å skrive.",
        ANNEN_HJELPER: "Kari Nordmann valgte en annen hjelper.",
        IKKE_LENGER_HJELPER: "Du er ikke lenger hjelper på dette oppdraget.",
        AVBRUTT: "Oppdraget er avbrutt.",
    }
    til_giver = {g: grunntekst(g, er_hjelper=False, motpart="Amir Haddad")
                 for g in (TRUKKET, ANNEN_HJELPER, IKKE_LENGER_HJELPER, AVBRUTT)}
    assert til_giver == {
        TRUKKET: "Amir Haddad har trukket interessen.",
        ANNEN_HJELPER: "Du valgte en annen hjelper.",
        IKKE_LENGER_HJELPER: "Amir Haddad er ikke lenger hjelper på oppdraget.",
        AVBRUTT: "Oppdraget er avbrutt.",
    }
    with pytest.raises(ValueError):
        grunntekst("ukjent", er_hjelper=True, motpart="Kari")


# ---------- sende (FR-28, NFR-5, AD-2, AD-10) ----------


@pytest.fixture
def apen_samtale(db, kari, amir, lag_oppdrag, lag_interesse, lag_samtale):
    oppdrag = lag_oppdrag(oppdragsgiver=kari)
    lag_interesse(oppdrag, bruker=amir)
    return lag_samtale(oppdrag, hjelper=amir)


def test_send_lagrer_normalisert_tekst_uten_ny_versjon(db, kari, amir, apen_samtale) -> None:
    """FR-28, AD-10, AD-19: teksten trimmes, CRLF blir LF, og `oppdrag.versjon` er uendret."""
    versjon = db.scalar(select(Oppdrag.versjon).where(Oppdrag.id == apen_samtale.oppdrag_id))
    noekkel = skjema()
    with db.begin_nested():
        melding_id = send_melding(db, apen_samtale.id, avsender_id=kari.id, tekst="  Hei\r\nAmir  ",
                                  skjema_id=noekkel)
    assert melding_id
    assert tekster(db, apen_samtale.id) == [(kari.id, "Hei\nAmir", noekkel)]
    db.expire_all()
    assert db.scalar(select(Oppdrag.versjon).where(Oppdrag.id == apen_samtale.oppdrag_id)) == versjon


@pytest.mark.parametrize(
    ("tekst", "feil"),
    [("", SKRIV_EN_MELDING), ("   \n ", SKRIV_EN_MELDING), (None, SKRIV_EN_MELDING),
     ("a" * 1001, "Teksten kan ha høyst 1000 tegn. Nå har den 1001.")],
)
def test_tom_eller_for_lang_gir_regelbrudd(db, amir, apen_samtale, tekst, feil) -> None:
    """FR-28: 1–1000 tegn etter `normaliser_tekst`. Feilen står ved feltet `tekst`, og ingenting lagres."""
    with pytest.raises(RegelBrudd) as brudd, db.begin_nested():
        send_melding(db, apen_samtale.id, avsender_id=amir.id, tekst=tekst, skjema_id=skjema())
    assert brudd.value.feil == [("tekst", feil)]
    assert antall_meldinger(db) == 0


def test_1000_tegn_og_kombinerende_tegn_godtas(db, amir, apen_samtale) -> None:
    """AD-10: grensen telles etter NFC, så «e» + kombinerende akutt er ett tegn."""
    with db.begin_nested():
        send_melding(db, apen_samtale.id, avsender_id=amir.id, tekst="é" * 1000, skjema_id=skjema())
    assert len(tekster(db, apen_samtale.id)[0][1]) == 1000
    assert melding_for_lang(1012) == "Teksten kan ha høyst 1000 tegn. Nå har den 1012."


def test_dobbel_innsending_gir_en_melding_og_duplikat(db, amir, apen_samtale) -> None:
    """NFR-5, AD-2: samme `skjema_id` to ganger gir én melding, og den andre gir `Duplikat` til samtalen."""
    noekkel = skjema()
    with db.begin_nested():
        send_melding(db, apen_samtale.id, avsender_id=amir.id, tekst="Hei", skjema_id=noekkel)
    with pytest.raises(Duplikat) as duplikat, db.begin_nested():
        send_melding(db, apen_samtale.id, avsender_id=amir.id, tekst="Hei", skjema_id=noekkel)
    assert duplikat.value.til_url == f"/meldinger/{apen_samtale.id}?fokus=ny"
    assert antall_meldinger(db) == 1


def test_kan_ikke_skrive_gir_konflikt_for_feltreglene(db, kari, amir, lag_oppdrag, lag_samtale) -> None:
    """FR-28, AD-19: trukket interesse gir `Konflikt` til samtalen med «Oppdraget er endret. Last siden på
    nytt.», også med tom tekst, og ingenting lagres."""
    samtale = lag_samtale(lag_oppdrag(oppdragsgiver=kari), hjelper=amir)  # ingen interesse
    for seer, tekst in ((amir, "Hei"), (kari, "")):
        with pytest.raises(Konflikt) as konflikt, db.begin_nested():
            send_melding(db, samtale.id, avsender_id=seer.id, tekst=tekst, skjema_id=skjema())
        assert (konflikt.value.melding, konflikt.value.til_url) == (KONFLIKT, f"/meldinger/{samtale.id}")
    assert antall_meldinger(db) == 0


def test_tredje_bruker_gir_finnes_ikke_for_alt_annet(db, ola, apen_samtale) -> None:
    """FR-28: en som ikke er part, får `FinnesIkke` også med ugyldig tekst, og ingenting lagres."""
    for tekst in ("Hei", ""):
        with pytest.raises(FinnesIkke), db.begin_nested():
            send_melding(db, apen_samtale.id, avsender_id=ola.id, tekst=tekst, skjema_id=skjema())
    assert antall_meldinger(db) == 0


# ---------- lista i «Meldinger» (FR-29, FR-9, FR-27) ----------


def test_samtaler_for_sortering_tekst_og_motpart(
    db, kari, amir, ola, lag_oppdrag, lag_samtale, lag_melding, lag_bruker
) -> None:
    """FR-29: nyeste melding først, og en samtale uten meldinger etter når den ble opprettet. Siste melding
    står som «Du: …» når den er egen, og ellers som den er, på én linje og kuttet ved 120 tegn med «…».
    Bare samtaler der brukeren er part."""
    na = klokke.na()
    gammel = lag_samtale(lag_oppdrag(oppdragsgiver=kari, tittel="Gammel"), hjelper=amir,
                         opprettet=na - timedelta(days=3))
    lag_melding(gammel, kari, "Første\nlinje   og  andre", opprettet=na - timedelta(hours=1))
    tom = lag_samtale(lag_oppdrag(oppdragsgiver=kari, tittel="Tom"), hjelper=ola, opprettet=na - timedelta(hours=2))
    som_hjelper = lag_samtale(lag_oppdrag(oppdragsgiver=amir, tittel="Hjelper"), hjelper=kari,
                              opprettet=na - timedelta(days=5))
    lag_melding(som_hjelper, amir, "x" * 130, opprettet=na - timedelta(minutes=5))
    lag_samtale(lag_oppdrag(oppdragsgiver=amir, tittel="Ikke Karis"), hjelper=ola)

    rader = samtaler_for(db, kari.id)
    assert [(r.tittel, r.motpart, r.siste) for r in rader] == [
        ("Hjelper", "Amir Haddad", "x" * 120 + "…"),
        ("Gammel", "Amir Haddad", "Du: Første linje og andre"),
        ("Tom", "Ola Hansen", INGEN_MELDINGER),
    ]
    assert rader[2].tidspunkt == tom.opprettet
    assert samtaler_for(db, lag_bruker().id) == []
    assert kort_tekst("a" * 120) == "a" * 120


def test_siste_melding_er_den_nederst_i_samtalen(db, kari, amir, lag_oppdrag, lag_samtale, lag_melding) -> None:
    """FR-29: lista bruker samme rekkefølge som samtalen (`opprettet`, så `id`), så en tilbakedatert rad med
    høyere id (seed, migrering) blir ikke forhåndsvisningen."""
    na = klokke.na()
    samtale = lag_samtale(lag_oppdrag(oppdragsgiver=kari), hjelper=amir)
    lag_melding(samtale, amir, "Nyest", opprettet=na)
    lag_melding(samtale, amir, "Tilbakedatert", opprettet=na - timedelta(hours=3))
    rad = samtaler_for(db, kari.id)[0]
    assert (rad.siste, rad.tidspunkt) == ("Nyest", na)
    assert [m.tekst for m in meldinger.meldinger_i(db, samtale_for(db, samtale.id, kari.id))][-1] == "Nyest"


def test_miniatyren_bare_med_innsyn(db, kari, amir, ola, lag_oppdrag, lag_bilde, lag_samtale) -> None:
    """FR-9, FR-27: Åpent oppdrag med bilde gir miniatyren til begge. Ved Hjelper valgt får oppdragsgiveren og
    valgt hjelper den, men ikke Ola, som ikke ble valgt. Uten bilde: ingen."""
    apent = lag_oppdrag(oppdragsgiver=kari, tittel="Åpent")
    lag_bilde(apent)
    valgt = lag_oppdrag(oppdragsgiver=kari, tittel="Valgt", status="hjelper_valgt", valgt_hjelper_id=amir.id)
    lag_bilde(valgt)
    uten = lag_oppdrag(oppdragsgiver=kari, tittel="Uten bilde")
    for oppdrag, hjelper in ((apent, ola), (valgt, amir), (valgt, ola), (uten, ola)):
        lag_samtale(oppdrag, hjelper=hjelper)

    def versjoner(bruker) -> dict[str, bool]:
        return {r.tittel + "/" + r.motpart: r.bildeversjon is not None for r in samtaler_for(db, bruker.id)}

    assert versjoner(ola) == {"Åpent/Kari Nordmann": True, "Valgt/Kari Nordmann": False,
                              "Uten bilde/Kari Nordmann": False}
    assert versjoner(amir) == {"Valgt/Kari Nordmann": True}
    assert versjoner(kari) == {"Åpent/Ola Hansen": True, "Valgt/Amir Haddad": True, "Valgt/Ola Hansen": True,
                               "Uten bilde/Ola Hansen": False}


def test_samtalelenker(db, kari, amir, ola, lag_oppdrag, lag_interesse, lag_samtale) -> None:
    """FR-28: oppdragsgiveren får lenker til alle samtalene om oppdraget, og hjelperen bare sin egen, med
    om det kan skrives."""
    oppdrag = lag_oppdrag(oppdragsgiver=kari)
    lag_interesse(oppdrag, bruker=amir)
    med_amir = lag_samtale(oppdrag, hjelper=amir)
    med_ola = lag_samtale(oppdrag, hjelper=ola)  # Ola har trukket interessen
    lenker = samtalelenker(db, oppdrag.id, kari.id)
    assert {h: (lenke.samtale_id, lenke.kan_skrive) for h, lenke in lenker.items()} == {
        amir.id: (med_amir.id, True), ola.id: (med_ola.id, False)}
    assert set(samtalelenker(db, oppdrag.id, amir.id)) == {amir.id}
    assert samtalelenker(db, oppdrag.id, 999_999) == {}


# ---------- sletting av konto (FR-4) ----------


def test_slett_samtaler_for_tar_alle_der_brukeren_er_part(
    db, kari, amir, ola, lag_oppdrag, lag_samtale, lag_melding
) -> None:
    """FR-4, AD-19: Amirs samtaler som hjelper og som oppdragsgiver slettes med alle meldingene, også
    motpartens. Kari og Ola sin samtale står."""
    som_hjelper = lag_samtale(lag_oppdrag(oppdragsgiver=kari), hjelper=amir)
    lag_melding(som_hjelper, kari, "Fra Kari")
    som_giver = lag_samtale(lag_oppdrag(oppdragsgiver=amir), hjelper=ola)
    lag_melding(som_giver, ola, "Fra Ola")
    andre = lag_samtale(lag_oppdrag(oppdragsgiver=kari), hjelper=ola)
    lag_melding(andre, ola, "Står")
    with db.begin_nested():
        slett_samtaler_for(db, amir.id)
    db.expire_all()
    assert list(db.scalars(select(Samtale.id))) == [andre.id]
    assert list(db.scalars(select(Melding.tekst))) == ["Står"]


# ---------- uleste (story 7.2, FR-29, AD-19) ----------


def lest(db: Session, samtale_id: int) -> tuple[int | None, int | None]:
    """(giver_lest_til, hjelper_lest_til)."""
    db.expire_all()
    return tuple(db.execute(
        select(Samtale.giver_lest_til, Samtale.hjelper_lest_til).where(Samtale.id == samtale_id)).one())


def sett_lest(db: Session, samtale_id: int, **verdier) -> None:
    with db.begin_nested():
        db.execute(update(Samtale).where(Samtale.id == samtale_id).values(**verdier))


def test_to_uleste_og_egne_meldinger_teller_ikke(db, kari, amir, lag_oppdrag, lag_samtale, lag_melding) -> None:
    """FR-29, AD-19, matrisen «To uleste»: 2 fra Amir som Kari ikke har sett, gir 2 for Kari. Kari sin egen
    melding (uten lest-status) teller ikke for henne, bare for Amir."""
    samtale = lag_samtale(lag_oppdrag(oppdragsgiver=kari), hjelper=amir)
    lag_melding(samtale, amir, "En")
    lag_melding(samtale, amir, "To")
    lag_melding(samtale, kari, "Egen")
    assert (antall_uleste(db, kari.id), antall_uleste(db, amir.id)) == (2, 1)


def test_send_endrer_ikke_lest_status(db, kari, amir, apen_samtale) -> None:
    """FR-29, AD-19, matrisen «Egen melding»: det Kari sender, teller ikke for Kari og gir 1 ulest for Amir.
    Bare GET av samtalen endrer lest-status, så begge kolonnene er urørt etter «Send»."""
    with db.begin_nested():
        send_melding(db, apen_samtale.id, avsender_id=kari.id, tekst="Hei", skjema_id=skjema())
    assert lest(db, apen_samtale.id) == (None, None)
    assert (antall_uleste(db, kari.id), antall_uleste(db, amir.id)) == (0, 1)
    with db.begin_nested():
        send_melding(db, apen_samtale.id, avsender_id=amir.id, tekst="Hei selv", skjema_id=skjema())
    assert lest(db, apen_samtale.id) == (None, None)
    assert (antall_uleste(db, kari.id), antall_uleste(db, amir.id)) == (1, 1)


def test_melding_fra_motparten_for_eget_send_forblir_ulest(db, kari, amir, apen_samtale) -> None:
    """FR-29, AD-19: Kari åpner samtalen, Amir skriver mens siden er åpen, og Kari sender. Amirs melding er
    fortsatt ulest for Kari og får «Ny» ved neste GET (`marker_lest` gir den gamle verdien)."""
    with db.begin_nested():
        assert marker_lest(db, apen_samtale.id, kari.id) == 0
    with db.begin_nested():
        amirs = send_melding(db, apen_samtale.id, avsender_id=amir.id, tekst="Kommer kl. 7", skjema_id=skjema())
    with db.begin_nested():
        send_melding(db, apen_samtale.id, avsender_id=kari.id, tekst="Fint!", skjema_id=skjema())
    assert antall_uleste(db, kari.id) == 1
    with db.begin_nested():
        ny_etter = marker_lest(db, apen_samtale.id, kari.id)
    assert ny_etter < amirs
    info = samtale_for(db, apen_samtale.id, kari.id)
    assert [(m.tekst, m.er_ny) for m in meldinger_i(db, info, ny_etter=ny_etter)] == [
        ("Kommer kl. 7", True), ("Fint!", False)]
    assert antall_uleste(db, kari.id) == 0


def test_meldingen_ved_interessen_er_ulest_bare_for_oppdragsgiveren(db, kari, amir, lag_oppdrag) -> None:
    """FR-12, FR-29, AD-19: meldingen ved «Meld interesse» endrer ikke lest-status. Den er egen for Amir og
    teller derfor bare for Kari."""
    oppdrag = lag_oppdrag(oppdragsgiver=kari)
    with db.begin_nested():
        meld_interesse(db, oppdrag.id, bruker_id=amir.id, melding="Kan jeg ta det?")
    samtale_id = samtale_id_for(db, oppdrag.id, amir.id)
    assert lest(db, samtale_id) == (None, None)
    assert (antall_uleste(db, kari.id), antall_uleste(db, amir.id)) == (1, 0)


def test_samme_tidspunkt_gir_riktig_tall(db, kari, amir, lag_oppdrag, lag_samtale, lag_melding) -> None:
    """AD-19, matrisen «Samme tidspunkt»: 2 meldinger med lik `opprettet`, der den første er lest, gir 1,
    fordi lest-status er id, ikke tidspunkt."""
    na = klokke.na()
    samtale = lag_samtale(lag_oppdrag(oppdragsgiver=kari), hjelper=amir)
    forste = lag_melding(samtale, amir, "En", opprettet=na)
    lag_melding(samtale, amir, "To", opprettet=na)
    sett_lest(db, samtale.id, giver_lest_til=forste.id)
    assert antall_uleste(db, kari.id) == 1
    assert [r.uleste for r in samtaler_for(db, kari.id)] == [1]


def test_to_brukere_og_tre_samtaler(db, kari, amir, lag_oppdrag, lag_samtale, lag_melding, lag_bruker) -> None:
    """FR-29, AD-19, matrisen «Flere samtaler» (påkrevd i DoD): to brukere og tre samtaler med blandet
    lest-status, i begge roller. Tallet er summen av uleste fra motparter, og bare de. En tredje bruker uten
    samtaler har 0."""
    # S1: Kari er oppdragsgiver, Amir hjelper. Ingen lest-status (NULL): alt fra motparten er ulest.
    s1 = lag_samtale(lag_oppdrag(oppdragsgiver=kari, tittel="S1"), hjelper=amir)
    lag_melding(s1, amir, "a1")
    lag_melding(s1, amir, "a2")
    lag_melding(s1, kari, "k1")
    # S2: Amir er oppdragsgiver, Kari hjelper. Kari har lest b1, Amir har lest til og med b2.
    s2 = lag_samtale(lag_oppdrag(oppdragsgiver=amir, tittel="S2"), hjelper=kari)
    b1 = lag_melding(s2, amir, "b1")
    b2 = lag_melding(s2, kari, "b2")
    lag_melding(s2, amir, "b3")
    sett_lest(db, s2.id, hjelper_lest_til=b1.id, giver_lest_til=b2.id)
    # S3: Kari er oppdragsgiver og har lest alt. Amir har ikke lest noe.
    s3 = lag_samtale(lag_oppdrag(oppdragsgiver=kari, tittel="S3"), hjelper=amir)
    lag_melding(s3, kari, "c1")
    c2 = lag_melding(s3, amir, "c2")
    sett_lest(db, s3.id, giver_lest_til=c2.id)

    assert antall_uleste(db, kari.id) == 2 + 1 + 0
    assert antall_uleste(db, amir.id) == 1 + 0 + 1
    assert antall_uleste(db, lag_bruker().id) == 0
    assert {r.tittel: r.uleste for r in samtaler_for(db, kari.id)} == {"S1": 2, "S2": 1, "S3": 0}
    assert {r.tittel: r.uleste for r in samtaler_for(db, amir.id)} == {"S1": 1, "S2": 0, "S3": 1}


def test_antall_uleste_er_en_sporring(db, kari, amir, lag_oppdrag, lag_samtale, lag_melding) -> None:
    """AD-19, spec 7.2: menytallet for meldinger er én spørring, uansett antall samtaler."""
    for tittel in ("A", "B", "C"):
        lag_melding(lag_samtale(lag_oppdrag(oppdragsgiver=kari, tittel=tittel), hjelper=amir), amir)
    sporringer: list[str] = []

    def tell(conn, cursor, statement, *args) -> None:
        sporringer.append(statement)

    motor = db.get_bind()
    event.listen(motor, "before_cursor_execute", tell)
    try:
        assert antall_uleste(db, kari.id) == 3
    finally:
        event.remove(motor, "before_cursor_execute", tell)
    assert len([s for s in sporringer if s.lstrip().upper().startswith("SELECT")]) == 1


def test_menytall_gir_begge_tallene(db, kari, amir, lag_oppdrag, lag_samtale, lag_melding) -> None:
    """NFR-11, FR-29, AD-3 (story 7.2): menykroken gir `Menytall` med «Trenger handling» uendret og
    antall uleste."""
    lag_melding(lag_samtale(lag_oppdrag(oppdragsgiver=kari), hjelper=amir), amir)
    assert menytall(db, kari.id) == Menytall(mine_oppdrag=antall_trenger_handling(db, kari.id), meldinger=1)
    assert menytall(db, amir.id).meldinger == 0


def test_marker_lest_gir_gammel_verdi_og_synker_aldri(db, kari, amir, lag_oppdrag, lag_samtale, lag_melding) -> None:
    """FR-29, AD-19: `marker_lest` gir den gamle verdien (NULL gir 0) og setter seerens kolonne til høyeste
    melding-id. Andre gang gir den den nye verdien. En høyere verdi enn nyeste melding senkes aldri, og en
    samtale uten meldinger forblir NULL."""
    samtale = lag_samtale(lag_oppdrag(oppdragsgiver=kari), hjelper=amir)
    with db.begin_nested():
        assert marker_lest(db, samtale.id, kari.id) == 0
    assert lest(db, samtale.id) == (None, None)
    lag_melding(samtale, amir, "En")
    to = lag_melding(samtale, amir, "To")
    with db.begin_nested():
        assert marker_lest(db, samtale.id, kari.id) == 0
    assert lest(db, samtale.id) == (to.id, None)
    with db.begin_nested():
        assert marker_lest(db, samtale.id, kari.id) == to.id
    assert antall_uleste(db, kari.id) == 0
    with db.begin_nested():
        assert marker_lest(db, samtale.id, amir.id) == 0
    assert lest(db, samtale.id) == (to.id, to.id)
    sett_lest(db, samtale.id, giver_lest_til=to.id + 1000)
    with db.begin_nested():
        assert marker_lest(db, samtale.id, kari.id) == to.id + 1000
    assert lest(db, samtale.id) == (to.id + 1000, to.id)


def test_marker_lest_for_tredje_bruker_gir_finnes_ikke(
    db, kari, amir, ola, lag_oppdrag, lag_samtale, lag_melding
) -> None:
    """FR-28, AD-19, matrisen «Tredje bruker»: `FinnesIkke` før noe skrives, så lest-status er uendret, også
    for en annen interessert på samme oppdrag."""
    oppdrag = lag_oppdrag(oppdragsgiver=kari)
    samtale = lag_samtale(oppdrag, hjelper=amir)
    lag_samtale(oppdrag, hjelper=ola)
    lag_melding(samtale, amir, "En")
    with pytest.raises(FinnesIkke), db.begin_nested():
        marker_lest(db, samtale.id, ola.id)
    assert lest(db, samtale.id) == (None, None)
    assert antall_uleste(db, kari.id) == 1


def test_ny_bare_pa_motpartens_meldinger_over_gammel_verdi(
    db, kari, amir, lag_oppdrag, lag_samtale, lag_melding
) -> None:
    """FR-29, UX-DR35: `meldinger_i(..., ny_etter=...)` gir `er_ny` bare på motpartens meldinger med id over
    den gamle verdien. Egne meldinger er aldri nye, og `None` (422-visningen) gir ingen «Ny»."""
    samtale = lag_samtale(lag_oppdrag(oppdragsgiver=kari), hjelper=amir)
    gammel = lag_melding(samtale, amir, "Gammel")
    lag_melding(samtale, kari, "Egen")
    lag_melding(samtale, amir, "Ny")
    info = samtale_for(db, samtale.id, kari.id)
    assert [(m.tekst, m.er_ny) for m in meldinger_i(db, info, ny_etter=gammel.id)] == [
        ("Gammel", False), ("Egen", False), ("Ny", True)]
    assert [m.er_ny for m in meldinger_i(db, info, ny_etter=0)] == [True, False, True]
    assert not any(m.er_ny for m in meldinger_i(db, info))


def test_uleste_forst_i_lista(db, kari, amir, ola, lag_oppdrag, lag_samtale, lag_melding) -> None:
    """FR-29: samtaler med uleste står først, også når meldingen er eldre. Innenfor hver gruppe nyeste
    melding først, som i 7.1."""
    na = klokke.na()
    gammel_ulest = lag_samtale(lag_oppdrag(oppdragsgiver=kari, tittel="Gammel ulest"), hjelper=amir)
    lag_melding(gammel_ulest, amir, "Ulest", opprettet=na - timedelta(days=2))
    ny_ulest = lag_samtale(lag_oppdrag(oppdragsgiver=kari, tittel="Ny ulest"), hjelper=ola)
    lag_melding(ny_ulest, ola, "Ulest", opprettet=na - timedelta(days=1))
    nyeste_lest = lag_samtale(lag_oppdrag(oppdragsgiver=kari, tittel="Nyeste lest"), hjelper=amir)
    lag_melding(nyeste_lest, kari, "Egen", opprettet=na)
    eldre_lest = lag_samtale(lag_oppdrag(oppdragsgiver=amir, tittel="Eldre lest"), hjelper=kari)
    m = lag_melding(eldre_lest, amir, "Lest", opprettet=na - timedelta(hours=1))
    sett_lest(db, eldre_lest.id, hjelper_lest_til=m.id)
    assert [r.tittel for r in samtaler_for(db, kari.id)] == ["Ny ulest", "Gammel ulest", "Nyeste lest", "Eldre lest"]
    with db.begin_nested():
        marker_lest(db, gammel_ulest.id, kari.id)
    assert [r.tittel for r in samtaler_for(db, kari.id)] == ["Ny ulest", "Nyeste lest", "Eldre lest", "Gammel ulest"]


# ---------- arkitektur (spec 7.1 § Never) ----------


def test_meldinger_importerer_ikke_service_pa_modulniva() -> None:
    """Spec 7.1: `meldinger.py` importerer ikke `service.py` på modulnivå, fordi `service.py` importerer
    `meldinger.py`. En lokal import inne i en funksjon er lov."""
    tre = ast.parse((ROT / "app/oppdrag/meldinger.py").read_text(encoding="utf-8"))
    for node in tre.body:
        if isinstance(node, ast.ImportFrom):
            assert node.module != "app.oppdrag.service", node.module
            assert not (node.module == "app.oppdrag" and any(a.name == "service" for a in node.names))
        if isinstance(node, ast.Import):
            assert all(a.name != "app.oppdrag.service" for a in node.names)
