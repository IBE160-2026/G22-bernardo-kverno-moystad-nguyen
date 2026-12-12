"""Regler for oppdrag (FR-5–FR-9, FR-12–FR-20, NFR-11, AD-2, AD-3, AD-16).

- `valider_oppdrag`: feltreglene for både utlegging og redigering. Alle
  feltfeil samles i én `RegelBrudd`, i feltrekkefølgen beskrivelse, bilde,
  bildetekst, tittel, kategori, postnummer, dato, klokkeslett, tilbud, beløp
  (NFR-10).
- `tolk_bildevalg` (FR-27, AD-18): ny fil, beholdt bilde (`bilde_beholdt`),
  «Fjern bildet» og en fil som gikk tapt ved utløpt innlogging (AD-7) blir et
  `Bildevalg`. Ruta kaller den før transaksjonen, så et
  stort bilde ikke dekodes mens databasen er låst. Den kaster aldri; en ugyldig
  fil blir `feil`, som `valider_oppdrag` legger inn ved `bilde`.
- `opprett_oppdrag`: innsettingen kjører i `begin_nested()`, også bildet, og en
  `skjema_id` som finnes fra før, gir `Duplikat` til oppdraget som finnes
  (AD-2, NFR-5).
- `rediger_oppdrag` (FR-6, FR-8): bare oppdragsgiveren og bare ved `apen`. Én
  betinget `UPDATE` lagrer endringen, øker `versjon` og setter
  `vesentlig_endret` når tidspunkt, beløp eller postnummer faktisk endres
  (AD-2, AD-3). Etter den lagres, byttes eller slettes bildet, eller
  bildeteksten oppdateres. Bildet setter aldri `vesentlig_endret` (FR-27).
  `hent_eget_oppdrag` og `skjemaverdier_for` gir skjemaet.
- `slett_bilde` sletter bildet til et oppdrag (fjerning ved redigering, og oppdrag
  som beholdes når en konto slettes, story 4.5). `hent_bilde` gir én av JPEG-ene etter tilgangsregelen i FR-9.
- `avbryt_oppdrag` (FR-7): `endre_status` fra `apen` eller `hjelper_valgt`.
- `behandle_slettet_konto` (FR-4, AD-8, story 4.5): tabellen i FR-4 for en konto som slettes.
  Samtalene der brukeren er part slettes først, med alle meldingene (story 7.1, AD-19).
  Egne Åpne og Avbrutte slettes med barna, egne med Hjelper valgt avbrytes, bildet slettes på
  egne som beholdes, `hjelperen_gar(slettet)` der brukeren er valgt hjelper, og meldte interesser
  og mottatte tilbakemeldinger slettes. `profil/service.slett_konto` kaller den.
- `endre_status`: eneste sted `oppdrag.status` endres (AD-2). Én betinget
  `UPDATE` som også øker `versjon`, og som setter `valgt_hjelper_id` når den er gitt.
  Med `valgt_hjelper` står hjelperen i `WHERE`, og med `nullstill_valgt_hjelper` settes
  kolonnen til `NULL` (story 3.4). Endres 0 rader, avgjør `_avvis` om det er `FinnesIkke`,
  «Tidspunktet er passert.» eller `Konflikt`.
- `velg_hjelper` (FR-15, AD-2, story 3.3): `endre_status(apen → hjelper_valgt)` med
  hjelperen, og etter den sjekken av at hjelperen har meldt interesse. `kan_velges`
  gir hjelperen til bekreftelsessiden, med de samme 404-reglene.
- `hjelperen_gar` (FR-17, AD-2, story 3.4): eneste overgang `hjelper_valgt → apen`. Den
  betingede `UPDATE`-en i `endre_status` nullstiller `valgt_hjelper_id`, og etter den skrives
  raden i `tidligere_hjelper`, og den valgte hjelperens interesse slettes, mens de andre står.
  `fjern_hjelper` (oppdragsgiveren, `fjernet`) og `trekk_seg` (valgt hjelper, `trakk_seg`)
  kaller den, og `behandle_slettet_konto` (FR-4, story 4.5) kaller den med `slettet`. `kan_fjerne` og `kan_trekke_seg` gir
  bekreftelsessidene med de samme 404-reglene. `er_fjernet` er eneste regel for «fjernet»
  (FR-12, AD-3), brukt av `meld_interesse` og av `interessevalg` gjennom ruta.
- `marker_utfort` (FR-19, AD-2, story 4.1): `endre_status(hjelper_valgt → utfort)` med hvem og
  når i `WHERE` (`ekstra_vilkar`): oppdragsgiveren når tidspunktet er passert (`utgatt`), og valgt
  hjelper fra kl. 00:00 norsk tid på datoen (`hjelper_kan_markere`, `tid.neste_midnatt`). Avvisninger
  går gjennom `_avvis` med `bruker_id`. `kan_markere_utfort` er den samme regelen for visningen,
  `utfort_fra` gir datoteksten, og `kan_markere` gir bekreftelsessiden med 404-reglene.
- `gi_tilbakemelding` (FR-20, AD-2, story 4.2): tilgang, status, motpart og tidligere innsending
  før feltvalidering, og så innsettingen i `begin_nested()`. Mottakeren er alltid den andre
  parten (`motpart_id`), aldri en verdi fra skjemaet. `gitt_tilbakemelding` gir den gitte
  tilbakemeldingen som `TilbakemeldingVisning`, og `skal_gi_tilbakemelding` er eneste regel for
  skjemaet i detaljene og merket «Gi tilbakemelding» (FR-18, AD-3).
- `telefon_for_motpart` (FR-16, AD-3, AD-16): eneste vei til et telefonnummer i en
  mal, som `Telefonkort`, bare for oppdragsgiveren og valgt hjelper ved Hjelper valgt
  og Utført. `telefon_visning` gir «410 00 003».
- `meld_interesse` og `trekk_interesse` (FR-12, FR-13, AD-2): en betinget `UPDATE`
  av `versjon` først, så sjekkes «fjernet» og interessen settes inn (SAVEPOINT), eller
  den slettes. `meld_interesse` finner eller lager samtalen og legger inn en ikke-tom melding som
  første melding i samme transaksjon (story 7.1, FR-28, AD-19). `trekk_interesse` sletter ikke
  samtalen. `har_interesse` og `interessevalg` gir det detaljene viser nederst.
- `meldt_for_endring` (FR-6, AD-3): eneste regel for «Meldt før endring» og for
  merket «Oppdraget er endret etter at du meldte interesse». `interesserte` (FR-14)
  gir lista til oppdragsgiveren, eldste først, med `Interessert` og et fast antall
  spørringer. `interessen_er_endret` gir merket i detaljene til den interesserte.
- `hjelper_med` (FR-18): radene i «Oppdrag jeg hjelper med», der brukeren har interesse,
  er valgt hjelper eller har en rad i `tidligere_hjelper` (story 3.4), med én situasjon per
  oppdrag fra `situasjon_hjelper` (den nyeste raden gjelder) og merket fra `merker_hjelper`.
  Situasjonene er ikke merker.
- `hent_for_visning`: det malene får vite om et oppdrag, etter tilgangsregelen
  i FR-9, med `BildeInfo` når oppdraget har bilde. Aldri telefon, e-post eller
  fødselsdato (AD-16), og aldri binærdata.
- `utgatt`: eneste definisjon av «tidspunktet er passert» (FR-8, AD-3). Brukes
  av `endre_status`, `meld_interesse`, `trekk_interesse`, `interessevalg`,
  `situasjon_hjelper`, `ledige_oppdrag`, `merker_lagt_ut`, `merker_hjelper` og
  `marker_utfort`.
- `lagt_ut_av`: radene i «Mine oppdrag» med merkene fra `merker_lagt_ut`, antallet
  interesserte på åpne oppdrag og navnet på hjelperen ved Hjelper valgt og Utført (FR-18).
  `merker_lagt_ut` gir «Hjelperen trakk seg» (regelen `hjelperen_trakk_seg`, nyeste rad i
  `tidligere_hjelper`), «Velg hjelper» og «Tidspunktet er passert», i den rekkefølgen
  (story 3.5), «Er jobben gjort?» ved Hjelper valgt når tidspunktet er passert (story 4.1), og
  «Gi tilbakemelding» ved Utført (story 4.2). `merker_hjelper` gir de to siste merkene til valgt
  hjelper («Du er valgt» og «Utført»).
- Gruppene (FR-18, story 3.5): `gruppe_lagt_ut` og `gruppe_hjelper` gir «Trenger handling»,
  «Pågår» eller «Ferdige» (radenes `gruppe`), `sorter_i_grupper` gir `Gruppe`-ene i den
  rekkefølgen uten tomme grupper, og `standardfane` velger fanen uten `?fane=`.
  `antall_trenger_handling` teller radene med minst ett merke i begge fanene (FR-8, FR-18,
  NFR-11, AR-13, AD-3). Ingenting av dette lagres. Menykroken `menytall` gir det tallet og
  antall uleste meldinger (`meldinger.antall_uleste`) som `Menytall` (FR-29, AD-19, story 7.2).
- `ledige_oppdrag`: kortene i oversikten (FR-10, FR-11), med `bildeversjon` når
  oppdraget har bilde, uten å lese binærkolonnene. `erfaring`: fullførte
  oppdrag som hjelper, til oppdragsgiverblokken, interessertlista og profilen
  (FR-9, FR-14, FR-21, AR-13).

Koden ble delt i mindre moduler 2026-12-12, uten endringer i selve koden. Denne fila
re-eksporterer alle navnene (`__all__`), så `service.<navn>` virker som før for ruter, andre
slicer og tester. Her ligger fortsatt velge, fjerne og trekke seg (`hjelperen_gar`) og
`behandle_slettet_konto`, fordi testene for sletting av konto bytter ut `endre_status` og
`_slett_egne_apne_og_avbrutte` i denne modulen. Resten ligger i:
`felles.py` (feiltekster, `OVERGANGER`, `utgatt`), `status.py` (`endre_status`, `_avvis`,
`er_fjernet`), `visning.py` (`hent_for_visning`), `interesse.py`, `utfort.py`,
`tilbakemelding.py`, `telefon.py`, `legge_ut.py` (bilde, `valider_oppdrag`, `opprett_oppdrag`),
`redigere.py` (redigere og avbryte), `mine_oppdrag.py` og `oversikt.py` (`ledige_oppdrag`, `erfaring`).

Funksjonene her committer aldri. Ruta eier transaksjonen (AD-17).
"""

from __future__ import annotations

from sqlalchemy import and_, delete, or_, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core import klokke
from app.core.db import laas_gir_konflikt
from app.core.feil import FinnesIkke, IngenTilgang, Konflikt
from app.identity.service import (
    OffentligBruker,
    hent_offentlige_brukere,
)
from app.oppdrag import meldinger
from app.oppdrag.models import ARSAKER, Interesse, Oppdrag, Oppdragsbilde, TidligereHjelper, Tilbakemelding
from app.oppdrag.felles import (  # re-eksport
    BELOP_FEIL,
    BESKRIVELSE_FOR_KORT,
    ENDRET_ETTER_INTERESSE,
    KONFLIKT,
    OVERGANGER,
    PASSERT,
    SKRIV_BESKRIVELSE,
    SKRIV_TITTEL,
    TIDSPUNKTET_ER_PASSERT,
    TILBUD,
    TITTEL_FOR_KORT,
    TITTEL_FOR_LANG,
    VELG_BILDET_PA_NYTT,
    VELG_KATEGORI,
    VELG_STJERNER,
    VELG_TILBUD,
    beskrivelse_for_lang,
    detaljer_url,
    ikke_utgatt,
    melding_for_lang,
    ny_skjema_id,
    utgatt,
)
from app.oppdrag.status import (  # re-eksport
    _avvis,
    _har_gatt,
    endre_status,
    er_fjernet,
)
from app.oppdrag.visning import (  # re-eksport
    BildeInfo,
    OppdragVisning,
    bildeversjon,
    hent_for_visning,
)
from app.oppdrag.oversikt import (  # re-eksport
    MottattTilbakemelding,
    OppdragKort,
    erfaring,
    ledige_oppdrag,
    mottatte_tilbakemeldinger,
)
from app.oppdrag.interesse import (  # re-eksport
    Interessert,
    _kan_meldes,
    har_interesse,
    interessen_er_endret,
    interesserte,
    interessevalg,
    meld_interesse,
    meldt_for_endring,
    trekk_interesse,
)
from app.oppdrag.utfort import (  # re-eksport
    _kan_markere_vilkar,
    hjelper_kan_markere,
    kan_markere,
    kan_markere_utfort,
    marker_utfort,
    utfort_fra,
)
from app.oppdrag.tilbakemelding import (  # re-eksport
    TilbakemeldingVisning,
    _har_gitt,
    gi_tilbakemelding,
    gitt_tilbakemelding,
    motpart_id,
    skal_gi_tilbakemelding,
    tolk_vurdering,
    valider_tilbakemelding,
)
from app.oppdrag.telefon import (  # re-eksport
    TELEFON_SYNLIG,
    Telefonkort,
    telefon_for_motpart,
    telefon_visning,
)
from app.oppdrag.legge_ut import (  # re-eksport
    Bildevalg,
    GyldigOppdrag,
    INGEN_BILDEVALG,
    _beholdt,
    _har_bilde,
    _lagre_bilde,
    _sjekk_belop,
    _sjekk_bildetekst,
    hent_bilde,
    opprett_oppdrag,
    slett_bilde,
    tolk_bildevalg,
    valider_oppdrag,
)
from app.oppdrag.redigere import (  # re-eksport
    AVBRYTBAR,
    REDIGERBAR,
    avbryt_oppdrag,
    hent_eget_oppdrag,
    rediger_oppdrag,
    skjemaverdier_for,
)
from app.oppdrag.mine_oppdrag import (  # re-eksport
    ARSAKER_TRAKK_SEG,
    AVBRUTT,
    DU_ER_IKKE_LENGER_VALGT,
    DU_ER_VALGT,
    DU_TRAKK_DEG,
    ER_JOBBEN_GJORT,
    FANE_HJELPER,
    FANE_LAGT_UT,
    FERDIGE,
    GI_TILBAKEMELDING,
    GRUPPENOKKEL,
    GRUPPER,
    Gruppe,
    HJELPEREN_TRAKK_SEG,
    HJELPER_SYNLIG,
    HjelperRad,
    IKKE_VALGT,
    OppdragRad,
    PAGAR,
    SITUASJONER_MED_LENKE,
    SITUASJONER_SOM_ANDRE,
    SITUASJON_ETTER_ARSAK,
    SITUASJON_PASSERT,
    TRENGER_HANDLING,
    UTFORT,
    VELG_HJELPER,
    VENTER_PA_SVAR,
    _nyeste_arsak,
    antall_trenger_handling,
    gruppe_hjelper,
    gruppe_lagt_ut,
    hjelper_med,
    hjelperen_trakk_seg,
    kan_apnes,
    lagt_ut_av,
    menytall,
    merker_hjelper,
    merker_lagt_ut,
    nyeste_arsak,
    situasjon_hjelper,
    sorter_i_grupper,
    standardfane,
)

# Navnene fra modulene over, så `service.<navn>` virker som før.
__all__ = [
    "ARSAKER_TRAKK_SEG",
    "AVBRUTT",
    "AVBRYTBAR",
    "BELOP_FEIL",
    "BESKRIVELSE_FOR_KORT",
    "BildeInfo",
    "Bildevalg",
    "DU_ER_IKKE_LENGER_VALGT",
    "DU_ER_VALGT",
    "DU_TRAKK_DEG",
    "ENDRET_ETTER_INTERESSE",
    "ER_JOBBEN_GJORT",
    "FANE_HJELPER",
    "FANE_LAGT_UT",
    "FERDIGE",
    "GI_TILBAKEMELDING",
    "GRUPPENOKKEL",
    "GRUPPER",
    "Gruppe",
    "GyldigOppdrag",
    "HJELPEREN_TRAKK_SEG",
    "HJELPER_SYNLIG",
    "HjelperRad",
    "IKKE_VALGT",
    "INGEN_BILDEVALG",
    "Interessert",
    "KONFLIKT",
    "MottattTilbakemelding",
    "OVERGANGER",
    "OppdragKort",
    "OppdragRad",
    "OppdragVisning",
    "PAGAR",
    "PASSERT",
    "REDIGERBAR",
    "SITUASJONER_MED_LENKE",
    "SITUASJONER_SOM_ANDRE",
    "SITUASJON_ETTER_ARSAK",
    "SITUASJON_PASSERT",
    "SKRIV_BESKRIVELSE",
    "SKRIV_TITTEL",
    "SLETTES_MED_KONTO",
    "TELEFON_SYNLIG",
    "TIDSPUNKTET_ER_PASSERT",
    "TILBUD",
    "TITTEL_FOR_KORT",
    "TITTEL_FOR_LANG",
    "TRENGER_HANDLING",
    "Telefonkort",
    "TilbakemeldingVisning",
    "UTFORT",
    "VELG_BILDET_PA_NYTT",
    "VELG_HJELPER",
    "VELG_KATEGORI",
    "VELG_STJERNER",
    "VELG_TILBUD",
    "VENTER_PA_SVAR",
    "_avvis",
    "_beholdt",
    "_har_bilde",
    "_har_gatt",
    "_har_gitt",
    "_kan_markere_vilkar",
    "_kan_meldes",
    "_lagre_bilde",
    "_nyeste_arsak",
    "_sjekk_belop",
    "_sjekk_bildetekst",
    "_slett_egne_apne_og_avbrutte",
    "_valgt_hjelper",
    "_velgbar_hjelper",
    "antall_trenger_handling",
    "avbryt_oppdrag",
    "behandle_slettet_konto",
    "beskrivelse_for_lang",
    "bildeversjon",
    "detaljer_url",
    "endre_status",
    "er_fjernet",
    "erfaring",
    "fjern_hjelper",
    "gi_tilbakemelding",
    "gitt_tilbakemelding",
    "gruppe_hjelper",
    "gruppe_lagt_ut",
    "har_interesse",
    "hent_bilde",
    "hent_eget_oppdrag",
    "hent_for_visning",
    "hjelper_kan_markere",
    "hjelper_med",
    "hjelperen_gar",
    "hjelperen_trakk_seg",
    "ikke_utgatt",
    "interessen_er_endret",
    "interesserte",
    "interessevalg",
    "kan_apnes",
    "kan_fjerne",
    "kan_markere",
    "kan_markere_utfort",
    "kan_trekke_seg",
    "kan_velges",
    "lagt_ut_av",
    "ledige_oppdrag",
    "marker_utfort",
    "meld_interesse",
    "melding_for_lang",
    "meldt_for_endring",
    "menytall",
    "merker_hjelper",
    "merker_lagt_ut",
    "motpart_id",
    "mottatte_tilbakemeldinger",
    "ny_skjema_id",
    "nyeste_arsak",
    "opprett_oppdrag",
    "rediger_oppdrag",
    "situasjon_hjelper",
    "skal_gi_tilbakemelding",
    "skjemaverdier_for",
    "slett_bilde",
    "sorter_i_grupper",
    "standardfane",
    "telefon_for_motpart",
    "telefon_visning",
    "tolk_bildevalg",
    "tolk_vurdering",
    "trekk_interesse",
    "trekk_seg",
    "utfort_fra",
    "utgatt",
    "valider_oppdrag",
    "valider_tilbakemelding",
    "velg_hjelper",
]


# ---------- velge hjelper (FR-15, AD-2) ----------


def _velgbar_hjelper(db: Session, hjelper_id: int) -> OffentligBruker | None:
    """Hjelperen som `OffentligBruker`, eller `None` når brukeren mangler eller er slettet (AD-8)."""
    hjelper = hent_offentlige_brukere(db, [hjelper_id]).get(hjelper_id)
    return None if hjelper is None or hjelper.slettet else hjelper


def kan_velges(db: Session, oppdrag_id: int, *, eier_id: int, hjelper_id: int) -> OffentligBruker:
    """Hjelperen til bekreftelsessiden «Velge {navn}?» (FR-15, FR-9, AD-16).

    Gir `FinnesIkke` (404) når oppdraget ikke finnes, når brukeren ikke er eieren, når
    status ikke er Åpen, og når hjelperen ikke har meldt interesse eller er slettet. Et
    passert tidspunkt gir siden, og POST-en gir «Tidspunktet er passert.».
    """
    try:
        oppdrag = hent_for_visning(db, oppdrag_id, eier_id)
    except IngenTilgang:
        raise FinnesIkke from None
    if not oppdrag.er_eier or oppdrag.status != "apen" or not har_interesse(db, oppdrag_id, hjelper_id):
        raise FinnesIkke
    hjelper = _velgbar_hjelper(db, hjelper_id)
    if hjelper is None:
        raise FinnesIkke
    return hjelper


def velg_hjelper(db: Session, oppdrag_id: int, *, eier_id: int, hjelper_id: int) -> str:
    """Velger hjelperen og gir visningsnavnet til kvitteringen (FR-15, NFR-5, AD-2).

    Første skriving er `endre_status(apen → hjelper_valgt)` med eier, `NOT utgatt` og
    `valgt_hjelper_id` i samme betingede `UPDATE`. Endres 0 rader, gir `_avvis`
    `FinnesIkke` (finnes ikke, annen eier), «Tidspunktet er passert.» eller `Konflikt`
    (status er ikke lenger Åpen: dobbeltklikk, to faner). Etter den sjekkes det at
    hjelperen har meldt interesse og ikke er slettet; ellers gir det `Konflikt`, og ruta
    ruller tilbake. Alt kjører i én `begin_nested()`, så `Konflikt` ruller tilbake `UPDATE`-en
    selv om kalleren ikke ruller tilbake. En id som ikke finnes i `bruker`, bryter
    fremmednøkkelen i `UPDATE`-en, som kjører i en indre `begin_nested()`, og gir også `Konflikt`. Eieren kan ikke ha
    interesse i eget oppdrag (`meld_interesse`), så eieren kan ikke velge seg selv.
    «database is locked» i SQLite gir `Konflikt`.
    """
    url = detaljer_url(oppdrag_id)
    with laas_gir_konflikt(KONFLIKT, url), db.begin_nested():
        try:
            with db.begin_nested():
                endre_status(
                    db,
                    oppdrag_id,
                    fra="apen",
                    til="hjelper_valgt",
                    oppdragsgiver_id=eier_id,
                    ikke_passert=True,
                    valgt_hjelper_id=hjelper_id,
                )
        except IntegrityError:
            raise Konflikt(KONFLIKT, url) from None
        # Inne i den ytre SAVEPOINT-en, så `Konflikt` ruller tilbake `UPDATE`-en også når kalleren
        # fanger den uten å rulle tilbake hele transaksjonen (seed, en senere service).
        hjelper = _velgbar_hjelper(db, hjelper_id)
        if hjelper is None or not har_interesse(db, oppdrag_id, hjelper_id):
            raise Konflikt(KONFLIKT, url)
    return hjelper.visningsnavn


def hjelperen_gar(
    db: Session, oppdrag_id: int, *, hjelper_id: int, arsak: str, eier_id: int | None = None
) -> None:
    """Valgt hjelper går, og oppdraget blir Åpent igjen (FR-17, FR-4, AD-2, story 3.4).

    Eneste overgang `hjelper_valgt → apen`. Første skriving er `endre_status` med status,
    `valgt_hjelper_id = hjelper_id` og eventuelt eier i `WHERE`, og `valgt_hjelper_id = NULL`
    og `versjon + 1` i `SET`. Endres 0 rader, gir `_avvis` `FinnesIkke` (finnes ikke, annen
    eier, ikke part) eller `Konflikt` (status eller hjelper er endret: dobbeltklikk, to faner,
    den andre parten var først). Etter `UPDATE`-en skrives raden i `tidligere_hjelper` med
    `klokke.na()`, og den valgte hjelperens interesse slettes. Samtalen slettes ikke (story 7.1).
    De andre interessene står, så oppdragsgiveren kan velge blant dem (AD-2). Alt kjører i én `begin_nested()`, så en feil
    etter `UPDATE`-en ruller den tilbake. `arsak` som ikke står i `ARSAKER`, gir `ValueError`.
    «database is locked» i SQLite gir `Konflikt`. Telefonnumrene er borte etterpå, fordi
    `telefon_for_motpart` gir `None` ved Åpen (FR-16).
    """
    if arsak not in ARSAKER:
        raise ValueError(f"Ukjent årsak: {arsak!r}")
    url = detaljer_url(oppdrag_id)
    with laas_gir_konflikt(KONFLIKT, url), db.begin_nested():
        endre_status(
            db,
            oppdrag_id,
            fra="hjelper_valgt",
            til="apen",
            oppdragsgiver_id=eier_id,
            valgt_hjelper=hjelper_id,
            nullstill_valgt_hjelper=True,
        )
        db.add(
            TidligereHjelper(
                oppdrag_id=oppdrag_id, bruker_id=hjelper_id, arsak=arsak, tidspunkt=klokke.na()
            )
        )
        db.execute(
            delete(Interesse).where(Interesse.oppdrag_id == oppdrag_id, Interesse.bruker_id == hjelper_id)
        )
        db.flush()


def _valgt_hjelper(db: Session, oppdrag_id: int) -> OffentligBruker | None:
    """Den valgte hjelperen som `OffentligBruker`, eller `None` (en lesing, ikke en skriving)."""
    hjelper_id = db.scalar(select(Oppdrag.valgt_hjelper_id).where(Oppdrag.id == oppdrag_id))
    return None if hjelper_id is None else hent_offentlige_brukere(db, [hjelper_id]).get(hjelper_id)


def kan_fjerne(db: Session, oppdrag_id: int, *, eier_id: int) -> tuple[OppdragVisning, OffentligBruker]:
    """Oppdraget og hjelperen til bekreftelsessiden «Fjerne {navn} …?» (FR-17, FR-9, AD-16).

    Gir `FinnesIkke` (404) når oppdraget ikke finnes, når brukeren ikke er eieren, og når
    status ikke er Hjelper valgt.
    """
    try:
        oppdrag = hent_for_visning(db, oppdrag_id, eier_id)
    except IngenTilgang:
        raise FinnesIkke from None
    if not oppdrag.er_eier or oppdrag.status != "hjelper_valgt" or oppdrag.valgt_hjelper_id is None:
        raise FinnesIkke
    hjelper = hent_offentlige_brukere(db, [oppdrag.valgt_hjelper_id]).get(oppdrag.valgt_hjelper_id)
    if hjelper is None:
        raise FinnesIkke
    return oppdrag, hjelper


def kan_trekke_seg(db: Session, oppdrag_id: int, *, hjelper_id: int) -> OppdragVisning:
    """Oppdraget til bekreftelsessiden «Trekke deg fra «…»?» (FR-17, FR-9).

    Gir `FinnesIkke` (404) når oppdraget ikke finnes, når status ikke er Hjelper valgt, og når
    brukeren ikke er valgt hjelper.
    """
    try:
        oppdrag = hent_for_visning(db, oppdrag_id, hjelper_id)
    except IngenTilgang:
        raise FinnesIkke from None
    if oppdrag.status != "hjelper_valgt" or oppdrag.valgt_hjelper_id != hjelper_id:
        raise FinnesIkke
    return oppdrag


def fjern_hjelper(db: Session, oppdrag_id: int, *, eier_id: int) -> str:
    """Oppdragsgiveren fjerner valgt hjelper og får visningsnavnet til kvitteringen (FR-17, NFR-5).

    Leser først hvem som er valgt (en lesing er ikke en skriving), og kaller så `hjelperen_gar`
    med `fjernet` og eieren, så den betingede `UPDATE`-en har både eieren og hjelperen i
    `WHERE`. Er en annen valgt i mellomtiden, eller har hjelperen trukket seg, endres 0 rader,
    og `_avvis` svarer. Uten valgt hjelper (Åpen, Avbrutt fra Åpen) svarer `_avvis` med det
    samme: `FinnesIkke` for andre enn eieren, ellers `Konflikt`.
    """
    with laas_gir_konflikt(KONFLIKT, detaljer_url(oppdrag_id)):
        hjelper = _valgt_hjelper(db, oppdrag_id)
        if hjelper is None:
            raise _avvis(db, oppdrag_id, na=klokke.na(), eier_id=eier_id)
    hjelperen_gar(db, oppdrag_id, hjelper_id=hjelper.id, arsak="fjernet", eier_id=eier_id)
    return hjelper.visningsnavn


def trekk_seg(db: Session, oppdrag_id: int, *, hjelper_id: int) -> None:
    """Valgt hjelper trekker seg fra oppdraget (FR-17, NFR-5).

    `hjelperen_gar` med `trakk_seg`, uten eier, og med den innloggede som hjelperen i `WHERE`.
    En bruker som ikke er valgt hjelper, får `FinnesIkke`, og den som allerede har gått
    (dobbeltklikk, to faner, fjernet i mellomtiden) får `Konflikt`.
    """
    hjelperen_gar(db, oppdrag_id, hjelper_id=hjelper_id, arsak="trakk_seg")


# ---------- slettet konto (FR-4, AD-2, AD-8, AD-18) ----------

SLETTES_MED_KONTO = ("apen", "avbrutt")  # FR-4: egne Åpne og Avbrutte slettes


def behandle_slettet_konto(db: Session, bruker_id: int) -> None:
    """Behandler oppdragsdataene til en konto som slettes, etter tabellen i FR-4 (AD-8).

    `profil/service.slett_konto` kaller den etter at gravsteinen er satt. Rekkefølgen er viktig:
    0. Alle samtaler der brukeren er part, slettes med alle meldingene, også motpartens
       (`meldinger.slett_samtaler_for`, story 7.1, AD-19).
    1. Egne Åpne og Avbrutte samles først, så de nylig avbrutte i steg 2 ikke slettes. Første
       skriving er `UPDATE oppdrag SET versjon = versjon + 1` med id, eier og status i `WHERE`
       (AD-2). Endres ikke alle, har en annen forespørsel endret ett av dem, og det gir
       `Konflikt`. Så slettes barna eksplisitt (bildet, interessene og `tidligere_hjelper`) og
       til slutt oppdragene. Ingen `ON DELETE CASCADE`.
    2. Egne med Hjelper valgt blir Avbrutt med `endre_status`, og hjelperen beholdes, så
       hjelperen ser at oppdraget ikke blir noe av (FR-7).
    3. Bildet slettes på egne oppdrag som er igjen (Utført, og Avbrutt fra steg 2, FR-27).
    4. Der brukeren er valgt hjelper ved Hjelper valgt, går oppdraget tilbake til Åpen med
       `hjelperen_gar(..., arsak="slettet")`, så oppdragsgiveren ser «Hjelperen trakk seg» (FR-17, FR-18).
    5. Interessene brukeren har meldt og tilbakemeldingene brukeren har fått, slettes.
    6. Eier brukeren fortsatt et oppdrag som er Åpent eller har Hjelper valgt, eller er brukeren
       valgt hjelper ved Hjelper valgt, har en samtidig forespørsel endret oppdragene etter
       lesingene, og det gir `Konflikt`.

    Tilbakemeldinger brukeren har gitt, røres ikke, og vises som «Slettet bruker». Utførte
    oppdrag beholdes og teller fortsatt i den andre partens profil. `FinnesIkke` fra en
    statusendring blir `Konflikt`, fordi brukeren er part i alle oppdragene her, så det betyr
    at noen har endret dem samtidig. Committer aldri: ruta eier transaksjonen (AD-17).
    """
    with laas_gir_konflikt(KONFLIKT, "/"):
        meldinger.slett_samtaler_for(db, bruker_id)
        try:
            _slett_egne_apne_og_avbrutte(db, bruker_id)
            egne_valgt = db.scalars(
                select(Oppdrag.id)
                .where(Oppdrag.oppdragsgiver_id == bruker_id, Oppdrag.status == "hjelper_valgt")
                .order_by(Oppdrag.id)
            ).all()
            for oppdrag_id in egne_valgt:
                endre_status(
                    db, oppdrag_id, fra="hjelper_valgt", til="avbrutt", oppdragsgiver_id=bruker_id
                )
            egne_igjen = db.scalars(
                select(Oppdrag.id).where(Oppdrag.oppdragsgiver_id == bruker_id).order_by(Oppdrag.id)
            ).all()
            for oppdrag_id in egne_igjen:
                slett_bilde(db, oppdrag_id)
            som_hjelper = db.scalars(
                select(Oppdrag.id)
                .where(Oppdrag.valgt_hjelper_id == bruker_id, Oppdrag.status == "hjelper_valgt")
                .order_by(Oppdrag.id)
            ).all()
            for oppdrag_id in som_hjelper:
                hjelperen_gar(db, oppdrag_id, hjelper_id=bruker_id, arsak="slettet")
        except FinnesIkke:
            raise Konflikt(KONFLIKT, "/") from None
        db.execute(delete(Interesse).where(Interesse.bruker_id == bruker_id))
        db.execute(delete(Tilbakemelding).where(Tilbakemelding.mottaker_id == bruker_id))
        # En samtidig endring etter lesingene over (hjelperen trakk seg mellom steg 1 og 2, eller en
        # oppdragsgiver valgte brukeren etter steg 4) kan ha etterlatt et oppdrag gravsteinen eier som
        # Åpent eller med Hjelper valgt, eller der den er valgt hjelper. Da rulles alt tilbake.
        igjen = db.scalar(
            select(
                select(Oppdrag.id)
                .where(
                    or_(
                        and_(
                            Oppdrag.oppdragsgiver_id == bruker_id,
                            Oppdrag.status.in_(("apen", "hjelper_valgt")),
                        ),
                        and_(Oppdrag.valgt_hjelper_id == bruker_id, Oppdrag.status == "hjelper_valgt"),
                    )
                )
                .exists()
            )
        )
        if igjen:
            raise Konflikt(KONFLIKT, "/")
        db.flush()


def _slett_egne_apne_og_avbrutte(db: Session, bruker_id: int) -> None:
    """Steg 1 i `behandle_slettet_konto`: egne Åpne og Avbrutte med barna (FR-4, AD-2)."""
    ider = db.scalars(
        select(Oppdrag.id).where(
            Oppdrag.oppdragsgiver_id == bruker_id, Oppdrag.status.in_(SLETTES_MED_KONTO)
        )
    ).all()
    if not ider:
        return
    resultat = db.execute(
        update(Oppdrag)
        .where(
            Oppdrag.id.in_(ider),
            Oppdrag.oppdragsgiver_id == bruker_id,
            Oppdrag.status.in_(SLETTES_MED_KONTO),
        )
        .values(versjon=Oppdrag.versjon + 1)
    )
    if resultat.rowcount != len(ider):
        raise Konflikt(KONFLIKT, "/")
    db.execute(delete(Oppdragsbilde).where(Oppdragsbilde.oppdrag_id.in_(ider)))
    db.execute(delete(Interesse).where(Interesse.oppdrag_id.in_(ider)))
    db.execute(delete(TidligereHjelper).where(TidligereHjelper.oppdrag_id.in_(ider)))
    db.execute(delete(Oppdrag).where(Oppdrag.id.in_(ider)))
