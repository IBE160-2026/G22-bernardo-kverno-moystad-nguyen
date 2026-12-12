"""Testbrukere og eksempeloppdrag i seed, og `app.admin nytt-passord` og `slett-konto`
(NFR-2, NFR-4, AR-9, AR-10, AR-29, NFR-5, FR-4, T-3)."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import func, inspect, select

from app import admin, seed
from app.core import tid
from app.core.config import Settings
from app.core.db import Base, lag_motor, url_uten_passord
from app.core.domene import KATEGORIKODER
from app.core.feil import FinnesIkke, Konflikt
from app.core.postnummer import finnes
from app.identity.models import Bruker, Innloggingsforsok, Sesjon
from app.ki.models import KiBruk
from app.identity.service import logg_inn, sjekk_passord
from app.oppdrag.models import Interesse, Melding, Oppdrag, Oppdragsbilde, Samtale, TidligereHjelper, Tilbakemelding
from app.oppdrag.service import KONFLIKT, erfaring
from app.profil.service import slett_konto

from .conftest import ROT, STANDARD_PASSORD

# Én samtale per interesse i seed og forløp, og én for valgt hjelper på oppdragene der seed setter
# hjelperen direkte (`utfort_av` eller `valgt_etter_tidspunktet`, uten interesse) (story 7.1, AD-19).
ANTALL_SAMTALER_I_SEED = len(seed.EKSEMPELINTERESSER) + len(seed.EKSEMPELFORLOP) + sum(
    1 for eksempel in seed.EKSEMPELOPPDRAG if eksempel.utfort_av or eksempel.valgt_etter_tidspunktet
)

# Tirsdag 24. november 2026 kl. 13 i Oslo.
T0 = datetime(2026, 11, 24, 12, 0, tzinfo=timezone.utc)
EIERE = {"kari@eksempel.no", "nora@eksempel.no", "sofie@eksempel.no"}


def test_testbrukerne_oppfyller_nfr2() -> None:
    """NFR-2: minst 6 oppdiktede brukere i 2–3 postnumre som finnes."""
    assert len(seed.TESTBRUKERE) == 6
    postnumre = {t.postnummer for t in seed.TESTBRUKERE}
    assert 2 <= len(postnumre) <= 3
    assert all(finnes(p) for p in postnumre)
    assert len({t.epost for t in seed.TESTBRUKERE}) == 6
    assert all(t.epost.endswith("@eksempel.no") for t in seed.TESTBRUKERE)


def test_seed_to_ganger_gir_seks_brukere_med_hash(db) -> None:
    """NFR-2/NFR-4: seed kan kjøres to ganger, og `passord_hash` inneholder ikke passordet."""
    assert seed.legg_inn_testbrukere(db) == 6
    assert seed.legg_inn_testbrukere(db) == 0
    eposter = [t.epost for t in seed.TESTBRUKERE]
    brukere = db.scalars(select(Bruker).where(Bruker.epost.in_(eposter))).all()
    assert len(brukere) == 6
    for testbruker in seed.TESTBRUKERE:
        bruker = next(b for b in brukere if b.epost == testbruker.epost)
        assert testbruker.passord not in bruker.passord_hash
        assert sjekk_passord(testbruker.passord, bruker.passord_hash)


def test_seed_normaliserer_epost_for_tilbakemelding(db, monkeypatch) -> None:
    """NFR-2, T8 R7: avvik i skrivemåten gir fortsatt riktig giver."""
    tittel, giver, vurdering, kommentar = seed.EKSEMPELTILBAKEMELDINGER[0]
    monkeypatch.setattr(
        seed, "EKSEMPELTILBAKEMELDINGER", ((tittel, f" {giver.upper()} ", vurdering, kommentar),)
    )
    seed.legg_inn_testbrukere(db)
    seed.legg_inn_eksempeloppdrag(db)

    rad = db.scalars(select(Tilbakemelding)).one()
    assert db.get(Bruker, rad.giver_id).epost == giver
    assert (rad.vurdering, rad.kommentar) == (vurdering, kommentar)


def test_testbrukerne_star_i_readme() -> None:
    """NFR-2: README har tabellen, merket «bare for lokal testing»."""
    readme = (ROT / "README.md").read_text(encoding="utf-8")
    assert "bare for lokal testing" in readme
    for testbruker in seed.TESTBRUKERE:
        assert testbruker.navn in readme
        assert testbruker.epost in readme
        assert testbruker.passord in readme
    assert "uv run python -m app.admin nytt-passord" in readme
    assert "uv run python -m app.admin slett-konto" in readme


def test_eksempeloppdragene_star_i_readme() -> None:
    """NFR-2: README beskriver eksempeloppdragene, med tittel på hvert av dem."""
    readme = (ROT / "README.md").read_text(encoding="utf-8")
    assert f"{len(seed.EKSEMPELOPPDRAG)} eksempeloppdrag" in readme
    for eksempel in seed.EKSEMPELOPPDRAG:
        assert eksempel.tittel in readme, eksempel.tittel


def test_eksempeloppdragene_oppfyller_nfr2() -> None:
    """NFR-2 (story 2.1): 10–15 oppdrag, bare Kari, Nora og Sofie eier, alle kategorier blant de åpne.

    Minst ett er utgått og minst ett avbrutt, minst ett av Noras ligger i 0571,
    og klokkeslettene er hele timer mellom 9 og 18.
    """
    eksempler = seed.EKSEMPELOPPDRAG
    assert 10 <= len(eksempler) <= 15
    assert {e.eier for e in eksempler} == EIERE
    apne_fram_i_tid = [e for e in eksempler if not e.avbrutt and not e.valgt and e.dager > 0]
    assert {e.kategori for e in apne_fram_i_tid} == KATEGORIKODER
    assert any(e.dager < 0 and not e.avbrutt for e in eksempler)  # utgått (FR-8)
    assert any(e.avbrutt for e in eksempler)
    assert any(e.eier == "nora@eksempel.no" and e.postnummer == "0571" for e in eksempler)
    assert all(9 <= e.klokka <= 18 for e in eksempler)
    assert all(finnes(e.postnummer) for e in eksempler)
    assert len({e.tittel for e in eksempler}) == len(eksempler)


def test_lastede_eksempeldata_oppfyller_nfr2(db, sett_na) -> None:
    """NFR-2, FR-21: lastede eksempeldata dekker oppdrags- og profiltilstandene."""
    sett_na(T0)
    seed.last_eksempeldata(db)
    brukere = {b.epost: b for b in db.scalars(select(Bruker))}
    assert len(brukere) >= 6
    assert 2 <= len({b.postnummer for b in brukere.values()}) <= 3

    oppdrag = db.scalars(select(Oppdrag)).all()
    assert 10 <= len(oppdrag) <= 15
    apne = [o for o in oppdrag if o.status == "apen" and o.tidspunkt > T0]
    assert {o.kategori for o in apne} == KATEGORIKODER
    flere_interesserte = set(db.scalars(
        select(Interesse.oppdrag_id).group_by(Interesse.oppdrag_id).having(func.count() > 1)
    ))
    assert any(o.id in flere_interesserte for o in apne)
    valgte = [o for o in oppdrag if o.status == "hjelper_valgt" and o.valgt_hjelper_id is not None]
    assert any(o.tidspunkt > T0 for o in valgte)
    assert any(o.tidspunkt < T0 for o in valgte)
    utforte = [o for o in oppdrag if o.status == "utfort" and o.valgt_hjelper_id is not None]
    givere_per_oppdrag: dict[int, set[int]] = {}
    for oppdrag_id, giver_id in db.execute(select(Tilbakemelding.oppdrag_id, Tilbakemelding.giver_id)):
        givere_per_oppdrag.setdefault(oppdrag_id, set()).add(giver_id)
    assert any(
        givere_per_oppdrag.get(o.id) == {o.oppdragsgiver_id, o.valgt_hjelper_id} for o in utforte
    )
    assert any(o.id not in givere_per_oppdrag for o in utforte)
    assert any(o.status == "avbrutt" for o in oppdrag)
    assert any(o.status == "apen" and o.tidspunkt < T0 for o in oppdrag)

    resultat = erfaring(db, (b.id for b in brukere.values()))
    nora = resultat[brukere["nora@eksempel.no"].id]
    assert (nora.fullforte, nora.per_kategori, nora.snitt, nora.antall_vurderinger) == (
        1, (("annet", 1),), 5.0, 1,
    )
    kari = resultat[brukere["kari@eksempel.no"].id]
    assert (kari.fullforte, kari.snitt, kari.antall_vurderinger) == (0, 4.0, 1)
    jonas = resultat[brukere["jonas@eksempel.no"].id]
    assert (jonas.fullforte, jonas.snitt, jonas.antall_vurderinger) == (1, None, 0)
    for epost in ("ola@eksempel.no", "amir@eksempel.no"):
        tom = resultat[brukere[epost].id]
        assert (tom.fullforte, tom.snitt, tom.antall_vurderinger) == (0, None, 0)


def test_eksempeloppdragene_i_databasen(db, sett_na) -> None:
    """NFR-2, AD-2, AD-9: tidspunkt relative til klokka, hele timer i norsk tid, avbrutt gjennom `endre_status`."""
    sett_na(T0)
    seed.last_eksempeldata(db)
    db.commit()
    oppdrag = db.scalars(select(Oppdrag)).all()
    assert len(oppdrag) == len(seed.EKSEMPELOPPDRAG)
    eiere = {b.id: b.epost for b in db.scalars(select(Bruker)).all()}
    assert {eiere[o.oppdragsgiver_id] for o in oppdrag} == EIERE
    for o in oppdrag:
        lokal = o.tidspunkt.astimezone(tid.OSLO)
        assert (lokal.minute, lokal.second) == (0, 0) and 9 <= lokal.hour <= 18, o.tittel
        assert o.opprettet <= T0
        assert o.skjema_id
    avbrutte = [o for o in oppdrag if o.status == "avbrutt"]
    assert avbrutte and all(o.versjon == 2 for o in avbrutte)  # gjennom endre_status
    assert any(o.status == "apen" and o.tidspunkt < T0 for o in oppdrag)  # utgått
    apne = [o for o in oppdrag if o.status == "apen" and o.tidspunkt > T0]
    assert {o.kategori for o in apne} == KATEGORIKODER
    assert all(o.tidspunkt <= T0 + timedelta(days=60) for o in oppdrag)


def test_eksempeloppdragene_har_to_utforte() -> None:
    """FR-9, FR-20, NFR-2: to utførte eksempeloppdrag."""
    utforte = {e.tittel: e for e in seed.EKSEMPELOPPDRAG if e.utfort_av}
    assert {tittel: e.utfort_av for tittel, e in utforte.items()} == {
        "Bytte lyspære i taket": "nora@eksempel.no",
        "Sette opp skriver": "jonas@eksempel.no",
    }
    for utfort in utforte.values():
        assert utfort.dager < 0 and not utfort.avbrutt
        assert utfort.lagt_ut_dager_siden > -utfort.dager


def test_utfort_oppdrag_i_databasen(db, sett_na) -> None:
    """FR-9, AD-2: utført gjennom `endre_status` (apen → hjelper_valgt → utfort), med Nora som
    valgt hjelper, så `erfaring` gir Nora ett fullført oppdrag."""
    sett_na(T0)
    seed.last_eksempeldata(db)
    db.commit()
    nora = db.scalar(select(Bruker.id).where(Bruker.epost == "nora@eksempel.no"))
    utfort = db.scalar(select(Oppdrag).where(Oppdrag.tittel == "Bytte lyspære i taket", Oppdrag.status == "utfort"))
    assert utfort.tittel == "Bytte lyspære i taket"
    assert utfort.valgt_hjelper_id == nora
    assert utfort.versjon == 3
    assert utfort.tidspunkt < T0
    assert erfaring(db, [nora])[nora].fullforte == 1


def test_ny_seed_etter_slettet_testkonto_gir_ikke_doble_oppdrag(db, sett_na, lag_bruker, lag_oppdrag) -> None:
    """#40, story 4.5, FR-4: slettes Kari og seed kjøres på nytt, står ikke gravsteinens utførte
    «Bytte lyspære i taket» igjen ved siden av den nye kopien, så Nora har ett fullført oppdrag.
    Andre oppdrag en gravstein eier, røres ikke."""
    sett_na(T0)
    seed.last_eksempeldata(db)
    db.commit()
    kari = db.scalar(select(Bruker.id).where(Bruker.epost == "kari@eksempel.no"))
    slett_konto(db, kari)
    annen = lag_bruker(epost="annen@eksempel.no")
    eget = lag_oppdrag(oppdragsgiver=annen, tittel="Vaske vinduer", status="avbrutt").id
    annen.slettet_tidspunkt = T0
    db.commit()
    assert db.scalar(select(func.count()).select_from(Oppdrag).where(Oppdrag.oppdragsgiver_id == kari)) > 0

    seed.legg_inn_testbrukere(db)
    seed.bytt_ut_eksempeloppdrag(db)
    db.commit()

    nora = db.scalar(select(Bruker.id).where(Bruker.epost == "nora@eksempel.no"))
    lyspaerer = db.scalars(select(Oppdrag).where(Oppdrag.tittel == "Bytte lyspære i taket")).all()
    assert len(lyspaerer) == 1
    assert lyspaerer[0].oppdragsgiver_id != kari
    assert db.scalar(select(func.count()).select_from(Oppdrag).where(Oppdrag.oppdragsgiver_id == kari)) == 0
    assert erfaring(db, [nora])[nora].fullforte == 1
    assert db.get(Oppdrag, eget) is not None


def test_eksempeloppdragene_har_hjelper_valgt_etter_tidspunktet() -> None:
    """NFR-2, FR-19, story 4.1: Sofies «Bære ut gammelt kjøleskap» har Jonas som valgt hjelper og er passert.
    Med 15 oppdrag er taket i NFR-2 nådd."""
    eksempler = [e for e in seed.EKSEMPELOPPDRAG if e.valgt_etter_tidspunktet]
    assert [(e.tittel, e.eier, e.valgt_etter_tidspunktet, e.kategori, e.postnummer, e.dager, e.klokka, e.belop,
             e.lagt_ut_dager_siden) for e in eksempler] == [
        ("Bære ut gammelt kjøleskap", "sofie@eksempel.no", "jonas@eksempel.no", "baerehjelp-flytting", "5006",
         -1, 15, 300, 4),
    ]
    assert not eksempler[0].utfort_av and not eksempler[0].avbrutt and not eksempler[0].valgt
    assert len(seed.EKSEMPELOPPDRAG) == 15


def test_hjelper_valgt_etter_tidspunktet_i_databasen(db, sett_na) -> None:
    """NFR-2, FR-18, AD-2, story 4.1: «Bære ut gammelt kjøleskap» er satt til Hjelper valgt med `endre_status`
    (`versjon` 2), med Jonas som valgt hjelper, uten interesse, og tidspunktet er passert. Sofie og Jonas får
    merket «Er jobben gjort?» og tallet 1 i menyen."""
    from app.oppdrag.service import ER_JOBBEN_GJORT, antall_trenger_handling, hjelper_med, lagt_ut_av

    sett_na(T0)
    seed.last_eksempeldata(db)
    db.commit()
    jonas = db.scalar(select(Bruker.id).where(Bruker.epost == "jonas@eksempel.no"))
    sofie = db.scalar(select(Bruker.id).where(Bruker.epost == "sofie@eksempel.no"))
    kjoleskap = db.scalars(select(Oppdrag).where(Oppdrag.tittel == "Bære ut gammelt kjøleskap")).one()
    assert (kjoleskap.status, kjoleskap.valgt_hjelper_id, kjoleskap.oppdragsgiver_id, kjoleskap.versjon) == (
        "hjelper_valgt", jonas, sofie, 2,
    )
    assert kjoleskap.tidspunkt < T0
    assert kjoleskap.tidspunkt.astimezone(tid.OSLO).strftime("%d.%m.%Y %H:%M") == "23.11.2026 15:00"
    assert db.scalar(select(func.count()).select_from(Interesse).where(Interesse.oppdrag_id == kjoleskap.id)) == 0
    assert [r.merker for r in lagt_ut_av(db, sofie) if r.id == kjoleskap.id] == [(ER_JOBBEN_GJORT,)]
    assert [r.merker for r in hjelper_med(db, jonas) if r.id == kjoleskap.id] == [(ER_JOBBEN_GJORT,)]
    assert antall_trenger_handling(db, sofie) == antall_trenger_handling(db, jonas) == 2


def _tell(url: str) -> dict[str, int]:
    motor = lag_motor(url)
    try:
        with motor.connect() as tilkobling:
            return {
                "brukere": tilkobling.scalar(select(func.count()).select_from(Bruker)),
                "oppdrag": tilkobling.scalar(select(func.count()).select_from(Oppdrag)),
                "bilder": tilkobling.scalar(select(func.count()).select_from(Oppdragsbilde)),
                "interesser": tilkobling.scalar(select(func.count()).select_from(Interesse)),
                "tidligere": tilkobling.scalar(select(func.count()).select_from(TidligereHjelper)),
                "samtaler": tilkobling.scalar(select(func.count()).select_from(Samtale)),
            }
    finally:
        motor.dispose()


def test_seed_main_to_ganger_pa_ren_database(monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
    """NFR-2, invariant 1.5: samme seks brukere og testbrukernes oppdrag byttes ut, ingen andre røres."""
    url = f"sqlite:///{(tmp_path / 'seed.db').as_posix()}"
    settings = Settings(_env_file=None, app_env="local", database_url=url)
    monkeypatch.setattr(seed, "hent_settings", lambda: settings)
    monkeypatch.setattr("app.core.config.hent_settings", lambda: settings)
    assert seed.main() == 0
    assert _tell(url) == {
        "brukere": 6, "oppdrag": len(seed.EKSEMPELOPPDRAG), "bilder": len(seed.EKSEMPELOPPDRAG), "interesser": 8, "tidligere": 2,
        "samtaler": ANTALL_SAMTALER_I_SEED,
    }

    # En annen bruker med eget oppdrag skal stå urørt etter neste seed.
    motor = lag_motor(url)
    try:
        with motor.begin() as tilkobling:
            na = datetime.now(timezone.utc)
            annen = tilkobling.execute(
                Bruker.__table__.insert().values(navn="Annen", epost="annen@eksempel.no", opprettet=na)
            ).inserted_primary_key[0]
            annens_oppdrag = tilkobling.execute(
                Oppdrag.__table__.insert().values(
                    oppdragsgiver_id=annen, tittel="Annens oppdrag", beskrivelse="Beskrivelse her.",
                    kategori="annet", postnummer="0571", tidspunkt=na + timedelta(days=2), belop=None,
                    status="apen", versjon=1, skjema_id="annen-skjema-id-123", opprettet=na,
                )
            ).inserted_primary_key[0]
            ola = tilkobling.scalar(select(Bruker.id).where(Bruker.epost == "ola@eksempel.no"))
            # Olas interesse for annens oppdrag skal stå, og annens interesse for Karis oppdrag
            # må slettes før Karis oppdrag byttes ut (story 3.1, AD-2).
            tilkobling.execute(
                Interesse.__table__.insert().values(
                    oppdrag_id=annens_oppdrag, bruker_id=ola, melding="Urørt", opprettet=na
                )
            )
            karis = tilkobling.scalar(select(Oppdrag.id).where(Oppdrag.tittel == "Måke snø i innkjørselen"))
            tilkobling.execute(
                Interesse.__table__.insert().values(oppdrag_id=karis, bruker_id=annen, opprettet=na)
            )
            # Samtalen med meldingen må også slettes før Karis oppdrag (story 7.1, AD-2).
            annens_samtale = tilkobling.execute(
                Samtale.__table__.insert().values(oppdrag_id=karis, hjelper_id=annen, opprettet=na)
            ).inserted_primary_key[0]
            tilkobling.execute(
                Melding.__table__.insert().values(samtale_id=annens_samtale, avsender_id=annen, tekst="Hei", opprettet=na)
            )
            gamle_ider = set(tilkobling.scalars(select(Oppdrag.id)).all())
    finally:
        motor.dispose()

    # Andre kjøring feiler ikke på fremmednøklene fra `oppdragsbilde`, `interesse` og
    # `tidligere_hjelper` (story 2.7, 3.1 og 3.4, AD-2).
    assert seed.main() == 0
    assert _tell(url) == {
        "brukere": 7, "oppdrag": len(seed.EKSEMPELOPPDRAG) + 1, "bilder": len(seed.EKSEMPELOPPDRAG), "interesser": 9, "tidligere": 2,
        "samtaler": ANTALL_SAMTALER_I_SEED,
    }
    motor = lag_motor(url)
    try:
        with motor.connect() as tilkobling:
            assert tilkobling.scalar(select(Oppdrag.tittel).where(Oppdrag.oppdragsgiver_id == annen)) == (
                "Annens oppdrag"
            )
            nye_ider = set(tilkobling.scalars(select(Oppdrag.id).where(Oppdrag.oppdragsgiver_id != annen)).all())
            assert tilkobling.scalar(
                select(Interesse.melding).where(Interesse.oppdrag_id == annens_oppdrag)
            ) == "Urørt"
            # `vesentlig_endret` på «Raking av løv i hagen» er satt på nytt (story 3.2, FR-6).
            assert tilkobling.scalar(
                select(Oppdrag.vesentlig_endret).where(Oppdrag.tittel == "Raking av løv i hagen")
            ) is not None
            # «Sette sammen bokhylle» har Hjelper valgt med Jonas også etter andre kjøring (story 3.3).
            jonas = tilkobling.scalar(select(Bruker.id).where(Bruker.epost == "jonas@eksempel.no"))
            assert tilkobling.execute(
                select(Oppdrag.status, Oppdrag.valgt_hjelper_id).where(Oppdrag.tittel == "Sette sammen bokhylle")
            ).one() == ("hjelper_valgt", jonas)
    finally:
        motor.dispose()
    assert not nye_ider & gamle_ider  # testbrukernes oppdrag er lagt inn på nytt


def test_url_uten_passord() -> None:
    assert url_uten_passord("postgresql+psycopg://u:hemmelig@h:5432/d") == "postgresql+psycopg://u:***@h:5432/d"


# ---------- admin ----------


def svar(*verdier):
    rest = list(verdier)
    return lambda _ledetekst: rest.pop(0)


def test_admin_nytt_passord(db, sesjonsfabrikk, lag_bruker, capsys) -> None:
    """AR-9: Kari kan logge inn med det nye passordet; gamle sesjoner og tellere er slettet."""
    kari = lag_bruker(epost="kari@eksempel.no")
    nokkel = logg_inn(db, "kari@eksempel.no", STANDARD_PASSORD).nokkel
    logg_inn(db, "kari@eksempel.no", "feil")
    db.commit()
    assert nokkel

    kode = admin.main(
        ["nytt-passord", " Kari@Eksempel.no "],
        sesjonsfabrikk=sesjonsfabrikk,
        les_passord=svar("nytt-passord-9", "nytt-passord-9"),
        spor=svar("ja"),
    )
    assert kode == 0
    db.expire_all()
    assert db.scalar(select(func.count()).select_from(Sesjon).where(Sesjon.bruker_id == kari.id)) == 0
    assert db.scalar(select(func.count()).select_from(Innloggingsforsok)) == 0
    assert logg_inn(db, "kari@eksempel.no", "nytt-passord-9").vellykket
    assert not logg_inn(db, "kari@eksempel.no", STANDARD_PASSORD).vellykket
    utskrift = capsys.readouterr()
    assert "Database: sqlite" in utskrift.out or "Database: postgresql" in utskrift.out
    assert "nytt-passord-9" not in utskrift.out + utskrift.err
    assert "kari@eksempel.no" not in utskrift.out + utskrift.err


@pytest.mark.parametrize(
    ("passord", "bekreftelse", "melding"),
    [
        (("kort", "kort"), "ja", "8–64 tegn"),
        (("        ", "        "), "ja", "bare være mellomrom"),
        (("nytt-passord-9", "annet-passord-9"), "ja", "ikke like"),
        (("nytt-passord-9", "nytt-passord-9"), "nei", "Avbrutt"),
    ],
    ids=["for-kort", "bare-mellomrom", "ulike", "ikke-ja"],
)
def test_admin_endrer_ingenting_ved_feil(
    db, sesjonsfabrikk, lag_bruker, capsys, passord, bekreftelse, melding
) -> None:
    kari = lag_bruker(epost="kari@eksempel.no")
    gammel_hash = kari.passord_hash
    kode = admin.main(
        ["nytt-passord", "kari@eksempel.no"],
        sesjonsfabrikk=sesjonsfabrikk,
        les_passord=svar(*passord),
        spor=svar(bekreftelse),
    )
    assert kode == 1
    utskrift = capsys.readouterr()
    assert melding in utskrift.out + utskrift.err
    assert "Ingenting er endret." in utskrift.out + utskrift.err
    db.expire_all()
    assert db.get(Bruker, kari.id).passord_hash == gammel_hash


def test_admin_ukjent_eller_slettet_bruker(db, sesjonsfabrikk, lag_bruker, capsys) -> None:
    lag_bruker(epost="borte@eksempel.no", slettet_tidspunkt=datetime(2026, 11, 1, tzinfo=timezone.utc))
    for epost in ("ukjent@eksempel.no", "borte@eksempel.no"):
        kode = admin.main(
            ["nytt-passord", epost],
            sesjonsfabrikk=sesjonsfabrikk,
            les_passord=svar("nytt-passord-9", "nytt-passord-9"),
            spor=svar("ja"),
        )
        assert kode == 1
    assert "Fant ingen aktiv bruker" in capsys.readouterr().err


def test_admin_slett_konto(db, sesjonsfabrikk, lag_bruker, lag_oppdrag, capsys) -> None:
    """FR-4, AR-9: samme sletting som siden, uten passord. Hele FR-4-tabellen testes i
    `tests/profil/test_slette_konto.py`. E-post og navn skrives aldri ut."""
    kari = lag_bruker(navn="Kari Nordmann", epost="kari@eksempel.no", telefon="41234567")
    ola = lag_bruker(epost="ola@eksempel.no")
    apen = lag_oppdrag(oppdragsgiver=kari).id
    logg_inn(db, "kari@eksempel.no", STANDARD_PASSORD)
    logg_inn(db, "kari@eksempel.no", "feil")
    db.commit()

    kode = admin.main(["slett-konto", " Kari@Eksempel.no "], sesjonsfabrikk=sesjonsfabrikk, spor=svar("ja"))
    assert kode == 0
    db.expire_all()
    gravstein = db.get(Bruker, kari.id)
    assert gravstein.slettet_tidspunkt is not None
    assert (gravstein.navn, gravstein.epost, gravstein.telefon, gravstein.passord_hash) == (None,) * 4
    assert db.scalar(select(func.count()).select_from(Sesjon).where(Sesjon.bruker_id == kari.id)) == 0
    assert db.scalar(select(func.count()).select_from(Innloggingsforsok)) == 0
    assert db.get(Oppdrag, apen) is None
    assert db.get(Bruker, ola.id).slettet_tidspunkt is None
    assert not logg_inn(db, "kari@eksempel.no", STANDARD_PASSORD).vellykket
    utskrift = capsys.readouterr()
    assert "Database: sqlite" in utskrift.out or "Database: postgresql" in utskrift.out
    assert "Kontoen er slettet." in utskrift.out
    for verdi in ("kari@eksempel.no", "Kari", "41234567"):
        assert verdi not in utskrift.out + utskrift.err


def test_admin_slett_konto_uten_ja(db, sesjonsfabrikk, lag_bruker, capsys) -> None:
    kari = lag_bruker(epost="kari@eksempel.no")
    kode = admin.main(["slett-konto", "kari@eksempel.no"], sesjonsfabrikk=sesjonsfabrikk, spor=svar("nei"))
    assert kode == 1
    assert "Avbrutt. Ingenting er endret." in capsys.readouterr().out
    db.expire_all()
    assert db.get(Bruker, kari.id).epost == "kari@eksempel.no"


def test_admin_slett_konto_ukjent_eller_slettet(db, sesjonsfabrikk, lag_bruker, capsys) -> None:
    lag_bruker(epost="borte@eksempel.no", slettet_tidspunkt=datetime(2026, 11, 1, tzinfo=timezone.utc))
    andre = lag_bruker(epost="andre@eksempel.no")
    for epost in ("ukjent@eksempel.no", "borte@eksempel.no", ""):
        kode = admin.main(["slett-konto", epost], sesjonsfabrikk=sesjonsfabrikk, spor=svar("ja"))
        assert kode == 1
        utskrift = capsys.readouterr()
        assert "Fant ingen aktiv bruker med den e-postadressen. Ingenting er endret." in utskrift.err
        assert not epost or epost not in utskrift.out + utskrift.err
    db.expire_all()
    assert db.get(Bruker, andre.id).slettet_tidspunkt is None


@pytest.mark.parametrize(
    ("feil", "melding"),
    [
        (Konflikt(KONFLIKT, "/"), "Noe ble endret mens kontoen ble slettet. Ingenting er endret. Prøv igjen."),
        (FinnesIkke(), "Fant ingen aktiv bruker med den e-postadressen. Ingenting er endret."),
    ],
    ids=["konflikt", "finnes-ikke"],
)
def test_admin_slett_konto_konflikt(db, sesjonsfabrikk, lag_bruker, capsys, monkeypatch, feil, melding) -> None:
    kari = lag_bruker(epost="kari@eksempel.no")

    def kaster(*_a, **_k):
        raise feil

    monkeypatch.setattr(admin, "slett_konto", kaster)
    kode = admin.main(["slett-konto", "kari@eksempel.no"], sesjonsfabrikk=sesjonsfabrikk, spor=svar("ja"))
    assert kode == 1
    utskrift = capsys.readouterr()
    assert melding in utskrift.err
    assert "kari@eksempel.no" not in utskrift.out + utskrift.err
    db.expire_all()
    assert db.get(Bruker, kari.id).slettet_tidspunkt is None


# Tabellene testen under lager fremmede rader i. En ny tabell i `Base.metadata`
# må legges til her, med en fremmed rad i testen (T-3).
TABELLER_MED_FREMMEDE_RADER = {
    "bruker", "sesjon", "innloggingsforsok", "oppdrag", "oppdragsbilde", "interesse", "tidligere_hjelper",
    "tilbakemelding", "ki_bruk", "samtale", "melding",
}


def test_last_eksempeldata_gir_bare_testbrukerne_og_eksempeloppdragene(
    db, lag_bruker, lag_oppdrag, lag_bilde, lag_interesse, lag_tilbakemelding, lag_samtale, lag_melding
) -> None:
    """AR-29, T-3: fremmede rader i hver tabell forsvinner, og bare seed-dataene står igjen."""
    annen = lag_bruker(epost="annen@eksempel.no")
    fremmed = lag_oppdrag(oppdragsgiver=annen, skjema_id="fremmed-skjema-id-1")
    lag_bilde(fremmed)
    lag_interesse(fremmed, melding="Fremmed interesse")
    fremmed_hjelper = lag_bruker(epost="fremmed-hjelper@eksempel.no")
    lag_tilbakemelding(fremmed.id, annen.id, fremmed_hjelper.id, kommentar="Fremmed tilbakemelding")
    db.add(TidligereHjelper(oppdrag_id=fremmed.id, bruker_id=fremmed_hjelper.id, arsak="trakk_seg",
                            tidspunkt=T0))
    db.commit()
    lag_melding(lag_samtale(fremmed, hjelper=fremmed_hjelper), fremmed_hjelper, "Fremmed melding")
    logg_inn(db, "annen@eksempel.no", STANDARD_PASSORD)
    logg_inn(db, "annen@eksempel.no", "feil")
    db.add(KiBruk(bruker_id=annen.id, tidspunkt=T0))
    db.commit()
    assert db.scalar(select(func.count()).select_from(Sesjon)) == 1
    assert db.scalar(select(func.count()).select_from(Innloggingsforsok)) == 1

    seed.last_eksempeldata(db)
    seed.last_eksempeldata(db)  # to ganger gir samme resultat
    db.commit()

    assert {t.name for t in Base.metadata.sorted_tables} - {"postnummer"} == TABELLER_MED_FREMMEDE_RADER
    assert db.scalar(select(func.count()).select_from(Sesjon)) == 0
    assert db.scalar(select(func.count()).select_from(Innloggingsforsok)) == 0
    assert db.scalar(select(func.count()).select_from(KiBruk)) == 0
    eposter = set(db.scalars(select(Bruker.epost)).all())
    assert eposter == {t.epost for t in seed.TESTBRUKERE}
    skjema_ider = set(db.scalars(select(Oppdrag.skjema_id)).all())
    assert fremmed.skjema_id not in skjema_ider
    assert len(skjema_ider) == len(seed.EKSEMPELOPPDRAG)
    assert db.scalar(select(func.count()).select_from(Oppdrag)) == len(seed.EKSEMPELOPPDRAG)
    assert db.scalar(select(func.count()).select_from(Oppdragsbilde)) == len(seed.EKSEMPELOPPDRAG)  # bare seed-bildene
    meldinger = set(db.scalars(select(Interesse.melding)).all())
    assert "Fremmed interesse" not in meldinger
    assert db.scalar(select(func.count()).select_from(Interesse)) == len(seed.EKSEMPELINTERESSER)
    # Bare radene fra forløpene i seed (story 3.4).
    assert db.scalar(select(func.count()).select_from(TidligereHjelper)) == len(seed.EKSEMPELFORLOP)
    assert db.scalar(select(func.count()).select_from(Tilbakemelding)) == len(seed.EKSEMPELTILBAKEMELDINGER)
    assert "Fremmed melding" not in set(db.scalars(select(Melding.tekst)).all())
    assert db.scalar(select(func.count()).select_from(Samtale)) == ANTALL_SAMTALER_I_SEED


# ---------- bilder i seed (story 2.7, FR-27, NFR-2) ----------

BILDER_I_SEED = {e.tittel for e in seed.EKSEMPELOPPDRAG}  # alle 15 har bilde (endret 2026-12-08)
MAKS_BILDEFIL = 200 * 1024  # små filer i repoet


def test_alle_eksempeloppdrag_har_bilde_og_bildetekst() -> None:
    """FR-27, NFR-2: alle 15 har hvert sitt motiv og en bildetekst på 3–120 tegn."""
    motiver = [e.bilde for e in seed.EKSEMPELOPPDRAG]
    assert all(motiver) and len(set(motiver)) == len(seed.EKSEMPELOPPDRAG) == 15
    for e in seed.EKSEMPELOPPDRAG:
        assert e.bildetekst and 3 <= len(e.bildetekst) <= 120, e.tittel


def test_bildefilene_finnes_og_er_sma() -> None:
    """FR-27: én JPEG per motiv i `data/eksempelbilder/`, ingen ekstra filer, høyst 1024 × 576 px og 200 KB."""
    from tests.bilder import apne

    filer = {f.stem: f for f in seed.EKSEMPELBILDER.iterdir()}
    assert set(filer) == {e.bilde for e in seed.EKSEMPELOPPDRAG}
    for motiv, fil in filer.items():
        assert fil.suffix == ".jpg" and fil.stat().st_size <= MAKS_BILDEFIL, motiv
        bilde = apne(fil.read_bytes())
        assert bilde.format == "JPEG" and bilde.width <= 1024 and bilde.height <= 576, motiv


def test_bildene_i_seed_er_behandlet(db, sett_na) -> None:
    """FR-27, AD-18: bildene i databasen er JPEG-er uten EXIF fra `oppdrag/bilde.py`."""
    from tests.bilder import apne

    sett_na(T0)
    seed.last_eksempeldata(db)
    db.commit()
    rader = db.execute(
        select(Oppdrag.tittel, Oppdragsbilde.bildetekst, Oppdragsbilde.bilde, Oppdragsbilde.miniatyr,
               Oppdragsbilde.bredde, Oppdragsbilde.hoyde)
        .join(Oppdragsbilde, Oppdragsbilde.oppdrag_id == Oppdrag.id)
    ).all()
    assert {r.tittel for r in rader} == BILDER_I_SEED
    for rad in rader:
        stor, liten = apne(rad.bilde), apne(rad.miniatyr)
        assert stor.format == liten.format == "JPEG"
        assert stor.size == (rad.bredde, rad.hoyde) and max(stor.size) <= 1600
        assert max(liten.size) <= 640
        assert not stor.getexif() and not liten.getexif()


def test_readme_forteller_om_bildene() -> None:
    """FR-27, NFR-2: README nevner alle oppdragene med bilde, og at Kari kan bytte og fjerne det."""
    readme = (ROT / "README.md").read_text(encoding="utf-8")
    for tittel in BILDER_I_SEED:
        assert f"«{tittel}»" in readme, tittel
    assert "Bytt bilde" in readme and "Fjern bildet" in readme


def test_alle_tabellene_i_databasen_finnes_i_metadataen(tilkobling) -> None:
    """T-3: når `app.seed` er importert, kjenner `Base.metadata` hver tabell, så `last_eksempeldata` tømmer alt."""
    tabeller = set(inspect(tilkobling).get_table_names()) - {"alembic_version"}
    assert tabeller == set(Base.metadata.tables)


# ---------- interesser i seed (story 3.1, FR-12, FR-18, NFR-2) ----------


def test_eksempelinteressene_er_olas_tre(db, sett_na) -> None:
    """FR-12, FR-18, NFR-2: Ola har interesse for et åpent, et utgått og et avbrutt oppdrag hos Kari,
    med melding bare på det åpne, og `opprettet` mellom utleggingen og tidspunktet. Amir og
    «Mate katten i helgen» har ingen interesser. Nora og Jonas fra story 3.2 og Jonas og Sofie fra
    story 3.3 testes under."""
    sett_na(T0)
    seed.last_eksempeldata(db)
    db.commit()
    alle = db.execute(
        select(Bruker.epost, Oppdrag.tittel, Oppdrag.status, Oppdrag.tidspunkt, Oppdrag.opprettet,
               Interesse.melding, Interesse.opprettet.label("meldt"))
        .join(Interesse, Interesse.bruker_id == Bruker.id)
        .join(Oppdrag, Oppdrag.id == Interesse.oppdrag_id)
    ).all()
    assert {r.epost for r in alle} == {
        "ola@eksempel.no", "nora@eksempel.no", "jonas@eksempel.no", "sofie@eksempel.no",
    }
    assert "amir@eksempel.no" not in {r.epost for r in alle}
    assert "Mate katten i helgen" not in {r.tittel for r in alle}
    for r in alle:
        assert r.opprettet < r.meldt < r.tidspunkt, (r.epost, r.tittel)
    rader = [r for r in alle if r.epost == "ola@eksempel.no"]
    assert {r.tittel: r.status for r in rader} == {
        "Raking av løv i hagen": "apen",
        "Bære ved opp til tredje etasje": "apen",
        "Lufte hunden mens jeg er bortreist": "avbrutt",
    }
    meldinger = {r.tittel: r.melding for r in rader}
    assert meldinger["Raking av løv i hagen"]
    assert meldinger["Bære ved opp til tredje etasje"] is None
    assert any(r.tidspunkt < T0 for r in rader)  # utgått


def test_eksempelinteressene_fra_3_2(db, sett_na) -> None:
    """FR-6, FR-14, NFR-2 (story 3.2): Nora (20 timer, med melding) og Jonas (3 timer, uten) på «Måke
    snø i innkjørselen». «Raking av løv i hagen» har `vesentlig_endret` 12 timer før innlastingen:
    Olas interesse (24 timer) er eldre, og Jonas sin (6 timer) er nyere. Ingen andre oppdrag har
    `vesentlig_endret`, og «Hjelp med nytt nettbrett» har ingen interesserte."""
    from app.oppdrag.service import meldt_for_endring

    sett_na(T0)
    seed.last_eksempeldata(db)
    db.commit()
    timer = timedelta(hours=1)
    rader = db.execute(
        select(Bruker.epost, Oppdrag.tittel, Oppdrag.vesentlig_endret, Interesse.melding,
               Interesse.opprettet.label("meldt"))
        .join(Interesse, Interesse.bruker_id == Bruker.id)
        .join(Oppdrag, Oppdrag.id == Interesse.oppdrag_id)
        .where(Oppdrag.tittel.in_(["Måke snø i innkjørselen", "Raking av løv i hagen"]))
        .order_by(Oppdrag.tittel, Interesse.opprettet)
    ).all()
    assert [(r.tittel, r.epost, T0 - r.meldt, bool(r.melding)) for r in rader] == [
        ("Måke snø i innkjørselen", "nora@eksempel.no", 20 * timer, True),
        ("Måke snø i innkjørselen", "jonas@eksempel.no", 3 * timer, False),
        ("Raking av løv i hagen", "ola@eksempel.no", 24 * timer, True),
        ("Raking av løv i hagen", "jonas@eksempel.no", 6 * timer, False),
    ]
    assert [meldt_for_endring(r.meldt, r.vesentlig_endret) for r in rader] == [False, False, True, False]
    endret = {tittel: tid_ for tittel, tid_ in db.execute(select(Oppdrag.tittel, Oppdrag.vesentlig_endret))}
    assert endret.pop("Raking av løv i hagen") == T0 - 12 * timer
    assert set(endret.values()) == {None}
    nettbrett = db.scalar(select(Oppdrag.id).where(Oppdrag.tittel == "Hjelp med nytt nettbrett"))
    assert db.scalar(select(func.count()).select_from(Interesse).where(Interesse.oppdrag_id == nettbrett)) == 0


def test_hjelper_valgt_fra_3_3(db, sett_na) -> None:
    """FR-15, FR-16, NFR-2 (story 3.3): «Sette sammen bokhylle» (Nora, Annet, 0572, om 2 dager kl. 14, 300
    kr, lagt ut for 3 dager siden) har interesse fra Jonas (30 timer, med melding) og Sofie (20 timer), og
    Jonas er valgt gjennom `velg_hjelper`: status `hjelper_valgt` og `versjon` 2. Det utførte oppdraget har
    fortsatt Nora som hjelper uten interesse."""
    sett_na(T0)
    seed.last_eksempeldata(db)
    db.commit()
    ider = dict(db.execute(select(Bruker.epost, Bruker.id)).all())
    bokhylle = db.scalars(select(Oppdrag).where(Oppdrag.tittel == "Sette sammen bokhylle")).one()
    lokal = bokhylle.tidspunkt.astimezone(tid.OSLO)
    assert (bokhylle.oppdragsgiver_id, bokhylle.kategori, bokhylle.postnummer, bokhylle.belop) == (
        ider["nora@eksempel.no"], "annet", "0572", 300,
    )
    assert (lokal.date() - T0.astimezone(tid.OSLO).date()).days == 2 and lokal.hour == 14
    assert T0 - bokhylle.opprettet >= timedelta(days=3)
    assert (bokhylle.status, bokhylle.valgt_hjelper_id, bokhylle.versjon) == (
        "hjelper_valgt", ider["jonas@eksempel.no"], 2,
    )
    rader = db.execute(
        select(Interesse.bruker_id, Interesse.melding, Interesse.opprettet)
        .where(Interesse.oppdrag_id == bokhylle.id)
        .order_by(Interesse.opprettet)
    ).all()
    assert [(r.bruker_id, bool(r.melding), T0 - r.opprettet) for r in rader] == [
        (ider["jonas@eksempel.no"], True, timedelta(hours=30)),
        (ider["sofie@eksempel.no"], False, timedelta(hours=20)),
    ]
    lyspaere = db.scalars(select(Oppdrag).where(Oppdrag.tittel == "Bytte lyspære i taket")).one()
    assert lyspaere.valgt_hjelper_id == ider["nora@eksempel.no"]
    assert db.scalar(select(func.count()).select_from(Interesse).where(Interesse.oppdrag_id == lyspaere.id)) == 0
    # Ola, Amir og Kari har ingen nye interesser (testene fra 3.1 og 3.2 står seg).
    for epost in ("ola@eksempel.no", "amir@eksempel.no", "kari@eksempel.no"):
        assert db.scalar(
            select(func.count()).select_from(Interesse).where(
                Interesse.bruker_id == ider[epost], Interesse.oppdrag_id == bokhylle.id
            )
        ) == 0


def test_readme_forteller_om_interessene() -> None:
    """NFR-2, story 3.1: README nevner Olas interesser, at Amir kan melde interesse, og at oppdrag
    laget for hånd på testkontoene forsvinner ved ny seed."""
    readme = (ROT / "README.md").read_text(encoding="utf-8")
    for interesse in seed.EKSEMPELINTERESSER:
        assert f"«{interesse.tittel}»" in readme
    assert "Oppdrag jeg hjelper med" in readme
    assert "«Flytte sofa ned i kjelleren»" in readme
    assert "laget for hånd" in readme
    # Story 3.2: hva Kari og Ola ser (FR-6, FR-14, FR-18).
    for tekst in ("2 har meldt interesse", "Meldt før endring", "Ingen har meldt interesse ennå",
                  "Oppdraget er endret etter at du meldte interesse", "Nora", "Jonas"):
        assert tekst in readme, tekst
    # Story 3.3: hva Kari, Nora, Jonas og Sofie ser (FR-15, FR-16, FR-18).
    for tekst in ("Velg Nora Berg", "Velg Jonas Dahl", "Du har valgt Jonas Dahl. Avtal detaljene direkte.",
                  "Hjelper: Jonas Dahl", "Du er valgt", "Ikke valgt", "Sofie",
                  "Velg et nytt tidspunkt for å kunne velge hjelper."):
        assert tekst in readme, tekst


# ---------- forløpene der valgt hjelper går (story 3.4, FR-12, FR-17, FR-18, NFR-2) ----------


def test_forlopene_fra_3_4(db, sett_na) -> None:
    """FR-12, FR-17, NFR-2 (story 3.4): Sofie er fjernet fra «Henge opp gardiner», og Jonas har trukket seg
    fra «Måke trappa før helgen», begge gjennom servicene. Oppdragene er Åpne uten valgt hjelper og uten
    interesser, med `versjon` 4 (melde, velge og gå), og én rad hver i `tidligere_hjelper` med
    innlastingstidspunktet. «Sette sammen bokhylle» er som i 3.3."""
    sett_na(T0)
    seed.last_eksempeldata(db)
    db.commit()
    ider = dict(db.execute(select(Bruker.epost, Bruker.id)).all())
    for tittel, epost, arsak in (
        ("Henge opp gardiner", "sofie@eksempel.no", "fjernet"),
        ("Måke trappa før helgen", "jonas@eksempel.no", "trakk_seg"),
    ):
        oppdrag = db.scalars(select(Oppdrag).where(Oppdrag.tittel == tittel)).one()
        assert (oppdrag.status, oppdrag.valgt_hjelper_id, oppdrag.versjon) == ("apen", None, 4), tittel
        assert db.scalar(select(func.count()).select_from(Interesse).where(Interesse.oppdrag_id == oppdrag.id)) == 0
        rader = db.execute(
            select(TidligereHjelper.bruker_id, TidligereHjelper.arsak, TidligereHjelper.tidspunkt)
            .where(TidligereHjelper.oppdrag_id == oppdrag.id)
        ).all()
        assert [tuple(r) for r in rader] == [(ider[epost], arsak, T0)], tittel
    assert db.scalar(select(func.count()).select_from(TidligereHjelper)) == 2
    bokhylle = db.scalars(select(Oppdrag).where(Oppdrag.tittel == "Sette sammen bokhylle")).one()
    assert (bokhylle.status, bokhylle.valgt_hjelper_id, bokhylle.versjon) == (
        "hjelper_valgt", ider["jonas@eksempel.no"], 2,
    )


def test_readme_forteller_om_forlopene() -> None:
    """NFR-2, story 3.4: README sier hva Sofie, Jonas og Nora ser og kan prøve (FR-12, FR-17, FR-18)."""
    readme = (ROT / "README.md").read_text(encoding="utf-8")
    for forlop in seed.EKSEMPELFORLOP:
        assert f"«{forlop.tittel}»" in readme, forlop.tittel
    for tekst in ("Du er ikke lenger valgt", "Du er ikke lenger valgt til dette oppdraget", "Du trakk deg",
                  "Fjern hjelper", "Trekk meg fra oppdraget", "Jonas Dahl er fjernet. Oppdraget er åpent igjen.",
                  "Du har trukket deg fra oppdraget.", "Velg Sofie Lie", "Venter på svar"):
        assert tekst in readme, tekst


# ---------- samtaler i seed (story 7.1, FR-28, FR-29, AD-19, NFR-2) ----------


def test_samtalene_i_seed(db, sett_na) -> None:
    """FR-28, FR-29, AD-19, DoD: seed har en samtale før valget med melding ved interessen (Kari og Nora på
    «Måke snø i innkjørselen», med bilde), en med valgt hjelper (Nora og Jonas på «Sette sammen
    bokhylle»), samtaler der det ikke kan skrives, og ingen for Amir. Hver interesse har en samtale."""
    from app.oppdrag.meldinger import kan_skrive, samtale_for, samtale_id_for, samtaler_for

    sett_na(T0)
    seed.last_eksempeldata(db)
    db.commit()
    ider = {b.epost: b.id for b in db.scalars(select(Bruker))}
    oppdrag = {o.tittel: o for o in db.scalars(select(Oppdrag))}

    def samtale(tittel: str, hjelper: str, seer: str):
        samtale_id = samtale_id_for(db, oppdrag[tittel].id, ider[hjelper])
        assert samtale_id is not None, (tittel, hjelper)
        return samtale_for(db, samtale_id, ider[seer])

    def tekster(info) -> list[tuple[int, str]]:
        return [(m.avsender_id, m.tekst) for m in db.scalars(
            select(Melding).where(Melding.samtale_id == info.id).order_by(Melding.opprettet, Melding.id))]

    for interesse in db.scalars(select(Interesse)):
        assert samtale_id_for(db, interesse.oppdrag_id, interesse.bruker_id) is not None

    make = samtale("Måke snø i innkjørselen", "nora@eksempel.no", "kari@eksempel.no")
    assert kan_skrive(db, make) == (True, None)
    assert tekster(make)[0] == (ider["nora@eksempel.no"], "Jeg bor i nabogata og kan komme før jobb.")
    assert {avsender for avsender, _ in tekster(make)} == {ider["nora@eksempel.no"], ider["kari@eksempel.no"]}
    rad = next(r for r in samtaler_for(db, ider["kari@eksempel.no"]) if r.id == make.id)
    assert rad.bildeversjon is not None  # oppdraget har bilde, og Kari har innsyn

    bokhylle = samtale("Sette sammen bokhylle", "jonas@eksempel.no", "nora@eksempel.no")
    assert (bokhylle.status, bokhylle.valgt_hjelper_id) == ("hjelper_valgt", ider["jonas@eksempel.no"])
    assert kan_skrive(db, bokhylle) == (True, None)
    assert len(tekster(bokhylle)) == 3

    assert kan_skrive(db, samtale("Sette sammen bokhylle", "sofie@eksempel.no", "sofie@eksempel.no")) == (
        False, "annen_hjelper")
    assert kan_skrive(db, samtale("Henge opp gardiner", "sofie@eksempel.no", "sofie@eksempel.no")) == (
        False, "ikke_lenger_hjelper")
    hunden = samtale("Lufte hunden mens jeg er bortreist", "ola@eksempel.no", "ola@eksempel.no")
    assert kan_skrive(db, hunden) == (False, "avbrutt")
    assert tekster(hunden)  # kan leses
    assert kan_skrive(db, samtale("Bære ut gammelt kjøleskap", "jonas@eksempel.no", "sofie@eksempel.no")) == (
        True, None)

    assert samtaler_for(db, ider["amir@eksempel.no"]) == []


def test_readme_forteller_om_samtalene() -> None:
    """DoD story 7.1: README sier hvilke testbrukere som har samtaler, og at Amir ikke har noen."""
    readme = (ROT / "README.md").read_text(encoding="utf-8")
    assert "### Samtaler (bare for lokal testing)" in readme
    for tittel in ("Måke snø i innkjørselen", "Sette sammen bokhylle", "Lufte hunden mens jeg er bortreist"):
        assert tittel in readme
    assert "Amir har ingen samtaler" in readme


# ---------- uleste i seed (story 7.2, FR-29, AD-19, NFR-2) ----------


def test_uleste_i_seed(db, sett_na) -> None:
    """FR-29, AD-19, NFR-2, DoD story 7.2: alt er lest unntatt meldingene merket `ulest`. Kari har 2 uleste
    fra Nora på «Måke snø i innkjørselen», Ola har 1 («Takk, Ola!»), og ingen andre har uleste. Seed kan
    kjøres to ganger med samme resultat."""
    from app.oppdrag.meldinger import antall_uleste, samtaler_for

    sett_na(T0)
    for _ in range(2):
        seed.last_eksempeldata(db)
        db.commit()
        ider = {b.epost: b.id for b in db.scalars(select(Bruker))}
        tall = {epost: antall_uleste(db, bruker_id) for epost, bruker_id in ider.items()}
        assert tall == {
            "kari@eksempel.no": 2, "ola@eksempel.no": 1, "nora@eksempel.no": 0,
            "jonas@eksempel.no": 0, "sofie@eksempel.no": 0, "amir@eksempel.no": 0,
        }
    kari = samtaler_for(db, ider["kari@eksempel.no"])
    assert (kari[0].tittel, kari[0].motpart, kari[0].uleste) == ("Måke snø i innkjørselen", "Nora Berg", 2)
    assert all(rad.uleste == 0 for rad in kari[1:])
    ola = samtaler_for(db, ider["ola@eksempel.no"])
    assert (ola[0].tittel, ola[0].uleste) == ("Raking av løv i hagen", 1)
    assert [m for m in seed.EKSEMPELMELDINGER if m.ulest and not m.fra_hjelper] == [
        m for m in seed.EKSEMPELMELDINGER if m.tekst.startswith("Takk, Ola!")]


def test_readme_forteller_om_uleste() -> None:
    """NFR-2, story 7.2: README sier hvem som har uleste meldinger, og hva tallet ved «Meldinger» betyr."""
    readme = (ROT / "README.md").read_text(encoding="utf-8")
    for tekst in ("Kari har 2 uleste", "Ola har 1 ulest", "Meldinger, 2 uleste", "Du har 2 uleste meldinger."):
        assert tekst in readme, tekst
