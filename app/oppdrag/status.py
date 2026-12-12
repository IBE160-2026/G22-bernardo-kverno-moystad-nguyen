"""Statusendringer for oppdrag (AD-2): `endre_status` og avvisningene i `_avvis`.

`er_fjernet` og `_har_gatt` (tabellen `tidligere_hjelper`) ligger her fordi `_avvis` og
`meld_interesse` bruker dem. Flyttet ut av `service.py` uendret 2026-12-12. Se oversikten i
`service.py`. Funksjonene her committer aldri (AD-17).
"""

from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime
from typing import Any

from sqlalchemy import ColumnElement, select, update
from sqlalchemy.orm import Session

from app.core import klokke
from app.core.feil import FinnesIkke, Konflikt
from app.oppdrag.models import Oppdrag, TidligereHjelper
from app.oppdrag.felles import KONFLIKT, OVERGANGER, PASSERT, detaljer_url, ikke_utgatt, utgatt

# ---------- status (AD-2) ----------


def _avvis(
    db: Session,
    oppdrag_id: int,
    *,
    na: datetime,
    eier_id: int | None = None,
    bruker_id: int | None = None,
    hjelper_id: int | None = None,
    ikke_passert: bool = False,
) -> Exception:
    """Hvorfor en betinget `UPDATE` endret 0 rader: lesingen etter (AD-2).

    Gir unntaket, som kalleren kaster:
    - `FinnesIkke` når raden mangler, når `eier_id` er gitt og ikke er eieren, eller når
      status ikke er `apen` og `bruker_id` verken er eier eller valgt hjelper (FR-9). En
      303 til detaljer brukeren ikke kan se, ville gitt 404 og latt feilmeldingen ligge.
    - `FinnesIkke` når `hjelper_id` er gitt (handlingen krever at brukeren er valgt hjelper,
      story 3.4) og brukeren verken er valgt hjelper eller, ved Åpen, har gått fra oppdraget
      (en rad i `tidligere_hjelper`). Den som trakk seg eller ble fjernet i en annen fane, får
      altså `Konflikt`, og alle andre 404.
    - `Konflikt(PASSERT)` når `ikke_passert` er sann, status er `apen` og tidspunktet er
      passert regnet fra `na` (FR-8, FR-13).
    - Ellers `Konflikt(KONFLIKT)`: noen har endret raden, eller handlingen er avvist
      (eget oppdrag, interesse finnes fra før), «bare første teller» (UJ-1).
    """
    rad = db.execute(
        select(
            Oppdrag.oppdragsgiver_id, Oppdrag.valgt_hjelper_id, Oppdrag.status, Oppdrag.tidspunkt
        ).where(Oppdrag.id == oppdrag_id)
    ).first()
    if rad is None:
        return FinnesIkke()
    if eier_id is not None and rad.oppdragsgiver_id != eier_id:
        return FinnesIkke()
    if (
        bruker_id is not None
        and rad.status != "apen"
        and bruker_id not in (rad.oppdragsgiver_id, rad.valgt_hjelper_id)
    ):
        return FinnesIkke()
    if hjelper_id is not None and rad.valgt_hjelper_id != hjelper_id:
        if rad.status != "apen" or not _har_gatt(db, oppdrag_id, hjelper_id):
            return FinnesIkke()
    if ikke_passert and rad.status == "apen" and utgatt(rad.tidspunkt, na=na):
        return Konflikt(PASSERT, detaljer_url(oppdrag_id))
    return Konflikt(KONFLIKT, detaljer_url(oppdrag_id))


def endre_status(
    db: Session,
    oppdrag_id: int,
    *,
    fra: str | Iterable[str],
    til: str,
    oppdragsgiver_id: int | None = None,
    ikke_passert: bool = False,
    valgt_hjelper_id: int | None = None,
    valgt_hjelper: int | None = None,
    nullstill_valgt_hjelper: bool = False,
    ekstra_vilkar: ColumnElement[bool] | None = None,
    bruker_id: int | None = None,
) -> None:
    """Endrer status med én betinget `UPDATE` og øker `versjon` (AD-2).

    `WHERE` har `id`, `status IN fra`, eier når `oppdragsgiver_id` er gitt,
    `valgt_hjelper_id = valgt_hjelper` når `valgt_hjelper` er gitt (story 3.4),
    `NOT utgatt(tidspunkt)` når `ikke_passert` er sann, og `ekstra_vilkar` når det er gitt
    (hvem som kan markere utført og når, story 4.1). `bruker_id` er brukeren som handler, og
    går til `_avvis`, så en som ikke er part, får `FinnesIkke` når status ikke er Åpen
    (FR-9). Uten de to er alt som før. Med `valgt_hjelper_id` settes
    hjelperen i samme `UPDATE` (FR-15, story 3.3), og med `nullstill_valgt_hjelper` settes
    den til `NULL` (FR-17, story 3.4). Uten noen av dem røres ikke kolonnen, så et
    avbrudd fra Hjelper valgt beholder hjelperen (FR-7). En overgang som ikke står i
    `OVERGANGER`, og både `valgt_hjelper_id` og `nullstill_valgt_hjelper`, gir `ValueError`.
    Endres ingen rad, avgjør `_avvis`: finnes den ikke, eller har den en annen eier, gir
    det `FinnesIkke`. Uten eier og med `valgt_hjelper` gir en bruker som ikke er part
    (`hjelper_id` i `_avvis`) også `FinnesIkke`. Er den åpen og tidspunktet passert (bare
    med `ikke_passert`), gir det `Konflikt` med «Tidspunktet er passert.» (story 3.1).
    Ellers har noen endret den, og det gir `Konflikt`.
    """
    fra_ = (fra,) if isinstance(fra, str) else tuple(fra)
    if not fra_:
        raise ValueError("endre_status krever minst én fra-status.")
    for status in fra_:
        if (status, til) not in OVERGANGER:
            raise ValueError(f"Ulovlig statusovergang: {status} → {til}")
    if valgt_hjelper_id is not None and nullstill_valgt_hjelper:
        raise ValueError("valgt_hjelper_id og nullstill_valgt_hjelper kan ikke brukes samtidig.")

    na = klokke.na()
    vilkar = [Oppdrag.id == oppdrag_id, Oppdrag.status.in_(fra_)]
    if oppdragsgiver_id is not None:
        vilkar.append(Oppdrag.oppdragsgiver_id == oppdragsgiver_id)
    if valgt_hjelper is not None:
        vilkar.append(Oppdrag.valgt_hjelper_id == valgt_hjelper)
    if ikke_passert:
        vilkar.append(ikke_utgatt(na))
    if ekstra_vilkar is not None:
        vilkar.append(ekstra_vilkar)
    verdier: dict[str, Any] = {"status": til, "versjon": Oppdrag.versjon + 1}
    if valgt_hjelper_id is not None:
        verdier["valgt_hjelper_id"] = valgt_hjelper_id
    if nullstill_valgt_hjelper:
        verdier["valgt_hjelper_id"] = None
    resultat = db.execute(
        update(Oppdrag)
        .where(*vilkar)
        .values(**verdier)
        .execution_options(synchronize_session="fetch")
    )
    if resultat.rowcount == 1:
        return
    raise _avvis(
        db,
        oppdrag_id,
        na=na,
        eier_id=oppdragsgiver_id,
        bruker_id=bruker_id,
        hjelper_id=valgt_hjelper if oppdragsgiver_id is None else None,
        ikke_passert=ikke_passert,
    )


# ---------- fjerne hjelper og trekke seg (FR-12, FR-17, AD-2, AD-3) ----------


def er_fjernet(db: Session, oppdrag_id: int, bruker_id: int) -> bool:
    """Om brukeren er fjernet som valgt hjelper fra oppdraget (FR-12, AD-3, story 3.4).

    `EXISTS` på en rad i `tidligere_hjelper` med `arsak='fjernet'`. Eneste regel for «fjernet»:
    `meld_interesse` avviser da en ny interesse, og detaljene viser «Du er ikke lenger valgt til
    dette oppdraget» (`interessevalg`). Regelen gjelder også om brukeren senere trakk seg.
    """
    return bool(
        db.scalar(
            select(
                select(TidligereHjelper.id)
                .where(
                    TidligereHjelper.oppdrag_id == oppdrag_id,
                    TidligereHjelper.bruker_id == bruker_id,
                    TidligereHjelper.arsak == "fjernet",
                )
                .exists()
            )
        )
    )


def _har_gatt(db: Session, oppdrag_id: int, bruker_id: int) -> bool:
    """Om brukeren har en rad i `tidligere_hjelper` for oppdraget, uansett årsak (`_avvis`)."""
    return bool(
        db.scalar(
            select(
                select(TidligereHjelper.id)
                .where(TidligereHjelper.oppdrag_id == oppdrag_id, TidligereHjelper.bruker_id == bruker_id)
                .exists()
            )
        )
    )
