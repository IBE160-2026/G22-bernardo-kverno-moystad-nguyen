"""`hent_offentlige_brukere`: mange `OffentligBruker` i én spørring (story 3.2, FR-14, AD-8, AD-16).

`hent_telefon` (story 3.3, FR-16, AD-16): telefonnummeret til `telefon_for_motpart`, aldri for en
slettet bruker."""

from __future__ import annotations

import dataclasses
from datetime import datetime, timezone

from sqlalchemy import event

from app.identity.service import OffentligBruker, hent_offentlig_bruker, hent_offentlige_brukere, hent_telefon

SLETTET = datetime(2026, 11, 20, 12, 0, tzinfo=timezone.utc)


def test_samme_regler_som_hent_offentlig_bruker(db, lag_bruker) -> None:
    """AD-8, AD-16: hver verdi er lik den `hent_offentlig_bruker` gir. Slettet bruker heter «Slettet bruker»
    og har verken postnummer eller poststed. Id-er som ikke finnes, er ikke med, og like id-er gir én."""
    kari = lag_bruker(navn="Kari Nordmann", postnummer="0571")
    slettet = lag_bruker(navn=None, epost=None, telefon=None, postnummer=None, fodselsdato=None,
                         passord=None, slettet_tidspunkt=SLETTET)
    brukere = hent_offentlige_brukere(db, [kari.id, slettet.id, kari.id, 999_999])
    assert set(brukere) == {kari.id, slettet.id}
    for bruker_id, bruker in brukere.items():
        assert bruker == hent_offentlig_bruker(db, bruker_id)
    assert brukere[kari.id] == OffentligBruker(kari.id, "Kari Nordmann", "0571", "Oslo", False)
    assert brukere[slettet.id] == OffentligBruker(slettet.id, "Slettet bruker", None, None, True)


def test_bare_offentlige_felt() -> None:
    """AD-16: ingen telefon, e-post eller fødselsdato."""
    assert {f.name for f in dataclasses.fields(OffentligBruker)} == {
        "id", "visningsnavn", "postnummer", "poststed", "slettet",
    }


def test_en_sporring_uansett_antall(db, tilkobling, lag_bruker) -> None:
    """FR-14: én SELECT for fem brukere, og ingen for en tom liste."""
    ider = [lag_bruker().id for _ in range(5)]
    setninger: list[str] = []

    def _tell(_conn, _cursor, sql, *_args) -> None:
        if not sql.startswith("SAVEPOINT"):
            setninger.append(sql)

    event.listen(tilkobling, "before_cursor_execute", _tell)
    try:
        assert len(hent_offentlige_brukere(db, ider)) == 5
        assert len(setninger) == 1
        setninger.clear()
        assert hent_offentlige_brukere(db, []) == {}
        assert setninger == []
    finally:
        event.remove(tilkobling, "before_cursor_execute", _tell)


def test_hent_telefon_slettet_og_ukjent_gir_none(db, lag_bruker) -> None:
    """FR-16, AD-16: identity gir nummeret, men ikke for en slettet bruker eller en id som ikke finnes."""
    kari = lag_bruker(telefon="41000001")
    slettet = lag_bruker(telefon="41000009", slettet_tidspunkt=SLETTET)
    assert hent_telefon(db, kari.id) == "41000001"
    assert hent_telefon(db, slettet.id) is None
    assert hent_telefon(db, 999_999) is None
