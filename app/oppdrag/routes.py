"""Ruter for oppdrag: oversikten, «Mine oppdrag», «Nytt oppdrag», detaljene,
redigering, avbrudd, interesse, valg av hjelper, å fjerne hjelper eller trekke seg og å markere
som utført (FR-5–FR-9, FR-12–FR-19, FR-21 grunnsider, NFR-11, UX-DR7, UX-DR10–UX-DR18, UX-DR23).

- GET `/oppdrag/ny` viser skjemaet med postnummeret fra profilen og en ny
  `skjema_id`. POST på samme sti legger ut oppdraget i `with db.begin():`. Ved
  `RegelBrudd` vises skjemaet igjen med 422, alle feilene og verdiene, også
  `skjema_id` (NFR-10). Ved suksess: 303 til detaljene med kvitteringen
  «Oppdraget er lagt ut.» (PRG). En `skjema_id` som mangler eller har feil
  form, gir feilsiden med 400.
- Skjemaet er alltid ett `<form>` på én skjerm, med to `section` (`data-steg`)
  og en forhåndsvisning over «Publiser». Under 768 px deler `steg.js` det i to
  steg (story 2.2, FR-5, UX-DR16). Ruta skriver overskriftene og titlene for
  stegene i `data-`-attributter, og startverdiene i forhåndsvisningen med de
  samme reglene som `skjema.js` (UX-DR15). Serveren vet ikke skjermbredden.
- GET `/oppdrag/{id}` viser detaljene etter tilgangsregelen i FR-9. Menyvalget
  er «Mine oppdrag» på eget oppdrag og «Oppdrag» på andres, med
  `aria-current="true"` (underside). Andre enn oppdragsgiveren ser
  oppdragsgiverblokken med erfaringen (UX-DR25), og etter den interesseblokken fra
  `interessevalg` (story 3.1): skjemaet «Melding til …», «Du har meldt interesse. …»
  med «Trekk interessen», eller «Tidspunktet er passert.». `?fokus=interesse` er
  eneste verdi som godtas, og gir fokus på teksten etter «Meld interesse». Ble
  interessen meldt før en vesentlig endring, står merket «Oppdraget er endret etter
  at du meldte interesse» mellom teksten og knappen (story 3.2, FR-6).
  Oppdragsgiveren ser i stedet lista over interesserte fra `interesserte` når status
  er Åpen, også etter tidspunktet, eller tomtilstanden (story 3.2, FR-14). Merket «Velg
  hjelper» står rett under overskriften «N har meldt interesse», og de andre merkene fra
  `merker_lagt_ut` der de stod i 2.5 (story 3.5, FR-18). Hver rad har
  «Velg {navn}» (`kan_velge`) før tidspunktet, og etter tidspunktet står «Velg et nytt
  tidspunkt for å kunne velge hjelper.» én gang under overskriften (story 3.3, FR-15). Ved
  Hjelper valgt og Utført viser detaljene telefonboksen fra `telefon_for_motpart` for de
  to partene (FR-16, AD-16), og oppdragsgiveren ser «Avbryt oppdrag» også ved Hjelper valgt
  (FR-7). Ved Hjelper valgt ser oppdragsgiveren også «Fjern hjelper» (`kan_fjerne`) før
  telefonboksen, og valgt hjelper ser «Trekk meg fra oppdraget» (`kan_trekke_seg`) etter den
  (story 3.4, FR-17). En hjelper som er fjernet, ser «Du er ikke lenger valgt til dette
  oppdraget» i stedet for skjemaet (`interessevalg` «fjernet», FR-12).
- POST `/oppdrag/{id}/interesse` melder interesse (FR-12) og gir 303 til
  `?fokus=interesse`, eller 422 på detaljene med feilen ved meldingen. POST
  `/oppdrag/{id}/trekk-interesse` trekker den (FR-13) og gir 303 til detaljene med
  «Interessen din er trukket.». Ingen GET-side for noen av dem, og ingen dialog.
- GET `/` er oversikten med filtrene som GET-parametre: `kategori` (kode eller
  `alle`), `postnummer` og `vist_postnummer`, som postnummerskjemaet sender
  (FR-10, FR-11, UX-DR24). Adressen bestemmer fokus, fordi serveren bare ser
  URL-en. Et ugyldig postnummer gir 200 med feilen ved feltet, og lista står
  uendret.
- GET `/mine-oppdrag` har fanene «Oppdrag jeg har lagt ut» og «Oppdrag jeg hjelper
  med» med antall (`?fane=lagt-ut|hjelper`, story 3.1, UX-DR23). Uten gyldig `fane` åpnes
  fanen med «Trenger handling», «lagt ut» når begge har det (`standardfane`, story 3.5).
  Begge fanene viser radene i gruppene «Trenger handling», «Pågår» og «Ferdige» som `h2`
  med lister (`sorter_i_grupper`, FR-18, story 3.5), og linja «N oppdrag trenger at du gjør
  noe.» med tallet fra menyen (FR-8, FR-18, UX-DR9, UX-DR26). «Lagt ut» viser lenkerader
  med statusmerke, handlingsmerker og tidspunkt. Åpne oppdrag har linja
  «N har meldt interesse» eller «Ingen har meldt interesse ennå» (story 3.2). Rader med merket
  «Tidspunktet er passert» har snarveiene «Endre tidspunkt» og «Avbryt oppdrag»
  under en skillelinje (story 2.5). «Hjelper med» viser én situasjon per oppdrag.
- GET `/oppdrag/{id}/rediger` viser det samme skjemaet (`skjema.html`) med de
  lagrede verdiene, uten KI, `skjema_id` og steg, og med «Lagre endringer»
  (FR-6, FR-8). `?fokus=tidspunkt` («Endre tidspunkt») gir `autofocus` på
  «Dato». POST lagrer i `with db.begin():` og gir 303 til detaljene med
  «Endringene er lagret.», eller 422 med feilene. `h1` og `<title>` har den
  lagrede tittelen. Bare oppdragsgiveren (andre får 404) og bare ved Åpen
  (ellers `Konflikt`).
- GET `/oppdrag/{id}/avbryt` er bekreftelsessiden uten JS, og POST avbryter
  (FR-7, UX-DR18). Med JS åpner `dialog.js` den samme bekreftelsen som
  `<dialog>`. `fra=mine` er den eneste verdien som godtas, og sender brukeren
  tilbake til «Mine oppdrag» etter avbruddet. Alt annet gir detaljene.
- GET `/oppdrag/{id}/velg?hjelper={bruker_id}` er bekreftelsessiden «Velge {navn}?»
  uten JS, og POST på samme sti med feltet `hjelper` velger hjelperen (FR-15, UX-DR18,
  AR-28). Med JS åpner `dialog.js` den samme bekreftelsen som `<dialog>`. `hjelper` som
  ikke er et heltall i området, gir 404 før databasen. Svaret er 303 til detaljene med
  «Du har valgt {navn}. Avtal detaljene direkte.», med navnet hentet ved valget.
- GET `/oppdrag/{id}/fjern-hjelper` og `/oppdrag/{id}/trekk-meg` er bekreftelsessidene
  «Fjerne {navn} som hjelper på «…»?» og «Trekke deg fra «…»?» uten JS, og POST på samme sti
  utfører (FR-17, UX-DR18, AR-28, story 3.4). Med JS åpner `dialog.js` den samme bekreftelsen
  som `<dialog>`. Skjemaene har bare `csrf_token`. Svaret er 303 til detaljene med «{navn} er
  fjernet. Oppdraget er åpent igjen.» eller «Du har trukket deg fra oppdraget.». Oppdraget er
  da Åpent, så også den som trakk seg, kan se det. 404 for andre enn den rette parten og ved
  annen status enn Hjelper valgt.
- GET `/oppdrag/{id}/utfort` er bekreftelsessiden «Marker som utført?» uten JS, og POST på samme sti
  markerer oppdraget som utført (FR-19, UX-DR18, AR-28, story 4.1). Med JS åpner `dialog.js` den
  samme bekreftelsen som `<dialog>`. Skjemaet har bare `csrf_token`. Svaret er 303 til detaljene med
  «Oppdraget er markert som utført.». GET gir 404 når `kan_markere_utfort` sier nei. I detaljene ser
  oppdragsgiveren «Marker som utført» (primær) først i handlingene når tidspunktet er passert, og
  valgt hjelper ser den etter telefonboksen fra kl. 00:00 på datoen, og før det datoteksten «Du kan
  markere oppdraget som utført fra …» (`utfort_fra`). Merket «Er jobben gjort?» kommer fra
  `merker_lagt_ut` og `merker_hjelper`.
- POST `/oppdrag/{id}/tilbakemelding` lagrer stjerner og valgfri kommentar (FR-20, story 4.2).
  Detaljene viser skjemaet eller partens egen gitte tilbakemelding etter telefonboksen.
  Svaret er 303 med kvittering eller 422 med feltfeil og beholdte skjemaverdier.
- `Konflikt` gir 303 til detaljene med «Oppdraget er endret. Last siden på
  nytt.» (handleren i `core/feil.py`, §4.0).
- Bilde (story 2.7, FR-27, AD-18): skjemaet er `multipart/form-data`. `send_ny`
  og `send_rediger` gir filen (`request.state.filer["bilde"]`), `bilde_beholdt`
  og `fjern_bilde` til `tolk_bildevalg` før `with db.begin():`, så bildet
  dekodes utenfor transaksjonen. Ruta leser aldri fila selv. Ved 422 får malen
  det gyldige bildet som `bilde_beholdt` (base64) og miniatyren som `data:`-URL.
  Ved redigering vises det lagrede bildet med «Bytt bilde» og «Fjern bildet».
- GET `/oppdrag/{id}/bilde` og `/oppdrag/{id}/bilde/liten` gir JPEG-en og
  miniatyren med samme tilgangsregel og samme 404 som detaljene (FR-9), og med
  `Cache-Control: private, max-age=31536000, immutable`. Malene lenker med
  `?v={versjon}`, så et nytt bilde får ny URL.
- Meldinger (story 7.1, FR-28, FR-29, AD-19, UX-DR34, UX-DR35): GET `/meldinger` (`oppdrag.meldinger`)
  viser alle samtalene til brukeren fra `meldinger.samtaler_for`, eller tomtilstanden. GET
  `/meldinger/{samtale_id}` (`oppdrag.samtale`) viser samtalen til de to partene, med meldingene eldste
  først og skrivefeltet, eller grunnen til at det ikke kan skrives. Alle andre får 404. POST på samme
  sti (`oppdrag.send_melding`) sender en melding med `skjema_id` (som `send_ny`) og gir 303 til
  `?fokus=ny`, så den nye meldingen får fokus. Tom eller for lang tekst gir 422 med teksten beholdt.
  `Duplikat` gir 303 til samtalen, og en samtale som ikke lenger kan skrives i, gir `Konflikt` med
  «Oppdraget er endret. Last siden på nytt.». «Meldinger» er aktivt menyvalg, med `aria-current="true"`
  på en samtale. Detaljene får lenkene «Skriv til …» eller «Se samtalen med …» fra
  `meldinger.samtalelenker`: ved hver interessert og ved telefonboksen hos oppdragsgiveren, og under
  interesseteksten eller telefonboksen hos hjelperen.
  Story 7.2: GET av samtalen markerer den som lest (`meldinger.marker_lest`) i en egen transaksjon
  før siden rendres, og motpartens meldinger som var uleste, får «Ny». Ingen andre GET-er, heller
  ikke «Send» eller 422-visningen, endrer lest-status.
"""

from __future__ import annotations

import re
from urllib.parse import urlsplit

from fastapi import APIRouter, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool
from starlette.requests import Request
from starlette.responses import Response

from app.core import domene, klokke
from app.core.db import hent_db, laas_gir_konflikt
from app.core.feil import FinnesIkke, Konflikt, RegelBrudd, feilside
from app.core.kvittering import sett_kvittering
from app.core.postnummer import finnes as postnummer_finnes
from app.core.postnummer import normaliser_postnummer, poststed
from app.core.render import render, render_fragment, sidetittel, tilbake_url
from app.core.sesjon import Innlogget, innlogget_bruker
from app.identity.service import POSTNUMMER_UKJENT, SKRIV_POSTNUMMER, hent_offentlig_bruker, las_aktiv_bruker
from app.ki.service import hent_forslag, registrer_ki_bruk, velg_utgave
from app.oppdrag import meldinger
from app.oppdrag.bilde import miniatyr_data_url, til_beholdt
from app.oppdrag.service import (
    AVBRYTBAR,
    ENDRET_ETTER_INTERESSE,
    FANE_HJELPER,
    FANE_LAGT_UT,
    INGEN_BILDEVALG,
    KONFLIKT,
    REDIGERBAR,
    SKRIV_BESKRIVELSE,
    SKRIV_TITTEL,
    TIDSPUNKTET_ER_PASSERT,
    VELG_HJELPER,
    VELG_KATEGORI,
    Bildevalg,
    OppdragVisning,
    avbryt_oppdrag,
    detaljer_url,
    er_fjernet,
    erfaring,
    fjern_hjelper,
    gi_tilbakemelding,
    gitt_tilbakemelding,
    kan_fjerne,
    kan_trekke_seg,
    kan_velges,
    hent_bilde,
    hent_eget_oppdrag,
    har_interesse,
    hent_for_visning,
    hjelper_med,
    hjelperen_trakk_seg,
    interessen_er_endret,
    interesserte,
    interessevalg,
    kan_markere,
    kan_markere_utfort,
    lagt_ut_av,
    ledige_oppdrag,
    marker_utfort,
    meld_interesse,
    merker_hjelper,
    merker_lagt_ut,
    motpart_id,
    ny_skjema_id,
    nyeste_arsak,
    opprett_oppdrag,
    rediger_oppdrag,
    skal_gi_tilbakemelding,
    situasjon_hjelper,
    skjemaverdier_for,
    sorter_i_grupper,
    standardfane,
    telefon_for_motpart,
    tolk_bildevalg,
    tolk_vurdering,
    trekk_interesse,
    trekk_seg,
    utfort_fra,
    utgatt,
    velg_hjelper,
)

router = APIRouter()

MAKS_ID = 2**31 - 1  # største verdi for en heltallskolonne i Postgres

# Feltene i «Nytt oppdrag», i rekkefølgen de vises (FR-5).
SKJEMAFELT = (
    "beskrivelse",
    "bildetekst",
    "tittel",
    "kategori",
    "postnummer",
    "dato",
    "klokkeslett",
    "tilbud",
    "belop",
)
SKJEMA_ID = re.compile(r"[A-Za-z0-9_-]{16,64}")

# Lenkene i feiloppsummeringen går til første felt i gruppen (UX-DR12).
GRUPPELENKER = {
    "bilde": "bilde",
    "nar": "dato",
    "kategori": f"kategori-{domene.KATEGORIER[0][0]}",
    "tilbud": "tilbud-belop",
}


# ---------- oversikten (FR-10, FR-11) ----------

ALLE = "alle"  # «Alle» i kategorifilteret: ingen kategori, men fokus på lenken


def _gyldig_postnummer(verdi: str | None) -> str | None:
    """Fire sifre som finnes i registeret, ellers `None`."""
    nummer = normaliser_postnummer(domene.normaliser_tekst(verdi))
    return nummer if nummer is not None and postnummer_finnes(nummer) else None


def _sted(postnummer: str) -> str:
    """«0571 Oslo». Postnummeret vises alltid med poststed (EXPERIENCE.md § Formater)."""
    return " ".join(del_ for del_ in (postnummer, poststed(postnummer)) if del_)


def antallslinje(antall: int, sted: str, kategori: str | None) -> str:
    """«4 ledige oppdrag i 0571 Oslo», «1 ledig oppdrag …», med kategori «… i Hage i 0571 Oslo»."""
    ord_ = "ledig oppdrag" if antall == 1 else "ledige oppdrag"
    hvor = f"{domene.kategori_tekst(kategori)} i {sted}" if kategori else sted
    return f"{antall} {ord_} i {hvor}"


@router.get("/", name="oppdrag.oversikt", response_class=HTMLResponse)
def oversikt(
    request: Request,
    innlogget: Innlogget = Depends(innlogget_bruker),
    db: Session = Depends(hent_db),
) -> HTMLResponse:
    """Ledige oppdrag i ett postnummer, med kategori- og postnummerfilter (FR-10, FR-11).

    Uten `postnummer` gjelder brukerens eget, fra `Innlogget` (R7). Et tomt
    eller ukjent postnummer gir feilen ved feltet, og lista viser
    `vist_postnummer` (det lista viste før innsendingen), eller eget
    postnummer. En ukjent kategori regnes som «Alle».

    Fokus (UX-DR24, høyst ett `autofocus`): feil i feltet eller innsending fra
    postnummerskjemaet gir feltet, ellers gir `kategori` i adressen den valgte
    kategorilenken, ellers flyttes ikke fokus.
    """
    sporring = request.query_params
    eget = innlogget.postnummer or ""
    kategori_verdi = sporring.get("kategori")
    kategori = kategori_verdi if kategori_verdi in domene.KATEGORIKODER else None

    skrevet = sporring.get("postnummer")
    fra_skjema = "vist_postnummer" in sporring
    postnummer_feil: str | None = None
    if skrevet is None:
        vist = eget
    elif (gyldig := _gyldig_postnummer(skrevet)) is not None:
        vist = gyldig
    else:
        tomt = not domene.normaliser_tekst(skrevet)
        postnummer_feil = SKRIV_POSTNUMMER if tomt else POSTNUMMER_UKJENT
        vist = _gyldig_postnummer(sporring.get("vist_postnummer")) or eget

    if postnummer_feil or fra_skjema:
        fokus = "postnummer"
    elif kategori_verdi is not None:
        fokus = "kategori"
    else:
        fokus = None

    oppdrag = ledige_oppdrag(
        db, postnummer=vist, kategori=kategori, bruker_id=innlogget.bruker_id
    ) if vist else []
    sted = _sted(vist)
    overskrift = f"Ledige oppdrag i {sted}"
    return render(
        request,
        "oppdrag/oversikt.html",
        tittel=f"{domene.kategori_tekst(kategori)} – {overskrift}" if kategori else overskrift,
        aktiv_meny="oppdrag",
        fokus=fokus,
        feil_i_tittel=postnummer_feil is not None,
        overskrift=overskrift,
        sted=sted,
        kategori=kategori,
        oppdrag=oppdrag,
        antallslinje=antallslinje(len(oppdrag), sted, kategori) if oppdrag else None,
        # Den valgte kategorien og feltet viser til antallslinja, eller ved 0 treff
        # til første setning i tomtilstanden (EXPERIENCE.md § Filtrene i oversikten).
        beskrevet_av="antallslinje" if oppdrag else "tom-forste",
        poststed=poststed(vist) or "",
        fra_skjema=fra_skjema,
        # Feltet viser det brukeren skrev, også ved feil (NFR-10).
        postnummer_verdi=vist if skrevet is None or postnummer_feil is None else skrevet,
        postnummer_feil=postnummer_feil,
        vist_postnummer=vist,
        # Lenkene i filtrene har postnummeret bare når lista viser et annet enn eget.
        lenkepostnummer=vist if vist != eget else None,
    )


# Fanene i «Mine oppdrag» (EXPERIENCE.md § tabs, UX-DR23). Nøkkelen er verdien av `?fane=`.
FANENAVN = {FANE_LAGT_UT: "Oppdrag jeg har lagt ut", FANE_HJELPER: "Oppdrag jeg hjelper med"}


@router.get("/mine-oppdrag", name="oppdrag.mine", response_class=HTMLResponse)
def mine_oppdrag(
    request: Request,
    innlogget: Innlogget = Depends(innlogget_bruker),
    db: Session = Depends(hent_db),
) -> HTMLResponse:
    """«Mine oppdrag» med fanene «Oppdrag jeg har lagt ut» og «Oppdrag jeg hjelper med» (FR-18, UX-DR23).

    `fane` er `lagt-ut` eller `hjelper`, og velger alltid fanen. Alt annet, også ingen verdi,
    gir `standardfane`: fanen med «Trenger handling», «lagt ut» når begge har det, og ellers
    «lagt ut» (story 3.5). Fanene er lenker med egen adresse, og begge viser antallet. Den
    aktive fanen har `aria-current="page"`, så menyvalget har `"true"` (`underside=True`).
    `<title>` følger fanen (EXPERIENCE.md § Sidetitler).

    Begge fanene viser radene i gruppene fra `sorter_i_grupper` («Trenger handling», «Pågår»,
    «Ferdige», uten tomme), med merkene fra `lagt_ut_av` og `hjelper_med` (AD-3). Linja «N
    oppdrag trenger at du gjør noe.» bruker `meny_antall`, så linja og menyen viser samme tall.
    Rader med merket «Tidspunktet er passert» får snarveiene og en dialog hver (2.5).
    """
    lagt_ut = lagt_ut_av(db, innlogget.bruker_id)
    hjelper = hjelper_med(db, innlogget.bruker_id)
    valgt = request.query_params.get("fane")
    fane = valgt if valgt in FANENAVN else standardfane(lagt_ut, hjelper)
    return render(
        request,
        "oppdrag/mine.html",
        tittel=f"Mine oppdrag: {FANENAVN[fane]}",
        aktiv_meny="mine_oppdrag",
        underside=True,
        fane=fane,
        faner=[
            (FANE_LAGT_UT, FANENAVN[FANE_LAGT_UT], len(lagt_ut)),
            (FANE_HJELPER, FANENAVN[FANE_HJELPER], len(hjelper)),
        ],
        grupper=sorter_i_grupper(lagt_ut if fane == FANE_LAGT_UT else hjelper),
        # Rader med dette merket får snarveiene «Endre tidspunkt» og «Avbryt oppdrag» (FR-8).
        passert_merke=TIDSPUNKTET_ER_PASSERT,
    )


# ---------- nytt oppdrag (FR-5) ----------

# Overskriften og titlen på én skjerm og i hvert steg, ordrett fra EXPERIENCE.md
# § To steg i nytt oppdrag og § Sidetitler (UX-DR16).
NYTT_OPPDRAG = "Nytt oppdrag"
STEGOVERSKRIFT = {1: "Nytt oppdrag 1 av 2", 2: "Nytt oppdrag 2 av 2"}
STEGTITTEL = {1: "Nytt oppdrag, steg 1 av 2", 2: "Nytt oppdrag, steg 2 av 2"}

# Teksten «Neste» viser når et felt i steg 1 er tomt. Samme tekst som serveren gir.
TOMME_FELT = {
    "beskrivelse": SKRIV_BESKRIVELSE,
    "tittel": SKRIV_TITTEL,
    "kategori": VELG_KATEGORI,
}

TOM = "–"  # tomt felt i forhåndsvisningen (EXPERIENCE.md § Forhåndsvisning)


def stegdata() -> list[tuple[str, str]]:
    """`data-`-attributtene steg.js henter overskrift og `<title>` fra (UX-DR16).

    Uten nummer gjelder én skjerm. «-feil» er titlen med «Feil: » foran.
    """
    data = [("data-overskrift", NYTT_OPPDRAG)]
    data += [(f"data-overskrift-{n}", tekst) for n, tekst in STEGOVERSKRIFT.items()]
    for nokkel, tittel in [("", NYTT_OPPDRAG)] + [(f"-{n}", t) for n, t in STEGTITTEL.items()]:
        data.append((f"data-tittel{nokkel}", sidetittel(tittel)))
        data.append((f"data-tittel{nokkel}-feil", sidetittel(tittel, feil=True)))
    return data


def _kr_fra_sifre(sifre: str) -> str:
    """Som `domene.kr`, men rett fra sifrene, uten `int()`.

    `int()` gir `ValueError` ved over 4300 sifre, og da ville 422-siden blitt en 500.
    skjema.js bruker samme algoritme, så server og klient gir samme tekst.
    """
    sifre = sifre.lstrip("0") or "0"
    forste = len(sifre) % 3 or 3
    grupper = [sifre[:forste]] + [sifre[i : i + 3] for i in range(forste, len(sifre), 3)]
    return domene.NBSP.join(grupper) + f"{domene.NBSP}kr"


def _pris(tilbud: str, belop: str) -> str:
    belop = belop.strip()
    if tilbud == "uten":
        return domene.UTEN_BETALING
    if tilbud != "belop" or not belop:
        return TOM
    sifre = re.sub(r"\s", "", belop)
    if sifre.isascii() and sifre.isdigit():
        return _kr_fra_sifre(sifre)
    return f"{belop}{domene.NBSP}kr"


def forhandsvisning(verdier: dict[str, str], sted: str) -> dict[str, str]:
    """Startverdiene i forhåndsvisningen, med de samme reglene som skjema.js (UX-DR15).

    Ingen tolkning av tid: dato og klokkeslett vises slik brukeren skrev dem
    (AD-9). Bare sifre i beløpet formateres som `kr`; annen tekst vises som den er.
    """
    dato, klokkeslett = verdier["dato"].strip(), verdier["klokkeslett"].strip()
    postnummer = verdier["postnummer"].strip()
    if postnummer:
        sted_tekst = f"{postnummer} {sted}" if sted else postnummer
    else:
        sted_tekst = TOM
    kategori = verdier["kategori"]
    return {
        "kategori": kategori if kategori in domene.KATEGORIKODER else "",
        "tittel": verdier["tittel"].strip() or TOM,
        "tid": f"{dato} kl. {klokkeslett}" if dato and klokkeslett else TOM,
        "sted": sted_tekst,
        "pris": _pris(verdier["tilbud"], verdier["belop"]),
    }


def _bildefelt(
    request: Request, valg: Bildevalg, oppdrag: OppdragVisning | None = None
) -> dict:
    """Det filfeltet trenger: miniatyren, `bilde_beholdt` og om det finnes et bilde (FR-27).

    Et gyldig bilde fra innsendingen (`valg.ny`) vises som `data:`-URL og følger
    med som `bilde_beholdt`. Ellers vises det lagrede bildet ved redigering, med
    «Fjern bildet» krysset av hvis brukeren krysset den av.
    """
    if valg.ny is not None:
        return {
            "src": miniatyr_data_url(valg.ny),
            "beholdt": til_beholdt(valg.ny),
            "finnes": True,
            "fjern_valgt": False,
        }
    if oppdrag is not None and oppdrag.bilde is not None:
        src = request.app.url_path_for("oppdrag.bilde_liten", id=oppdrag.id)
        return {
            "src": f"{src}?v={oppdrag.bilde.versjon}",
            "beholdt": None,
            "finnes": True,
            "fjern_valgt": valg.fjern,
        }
    return {"src": None, "beholdt": None, "finnes": False, "fjern_valgt": False}


def _vis_skjema(
    request: Request,
    *,
    verdier: dict[str, str],
    feil: list[tuple[str, str]] | None = None,
    status_code: int = 200,
    bildevalg: Bildevalg = INGEN_BILDEVALG,
) -> HTMLResponse:
    """«Nytt oppdrag»: to steg under 768 px, `skjema_id` og «Publiser» (FR-5, UX-DR16)."""
    sted = poststed(verdier["postnummer"]) or ""
    return render(
        request,
        "oppdrag/skjema.html",
        tittel=NYTT_OPPDRAG,
        aktiv_meny="mine_oppdrag",
        underside=True,
        fokus="beskrivelse",
        status_code=status_code,
        skjema_handling=request.app.url_path_for("oppdrag.send_ny"),
        knappetekst="Publiser",
        skjema_id=verdier["skjema_id"],
        to_steg=True,
        forslag_url=request.app.url_path_for("oppdrag.forslag"),
        ki_sender_eksternt=velg_utgave(request.app.state.ki_utgave).sender_eksternt(),
        beskrivelse_min=domene.BESKRIVELSE_MIN,
        **_skjemakontekst(verdier, sted, feil, _bildefelt(request, bildevalg)),
    )


def _skjemakontekst(
    verdier: dict[str, str], sted: str, feil: list[tuple[str, str]] | None, bildefelt: dict
) -> dict:
    """Det skjemaet trenger, felles for «Nytt oppdrag» og redigering (FR-5, FR-6, FR-27)."""
    return {
        "verdier": verdier,
        "bildefelt": bildefelt,
        "bildetekst_antall": domene.antall_tegn(verdier["bildetekst"]),
        "bildetekst_maks": domene.BILDETEKST_MAKS,
        "poststed": sted,
        "forhandsvisning": forhandsvisning(verdier, sted),
        "stegdata": stegdata(),
        "tomme_felt": TOMME_FELT,
        "antall_tegn": domene.antall_tegn(verdier["beskrivelse"]),
        "beskrivelse_maks": domene.BESKRIVELSE_MAKS,
        "gruppelenker": GRUPPELENKER,
        "feil": feil or [],
        "feltfeil": dict(feil or []),
    }


def _bildevalg(request: Request) -> Bildevalg:
    """Filfeltet `bilde`, `bilde_beholdt` og `fjern_bilde` fra mellomvaren (AD-5, AD-18).

    `request.state.tapte_filer` har `bilde` når fila gikk tapt fordi innloggingen
    var utløpt (AD-7, story 2.6).
    """
    skjema: dict[str, str] = request.state.skjema
    filer: dict[str, bytes] = getattr(request.state, "filer", {})
    tapt = "bilde" in getattr(request.state, "tapte_filer", frozenset())
    return tolk_bildevalg(
        filer.get("bilde"), skjema.get("bilde_beholdt"), skjema.get("fjern_bilde"), tapt=tapt
    )


@router.get("/oppdrag/ny", name="oppdrag.ny", response_class=HTMLResponse)
def ny(
    request: Request,
    innlogget: Innlogget = Depends(innlogget_bruker),
    db: Session = Depends(hent_db),
) -> HTMLResponse:
    """Tomt skjema med postnummeret fra profilen og en ny `skjema_id` (FR-5, AD-2)."""
    verdier = {felt: "" for felt in SKJEMAFELT}
    verdier["postnummer"] = innlogget.postnummer or ""
    verdier["skjema_id"] = ny_skjema_id()
    return _vis_skjema(request, verdier=verdier)


_FORSLAG_MAL = "oppdrag/forslag_fragment.html"
_FORSLAG_FEIL = "Vi fikk ikke laget forslag akkurat nå. Du kan fylle inn selv."


def _registrer_ki_bruk(request: Request, bruker_id: int) -> bool:
    with request.app.state.sesjonsfabrikk.begin() as db:
        # Postgres låser brukerraden før telling. SQLite bruker BEGIN IMMEDIATE.
        return las_aktiv_bruker(db, bruker_id) and registrer_ki_bruk(db, bruker_id)


@router.post("/oppdrag/forslag", name="oppdrag.forslag", response_class=HTMLResponse)
async def forslag(request: Request, innlogget: Innlogget = Depends(innlogget_bruker)) -> HTMLResponse:
    """FR-23–FR-25: valider, registrer kvotebruk og hent forslag uten åpent databaseomfang."""
    beskrivelse = domene.normaliser_tekst(request.state.skjema.get("beskrivelse"))
    if not domene.BESKRIVELSE_MIN <= len(beskrivelse) <= domene.BESKRIVELSE_MAKS:
        return render_fragment(
            request, _FORSLAG_MAL, melding="Skriv en beskrivelse på mellom 10 og 1000 tegn."
        )
    if not await run_in_threadpool(_registrer_ki_bruk, request, innlogget.bruker_id):
        return render_fragment(
            request, _FORSLAG_MAL, melding="Du har bedt om mange forslag den siste timen. Prøv igjen senere, eller fyll inn selv."
        )
    svar = await hent_forslag(velg_utgave(request.app.state.ki_utgave), beskrivelse)
    return render_fragment(
        request, _FORSLAG_MAL, forslag=svar, melding=_FORSLAG_FEIL,
    )


@router.post("/oppdrag/ny", name="oppdrag.send_ny", response_class=HTMLResponse)
def send_ny(
    request: Request,
    innlogget: Innlogget = Depends(innlogget_bruker),
    db: Session = Depends(hent_db),
) -> Response:
    """Legger ut oppdraget, eller viser skjemaet igjen med alle feilene (FR-5, FR-27, NFR-5, NFR-10).

    Bildet tolkes før transaksjonen (`tolk_bildevalg`), og et gyldig bilde vises
    igjen ved 422 (AD-18).
    """
    skjema: dict[str, str] = request.state.skjema
    skjema_id = skjema.get("skjema_id", "")
    if not SKJEMA_ID.fullmatch(skjema_id):
        return feilside(request, 400)
    verdier = {felt: skjema.get(felt, "") for felt in SKJEMAFELT}
    valg = _bildevalg(request)
    try:
        with db.begin():
            oppdrag_id = opprett_oppdrag(
                db,
                oppdragsgiver_id=innlogget.bruker_id,
                skjema_id=skjema_id,
                bildevalg=valg,
                **verdier,
            )
    except RegelBrudd as brudd:
        return _vis_skjema(
            request,
            verdier={**verdier, "skjema_id": skjema_id},
            feil=brudd.feil,
            status_code=422,
            bildevalg=valg,
        )
    svar = RedirectResponse(
        request.app.url_path_for("oppdrag.detaljer", id=oppdrag_id), status_code=303
    )
    sett_kvittering(request, svar, "oppdrag_lagt_ut")
    return svar


# ---------- detaljer (FR-9) ----------

# Skjemaene og bekreftelsene «Tilbake» i detaljene aldri skal gå til (spec 2.1 og 2.5).
_SKJEMASTIER = re.compile(
    r"/oppdrag/(ny|[0-9]+/rediger|[0-9]+/avbryt|[0-9]+/interesse|[0-9]+/trekk-interesse|[0-9]+/velg"
    r"|[0-9]+/fjern-hjelper|[0-9]+/trekk-meg|[0-9]+/utfort)"
)


def _mine_lagt_ut(request: Request) -> str:
    """«Oppdrag jeg har lagt ut» med fanen i adressen (story 3.5).

    Uten `?fane=` velger `standardfane` fanen, og en eier som nettopp har tatt bort det siste
    merket i «lagt ut», ville ellers havnet i hjelper-fanen, borte fra raden og kvitteringen.
    """
    return f"{request.app.url_path_for('oppdrag.mine')}?fane={FANE_LAGT_UT}"


def _mine_hjelper(request: Request) -> str:
    """«Oppdrag jeg hjelper med» med fanen i adressen (story 4.1), som `_mine_lagt_ut` for eieren.

    Uten `?fane=` velger `standardfane` fanen, og valgt hjelper som nettopp har markert som utført eller
    trukket seg, ville ellers havnet i «lagt ut», borte fra raden.
    """
    return f"{request.app.url_path_for('oppdrag.mine')}?fane={FANE_HJELPER}"


def _tilbake_fra_detaljer(request: Request, id: int, *, er_eier: bool = False) -> str:
    """`tilbake_url`, men aldri tilbake til et skjema, en bekreftelse eller detaljene selv.

    Etter «Nytt oppdrag», redigering og avbrudd går «Tilbake» til «Mine oppdrag», på fanen
    «Oppdrag jeg har lagt ut» for eieren (`_mine_lagt_ut`). Etter en bekreftelse for en som ikke er
    eier («Trekk meg fra oppdraget», «Marker som utført») går den til «Oppdrag jeg hjelper med»
    (`_mine_hjelper`, story 4.1). En
    adresse med samme sti som detaljene (for eksempel `/oppdrag/7` når siden er
    `/oppdrag/7?fokus=interesse`, eller etter «Meld interesse» og «Trekk interessen»),
    og POST-stiene for interesse og tilbakemelding (nytt forsøk etter 422, innlogging på 401-siden),
    regnes som siden selv, og da faller «Tilbake» tilbake til oversikten, eller til
    «Mine oppdrag» på eget oppdrag. Det samme gjelder når `tilbake_url` faller
    tilbake til `/` på eget oppdrag (avbrudd eller `Konflikt` fra dialogen). På eget oppdrag
    er målet fanen «Oppdrag jeg har lagt ut» (`_mine_lagt_ut`, story 3.5).
    """
    url = tilbake_url(request)
    sti = urlsplit(url).path
    detaljer = detaljer_url(id)
    # POST-stiene (nytt forsøk etter 422, innlogging på 401-siden) er siden selv.
    if sti in (detaljer, f"{detaljer}/interesse", f"{detaljer}/trekk-interesse", f"{detaljer}/tilbakemelding"):
        url = "/"
    elif _SKJEMASTIER.fullmatch(sti):
        return _mine_lagt_ut(request) if er_eier else _mine_hjelper(request)
    if er_eier and url == "/":
        return _mine_lagt_ut(request)
    return url


def _sjekk_id(id: int) -> None:
    if not 1 <= id <= MAKS_ID:
        raise FinnesIkke  # før databasekallet, så store tall ikke gir OverflowError


def _hjelper_id(verdi: str | None) -> int:
    """Feltet `hjelper` som id, eller `FinnesIkke` før databasen (story 3.3).

    Bare ASCII-sifre, høyst ti, og så `_sjekk_id`, så tomt, tekst, 0 og 2³¹ gir samme 404
    som andre ugyldige id-er, og `int()` aldri får en lang streng.
    """
    tekst = (verdi or "").strip()
    if not tekst or len(tekst) > 10 or not (tekst.isascii() and tekst.isdigit()):
        raise FinnesIkke
    hjelper_id = int(tekst)
    _sjekk_id(hjelper_id)
    return hjelper_id


FOKUS_INTERESSE = "interesse"  # eneste godtatte verdi av `?fokus=` i detaljene


def _vis_detaljer(
    request: Request,
    db: Session,
    id: int,
    innlogget: Innlogget,
    *,
    fokus: str | None = None,
    melding: str = "",
    vurdering: int | None = None,
    kommentar: str = "",
    tilbakemeldingsfeil: bool = False,
    feil: list[tuple[str, str]] | None = None,
    status_code: int = 200,
) -> HTMLResponse:
    """Detaljene, også med 422 ved feltfeil (FR-9, FR-12, FR-20, NFR-10).

    Ved 422 står skjemaet med feiloppsummeringen, feilene ved feltene og det
    brukeren skrev, og `<title>` får «Feil: » foran.
    """
    oppdrag = hent_for_visning(db, id, innlogget.bruker_id)
    # Lista over interesserte bare til oppdragsgiveren og bare ved Åpen (FR-14, FR-9).
    interesserte_ = (
        interesserte(db, oppdrag.id, eier_id=innlogget.bruker_id)
        if oppdrag.er_eier and oppdrag.status == "apen"
        else None
    )
    oppdragsgiver = None
    oppdragsgivers_erfaring = None
    if not oppdrag.er_eier:
        oppdragsgiver = hent_offentlig_bruker(db, oppdrag.oppdragsgiver_id)
        if oppdragsgiver is not None and not oppdragsgiver.slettet:
            oppdragsgivers_erfaring = erfaring(db, [oppdragsgiver.id])[oppdragsgiver.id]
    na = klokke.na()
    valg = None
    if oppdragsgiver is not None:
        valg = interessevalg(
            oppdrag,
            har_interesse(db, oppdrag.id, innlogget.bruker_id),
            na=na,
            fjernet=oppdrag.status == "apen" and er_fjernet(db, oppdrag.id, innlogget.bruker_id),
        )
    # «Fjern hjelper» med navnet i dialogen, og «Trekk meg fra oppdraget» (FR-17, story 3.4).
    valgt_hjelper = None
    if oppdrag.er_eier and oppdrag.status == "hjelper_valgt" and oppdrag.valgt_hjelper_id is not None:
        valgt_hjelper = hent_offentlig_bruker(db, oppdrag.valgt_hjelper_id)
    kan_trekke_seg_ = (
        not oppdrag.er_eier
        and oppdrag.status == "hjelper_valgt"
        and oppdrag.valgt_hjelper_id == innlogget.bruker_id
    )
    interessen_endret = valg == "meldt" and interessen_er_endret(db, oppdrag.id, innlogget.bruker_id)
    passert = bool(utgatt(oppdrag.tidspunkt, na=na))
    # «Marker som utført» (FR-19, story 4.1): samme regel som `WHERE` i `marker_utfort`.
    er_valgt_hjelper = not oppdrag.er_eier and oppdrag.valgt_hjelper_id == innlogget.bruker_id
    kan_markere_utfort_ = kan_markere_utfort(
        oppdrag.status, oppdrag.tidspunkt, er_eier=oppdrag.er_eier, er_valgt_hjelper=er_valgt_hjelper, na=na
    )
    # Datoteksten i stedet for knappen for valgt hjelper før datoen, og merkene fra `merker_hjelper`
    # med situasjonen fra `situasjon_hjelper`, som i «Mine oppdrag» (FR-18, AD-3).
    utfort_fra_ = None
    hjelper_merker: tuple[str, ...] = ()
    if er_valgt_hjelper:
        if oppdrag.status == "hjelper_valgt" and not kan_markere_utfort_:
            utfort_fra_ = utfort_fra(oppdrag.tidspunkt)
        situasjon = situasjon_hjelper(
            oppdrag.status, oppdrag.tidspunkt, oppdrag.valgt_hjelper_id, innlogget.bruker_id, na=na
        )
        hjelper_merker = merker_hjelper(situasjon, None, None, tidspunkt=oppdrag.tidspunkt, na=na)
    # Merkene til eieren fra `merker_lagt_ut`, som i «Mine oppdrag» (FR-18, AD-3). «Velg hjelper»
    # står under «N har meldt interesse», de andre der eierens merker står (story 2.5, 3.5).
    eier_merker: tuple[str, ...] = ()
    if oppdrag.er_eier:
        eier_merker = merker_lagt_ut(
            oppdrag.status,
            oppdrag.tidspunkt,
            na=na,
            antall_interesserte=len(interesserte_ or ()),
            # `status == "apen"` først bare for å spare spørringen; regelen er `hjelperen_trakk_seg`.
            hjelperen_trakk_seg=oppdrag.status == "apen"
            and hjelperen_trakk_seg(oppdrag.status, nyeste_arsak(db, oppdrag.id)),
        )
    tilbakemelding = None
    mottakernavn = None
    if oppdrag.status == "utfort":
        motpart = motpart_id(oppdrag.oppdragsgiver_id, oppdrag.valgt_hjelper_id, innlogget.bruker_id)
        if motpart is not None:
            tilbakemelding = gitt_tilbakemelding(db, oppdrag.id, innlogget.bruker_id)
            mottaker = oppdragsgiver
            if oppdrag.er_eier and tilbakemelding is None:
                mottaker = hent_offentlig_bruker(db, motpart)
            if mottaker is not None and skal_gi_tilbakemelding(
                oppdrag.status, har_gitt=tilbakemelding is not None, motpart_slettet=mottaker.slettet
            ):
                mottakernavn = mottaker.visningsnavn
    if tilbakemeldingsfeil and not mottakernavn:
        # En ny innsending eller sletting kan ha blitt synlig etter at POST rullet tilbake.
        raise Konflikt(KONFLIKT, detaljer_url(id))
    # Lenkene til samtalene (story 7.1, FR-28): oppdragsgiveren får én per hjelper, andre bare sin egen.
    samtaler = meldinger.samtalelenker(db, oppdrag.id, innlogget.bruker_id)
    egen_samtale = None if oppdrag.er_eier else samtaler.get(innlogget.bruker_id)
    telefon = telefon_for_motpart(db, oppdrag, innlogget.bruker_id)
    if egen_samtale is None:
        samtale_plass = None
    elif telefon is not None:
        samtale_plass = "telefon"
    elif valg is not None:
        samtale_plass = "interesse"
    else:
        samtale_plass = "slutt"
    return render(
        request,
        "oppdrag/detaljer.html",
        tittel=oppdrag.tittel,
        aktiv_meny="mine_oppdrag" if oppdrag.er_eier else "oppdrag",
        underside=True,
        fokus=fokus if fokus == FOKUS_INTERESSE and valg == "meldt" else None,
        status_code=status_code,
        oppdrag=oppdrag,
        oppdragsgiver=oppdragsgiver,
        erfaring=oppdragsgivers_erfaring,
        tilbake_url=_tilbake_fra_detaljer(request, id, er_eier=oppdrag.er_eier),
        kan_endres=oppdrag.er_eier and oppdrag.status in REDIGERBAR,
        # «Avbryt oppdrag» også ved Hjelper valgt (FR-7, EXPERIENCE.md § Oppdragsdetaljer).
        kan_avbrytes=oppdrag.er_eier and oppdrag.status in AVBRYTBAR,
        passert=passert,
        # «Velg {navn}» per interessert: eier, Åpen og ikke passert (FR-15, FR-8).
        kan_velge=oppdrag.er_eier and oppdrag.status == "apen" and not passert,
        # Telefonboksen bare fra `telefon_for_motpart` (FR-16, AD-16).
        telefon=telefon,
        samtaler=samtaler if oppdrag.er_eier else {},
        egen_samtale=egen_samtale,
        samtale_plass=samtale_plass,
        # «Fjern hjelper» for eieren og «Trekk meg fra oppdraget» for valgt hjelper (FR-17).
        kan_fjerne=valgt_hjelper is not None,
        valgt_hjelper=valgt_hjelper,
        kan_trekke_seg=kan_trekke_seg_,
        kan_markere_utfort=kan_markere_utfort_,
        utfort_fra=utfort_fra_,
        hjelper_merker=hjelper_merker,
        forklaring_hjelperen_gar=FORKLARING_HJELPEREN_GAR,
        merker=tuple(merke for merke in eier_merker if merke != VELG_HJELPER),
        velg_hjelper_merke=VELG_HJELPER if VELG_HJELPER in eier_merker else None,
        interessevalg=valg,
        interessen_endret=interessen_endret,
        endret_merke=ENDRET_ETTER_INTERESSE,
        interesserte=interesserte_,
        melding=melding,
        melding_antall=domene.antall_tegn(melding),
        melding_maks=domene.MELDING_MAKS,
        tilbakemelding=tilbakemelding,
        mottakernavn=mottakernavn,
        vurdering=vurdering,
        kommentar=kommentar,
        kommentar_antall=domene.antall_tegn(kommentar),
        feil=feil or [],
        feltfeil=dict(feil or []),
    )


@router.get("/oppdrag/{id:int}", name="oppdrag.detaljer", response_class=HTMLResponse)
def detaljer(
    request: Request,
    id: int,
    innlogget: Innlogget = Depends(innlogget_bruker),
    db: Session = Depends(hent_db),
) -> HTMLResponse:
    """Detaljene for et oppdrag (FR-9). Finnes ikke og ingen tilgang gir samme 404.

    Andre enn oppdragsgiveren får `OffentligBruker` og `Erfaring` for
    oppdragsgiveren til blokken «Lagt ut av …» (UX-DR25). En slettet
    oppdragsgiver vises som «Slettet bruker», uten erfaring og lenke (AD-8).
    Etter blokken står interesseblokken fra `interessevalg` (FR-12, FR-13), med merket
    «Oppdraget er endret etter at du meldte interesse» fra `interessen_er_endret` (FR-6).
    `?fokus=interesse` gir fokus på «Du har meldt interesse. …», bare når brukeren
    har interesse; ellers ignoreres den.

    Oppdragsgiveren ser handlingene etter beskrivelsen når status er Åpen
    (FR-6, FR-7, FR-8): «Rediger» og «Avbryt oppdrag», eller merkene fra
    `merker_lagt_ut` med «Endre tidspunkt» og «Avbryt oppdrag» når `utgatt`
    sier at tidspunktet er passert (AD-3). Ved Hjelper valgt står bare «Avbryt oppdrag»
    (FR-7). Etter handlingene står lista fra `interesserte`, eldste først, med «Velg
    {navn}» per rad, eller tomtilstanden, bare ved Åpen (FR-14, FR-15). Ved andre statuser
    står ingen liste, men telefonboksen ved Hjelper valgt og Utført (FR-16).
    """
    _sjekk_id(id)
    return _vis_detaljer(request, db, id, innlogget, fokus=request.query_params.get("fokus"))


@router.post("/oppdrag/{id:int}/interesse", name="oppdrag.meld_interesse", response_class=HTMLResponse)
def send_meld_interesse(
    request: Request,
    id: int,
    innlogget: Innlogget = Depends(innlogget_bruker),
    db: Session = Depends(hent_db),
) -> Response:
    """Melder interesse og gir 303 til detaljene med fokus på teksten (FR-12, NFR-5, AR-28).

    En for lang melding gir 422 på detaljene, med meldingen beholdt. Eget oppdrag,
    en interesse som finnes fra før og et endret oppdrag gir `Konflikt`, et passert
    tidspunkt «Tidspunktet er passert.», og et oppdrag brukeren ikke kan se 404.
    """
    _sjekk_id(id)
    melding = request.state.skjema.get("melding", "")
    try:
        with db.begin():
            meld_interesse(db, id, bruker_id=innlogget.bruker_id, melding=melding)
    except RegelBrudd as brudd:
        with laas_gir_konflikt(KONFLIKT, detaljer_url(id)):
            return _vis_detaljer(
                request, db, id, innlogget, melding=melding, feil=brudd.feil, status_code=422
            )
    til = request.app.url_path_for("oppdrag.detaljer", id=id)
    return RedirectResponse(f"{til}?fokus={FOKUS_INTERESSE}", status_code=303)


@router.post(
    "/oppdrag/{id:int}/trekk-interesse", name="oppdrag.trekk_interesse", response_class=HTMLResponse
)
def send_trekk_interesse(
    request: Request,
    id: int,
    innlogget: Innlogget = Depends(innlogget_bruker),
    db: Session = Depends(hent_db),
) -> Response:
    """Trekker interessen og gir 303 til detaljene med «Interessen din er trukket.» (FR-13, NFR-5).

    Uten interesse (to trykk) gir det `Konflikt`, og et passert tidspunkt «Tidspunktet
    er passert.», og interessen beholdes.
    """
    _sjekk_id(id)
    with db.begin():
        trekk_interesse(db, id, bruker_id=innlogget.bruker_id)
    svar = RedirectResponse(request.app.url_path_for("oppdrag.detaljer", id=id), status_code=303)
    sett_kvittering(request, svar, "interesse_trukket")
    return svar


# ---------- bildet (FR-9, FR-27, AD-18) ----------

# Bildet kan ligge i nettleserens buffer, men bare for den som allerede kunne se det
# (AD-18). `core/headere.py` beholder en `Cache-Control` som ruta har satt selv.
BILDEBUFFER = "private, max-age=31536000, immutable"


def _bildesvar(db: Session, id: int, innlogget: Innlogget, *, liten: bool) -> Response:
    _sjekk_id(id)
    data = hent_bilde(db, id, innlogget.bruker_id, liten=liten)
    return Response(data, media_type="image/jpeg", headers={"Cache-Control": BILDEBUFFER})


@router.get("/oppdrag/{id:int}/bilde", name="oppdrag.bilde", response_class=Response)
def bilde(
    id: int,
    innlogget: Innlogget = Depends(innlogget_bruker),
    db: Session = Depends(hent_db),
) -> Response:
    """Bildet i detaljene, høyst 1 600 px (FR-9, FR-27). Ingen tilgang gir samme 404 som detaljene."""
    return _bildesvar(db, id, innlogget, liten=False)


@router.get("/oppdrag/{id:int}/bilde/liten", name="oppdrag.bilde_liten", response_class=Response)
def bilde_liten(
    id: int,
    innlogget: Innlogget = Depends(innlogget_bruker),
    db: Session = Depends(hent_db),
) -> Response:
    """Miniatyren på kortet og i skjemaet, høyst 640 px (FR-9, FR-10, FR-27)."""
    return _bildesvar(db, id, innlogget, liten=True)


# ---------- redigere (FR-6, FR-8) ----------


def _tilbake_fra_redigering(request: Request, id: int) -> str:
    """`tilbake_url`, men detaljene når forrige side var skjemaet selv (etter en 422)."""
    rediger = str(request.app.url_path_for("oppdrag.rediger", id=id))
    referer = urlsplit(request.headers.get("referer", "")).path
    url = tilbake_url(request)
    if referer == rediger or urlsplit(url).path == rediger:
        return str(request.app.url_path_for("oppdrag.detaljer", id=id))
    return url


def _vis_redigering(
    request: Request,
    oppdrag: OppdragVisning,
    *,
    verdier: dict[str, str],
    fokus: str | None = None,
    feil: list[tuple[str, str]] | None = None,
    status_code: int = 200,
    bildevalg: Bildevalg = INGEN_BILDEVALG,
) -> HTMLResponse:
    """Skjemaet fra «Nytt oppdrag» uten KI, `skjema_id` og steg, med «Lagre endringer» (FR-6).

    `h1` og `<title>` har den lagrede tittelen, også ved 422 når tittelfeltet er
    endret, så siden ikke skifter navn før endringen er lagret.
    """
    sted = poststed(verdier["postnummer"]) or ""
    return render(
        request,
        "oppdrag/skjema.html",
        tittel=f"Rediger «{oppdrag.tittel}»",
        aktiv_meny="mine_oppdrag",
        underside=True,
        fokus=fokus,
        status_code=status_code,
        skjema_handling=request.app.url_path_for("oppdrag.send_rediger", id=oppdrag.id),
        knappetekst="Lagre endringer",
        skjema_id=None,
        to_steg=False,
        tilbake_url=_tilbake_fra_redigering(request, oppdrag.id),
        **_skjemakontekst(verdier, sted, feil, _bildefelt(request, bildevalg, oppdrag)),
    )


@router.get("/oppdrag/{id:int}/rediger", name="oppdrag.rediger", response_class=HTMLResponse)
def rediger(
    request: Request,
    id: int,
    innlogget: Innlogget = Depends(innlogget_bruker),
    db: Session = Depends(hent_db),
) -> HTMLResponse:
    """Skjemaet med de lagrede verdiene, også et passert tidspunkt (FR-6, FR-8).

    `?fokus=tidspunkt` gir `autofocus` på «Dato» («Endre tidspunkt»). Ellers
    flyttes ikke fokus (EXPERIENCE.md § Fokus og opplesning).
    """
    _sjekk_id(id)
    oppdrag = hent_eget_oppdrag(db, id, innlogget.bruker_id, statuser=REDIGERBAR)
    fokus = "dato" if request.query_params.get("fokus") == "tidspunkt" else None
    return _vis_redigering(request, oppdrag, verdier=skjemaverdier_for(oppdrag), fokus=fokus)


@router.post("/oppdrag/{id:int}/rediger", name="oppdrag.send_rediger", response_class=HTMLResponse)
def send_rediger(
    request: Request,
    id: int,
    innlogget: Innlogget = Depends(innlogget_bruker),
    db: Session = Depends(hent_db),
) -> Response:
    """Lagrer endringene, eller viser skjemaet igjen med alle feilene (FR-6, FR-27, NFR-5, NFR-10).

    Bildet tolkes før transaksjonen, som i `send_ny`.
    """
    _sjekk_id(id)
    skjema: dict[str, str] = request.state.skjema
    verdier = {felt: skjema.get(felt, "") for felt in SKJEMAFELT}
    valg = _bildevalg(request)
    try:
        with db.begin():
            rediger_oppdrag(
                db, id, oppdragsgiver_id=innlogget.bruker_id, bildevalg=valg, **verdier
            )
    except RegelBrudd as brudd:
        with laas_gir_konflikt(KONFLIKT, detaljer_url(id)):
            oppdrag = hent_eget_oppdrag(db, id, innlogget.bruker_id, statuser=REDIGERBAR)
        return _vis_redigering(
            request, oppdrag, verdier=verdier, feil=brudd.feil, status_code=422, bildevalg=valg
        )
    svar = RedirectResponse(request.app.url_path_for("oppdrag.detaljer", id=id), status_code=303)
    sett_kvittering(request, svar, "endringer_lagret")
    return svar


# ---------- velge hjelper (FR-15, FR-16, UX-DR18) ----------


@router.get("/oppdrag/{id:int}/velg", name="oppdrag.velg", response_class=HTMLResponse)
def velg(
    request: Request,
    id: int,
    innlogget: Innlogget = Depends(innlogget_bruker),
    db: Session = Depends(hent_db),
) -> HTMLResponse:
    """Bekreftelsessiden uten JS: «Velge {navn}?» med «Ja, velg {navn}» og «Ikke ennå» (FR-15).

    Samme innhold som dialogen: «Dere får se hverandres telefonnummer.» og «Gjelder «…».».
    `?hjelper=` må være en id med interesse; ellers, og for andre enn eieren og når status
    ikke er Åpen, gir den 404 (`kan_velges`). «Ikke ennå» går tilbake til detaljene.
    """
    _sjekk_id(id)
    hjelper_id = _hjelper_id(request.query_params.get("hjelper"))
    hjelper = kan_velges(db, id, eier_id=innlogget.bruker_id, hjelper_id=hjelper_id)
    oppdrag = hent_for_visning(db, id, innlogget.bruker_id)
    return render(
        request,
        "oppdrag/velg.html",
        tittel=f"Velge {hjelper.visningsnavn}?",
        aktiv_meny="mine_oppdrag",
        underside=True,
        oppdrag=oppdrag,
        hjelper=hjelper,
        ikke_enna_url=str(request.app.url_path_for("oppdrag.detaljer", id=id)),
    )


@router.post("/oppdrag/{id:int}/velg", name="oppdrag.send_velg", response_class=HTMLResponse)
def send_velg(
    request: Request,
    id: int,
    innlogget: Innlogget = Depends(innlogget_bruker),
    db: Session = Depends(hent_db),
) -> Response:
    """Velger hjelperen og gir 303 til detaljene med «Du har valgt {navn}. …» (FR-15, NFR-5, AD-2).

    Navnet hentes ved valget, ikke fra skjemaet. En annen eier gir 404, en hjelper uten
    interesse og en status som ikke er Åpen (dobbeltklikk, to faner) `Konflikt`, og et
    passert tidspunkt «Tidspunktet er passert.». Alt rulles tilbake (AD-17).
    """
    _sjekk_id(id)
    hjelper_id = _hjelper_id(request.state.skjema.get("hjelper"))
    with db.begin():
        navn = velg_hjelper(db, id, eier_id=innlogget.bruker_id, hjelper_id=hjelper_id)
    svar = RedirectResponse(request.app.url_path_for("oppdrag.detaljer", id=id), status_code=303)
    sett_kvittering(request, svar, "hjelper_valgt", navn=navn)
    return svar


# ---------- fjerne hjelper og trekke seg (FR-17, UX-DR18, story 3.4) ----------

# Forklaringen i begge dialogene og på begge bekreftelsessidene (EXPERIENCE.md § Bekreftelser,
# delt i spørsmål og forklaring som «Avbryt oppdrag»).
FORKLARING_HJELPEREN_GAR = "Oppdraget blir åpent igjen, og telefonnumrene skjules."


@router.get("/oppdrag/{id:int}/fjern-hjelper", name="oppdrag.fjern_hjelper", response_class=HTMLResponse)
def fjern_hjelper_side(
    request: Request,
    id: int,
    innlogget: Innlogget = Depends(innlogget_bruker),
    db: Session = Depends(hent_db),
) -> HTMLResponse:
    """Bekreftelsessiden uten JS: «Fjerne {navn} som hjelper på «…»?» (FR-17, AR-28).

    Samme innhold som dialogen: forklaringen, «Ja, fjern {navn}» og «Nei, behold {navn}» som
    lenke tilbake til detaljene. Andre enn eieren og en status som ikke er Hjelper valgt gir
    404 (`kan_fjerne`).
    """
    _sjekk_id(id)
    oppdrag, hjelper = kan_fjerne(db, id, eier_id=innlogget.bruker_id)
    return render(
        request,
        "oppdrag/fjern_hjelper.html",
        tittel=f"Fjerne {hjelper.visningsnavn} som hjelper på «{oppdrag.tittel}»?",
        aktiv_meny="mine_oppdrag",
        underside=True,
        oppdrag=oppdrag,
        hjelper=hjelper,
        forklaring=FORKLARING_HJELPEREN_GAR,
        tilbake=str(request.app.url_path_for("oppdrag.detaljer", id=id)),
    )


@router.post(
    "/oppdrag/{id:int}/fjern-hjelper", name="oppdrag.send_fjern_hjelper", response_class=HTMLResponse
)
def send_fjern_hjelper(
    request: Request,
    id: int,
    innlogget: Innlogget = Depends(innlogget_bruker),
    db: Session = Depends(hent_db),
) -> Response:
    """Fjerner valgt hjelper og gir 303 til detaljene med «{navn} er fjernet. …» (FR-17, NFR-5, AD-2).

    Navnet hentes ved fjerningen, ikke fra skjemaet. En annen eier gir 404, og en status som
    ikke er Hjelper valgt (dobbeltklikk, to faner, hjelperen trakk seg først) `Konflikt`. Alt
    rulles tilbake (AD-17).
    """
    _sjekk_id(id)
    with db.begin():
        navn = fjern_hjelper(db, id, eier_id=innlogget.bruker_id)
    svar = RedirectResponse(request.app.url_path_for("oppdrag.detaljer", id=id), status_code=303)
    sett_kvittering(request, svar, "hjelper_fjernet", navn=navn)
    return svar


@router.get("/oppdrag/{id:int}/trekk-meg", name="oppdrag.trekk_meg", response_class=HTMLResponse)
def trekk_meg(
    request: Request,
    id: int,
    innlogget: Innlogget = Depends(innlogget_bruker),
    db: Session = Depends(hent_db),
) -> HTMLResponse:
    """Bekreftelsessiden uten JS: «Trekke deg fra «…»?» (FR-17, AR-28).

    Samme innhold som dialogen: forklaringen, «Ja, trekk meg» og «Nei, jeg blir» som lenke
    tilbake til detaljene. Andre enn valgt hjelper og en status som ikke er Hjelper valgt gir
    404 (`kan_trekke_seg`). Menyvalget er «Oppdrag», som i detaljene for andres oppdrag.
    """
    _sjekk_id(id)
    oppdrag = kan_trekke_seg(db, id, hjelper_id=innlogget.bruker_id)
    return render(
        request,
        "oppdrag/trekk_meg.html",
        tittel=f"Trekke deg fra «{oppdrag.tittel}»?",
        aktiv_meny="oppdrag",
        underside=True,
        oppdrag=oppdrag,
        forklaring=FORKLARING_HJELPEREN_GAR,
        tilbake=str(request.app.url_path_for("oppdrag.detaljer", id=id)),
    )


@router.post("/oppdrag/{id:int}/trekk-meg", name="oppdrag.send_trekk_meg", response_class=HTMLResponse)
def send_trekk_meg(
    request: Request,
    id: int,
    innlogget: Innlogget = Depends(innlogget_bruker),
    db: Session = Depends(hent_db),
) -> Response:
    """Valgt hjelper trekker seg og får 303 til detaljene med «Du har trukket deg fra oppdraget.»
    (FR-17, NFR-5, AD-2).

    Andre enn valgt hjelper får 404, og den som allerede har gått (dobbeltklikk, to faner,
    fjernet i mellomtiden) `Konflikt`. Alt rulles tilbake (AD-17).
    """
    _sjekk_id(id)
    with db.begin():
        trekk_seg(db, id, hjelper_id=innlogget.bruker_id)
    svar = RedirectResponse(request.app.url_path_for("oppdrag.detaljer", id=id), status_code=303)
    sett_kvittering(request, svar, "trukket_seg")
    return svar


# ---------- markere som utført (FR-19, UX-DR18, story 4.1) ----------

# Spørsmålet i dialogen og på bekreftelsessiden, ordrett fra FR-19 (EXPERIENCE.md § Bekreftelser).
SPORSMAL_UTFORT = "Marker som utført?"


@router.get("/oppdrag/{id:int}/utfort", name="oppdrag.utfort", response_class=HTMLResponse)
def utfort(
    request: Request,
    id: int,
    innlogget: Innlogget = Depends(innlogget_bruker),
    db: Session = Depends(hent_db),
) -> HTMLResponse:
    """Bekreftelsessiden uten JS: «Marker som utført?» (FR-19, AR-28).

    Samme innhold som dialogen: «Det kan ikke angres.», «Gjelder «…».», «Ja, marker som utført» og
    «Ikke ennå» som lenke tilbake til detaljene. 404 når handlingen ikke er lov akkurat nå
    (`kan_markere`): for andre enn partene, ved annen status enn Hjelper valgt og for tidlig.
    Menyvalget er som i detaljene.
    """
    _sjekk_id(id)
    oppdrag = kan_markere(db, id, bruker_id=innlogget.bruker_id)
    return render(
        request,
        "oppdrag/utfort.html",
        tittel=SPORSMAL_UTFORT,
        aktiv_meny="mine_oppdrag" if oppdrag.er_eier else "oppdrag",
        underside=True,
        oppdrag=oppdrag,
        ikke_enna_url=str(request.app.url_path_for("oppdrag.detaljer", id=id)),
    )


@router.post("/oppdrag/{id:int}/utfort", name="oppdrag.send_utfort", response_class=HTMLResponse)
def send_utfort(
    request: Request,
    id: int,
    innlogget: Innlogget = Depends(innlogget_bruker),
    db: Session = Depends(hent_db),
) -> Response:
    """Markerer oppdraget som utført og gir 303 til detaljene med «Oppdraget er markert som utført.»
    (FR-19, NFR-5, AD-2).

    En som ikke er part, får 404 (ved Åpen `Konflikt`, som andre handlinger). En part som er for
    tidlig, eller ved feil status (dobbeltklikk, to faner, den andre parten var først), får
    `Konflikt`. Alt rulles tilbake (AD-17).
    """
    _sjekk_id(id)
    with db.begin():
        marker_utfort(db, id, bruker_id=innlogget.bruker_id)
    svar = RedirectResponse(request.app.url_path_for("oppdrag.detaljer", id=id), status_code=303)
    sett_kvittering(request, svar, "markert_utfort")
    return svar


@router.post(
    "/oppdrag/{id:int}/tilbakemelding", name="oppdrag.send_tilbakemelding", response_class=HTMLResponse
)
def send_tilbakemelding(
    request: Request,
    id: int,
    innlogget: Innlogget = Depends(innlogget_bruker),
    db: Session = Depends(hent_db),
) -> Response:
    """Lagrer tilbakemeldingen eller viser feltfeil ved 422 (FR-20, UX-DR22, AD-17)."""
    _sjekk_id(id)
    vurdering = tolk_vurdering(request.state.skjema.get("vurdering"))
    kommentar = request.state.skjema.get("kommentar", "")
    with laas_gir_konflikt(KONFLIKT, detaljer_url(id)):
        try:
            with db.begin():
                navn = gi_tilbakemelding(
                    db, id, giver_id=innlogget.bruker_id, vurdering=vurdering, kommentar=kommentar
                )
        except RegelBrudd as brudd:
            return _vis_detaljer(
                request,
                db,
                id,
                innlogget,
                vurdering=vurdering,
                kommentar=kommentar,
                tilbakemeldingsfeil=True,
                feil=brudd.feil,
                status_code=422,
            )
    svar = RedirectResponse(request.app.url_path_for("oppdrag.detaljer", id=id), status_code=303)
    sett_kvittering(request, svar, "tilbakemelding_gitt", navn=domene.eieform(navn))
    return svar


# ---------- avbryte (FR-7, UX-DR18) ----------

FRA_MINE = "mine"  # eneste godtatte verdi av `fra`; alt annet gir detaljene


def _fra(verdi: str | None) -> str | None:
    return FRA_MINE if verdi == FRA_MINE else None


@router.get("/oppdrag/{id:int}/avbryt", name="oppdrag.avbryt", response_class=HTMLResponse)
def avbryt(
    request: Request,
    id: int,
    innlogget: Innlogget = Depends(innlogget_bruker),
    db: Session = Depends(hent_db),
) -> HTMLResponse:
    """Bekreftelsessiden uten JS: «Avbryte «…»?» med «Ja, avbryt oppdraget» og «Behold oppdraget» (FR-7).

    Samme innhold som dialogen. «Behold oppdraget» går tilbake til «Mine oppdrag»
    med `fra=mine`, ellers til detaljene.
    """
    _sjekk_id(id)
    oppdrag = hent_eget_oppdrag(db, id, innlogget.bruker_id, statuser=AVBRYTBAR)
    fra = _fra(request.query_params.get("fra"))
    behold = _mine_lagt_ut(request) if fra else request.app.url_path_for("oppdrag.detaljer", id=id)
    return render(
        request,
        "oppdrag/avbryt.html",
        tittel=f"Avbryte «{oppdrag.tittel}»?",
        aktiv_meny="mine_oppdrag",
        underside=True,
        oppdrag=oppdrag,
        fra=fra,
        behold_url=str(behold),
    )


@router.post("/oppdrag/{id:int}/avbryt", name="oppdrag.send_avbryt", response_class=HTMLResponse)
def send_avbryt(
    request: Request,
    id: int,
    innlogget: Innlogget = Depends(innlogget_bruker),
    db: Session = Depends(hent_db),
) -> Response:
    """Avbryter oppdraget og gir 303 med «Oppdraget er avbrutt.» (FR-7, NFR-5).

    Til «Mine oppdrag» med `fra=mine`, ellers til detaljene. En annen eier gir
    404, og en status som ikke kan avbrytes, gir `Konflikt` til detaljene, også
    ved dobbel innsending: «bare første teller; den andre får «Oppdraget er endret.
    Last siden på nytt.»» (EXPERIENCE.md UJ-1, spec 2.5 «To faner», NFR-5).
    """
    _sjekk_id(id)
    fra = _fra(request.state.skjema.get("fra"))
    with db.begin():
        avbryt_oppdrag(db, id, oppdragsgiver_id=innlogget.bruker_id)
    til = _mine_lagt_ut(request) if fra else request.app.url_path_for("oppdrag.detaljer", id=id)
    svar = RedirectResponse(str(til), status_code=303)
    sett_kvittering(request, svar, "oppdrag_avbrutt")
    return svar


# ---------- meldinger (FR-28, FR-29, AD-19, story 7.1 og 7.2) ----------

FOKUS_NY = "ny"  # eneste godtatte verdi av `?fokus=` i samtalen: den nye meldingen


@router.get("/meldinger", name="oppdrag.meldinger", response_class=HTMLResponse)
def meldinger_side(
    request: Request,
    innlogget: Innlogget = Depends(innlogget_bruker),
    db: Session = Depends(hent_db),
) -> HTMLResponse:
    """«Meldinger»: alle samtalene til brukeren, eller tomtilstanden (FR-29).

    Samtaler med uleste først, så nyeste melding først (story 7.2). Linja «Du har 2 uleste meldinger.»
    bruker `meny_uleste` fra `render`, så linja og menyen viser samme tall. Siden endrer ikke
    lest-status.
    """
    return render(
        request,
        "oppdrag/meldinger.html",
        tittel="Meldinger",
        aktiv_meny="meldinger",
        rader=meldinger.samtaler_for(db, innlogget.bruker_id),
    )


def _vis_samtale(
    request: Request,
    db: Session,
    samtale_id: int,
    innlogget: Innlogget,
    *,
    fokus: str | None = None,
    tekst: str = "",
    skjema_id: str | None = None,
    feil: list[tuple[str, str]] | None = None,
    status_code: int = 200,
    ny_etter: int | None = None,
) -> HTMLResponse:
    """Samtalen, også med 422 ved feltfeil (FR-28, NFR-10). Andre enn partene får 404.

    `ny_etter` er seerens gamle lest-status fra `marker_lest` (bare ved GET): motpartens meldinger
    over den får «Ny» (FR-29, story 7.2). Bare 422-visningen gir `None`, og da får ingen melding «Ny».
    """
    samtale = meldinger.samtale_for(db, samtale_id, innlogget.bruker_id)
    kan, grunn = meldinger.kan_skrive(db, samtale)
    motpart = hent_offentlig_bruker(db, samtale.motpart_id)
    motpartnavn = motpart.visningsnavn if motpart is not None else ""
    liste = meldinger.meldinger_i(db, samtale, ny_etter=ny_etter)
    # Fokus på den nye meldingen etter «Send» (`?fokus=ny`): den nyeste egne meldingen.
    fokus_id = None
    if fokus == FOKUS_NY:
        fokus_id = next((melding.id for melding in reversed(liste) if melding.er_egen), None)
    return render(
        request,
        "oppdrag/samtale.html",
        tittel=f"{samtale.tittel} – samtale med {motpartnavn}",
        aktiv_meny="meldinger",
        underside=True,
        fokus=FOKUS_NY if fokus_id is not None else None,
        status_code=status_code,
        samtale=samtale,
        motpart=motpart,
        motpartnavn=motpartnavn,
        meldingsliste=liste,
        fokus_id=fokus_id,
        kan_skrive=kan,
        grunntekst=None
        if kan
        else meldinger.grunntekst(grunn or "", er_hjelper=samtale.er_hjelper, motpart=motpartnavn),
        tekst=tekst,
        tekst_antall=domene.antall_tegn(tekst),
        tekst_maks=meldinger.MELDINGSTEKST_MAKS,
        skjema_id=skjema_id or meldinger.ny_skjema_id(),
        feil=feil or [],
        feltfeil=dict(feil or []),
    )


@router.get("/meldinger/{samtale_id:int}", name="oppdrag.samtale", response_class=HTMLResponse)
def samtale_side(
    request: Request,
    samtale_id: int,
    innlogget: Innlogget = Depends(innlogget_bruker),
    db: Session = Depends(hent_db),
) -> HTMLResponse:
    """Samtalen om et oppdrag (FR-28). `?fokus=ny` gir fokus på den nyeste egne meldingen.

    Samtalen markeres som lest for seeren i en egen transaksjon før siden rendres, så menytallet på
    samme side er uten disse meldingene (FR-29, AD-19, story 7.2). Det er det eneste unntaket fra at
    bare POST endrer. `marker_lest` gir 404 til andre enn partene før noe skrives.
    """
    _sjekk_id(samtale_id)
    with db.begin():
        ny_etter = meldinger.marker_lest(db, samtale_id, innlogget.bruker_id)
    return _vis_samtale(
        request, db, samtale_id, innlogget, fokus=request.query_params.get("fokus"), ny_etter=ny_etter
    )


@router.post("/meldinger/{samtale_id:int}", name="oppdrag.send_melding", response_class=HTMLResponse)
def send_melding(
    request: Request,
    samtale_id: int,
    innlogget: Innlogget = Depends(innlogget_bruker),
    db: Session = Depends(hent_db),
) -> Response:
    """Sender en melding og gir 303 til samtalen med `?fokus=ny` (FR-28, NFR-5, AR-28).

    Tom eller for lang tekst gir 422 med feilen ved feltet og teksten beholdt. En `skjema_id` som
    mangler eller har feil form, gir 400. `Duplikat` og `Konflikt` går til handlerne i `core/feil.py`.
    """
    _sjekk_id(samtale_id)
    skjema: dict[str, str] = request.state.skjema
    skjema_id = skjema.get("skjema_id", "")
    if not SKJEMA_ID.fullmatch(skjema_id):
        return feilside(request, 400)
    tekst = skjema.get("tekst", "")
    try:
        with db.begin():
            meldinger.send_melding(
                db, samtale_id, avsender_id=innlogget.bruker_id, tekst=tekst, skjema_id=skjema_id
            )
    except RegelBrudd as brudd:
        with laas_gir_konflikt(meldinger.KONFLIKT, meldinger.samtale_url(samtale_id)):
            return _vis_samtale(
                request,
                db,
                samtale_id,
                innlogget,
                tekst=tekst,
                skjema_id=skjema_id,
                feil=brudd.feil,
                status_code=422,
            )
    til = request.app.url_path_for("oppdrag.samtale", samtale_id=samtale_id)
    return RedirectResponse(f"{til}?fokus={FOKUS_NY}", status_code=303)
