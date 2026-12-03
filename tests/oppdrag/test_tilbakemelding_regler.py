"""Regler og databasetilstand for tilbakemeldinger (FR-18, FR-20, AD-2, NFR-5)."""

from datetime import datetime, timezone

import pytest
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from app.core import domene, tid
from app.core.feil import FinnesIkke, Konflikt, RegelBrudd
from app.oppdrag.models import Tilbakemelding
from app.oppdrag.service import gi_tilbakemelding, gitt_tilbakemelding


@pytest.fixture
def parter(lag_bruker, lag_oppdrag):
    eier, hjelper = lag_bruker(navn="Lars"), lag_bruker(navn="Sofie Lie")
    oppdrag = lag_oppdrag(oppdragsgiver=eier, status="utfort", valgt_hjelper_id=hjelper.id)
    return oppdrag, eier, hjelper


def test_grense_for_kommentar_og_eieform(db, parter):
    oppdrag, eier, hjelper = parter
    assert gi_tilbakemelding(db, oppdrag.id, giver_id=eier.id, vurdering=1, kommentar="a" * 500) == "Sofie Lie"
    assert gi_tilbakemelding(db, oppdrag.id, giver_id=hjelper.id, vurdering=5, kommentar=None) == "Lars"
    til_eier = gitt_tilbakemelding(db, oppdrag.id, hjelper.id)
    til_hjelper = gitt_tilbakemelding(db, oppdrag.id, eier.id)
    assert (til_eier.mottaker_rolle, til_eier.kommentar) == ("oppdragsgiver", None)
    assert (til_hjelper.mottaker_rolle, til_hjelper.kommentar) == ("hjelper", "a" * 500)
    assert [domene.eieform(navn) for navn in ("Lars", "Max", "Cruz", "Sofie Lie")] == [
        "Lars'", "Max'", "Cruz'", "Sofie Lies",
    ]


def test_feltfeil_samles_for_en_part(db, parter):
    oppdrag, eier, _ = parter
    with pytest.raises(RegelBrudd) as brudd:
        gi_tilbakemelding(db, oppdrag.id, giver_id=eier.id, vurdering="x", kommentar="a" * 501)
    assert brudd.value.feil == [
        ("vurdering", "Velg antall stjerner."),
        ("kommentar", "Teksten kan ha høyst 500 tegn. Nå har den 501."),
    ]
    with pytest.raises(FinnesIkke):
        gi_tilbakemelding(db, 999_999, giver_id=eier.id, vurdering="x", kommentar=None)
    assert db.scalar(select(func.count()).select_from(Tilbakemelding)) == 0


def test_unik_constraint_og_check(db, parter, lag_tilbakemelding):
    oppdrag, eier, hjelper = parter
    with pytest.raises(IntegrityError), db.begin_nested():
        db.add(Tilbakemelding(oppdrag_id=oppdrag.id, giver_id=eier.id, mottaker_id=hjelper.id,
                              vurdering=6, opprettet=oppdrag.opprettet))
        db.flush()
    lag_tilbakemelding(oppdrag.id, eier.id, hjelper.id)
    with pytest.raises(Konflikt):
        gi_tilbakemelding(db, oppdrag.id, giver_id=eier.id, vurdering=1, kommentar=None)
    assert db.scalar(select(func.count()).select_from(Tilbakemelding)) == 1


def test_dag_maned_i_norsk_tid_med_ar_ved_arsskiftet():
    """FR-20, AD-9: dag, måned og år følger norsk tid."""
    na = datetime(2025, 12, 31, 23, 30, tzinfo=timezone.utc)
    assert tid.vis_dag_maned(na, na=na) == "1. jan."
    assert tid.vis_dag_maned(na.replace(hour=22), na=na) == "31. des. 2025"
