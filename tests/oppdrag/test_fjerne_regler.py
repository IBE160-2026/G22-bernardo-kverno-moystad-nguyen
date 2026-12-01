"""Reglene for å fjerne hjelper og trekke seg, direkte mot servicen (story 3.4).

FR-12, FR-16, FR-17, FR-18, NFR-5, AD-2, AD-3. `hjelperen_gar` er eneste overgang `hjelper_valgt →
apen`: én betinget `UPDATE` i `endre_status` med hjelperen (og eventuelt eieren) i `WHERE`, og så raden
i `tidligere_hjelper` og slettingen av den valgte hjelperens interesse. `fjern_hjelper` og `trekk_seg`
kaller den. `er_fjernet` er eneste regel for «fjernet», og `situasjon_hjelper` og `hjelper_med` bruker
den nyeste raden. Kall som kan avvises, kjøres i en SAVEPOINT, som ruta sin transaksjon (AD-17).
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.feil import FinnesIkke, Konflikt
from app.oppdrag.models import Interesse, Oppdrag, TidligereHjelper
from app.oppdrag.service import (
    KONFLIKT,
    endre_status,
    er_fjernet,
    fjern_hjelper,
    hent_for_visning,
    hjelper_med,
    hjelperen_gar,
    interessevalg,
    kan_apnes,
    kan_fjerne,
    kan_trekke_seg,
    meld_interesse,
    situasjon_hjelper,
    telefon_for_motpart,
    trekk_seg,
)

T0 = datetime(2026, 11, 24, 12, 0, tzinfo=timezone.utc)


@pytest.fixture(autouse=True)
def _klokke(sett_na) -> None:
    sett_na(T0)


def les(db: Session, oppdrag_id: int) -> Oppdrag:
    db.expire_all()
    return db.scalars(select(Oppdrag).where(Oppdrag.id == oppdrag_id)).one()


def rader(db: Session, oppdrag_id: int) -> list[tuple[int, str, datetime]]:
    db.expire_all()
    return [
        tuple(r)
        for r in db.execute(
            select(TidligereHjelper.bruker_id, TidligereHjelper.arsak, TidligereHjelper.tidspunkt)
            .where(TidligereHjelper.oppdrag_id == oppdrag_id)
            .order_by(TidligereHjelper.id)
        )
    ]


def interessenter(db: Session, oppdrag_id: int) -> set[int]:
    db.expire_all()
    return set(db.scalars(select(Interesse.bruker_id).where(Interesse.oppdrag_id == oppdrag_id)))


def i_savepoint(db: Session, handling):
    """Som ruta: kallet i én transaksjon (SAVEPOINT i testen), som rulles tilbake ved feil."""
    with db.begin_nested():
        return handling()


@pytest.fixture
def parter(lag_bruker, lag_oppdrag, lag_interesse):
    """Nora eier et oppdrag i morgen med Jonas valgt. Jonas og Sofie har meldt interesse."""
    nora = lag_bruker(navn="Nora Berg", telefon="41000004")
    jonas = lag_bruker(navn="Jonas Dahl", telefon="41000006")
    sofie = lag_bruker(navn="Sofie Lie", telefon="41000005")
    oppdrag = lag_oppdrag(oppdragsgiver=nora, tidspunkt=T0 + timedelta(days=1), status="hjelper_valgt",
                          valgt_hjelper_id=jonas.id, versjon=2)
    lag_interesse(oppdrag, bruker=jonas, melding="Jeg har verktøy.")
    lag_interesse(oppdrag, bruker=sofie)
    return nora, jonas, sofie, oppdrag


# ---------- endre_status med valgt_hjelper og nullstill_valgt_hjelper (AD-2) ----------


def test_endre_status_nullstiller_valgt_hjelper_i_samme_update(db: Session, parter) -> None:
    """FR-17, AD-2: `valgt_hjelper_id = NULL`, status `apen` og `versjon` + 1 i samme `UPDATE`."""
    nora, jonas, _, oppdrag = parter
    endre_status(db, oppdrag.id, fra="hjelper_valgt", til="apen", oppdragsgiver_id=nora.id,
                 valgt_hjelper=jonas.id, nullstill_valgt_hjelper=True)
    lagret = les(db, oppdrag.id)
    assert (lagret.status, lagret.valgt_hjelper_id, lagret.versjon) == ("apen", None, 3)


def test_endre_status_med_en_annen_hjelper_i_where_gir_konflikt(db: Session, parter) -> None:
    """AD-2: en annen hjelper i `WHERE` endrer 0 rader, og eieren får `Konflikt`."""
    nora, _, sofie, oppdrag = parter
    with pytest.raises(Konflikt):
        endre_status(db, oppdrag.id, fra="hjelper_valgt", til="apen", oppdragsgiver_id=nora.id,
                     valgt_hjelper=sofie.id, nullstill_valgt_hjelper=True)
    assert les(db, oppdrag.id).valgt_hjelper_id is not None


def test_endre_status_avviser_bade_sett_og_nullstill(db: Session, parter) -> None:
    _, jonas, _, oppdrag = parter
    with pytest.raises(ValueError):
        endre_status(db, oppdrag.id, fra="hjelper_valgt", til="apen", valgt_hjelper_id=jonas.id,
                     nullstill_valgt_hjelper=True)


# ---------- hjelperen_gar, fjern_hjelper og trekk_seg (FR-17, AD-2) ----------


def test_fjern_hjelper_gir_navnet_og_gjor_overgangen(db: Session, parter) -> None:
    """FR-17, AD-2: status `apen`, `valgt_hjelper_id` `NULL`, `versjon` + 1, én rad (`fjernet`, Jonas,
    `klokke.na()`), Jonas sin interesse er slettet og Sofie sin står. Navnet går til kvitteringen."""
    nora, jonas, sofie, oppdrag = parter
    assert i_savepoint(db, lambda: fjern_hjelper(db, oppdrag.id, eier_id=nora.id)) == "Jonas Dahl"
    lagret = les(db, oppdrag.id)
    assert (lagret.status, lagret.valgt_hjelper_id, lagret.versjon) == ("apen", None, 3)
    assert rader(db, oppdrag.id) == [(jonas.id, "fjernet", T0)]
    assert interessenter(db, oppdrag.id) == {sofie.id}


def test_trekk_seg_gjor_overgangen_med_trakk_seg(db: Session, parter) -> None:
    """FR-17, AD-2: det samme med `trakk_seg`, uten eier."""
    _, jonas, sofie, oppdrag = parter
    i_savepoint(db, lambda: trekk_seg(db, oppdrag.id, hjelper_id=jonas.id))
    lagret = les(db, oppdrag.id)
    assert (lagret.status, lagret.valgt_hjelper_id, lagret.versjon) == ("apen", None, 3)
    assert rader(db, oppdrag.id) == [(jonas.id, "trakk_seg", T0)]
    assert interessenter(db, oppdrag.id) == {sofie.id}


def test_hjelperen_gar_uten_interesse_og_med_slettet(db: Session, lag_bruker, lag_oppdrag) -> None:
    """AD-2, FR-4: valgt hjelper uten interesse kan også gå (ingen rad å slette), og `slettet` er en
    gyldig årsak, som FR-4 bruker i Epic 4."""
    eier, hjelper = lag_bruker(), lag_bruker()
    oppdrag = lag_oppdrag(oppdragsgiver=eier, status="hjelper_valgt", valgt_hjelper_id=hjelper.id)
    i_savepoint(db, lambda: hjelperen_gar(db, oppdrag.id, hjelper_id=hjelper.id, arsak="slettet"))
    assert rader(db, oppdrag.id) == [(hjelper.id, "slettet", T0)]
    assert les(db, oppdrag.id).status == "apen"


def test_hjelperen_gar_avviser_ukjent_arsak(db: Session, parter) -> None:
    _, jonas, _, oppdrag = parter
    with pytest.raises(ValueError):
        hjelperen_gar(db, oppdrag.id, hjelper_id=jonas.id, arsak="borte")
    assert les(db, oppdrag.id).status == "hjelper_valgt"


def test_telefonnumrene_er_borte_etter_overgangen(db: Session, parter) -> None:
    """FR-16: `telefon_for_motpart` gir `None` for begge når oppdraget er Åpent igjen."""
    nora, jonas, _, oppdrag = parter
    assert telefon_for_motpart(db, hent_for_visning(db, oppdrag.id, nora.id), nora.id) is not None
    i_savepoint(db, lambda: fjern_hjelper(db, oppdrag.id, eier_id=nora.id))
    for seer in (nora, jonas):
        assert telefon_for_motpart(db, hent_for_visning(db, oppdrag.id, seer.id), seer.id) is None


@pytest.mark.parametrize("hvem", ["sofie", "annen", "jonas"])
def test_fjern_for_andre_enn_eieren_gir_finnesikke(db: Session, parter, lag_bruker, hvem: str) -> None:
    """FR-9, FR-17: Sofie (interessert), en annen bruker og hjelperen selv får `FinnesIkke`, og ingenting
    endres."""
    _, jonas, sofie, oppdrag = parter
    bruker_id = {"sofie": sofie.id, "annen": lag_bruker().id, "jonas": jonas.id}[hvem]
    with pytest.raises(FinnesIkke):
        i_savepoint(db, lambda: fjern_hjelper(db, oppdrag.id, eier_id=bruker_id))
    assert (les(db, oppdrag.id).status, rader(db, oppdrag.id)) == ("hjelper_valgt", [])


@pytest.mark.parametrize("hvem", ["sofie", "annen", "nora"])
def test_trekk_seg_for_andre_enn_valgt_hjelper_gir_finnesikke(db: Session, parter, lag_bruker, hvem: str) -> None:
    """FR-9, FR-17: Sofie, en annen bruker og eieren får `FinnesIkke` (de er ikke valgt hjelper)."""
    nora, _, sofie, oppdrag = parter
    bruker_id = {"sofie": sofie.id, "annen": lag_bruker().id, "nora": nora.id}[hvem]
    with pytest.raises(FinnesIkke):
        i_savepoint(db, lambda: trekk_seg(db, oppdrag.id, hjelper_id=bruker_id))
    assert (les(db, oppdrag.id).status, rader(db, oppdrag.id)) == ("hjelper_valgt", [])


def test_ukjent_oppdrag_gir_finnesikke(db: Session, parter) -> None:
    nora, jonas, _, _ = parter
    with pytest.raises(FinnesIkke):
        fjern_hjelper(db, 999_999, eier_id=nora.id)
    with pytest.raises(FinnesIkke):
        trekk_seg(db, 999_999, hjelper_id=jonas.id)


@pytest.mark.parametrize("status", ["apen", "utfort", "avbrutt"])
def test_feil_status_gir_konflikt_for_parten_og_finnesikke_for_andre(
    db: Session, parter, lag_bruker, status: str
) -> None:
    """FR-17: bare ved Hjelper valgt. Åpen (uten hjelper), Utført og Avbrutt (med hjelperen beholdt) gir
    `Konflikt` for eieren. For Utført og Avbrutt får hjelperen `Konflikt`, og en annen `FinnesIkke`.
    Ingenting endres."""
    nora, jonas, _, oppdrag = parter
    oppdrag.status = status
    oppdrag.valgt_hjelper_id = None if status == "apen" else jonas.id
    db.commit()
    with pytest.raises(Konflikt) as feil:
        i_savepoint(db, lambda: fjern_hjelper(db, oppdrag.id, eier_id=nora.id))
    assert (feil.value.melding, feil.value.til_url) == (KONFLIKT, f"/oppdrag/{oppdrag.id}")
    if status != "apen":
        with pytest.raises(Konflikt):
            i_savepoint(db, lambda: trekk_seg(db, oppdrag.id, hjelper_id=jonas.id))
    annen = lag_bruker().id
    with pytest.raises(FinnesIkke):
        i_savepoint(db, lambda: fjern_hjelper(db, oppdrag.id, eier_id=annen))
    with pytest.raises(FinnesIkke):
        i_savepoint(db, lambda: trekk_seg(db, oppdrag.id, hjelper_id=annen))
    lagret = les(db, oppdrag.id)
    assert (lagret.status, lagret.versjon, rader(db, oppdrag.id)) == (status, 2, [])


def test_dobbeltklikk_gir_konflikt_og_en_rad(db: Session, parter) -> None:
    """NFR-5, §4.0: Nora fjerner to ganger. Den andre gir `Konflikt`, og det finnes nøyaktig én rad."""
    nora, jonas, _, oppdrag = parter
    i_savepoint(db, lambda: fjern_hjelper(db, oppdrag.id, eier_id=nora.id))
    with pytest.raises(Konflikt):
        i_savepoint(db, lambda: fjern_hjelper(db, oppdrag.id, eier_id=nora.id))
    assert rader(db, oppdrag.id) == [(jonas.id, "fjernet", T0)]
    assert les(db, oppdrag.id).versjon == 3


@pytest.mark.parametrize("forst", ["fjerne", "trekke"])
def test_fjerne_og_trekke_seg_etter_hverandre_gir_konflikt(db: Session, parter, forst: str) -> None:
    """NFR-5, §4.0 (to faner): den første teller. Den andre parten får `Konflikt`, også hjelperen som nå
    ikke er valgt lenger (han har en rad i `tidligere_hjelper`). Nøyaktig én rad."""
    nora, jonas, _, oppdrag = parter
    fjern = lambda: fjern_hjelper(db, oppdrag.id, eier_id=nora.id)  # noqa: E731
    trekk = lambda: trekk_seg(db, oppdrag.id, hjelper_id=jonas.id)  # noqa: E731
    forste, andre = (fjern, trekk) if forst == "fjerne" else (trekk, fjern)
    i_savepoint(db, forste)
    with pytest.raises(Konflikt):
        i_savepoint(db, andre)
    assert [r[1] for r in rader(db, oppdrag.id)] == ["fjernet" if forst == "fjerne" else "trakk_seg"]


def test_konflikt_ruller_tilbake_update_uten_kallerens_tilbakerulling(db: Session, parter) -> None:
    """AD-2, AD-17: `hjelperen_gar` kjører i en egen SAVEPOINT. Etter en avvisning er ingenting endret,
    selv når kalleren fanger unntaket uten egen SAVEPOINT."""
    nora, _, sofie, oppdrag = parter
    with pytest.raises(Konflikt):
        hjelperen_gar(db, oppdrag.id, hjelper_id=sofie.id, arsak="fjernet", eier_id=nora.id)
    db.flush()
    assert les(db, oppdrag.id).status == "hjelper_valgt"
    assert rader(db, oppdrag.id) == []


def test_avbrudd_fra_hjelper_valgt_skriver_ingen_rad(db: Session, parter) -> None:
    """FR-7: avbrudd fra Hjelper valgt beholder `valgt_hjelper_id` og skriver ingen rad."""
    nora, jonas, _, oppdrag = parter
    from app.oppdrag.service import avbryt_oppdrag

    avbryt_oppdrag(db, oppdrag.id, oppdragsgiver_id=nora.id)
    lagret = les(db, oppdrag.id)
    assert (lagret.status, lagret.valgt_hjelper_id, rader(db, oppdrag.id)) == ("avbrutt", jonas.id, [])


# ---------- kan_fjerne og kan_trekke_seg (bekreftelsessidene) ----------


def test_kan_fjerne_og_kan_trekke_seg(db: Session, parter, lag_bruker) -> None:
    """FR-17, FR-9, AD-16: eieren får oppdraget og hjelperen som `OffentligBruker`, og valgt hjelper får
    oppdraget. Alle andre, og en annen status, gir `FinnesIkke`."""
    nora, jonas, sofie, oppdrag = parter
    visning, hjelper = kan_fjerne(db, oppdrag.id, eier_id=nora.id)
    assert (visning.id, hjelper.id, hjelper.visningsnavn) == (oppdrag.id, jonas.id, "Jonas Dahl")
    assert not hasattr(hjelper, "telefon")
    assert kan_trekke_seg(db, oppdrag.id, hjelper_id=jonas.id).id == oppdrag.id
    for bruker_id in (jonas.id, sofie.id, lag_bruker().id):
        with pytest.raises(FinnesIkke):
            kan_fjerne(db, oppdrag.id, eier_id=bruker_id)
    for bruker_id in (nora.id, sofie.id, lag_bruker().id):
        with pytest.raises(FinnesIkke):
            kan_trekke_seg(db, oppdrag.id, hjelper_id=bruker_id)
    with pytest.raises(FinnesIkke):
        kan_fjerne(db, 999_999, eier_id=nora.id)
    for status in ("apen", "utfort", "avbrutt"):
        oppdrag.status = status
        db.commit()
        with pytest.raises(FinnesIkke):
            kan_fjerne(db, oppdrag.id, eier_id=nora.id)
        with pytest.raises(FinnesIkke):
            kan_trekke_seg(db, oppdrag.id, hjelper_id=jonas.id)


# ---------- er_fjernet og meld_interesse (FR-12, AD-3) ----------


def _rad(db: Session, oppdrag_id: int, bruker_id: int, arsak: str, tidspunkt: datetime) -> None:
    db.add(TidligereHjelper(oppdrag_id=oppdrag_id, bruker_id=bruker_id, arsak=arsak, tidspunkt=tidspunkt))
    db.commit()


def test_er_fjernet(db: Session, lag_oppdrag, lag_bruker) -> None:
    """FR-12, AD-3: sann når det finnes minst én rad med `fjernet` for brukeren og oppdraget, også når en
    nyere rad er `trakk_seg`. `trakk_seg` alene, en annen bruker og et annet oppdrag gir usann."""
    oppdrag, annet = lag_oppdrag(), lag_oppdrag()
    sofie, jonas = lag_bruker(), lag_bruker()
    assert not er_fjernet(db, oppdrag.id, sofie.id)
    _rad(db, oppdrag.id, jonas.id, "trakk_seg", T0)
    assert not er_fjernet(db, oppdrag.id, jonas.id)
    _rad(db, oppdrag.id, sofie.id, "fjernet", T0 - timedelta(days=1))
    _rad(db, oppdrag.id, sofie.id, "trakk_seg", T0)
    assert er_fjernet(db, oppdrag.id, sofie.id)
    assert not er_fjernet(db, annet.id, sofie.id)


def test_meld_interesse_avviser_fjernet_og_ruller_tilbake(db: Session, parter) -> None:
    """FR-12, AD-2: Jonas er fjernet og melder interesse direkte. `Konflikt` («Oppdraget er endret. …»),
    ingen interesse, og `versjon` er uendret, fordi sjekken kommer etter `UPDATE`-en og rulles tilbake."""
    nora, jonas, _, oppdrag = parter
    i_savepoint(db, lambda: fjern_hjelper(db, oppdrag.id, eier_id=nora.id))
    with pytest.raises(Konflikt) as feil:
        i_savepoint(db, lambda: meld_interesse(db, oppdrag.id, bruker_id=jonas.id, melding="Igjen"))
    assert feil.value.melding == KONFLIKT
    assert jonas.id not in interessenter(db, oppdrag.id)
    assert les(db, oppdrag.id).versjon == 3


def test_meld_interesse_for_lang_melding_gir_konflikt_for_fjernet(db: Session, parter) -> None:
    """FR-12: også med for lang melding får den fjernede `Konflikt`, ikke 422."""
    nora, jonas, _, oppdrag = parter
    i_savepoint(db, lambda: fjern_hjelper(db, oppdrag.id, eier_id=nora.id))
    with pytest.raises(Konflikt):
        meld_interesse(db, oppdrag.id, bruker_id=jonas.id, melding="a" * 501)


def test_den_som_trakk_seg_kan_melde_interesse_igjen(db: Session, parter) -> None:
    """FR-12: en som trakk seg selv, kan melde interesse på nytt."""
    _, jonas, _, oppdrag = parter
    i_savepoint(db, lambda: trekk_seg(db, oppdrag.id, hjelper_id=jonas.id))
    i_savepoint(db, lambda: meld_interesse(db, oppdrag.id, bruker_id=jonas.id, melding="Kan likevel"))
    assert jonas.id in interessenter(db, oppdrag.id)


def test_interessevalg_fjernet(db: Session, parter) -> None:
    """FR-12: `fjernet` gir «fjernet» ved Åpen, også etter tidspunktet, og aldri for eieren."""
    nora, jonas, _, oppdrag = parter
    i_savepoint(db, lambda: fjern_hjelper(db, oppdrag.id, eier_id=nora.id))
    visning = hent_for_visning(db, oppdrag.id, jonas.id)
    assert interessevalg(visning, False, na=T0, fjernet=True) == "fjernet"
    assert interessevalg(visning, False, na=T0 + timedelta(days=2), fjernet=True) == "fjernet"
    assert interessevalg(visning, False, na=T0) == "meld"
    assert interessevalg(hent_for_visning(db, oppdrag.id, nora.id), False, na=T0, fjernet=True) is None


# ---------- situasjon_hjelper, kan_apnes og hjelper_med (FR-18, AD-3) ----------


@pytest.mark.parametrize(("tidligere", "forventet"), [
    ("fjernet", "Du er ikke lenger valgt"),
    ("trakk_seg", "Du trakk deg"),
])
@pytest.mark.parametrize("status", ["apen", "hjelper_valgt", "utfort", "avbrutt"])
def test_situasjon_etter_nyeste_rad(status: str, tidligere: str, forventet: str) -> None:
    """FR-18: uten interesse og uten å være valgt gir årsaken i den nyeste raden situasjonen, uansett
    status og på begge sider av tidspunktet."""
    for na in (T0 - timedelta(days=1), T0 + timedelta(days=1)):
        assert situasjon_hjelper(status, T0, 9 if status != "apen" else None, 7, na=na,
                                 har_interesse=False, tidligere=tidligere) == forventet


def test_situasjon_prioritet() -> None:
    """FR-18 (Beslutninger): valgt hjelper går foran interesse, og interesse går foran en rad i
    `tidligere_hjelper`. Uten interesse og uten rad (eller med `slettet`) finnes ingen situasjon."""
    assert situasjon_hjelper("hjelper_valgt", T0, 7, 7, na=T0 - timedelta(hours=1),
                             har_interesse=False, tidligere="trakk_seg") == "Du er valgt"
    assert situasjon_hjelper("apen", T0, None, 7, na=T0 - timedelta(hours=1),
                             har_interesse=True, tidligere="trakk_seg") == "Venter på svar"
    for tidligere in (None, "slettet"):
        with pytest.raises(ValueError):
            situasjon_hjelper("apen", T0, None, 7, na=T0, har_interesse=False, tidligere=tidligere)


@pytest.mark.parametrize("situasjon", ["Du er ikke lenger valgt", "Du trakk deg"])
def test_kan_apnes_som_andre_innloggede(situasjon: str) -> None:
    """FR-9, FR-18: lenkerad bare når status er Åpen."""
    assert kan_apnes(situasjon, er_valgt_hjelper=False, status="apen") is True
    for status in ("hjelper_valgt", "utfort", "avbrutt"):
        assert kan_apnes(situasjon, er_valgt_hjelper=False, status=status) is False


def test_hjelper_med_bruker_nyeste_rad_og_gir_en_rad_per_oppdrag(db: Session, lag_oppdrag, lag_bruker) -> None:
    """FR-18, AD-3: flere rader for samme bruker og oppdrag gir én rad i fanen, etter den nyeste
    (`tidspunkt`, så `id`). Rader for andre brukere telles ikke."""
    sofie, annen = lag_bruker(), lag_bruker()
    a = lag_oppdrag(tittel="A", tidspunkt=T0 + timedelta(days=1))
    b = lag_oppdrag(tittel="B", tidspunkt=T0 + timedelta(days=2))
    c = lag_oppdrag(tittel="C", tidspunkt=T0 + timedelta(days=3))
    _rad(db, a.id, sofie.id, "trakk_seg", T0 - timedelta(days=2))
    _rad(db, a.id, sofie.id, "fjernet", T0 - timedelta(days=1))  # nyere: fjernet
    _rad(db, b.id, sofie.id, "fjernet", T0 - timedelta(days=2))
    _rad(db, b.id, sofie.id, "trakk_seg", T0 - timedelta(days=1))  # nyere: trakk seg
    _rad(db, c.id, sofie.id, "fjernet", T0)
    _rad(db, c.id, sofie.id, "trakk_seg", T0)  # samme tidspunkt: høyeste id gjelder
    _rad(db, c.id, annen.id, "fjernet", T0 + timedelta(hours=1))
    assert [(r.tittel, r.situasjon, r.lenke, r.situasjon_synlig) for r in hjelper_med(db, sofie.id)] == [
        ("A", "Du er ikke lenger valgt", True, True),
        ("B", "Du trakk deg", True, True),
        ("C", "Du trakk deg", True, True),
    ]


def test_hjelper_med_prioritet_og_lenke(db: Session, parter, lag_oppdrag) -> None:
    """FR-18, FR-9: Jonas trekker seg og ser «Du trakk deg» (lenkerad). Melder han interesse på nytt, ser
    han «Venter på svar». Sofie fjernes fra et annet oppdrag, og når Nora velger en annen der, blir raden en
    ikke-lenkerad med «Du er ikke lenger valgt»."""
    nora, jonas, sofie, oppdrag = parter
    i_savepoint(db, lambda: trekk_seg(db, oppdrag.id, hjelper_id=jonas.id))
    assert [(r.situasjon, r.lenke) for r in hjelper_med(db, jonas.id)] == [("Du trakk deg", True)]
    i_savepoint(db, lambda: meld_interesse(db, oppdrag.id, bruker_id=jonas.id, melding=None))
    assert [(r.situasjon, r.lenke) for r in hjelper_med(db, jonas.id)] == [("Venter på svar", True)]

    annet = lag_oppdrag(oppdragsgiver=nora, tittel="Annet", tidspunkt=T0 + timedelta(days=4),
                        status="hjelper_valgt", valgt_hjelper_id=sofie.id)
    i_savepoint(db, lambda: fjern_hjelper(db, annet.id, eier_id=nora.id))
    rad = next(r for r in hjelper_med(db, sofie.id) if r.id == annet.id)
    assert (rad.situasjon, rad.lenke) == ("Du er ikke lenger valgt", True)
    endre_status(db, annet.id, fra="apen", til="hjelper_valgt", valgt_hjelper_id=jonas.id)
    rad = next(r for r in hjelper_med(db, sofie.id) if r.id == annet.id)
    assert (rad.situasjon, rad.lenke) == ("Du er ikke lenger valgt", False)
