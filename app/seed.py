"""Gjør databasen klar lokalt: `uv run python -m app.seed` (NFR-1, NFR-2, AD-14).

Kjører `alembic upgrade head`, som også laster postnumrene, og legger inn seks
oppdiktede testbrukere i tre postnumre og 15 eksempeloppdrag. Passordene
lagres bare som hash, med `hash_passord` fra identity (NFR-4, AD-6). Seed kan
kjøres flere ganger: en bruker som allerede finnes, røres ikke, og
testbrukernes oppdrag byttes ut, så tidspunktene alltid er relative til
innlastingen. Andre brukere og deres oppdrag røres ikke. Nekter å kjøre i
produksjon (AD-14).

`last_eksempeldata` (bare for test, `POST /_test/tilstand`) tømmer alle
tabellene unntatt `postnummer` og legger inn det samme på nytt.

Ola har meldt interesse for tre av Karis oppdrag (`EKSEMPELINTERESSER`, story 3.1,
FR-12, FR-18): ett åpent, ett utgått og ett avbrutt, så «Oppdrag jeg hjelper med»
viser «Venter på svar», «Tidspunktet er passert» og «Avbrutt». Interessene legges
inn etter oppdragene og slettes før dem, fordi fremmednøkkelen ikke har
`ON DELETE CASCADE` (AD-2). Oppdrag laget for hånd på testkontoene forsvinner ved ny seed.

Story 3.2 (FR-6, FR-14, FR-18): Nora (med melding) og Jonas har meldt interesse for «Måke snø
i innkjørselen», så Kari ser «2 har meldt interesse» med Nora først. «Raking av løv i hagen»
fikk en vesentlig endring for 12 timer siden (`vesentlig_endret`): Olas interesse er eldre
og merkes «Meldt før endring» hos Kari, og Ola ser «Oppdraget er endret etter at du meldte
interesse» i hjelper-fanen og i detaljene. Jonas meldte interesse etter endringen. «Hjelp
med nytt nettbrett» har ingen interesserte og viser tomtilstanden. Amir har ingen interesser.

Story 3.3 (FR-15, FR-16, FR-18): Nora har lagt ut «Sette sammen bokhylle». Jonas (med melding)
og Sofie har meldt interesse, og Jonas er valgt gjennom `velg_hjelper`, som i appen. Jonas ser
«Du er valgt» og Noras telefonnummer, Sofie ser «Ikke valgt», og Nora ser «Hjelper: Jonas
Dahl» og Jonas sitt nummer. Kari kan velge Nora eller Jonas på «Måke snø i innkjørselen».

Story 3.4 (FR-12, FR-17, FR-18): to forløp går gjennom servicene (`EKSEMPELFORLOP`), som i appen.
Sofie melder interesse for Noras «Henge opp gardiner», Nora velger henne og fjerner henne, så Sofie
ser «Du er ikke lenger valgt» og ikke kan melde interesse igjen. Jonas melder interesse for Noras
«Måke trappa før helgen», blir valgt og trekker seg, så han ser «Du trakk deg» og kan melde
interesse på nytt. Begge oppdragene er Åpne uten interesserte etterpå. Radene i
`tidligere_hjelper` slettes før oppdragene, som interessene. Kari, Ola og Amir røres ikke.

Story 4.1 (FR-18, FR-19): Sofie har lagt ut «Bære ut gammelt kjøleskap» for 1 dag siden kl. 15, med
Jonas som valgt hjelper (`Eksempeloppdrag.valgt_etter_tidspunktet`). Han settes med `endre_status`, som for
`utfort_av`, fordi `velg_hjelper` krever at tidspunktet ikke er passert. Tidspunktet er passert, så
både Sofie og Jonas ser merket «Er jobben gjort?» og «Marker som utført». Jonas åpner hjelper-fanen.

Story 4.2 (FR-18, FR-20): Kari og Nora har gitt hverandre tilbakemelding på «Bytte lyspære i taket».
«Sette opp skriver» er utført med Jonas, og begge har merket «Gi tilbakemelding» og tallet 2 i menyen.

Story 7.1 (FR-28, FR-29, AD-19): hver interesse har en samtale med oppdragsgiveren, og en melding ved
interessen er første melding. Valgt hjelper på «Sette opp skriver», «Bytte lyspære i taket» og «Bære ut
gammelt kjøleskap» har også en samtale, som etter migreringen 0010. Forløpene får samtalen gjennom
`meld_interesse`. `EKSEMPELMELDINGER` legger inn flere meldinger: Kari og Nora skriver før valget på
«Måke snø i innkjørselen» (med bilde), Nora og Jonas etter valget på «Sette sammen bokhylle», og Ola skrev
til Kari på «Lufte hunden mens jeg er bortreist» før det ble avbrutt, så den samtalen kan leses, men ikke
skrives i. Sofie kan ikke skrive på «Sette sammen bokhylle» (Nora valgte Jonas) eller «Henge opp
gardiner» (fjernet). Amir har ingen samtaler, så «Meldinger» viser tomtilstanden. Meldingene og
samtalene slettes før interessene, og samtalene før oppdragene (AD-2).

Story 7.2 (FR-29, AD-19): lest-status settes etter meldingene (`_sett_lest_status`), så alt er lest
unntatt meldingene med `ulest=True`. Kari har 2 uleste fra Nora på «Måke snø i innkjørselen», og Ola
har 1 («Takk, Ola!» fra Kari). Alle andre har ingen uleste.

Fire av eksempeloppdragene har bilde (FR-27, story 2.7). Bildene tegnes her med
Pillow (`tegn_bilde`), uten personer og tekst, og går gjennom
`oppdrag/bilde.py` som en vanlig opplasting. Ingen bildefiler i repoet.

Testbrukerne og eksempeloppdragene er bare for lokal testing. Tabellene står også i README.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from functools import cache
from io import BytesIO
from pathlib import Path

from alembic import command
from alembic.config import Config
from PIL import Image, ImageDraw
from sqlalchemy import and_, delete, or_, select, update
from sqlalchemy.orm import Session

from app.core import klokke, tid
from app.core.config import hent_settings
from app.core.db import Base, lag_motor, lag_sesjonsfabrikk, url_uten_passord
from app.core.postnummer import postnummer_tabell
from app.identity.models import Bruker
from app.identity.service import hash_passord, normaliser_epost
from app.oppdrag import bilde as bildebehandling
from app.oppdrag.meldinger import samtale_id_for, slett_samtaler_for_oppdrag
from app.oppdrag.models import Interesse, Melding, Oppdrag, Oppdragsbilde, Samtale, TidligereHjelper, Tilbakemelding
from app.oppdrag.service import (
    endre_status,
    fjern_hjelper,
    gi_tilbakemelding,
    meld_interesse,
    ny_skjema_id,
    trekk_seg,
    velg_hjelper,
)

ROT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Testbruker:
    navn: str
    epost: str
    passord: str
    telefon: str
    postnummer: str
    fodselsdato: date
    rolle: str


# Bare for lokal testing. Oppdiktede personer; passordene er ikke hemmelige.
TESTBRUKERE: tuple[Testbruker, ...] = (
    Testbruker("Kari Nordmann", "kari@eksempel.no", "kari-lokal-1", "41000001", "0571",
               date(1954, 5, 3), "Oppdragsgiver (UJ-1): legger ut oppdrag og velger hjelper."),
    Testbruker("Ola Hansen", "ola@eksempel.no", "ola-lokal-1", "41000002", "0571",
               date(1968, 9, 12), "Hjelper i samme postnummer som Kari: melder interesse og konkurrerer med Amir."),
    Testbruker("Amir Haddad", "amir@eksempel.no", "amir-lokal-1", "41000003", "0572",
               date(2005, 2, 14), "Hjelper (UJ-2): melder interesse, blir valgt og bygger profil."),
    Testbruker("Nora Berg", "nora@eksempel.no", "nora-lokal-1", "41000004", "0572",
               date(1990, 11, 30), "Oppdragsgiver i 0572: oppdrag i et annet postnummer enn Kari."),
    Testbruker("Sofie Lie", "sofie@eksempel.no", "sofie-lokal-1", "41000005", "5006",
               date(1985, 6, 21), "Oppdragsgiver i Bergen: viser at oversikten bare viser eget postnummer."),
    Testbruker("Jonas Dahl", "jonas@eksempel.no", "jonas-lokal-1", "41000006", "5006",
               date(2000, 3, 8), "Hjelper i Bergen: tester postnummerfilteret og andre postnumre."),
)


@dataclass(frozen=True)
class Eksempeloppdrag:
    """Et oppdrag i seed. Tidspunktet er `dager` fra i dag kl. `klokka` norsk tid."""

    eier: str  # e-posten til testbrukeren
    tittel: str
    beskrivelse: str
    kategori: str
    postnummer: str
    dager: int  # negativt: tidspunktet er passert (utgått oppdrag, FR-8)
    klokka: int  # hel time mellom 9 og 18
    belop: int | None  # None: «Uten betaling»
    lagt_ut_dager_siden: int
    avbrutt: bool = False  # avbrytes gjennom `endre_status` etter innsettingen
    # E-posten til hjelperen som utførte oppdraget. Oppdraget går gjennom
    # `endre_status` apen → hjelper_valgt → utfort, med hjelperen som valgt hjelper.
    utfort_av: str | None = None
    # Motivet `tegn_bilde` tegner (FR-27), og bildeteksten («Hva viser bildet?»).
    bilde: str | None = None
    bildetekst: str | None = None
    # Timer siden en vesentlig endring (tidspunkt, godtgjørelse eller postnummer): gir
    # `vesentlig_endret`, så interesser meldt før den merkes «Meldt før endring» (FR-6, story 3.2).
    endret_timer_siden: int | None = None
    # E-posten til hjelperen som velges gjennom `velg_hjelper` etter at interessene er lagt
    # inn (FR-15, story 3.3). Hjelperen må ha interesse, og tidspunktet må være fram i tid.
    valgt: str | None = None
    # E-posten til hjelperen som settes som valgt hjelper med `endre_status` (apen → hjelper_valgt),
    # uten interesse, når tidspunktet er passert og `velg_hjelper` ikke kan brukes (story 4.1).
    valgt_etter_tidspunktet: str | None = None


# Bare for lokal testing. Oppdiktede oppdrag (NFR-2). Bare Kari, Nora og Sofie eier
# oppdrag. Alle seks kategorier finnes blant de åpne, ett er utgått, ett avbrutt og
# ett utført med Nora som hjelper, så oppdragsgiverblokken på Noras oppdrag viser
# «1 fullført oppdrag» (FR-9, story 2.3). Fire oppdrag i fire kategorier har bilde (FR-27,
# story 2.7): Ola i 0571 ser to kort med bilde og to uten, og Kari kan bytte og fjerne
# bildet på «Måke snø i innkjørselen».
EKSEMPELOPPDRAG: tuple[Eksempeloppdrag, ...] = (
    Eksempeloppdrag("kari@eksempel.no", "Måke snø i innkjørselen",
                    "Trenger noen som kan måke snø i innkjørselen min i morgen tidlig.",
                    "snomaking", "0571", 1, 9, 200, 1,
                    bilde="sno", bildetekst="Snødekt innkjørsel med en spade"),
    Eksempeloppdrag("kari@eksempel.no", "Raking av løv i hagen",
                    "Hagen er full av løv etter stormen. Jeg har river og sekker.",
                    "hage", "0571", 4, 11, 300, 2, endret_timer_siden=12),
    Eksempeloppdrag("kari@eksempel.no", "Hjelp med nytt nettbrett",
                    "Jeg har fått et nytt nettbrett og trenger hjelp til å komme i gang med e-post og bilder.",
                    "teknologihjelp", "0571", 6, 14, None, 1),
    Eksempeloppdrag("kari@eksempel.no", "Bære ved opp til tredje etasje",
                    "Jeg har fått levert ved i oppkjørselen og trenger hjelp til å bære den opp trappa.",
                    "baerehjelp-flytting", "0571", -2, 10, 400, 6),
    Eksempeloppdrag("kari@eksempel.no", "Lufte hunden mens jeg er bortreist",
                    "Jeg skal på besøk til datteren min og trenger noen som kan lufte Bamse morgen og kveld.",
                    "dyrepass", "0571", 10, 16, 500, 3, avbrutt=True),
    Eksempeloppdrag("nora@eksempel.no", "Mate katten i helgen",
                    "Katten Pus trenger mat og vann lørdag og søndag. Nøkkel avtales når hjelperen er valgt.",
                    "dyrepass", "0571", 3, 12, 250, 1,
                    bilde="matskal", bildetekst="Matskål og vannskål på kjøkkengulvet"),
    Eksempeloppdrag("nora@eksempel.no", "Flytte sofa ned i kjelleren",
                    "En tung sofa skal ned én trapp til kjelleren. Det trengs to personer.",
                    "baerehjelp-flytting", "0572", 5, 17, 600, 2,
                    bilde="sofa", bildetekst="Sofa ved toppen av en kjellertrapp"),
    Eksempeloppdrag("nora@eksempel.no", "Henge opp gardiner",
                    "Jeg trenger hjelp til å henge opp tre gardinstenger. Drill og skruer finnes.",
                    "annet", "0572", 8, 13, 350, 1),
    Eksempeloppdrag("nora@eksempel.no", "Måke trappa før helgen",
                    "Trappa opp til inngangen må måkes og strøs før gjestene kommer på fredag.",
                    "snomaking", "0572", 2, 15, 150, 1),
    Eksempeloppdrag("sofie@eksempel.no", "Klippe hekken",
                    "Hekken mot veien har vokst seg høy og må klippes ned til brysthøyde.",
                    "hage", "5006", 7, 10, 450, 2,
                    bilde="hekk", bildetekst="Høy hekk mot veien og en hekksaks"),
    Eksempeloppdrag("sofie@eksempel.no", "Sette opp skriver",
                    "Ny skriver skal kobles til det trådløse nettet og til PC-en min.",
                    "teknologihjelp", "5006", -4, 18, 200, 5, utfort_av="jonas@eksempel.no"),
    Eksempeloppdrag("sofie@eksempel.no", "Handle og bære opp varer",
                    "Jeg har brukket armen og trenger hjelp til å bære opp ukens varer fra butikken på hjørnet.",
                    "annet", "5006", 1, 16, None, 1),
    Eksempeloppdrag("kari@eksempel.no", "Bytte lyspære i taket",
                    "Lampen i stua henger høyt, og jeg vil ikke gå opp på stigen alene.",
                    "annet", "0571", -5, 12, 150, 8, utfort_av="nora@eksempel.no"),
    Eksempeloppdrag("nora@eksempel.no", "Sette sammen bokhylle",
                    "Jeg har kjøpt en bokhylle i flatpakke og trenger hjelp til å sette den sammen.",
                    "annet", "0572", 2, 14, 300, 3, valgt="jonas@eksempel.no"),
    Eksempeloppdrag("sofie@eksempel.no", "Bære ut gammelt kjøleskap",
                    "Det gamle kjøleskapet skal bæres ned to etasjer og ut til gjenvinningsbilen.",
                    "baerehjelp-flytting", "5006", -1, 15, 300, 4, valgt_etter_tidspunktet="jonas@eksempel.no"),
)


@dataclass(frozen=True)
class Eksempelinteresse:
    """En interesse i seed. `timer_siden` gir `opprettet`, mellom utleggingen og tidspunktet."""

    hjelper: str  # e-posten til testbrukeren
    tittel: str  # tittelen på eksempeloppdraget
    melding: str | None
    timer_siden: int


# Bare for lokal testing (NFR-2, story 3.1 og 3.2). Ola har interesse for et åpent, et utgått og
# et avbrutt oppdrag hos Kari, så alle tre situasjonene i 3.1 vises. Olas interesse for «Raking av
# løv i hagen» er eldre enn endringen (12 timer siden), og Jonas sin er nyere, så lista har én
# «Meldt før endring» (FR-6). Nora og Jonas har interesse for «Måke snø i innkjørselen», så
# lista har flere interesserte, eldste først (FR-14). Amir og «Mate katten i helgen» har ingen
# interesser, så Amir kan melde interesse selv (UJ-2). Jonas (med melding) og Sofie har interesse
# for «Sette sammen bokhylle», og Jonas velges etterpå (story 3.3, `Eksempeloppdrag.valgt`).
EKSEMPELINTERESSER: tuple[Eksempelinteresse, ...] = (
    Eksempelinteresse("ola@eksempel.no", "Raking av løv i hagen",
                      "Jeg kan komme lørdag formiddag og har med egen rive.", 24),
    Eksempelinteresse("ola@eksempel.no", "Bære ved opp til tredje etasje", None, 4 * 24),
    Eksempelinteresse("ola@eksempel.no", "Lufte hunden mens jeg er bortreist", None, 2 * 24),
    Eksempelinteresse("nora@eksempel.no", "Måke snø i innkjørselen",
                      "Jeg bor i nabogata og kan komme før jobb.", 20),
    Eksempelinteresse("jonas@eksempel.no", "Måke snø i innkjørselen", None, 3),
    Eksempelinteresse("jonas@eksempel.no", "Raking av løv i hagen", None, 6),
    Eksempelinteresse("jonas@eksempel.no", "Sette sammen bokhylle",
                      "Jeg har satt sammen mange bokhyller og har med eget verktøy.", 30),
    Eksempelinteresse("sofie@eksempel.no", "Sette sammen bokhylle", None, 20),
)


@dataclass(frozen=True)
class Eksempelforlop:
    """Et forløp der valgt hjelper går (story 3.4): melde interesse, bli valgt og så gå.

    `arsak` er `fjernet` (oppdragsgiveren fjerner hjelperen) eller `trakk_seg` (hjelperen trekker
    seg). Alt går gjennom servicene med `klokke.na()`, så radene i `tidligere_hjelper` får
    innlastingstidspunktet.
    """

    hjelper: str  # e-posten til testbrukeren
    tittel: str  # tittelen på eksempeloppdraget
    arsak: str


# Bare for lokal testing (NFR-2, story 3.4, FR-12, FR-17, FR-18).
EKSEMPELFORLOP: tuple[Eksempelforlop, ...] = (
    Eksempelforlop("sofie@eksempel.no", "Henge opp gardiner", "fjernet"),
    Eksempelforlop("jonas@eksempel.no", "Måke trappa før helgen", "trakk_seg"),
)

EKSEMPELTILBAKEMELDINGER = (
    ("Bytte lyspære i taket", "kari@eksempel.no", 5, "Nora kom presis og byttet lyspæren."),
    ("Bytte lyspære i taket", "nora@eksempel.no", 4, None),
)



@dataclass(frozen=True)
class Eksempelmelding:
    """En melding i en samtale i seed (story 7.1). `fra_hjelper` er usann når oppdragsgiveren skriver.

    Samtalen er den mellom oppdragsgiveren på `tittel` og `hjelper`. `timer_siden` gir `opprettet`, og
    meldingene legges inn i rekkefølgen her, eldste først. `ulest=True` gir en melding mottakeren ikke
    har sett (story 7.2).
    """

    tittel: str
    hjelper: str  # e-posten til hjelperen i samtalen
    fra_hjelper: bool
    tekst: str
    timer_siden: int
    ulest: bool = False


# Bare for lokal testing (NFR-2, story 7.1 og 7.2, FR-28, FR-29). Oppdiktede meldinger.
EKSEMPELMELDINGER: tuple[Eksempelmelding, ...] = (
    Eksempelmelding("Lufte hunden mens jeg er bortreist", "ola@eksempel.no", True,
                    "Jeg er glad i hunder og kan lufte Bamse begge dagene.", 40),
    Eksempelmelding("Raking av løv i hagen", "ola@eksempel.no", False,
                    "Takk, Ola! Lørdag formiddag passer bra.", 20, ulest=True),
    Eksempelmelding("Måke snø i innkjørselen", "nora@eksempel.no", False,
                    "Så fint! Kan du komme før klokka åtte? Da rekker jeg å flytte bilen.", 18),
    Eksempelmelding("Måke snø i innkjørselen", "nora@eksempel.no", True,
                    "Ja, det går fint. Jeg kommer halv åtte.", 17, ulest=True),
    Eksempelmelding("Måke snø i innkjørselen", "nora@eksempel.no", True,
                    "Skal jeg ta med strøsand også?", 16, ulest=True),
    Eksempelmelding("Sette sammen bokhylle", "jonas@eksempel.no", False,
                    "Hei Jonas! Passer det at du kommer klokka to?", 10),
    Eksempelmelding("Sette sammen bokhylle", "jonas@eksempel.no", True,
                    "Det passer fint.\nJeg tar med drill og skrutrekker.", 9),
)

MOTIVER = ("sno", "matskal", "sofa", "hekk")


def tegn_bilde(motiv: str) -> bytes:
    """Et enkelt bilde av motivet som PNG, 1200 × 675 (FR-27). Uten personer og tekst."""
    bredde, hoyde = 1200, 675
    if motiv == "sno":
        im = Image.new("RGB", (bredde, hoyde), (176, 196, 214))  # grå himmel
        tegning = ImageDraw.Draw(im)
        tegning.rectangle((0, 300, bredde, hoyde), fill=(246, 248, 250))  # snø
        tegning.polygon([(420, hoyde), (560, 300), (640, 300), (780, hoyde)], fill=(214, 220, 228))
        tegning.rectangle((80, 140, 380, 320), fill=(150, 70, 55))  # hus
        tegning.polygon([(60, 150), (230, 50), (400, 150)], fill=(90, 60, 50))
        tegning.rectangle((200, 220, 260, 320), fill=(80, 55, 40))
        tegning.line((900, 610, 1010, 330), fill=(110, 80, 50), width=14)  # skaft
        tegning.polygon([(840, 640), (960, 640), (950, 580), (850, 580)], fill=(60, 90, 140))  # blad
        for x, y in ((150, 420), (330, 520), (1080, 450), (720, 380), (1000, 560)):
            tegning.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(255, 255, 255))
    elif motiv == "matskal":
        im = Image.new("RGB", (bredde, hoyde), (222, 205, 176))  # kjøkkengulv
        tegning = ImageDraw.Draw(im)
        for x in range(0, bredde, 150):
            tegning.line((x, 0, x, hoyde), fill=(200, 182, 152), width=4)
        tegning.ellipse((260, 330, 560, 470), fill=(70, 85, 63))  # matskål
        tegning.ellipse((290, 340, 530, 410), fill=(140, 90, 50))  # mat
        tegning.ellipse((640, 330, 940, 470), fill=(60, 90, 140))  # vannskål
        tegning.ellipse((670, 340, 910, 410), fill=(170, 205, 230))  # vann
    elif motiv == "sofa":
        im = Image.new("RGB", (bredde, hoyde), (232, 222, 205))  # vegg
        tegning = ImageDraw.Draw(im)
        tegning.rectangle((0, 520, bredde, hoyde), fill=(150, 120, 90))  # gulv
        for trinn in range(6):  # trapp ned til høyre
            x = 760 + trinn * 70
            tegning.rectangle((x, 520 + trinn * 26, bredde, 546 + trinn * 26), fill=(110, 85, 60))
        tegning.rectangle((120, 330, 640, 500), fill=(71, 85, 63))  # sofa
        tegning.rectangle((120, 250, 640, 340), fill=(60, 72, 54))  # rygg
        tegning.rectangle((90, 300, 160, 500), fill=(60, 72, 54))  # armlener
        tegning.rectangle((600, 300, 670, 500), fill=(60, 72, 54))
        tegning.rectangle((140, 500, 170, 530), fill=(50, 40, 30))  # bein
        tegning.rectangle((590, 500, 620, 530), fill=(50, 40, 30))
    elif motiv == "hekk":
        im = Image.new("RGB", (bredde, hoyde), (190, 214, 230))  # himmel
        tegning = ImageDraw.Draw(im)
        tegning.rectangle((0, 560, bredde, hoyde), fill=(150, 150, 145))  # vei
        tegning.rectangle((0, 160, bredde, 560), fill=(58, 104, 52))  # hekk
        for x in range(0, bredde, 60):
            tegning.ellipse((x - 40, 120, x + 40, 200), fill=(58, 104, 52))
        tegning.line((820, 620, 960, 470), fill=(120, 120, 125), width=10)  # saks
        tegning.line((860, 640, 1000, 490), fill=(120, 120, 125), width=10)
        tegning.rectangle((760, 610, 840, 650), fill=(150, 40, 40))  # håndtak
    else:
        raise ValueError(f"Ukjent motiv: {motiv!r}")
    ut = BytesIO()
    im.save(ut, format="PNG")
    return ut.getvalue()


@cache
def eksempelbilde(motiv: str) -> bildebehandling.Bilde:
    """Motivet gjennom `oppdrag/bilde.py`, som en opplasting (AD-18). Huskes mellom kjøringene."""
    return bildebehandling.behandle(tegn_bilde(motiv))


def alembic_config() -> Config:
    return Config(str(ROT / "alembic.ini"))


def legg_inn_testbrukere(db: Session) -> int:
    """Legger inn testbrukerne som mangler. Gir antall nye. Committer ikke."""
    nye = 0
    for testbruker in TESTBRUKERE:
        epost = normaliser_epost(testbruker.epost)
        if db.scalar(select(Bruker.id).where(Bruker.epost == epost)) is not None:
            continue
        db.add(
            Bruker(
                navn=testbruker.navn,
                epost=epost,
                passord_hash=hash_passord(testbruker.passord),
                telefon=testbruker.telefon,
                postnummer=testbruker.postnummer,
                fodselsdato=testbruker.fodselsdato,
                opprettet=klokke.na(),
            )
        )
        nye += 1
    db.flush()
    return nye


def _lag_samtale(db: Session, oppdrag_id: int, hjelper_id: int, opprettet: datetime) -> int:
    """En samtale med tidspunktet fra seed, som en interesse fra før (story 7.1, AD-19)."""
    samtale = Samtale(oppdrag_id=oppdrag_id, hjelper_id=hjelper_id, opprettet=opprettet)
    db.add(samtale)
    db.flush()
    return samtale.id


def _testbruker_ider(db: Session) -> dict[str, int]:
    eposter = [normaliser_epost(t.epost) for t in TESTBRUKERE]
    rader = db.execute(select(Bruker.epost, Bruker.id).where(Bruker.epost.in_(eposter))).all()
    return {rad.epost: rad.id for rad in rader}


def legg_inn_eksempeloppdrag(db: Session) -> int:
    """Legger inn `EKSEMPELOPPDRAG` for testbrukerne. Gir antallet. Committer ikke.

    Tidspunktene er relative til `klokke.na()`, med hele klokkeslett i norsk
    tid. De avbrutte legges inn som åpne og avbrytes gjennom `endre_status`
    (AD-2), slik appen gjør. De utførte går gjennom `endre_status` til
    `hjelper_valgt` med hjelperen som `valgt_hjelper_id`, og så til `utfort`.
    Oppdrag med `bilde` får et tegnet bilde i `oppdragsbilde` (FR-27). Oppdrag med
    `endret_timer_siden` får `vesentlig_endret` (FR-6, story 3.2). Så legges
    `EKSEMPELINTERESSER` inn (story 3.1), og til slutt velges hjelperen på oppdragene med
    `valgt` gjennom `velg_hjelper`, som i appen (story 3.3). Det utførte oppdraget og oppdraget med
    `valgt_etter_tidspunktet` (story 4.1) får `valgt_hjelper_id` i `endre_status` uten `ikke_passert`, fordi
    tidspunktet er passert og `velg_hjelper` krever at det ikke er det. Til sist kjøres `EKSEMPELFORLOP` gjennom
    `meld_interesse`, `velg_hjelper` og `fjern_hjelper` eller `trekk_seg` (story 3.4), og
    `EKSEMPELTILBAKEMELDINGER` går gjennom `gi_tilbakemelding` (FR-20, story 4.2).
    Samtalene (story 7.1) legges inn sammen med interessene og for valgt hjelper uten interesse, og
    `EKSEMPELMELDINGER` til slutt. Så settes lest-status, så bare meldingene med `ulest=True` er
    uleste (story 7.2).
    """
    na = klokke.na()
    i_dag = na.astimezone(tid.OSLO).date()
    ider = _testbruker_ider(db)
    oppdrag_ider: dict[str, int] = {}
    for nummer, eksempel in enumerate(EKSEMPELOPPDRAG):
        eier_id = ider[normaliser_epost(eksempel.eier)]
        lokal = datetime.combine(i_dag + timedelta(days=eksempel.dager), time(eksempel.klokka))
        oppdrag = Oppdrag(
            oppdragsgiver_id=eier_id,
            tittel=eksempel.tittel,
            beskrivelse=eksempel.beskrivelse,
            kategori=eksempel.kategori,
            postnummer=eksempel.postnummer,
            tidspunkt=tid.til_utc(lokal),
            belop=eksempel.belop,
            status="apen",
            versjon=1,
            skjema_id=ny_skjema_id(),
            # Ulike minutter, så rekkefølgen etter `opprettet` er fast.
            opprettet=na - timedelta(days=eksempel.lagt_ut_dager_siden, minutes=nummer),
            vesentlig_endret=None
            if eksempel.endret_timer_siden is None
            else na - timedelta(hours=eksempel.endret_timer_siden),
        )
        db.add(oppdrag)
        db.flush()
        oppdrag_ider[eksempel.tittel] = oppdrag.id
        if eksempel.bilde and eksempel.bildetekst:
            bilde = eksempelbilde(eksempel.bilde)
            db.add(
                Oppdragsbilde(
                    oppdrag_id=oppdrag.id,
                    bilde=bilde.bilde,
                    miniatyr=bilde.miniatyr,
                    bildetekst=eksempel.bildetekst,
                    bredde=bilde.bredde,
                    hoyde=bilde.hoyde,
                    opprettet=na,
                )
            )
            db.flush()
        if eksempel.avbrutt:
            endre_status(db, oppdrag.id, fra="apen", til="avbrutt", oppdragsgiver_id=eier_id)
        hjelper = eksempel.utfort_av or eksempel.valgt_etter_tidspunktet
        if hjelper:
            # `velg_hjelper` (story 3.3) krever at tidspunktet ikke er passert og at hjelperen har
            # interesse, så det utførte oppdraget og det med Hjelper valgt etter tidspunktet
            # (story 4.1) får hjelperen direkte i `endre_status`.
            endre_status(
                db,
                oppdrag.id,
                fra="apen",
                til="hjelper_valgt",
                oppdragsgiver_id=eier_id,
                valgt_hjelper_id=ider[normaliser_epost(hjelper)],
            )
        if eksempel.utfort_av:
            endre_status(db, oppdrag.id, fra="hjelper_valgt", til="utfort", oppdragsgiver_id=eier_id)
        if hjelper:
            # Valgt hjelper uten interesse får en samtale, som etter migreringen 0010 (story 7.1).
            _lag_samtale(db, oppdrag.id, ider[normaliser_epost(hjelper)], oppdrag.opprettet)
    for interesse in EKSEMPELINTERESSER:
        meldt = na - timedelta(hours=interesse.timer_siden)
        hjelper_id = ider[normaliser_epost(interesse.hjelper)]
        db.add(
            Interesse(
                oppdrag_id=oppdrag_ider[interesse.tittel],
                bruker_id=hjelper_id,
                melding=interesse.melding,
                opprettet=meldt,
            )
        )
        # Samtalen fra «Meld interesse», med meldingen som første melding (story 7.1, AD-19).
        samtale_id = _lag_samtale(db, oppdrag_ider[interesse.tittel], hjelper_id, meldt)
        if interesse.melding:
            db.add(Melding(samtale_id=samtale_id, avsender_id=hjelper_id, tekst=interesse.melding, opprettet=meldt))
    db.flush()
    for eksempel in EKSEMPELOPPDRAG:
        if eksempel.valgt:
            velg_hjelper(
                db,
                oppdrag_ider[eksempel.tittel],
                eier_id=ider[normaliser_epost(eksempel.eier)],
                hjelper_id=ider[normaliser_epost(eksempel.valgt)],
            )
    eiere = {eksempel.tittel: ider[normaliser_epost(eksempel.eier)] for eksempel in EKSEMPELOPPDRAG}
    for forlop in EKSEMPELFORLOP:
        oppdrag_id = oppdrag_ider[forlop.tittel]
        hjelper_id = ider[normaliser_epost(forlop.hjelper)]
        meld_interesse(db, oppdrag_id, bruker_id=hjelper_id, melding=None)
        velg_hjelper(db, oppdrag_id, eier_id=eiere[forlop.tittel], hjelper_id=hjelper_id)
        if forlop.arsak == "fjernet":
            fjern_hjelper(db, oppdrag_id, eier_id=eiere[forlop.tittel])
        else:
            trekk_seg(db, oppdrag_id, hjelper_id=hjelper_id)
    for tittel, giver, vurdering, kommentar in EKSEMPELTILBAKEMELDINGER:
        gi_tilbakemelding(
            db,
            oppdrag_ider[tittel],
            giver_id=ider[normaliser_epost(giver)],
            vurdering=vurdering,
            kommentar=kommentar,
        )
    uleste: set[int] = set()
    for melding in EKSEMPELMELDINGER:
        hjelper_id = ider[normaliser_epost(melding.hjelper)]
        samtale_id = samtale_id_for(db, oppdrag_ider[melding.tittel], hjelper_id)
        if samtale_id is None:
            raise ValueError(f"Mangler samtale for meldingen på {melding.tittel!r}")
        ny = Melding(
            samtale_id=samtale_id,
            avsender_id=hjelper_id if melding.fra_hjelper else eiere[melding.tittel],
            tekst=melding.tekst,
            opprettet=na - timedelta(hours=melding.timer_siden),
        )
        db.add(ny)
        db.flush()
        if melding.ulest:
            uleste.add(ny.id)
    _sett_lest_status(db, list(oppdrag_ider.values()), uleste)
    return len(EKSEMPELOPPDRAG)


def _sett_lest_status(db: Session, oppdrag_ider: list[int], uleste: set[int]) -> None:
    """Setter `giver_lest_til` og `hjelper_lest_til` i samtalene om oppdragene (story 7.2, AD-19).

    For hver part er verdien høyeste melding-id under første uleste melding til parten (fra
    motparten og i `uleste`), og ellers høyeste id i samtalen. Uten meldinger blir den NULL.
    """
    samtaler = db.execute(
        select(Samtale.id, Samtale.hjelper_id).where(Samtale.oppdrag_id.in_(oppdrag_ider))
    ).all()
    for samtale in samtaler:
        rader = db.execute(
            select(Melding.id, Melding.avsender_id).where(Melding.samtale_id == samtale.id).order_by(Melding.id)
        ).all()
        meldinger = [(rad.id, rad.avsender_id == samtale.hjelper_id) for rad in rader]
        db.execute(
            update(Samtale)
            .where(Samtale.id == samtale.id)
            .values(
                giver_lest_til=_lest_til(meldinger, uleste, er_hjelper=False),
                hjelper_lest_til=_lest_til(meldinger, uleste, er_hjelper=True),
            )
        )
    db.flush()


def _lest_til(meldinger: list[tuple[int, bool]], uleste: set[int], *, er_hjelper: bool) -> int | None:
    """Høyeste id før første uleste melding fra motparten. `meldinger` er `(id, fra_hjelper)` etter id."""
    siste = None
    for melding_id, fra_hjelper in meldinger:
        if fra_hjelper != er_hjelper and melding_id in uleste:
            break
        siste = melding_id
    return siste


def bytt_ut_eksempeloppdrag(db: Session) -> int:
    """Sletter testbrukernes oppdrag og legger inn `EKSEMPELOPPDRAG` på nytt. Committer ikke.

    Andre brukeres oppdrag og interessene for dem røres ikke (invarianten fra story 1.5).
    Samtalene med meldingene, interessene, radene i `tidligere_hjelper`, tilbakemeldingene og bildene til
    testbrukernes oppdrag slettes eksplisitt før oppdragene, fordi fremmednøklene ikke har
    `ON DELETE CASCADE` (AD-2, story 3.1, 3.4 og 7.1). Oppdrag som er laget for hånd på testkontoene, forsvinner derfor også.

    Oppdrag med en tittel fra `EKSEMPELOPPDRAG` som eies av en gravstein, slettes også (#40, story 4.5).
    En slettet testkonto har ikke lenger e-post og finnes ikke med `_testbruker_ider`, men de utførte
    oppdragene den eide, er igjen etter FR-4. Uten dette får hjelperen dem dobbelt etter ny seed.
    """
    ider = list(_testbruker_ider(db).values())
    gravsteiner = select(Bruker.id).where(Bruker.slettet_tidspunkt.is_not(None))
    titler = [eksempel.tittel for eksempel in EKSEMPELOPPDRAG]
    slettes = or_(
        Oppdrag.oppdragsgiver_id.in_(ider),
        and_(Oppdrag.oppdragsgiver_id.in_(gravsteiner), Oppdrag.tittel.in_(titler)),
    )
    egne = select(Oppdrag.id).where(slettes)
    db.execute(delete(Tilbakemelding).where(Tilbakemelding.oppdrag_id.in_(egne)))
    slett_samtaler_for_oppdrag(db, egne)
    db.execute(delete(Interesse).where(Interesse.oppdrag_id.in_(egne)))
    db.execute(delete(TidligereHjelper).where(TidligereHjelper.oppdrag_id.in_(egne)))
    db.execute(delete(Oppdragsbilde).where(Oppdragsbilde.oppdrag_id.in_(egne)))
    db.execute(delete(Oppdrag).where(slettes))
    return legg_inn_eksempeloppdrag(db)


def last_eksempeldata(db: Session) -> None:
    """Nullstiller databasen til testbrukerne og eksempeloppdragene (AR-29, AD-14, T-3).

    Brukes av `POST /_test/tilstand` med `seed=1` i T1, gjennom
    `app.state.last_eksempeldata`. Tømmer alle tabellene i `Base.metadata`
    unntatt `postnummer`, barn før foreldre, så nye tabeller tømmes uten at
    denne funksjonen endres. Committer ikke.
    """
    for tabell in reversed(Base.metadata.sorted_tables):
        if tabell is not postnummer_tabell:
            db.execute(tabell.delete())
    # Radene er borte, så objekter sesjonen husker, hører ikke til noe lenger.
    db.expunge_all()
    legg_inn_testbrukere(db)
    legg_inn_eksempeloppdrag(db)


def main() -> int:
    settings = hent_settings()
    if settings.produksjon:
        print("Seed kjøres ikke i produksjon (APP_ENV=production).", file=sys.stderr)
        return 1
    command.upgrade(alembic_config(), "head")
    motor = lag_motor(settings.database_url)
    try:
        with lag_sesjonsfabrikk(motor)() as db, db.begin():
            nye = legg_inn_testbrukere(db)
            oppdrag = bytt_ut_eksempeloppdrag(db)
    finally:
        motor.dispose()
    print(f"Databasen er klar ({url_uten_passord(settings.database_url)}).")
    print(f"Testbrukere: {len(TESTBRUKERE)} ({nye} nye). Se README for e-post og passord.")
    print(f"Eksempeloppdrag: {oppdrag} (testbrukernes oppdrag er lagt inn på nytt).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
