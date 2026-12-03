"""Sideramme, filtre, menyvalg på undersider, menykroken og stilark.

UX-DR1, UX-DR2, UX-DR3, UX-DR4, AR-27, AD-3, AD-9, AD-10, NFR-11.
"""

from __future__ import annotations

import re
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from starlette.requests import Request

from app import lag_app
from app.core import domene
from app.core.domene import Menytall
from app.core.render import miljo, render, render_fragment, sidetittel
from app.core.sesjon import Innlogget

ROT = Path(__file__).resolve().parents[2]
CSS = ROT / "app" / "core" / "static" / "css" / "app.css"
DESIGN_MD = (
    ROT
    / "_bmad-output/planning-artifacts/ux-designs/ux-G22-bernardo-kverno-moystad-nguyen-2026-11-07/DESIGN.md"
)


class Sideleser(HTMLParser):
    """Samler elementer, landemerker og første fokuserbare element."""

    def __init__(self) -> None:
        super().__init__()
        self.html_lang: str | None = None
        self.tagger: list[tuple[str, dict]] = []
        self.forste_fokuserbare: tuple[str, dict, str] | None = None
        self._samler_tekst = False
        self._tekst: list[str] = []

    def handle_starttag(self, tag: str, attrs: list) -> None:
        a = dict(attrs)
        self.tagger.append((tag, a))
        if tag == "html":
            self.html_lang = a.get("lang")
        if self.forste_fokuserbare is None and self._fokuserbar(tag, a):
            self.forste_fokuserbare = (tag, a, "")
            self._samler_tekst = True

    def handle_endtag(self, tag: str) -> None:
        if self._samler_tekst and self.forste_fokuserbare and tag == self.forste_fokuserbare[0]:
            t, a, _ = self.forste_fokuserbare
            self.forste_fokuserbare = (t, a, "".join(self._tekst).strip())
            self._samler_tekst = False

    def handle_data(self, data: str) -> None:
        if self._samler_tekst:
            self._tekst.append(data)

    @staticmethod
    def _fokuserbar(tag: str, a: dict) -> bool:
        if "tabindex" in a:
            return int(a["tabindex"]) >= 0
        if tag == "a":
            return "href" in a
        if tag == "input":
            return a.get("type") != "hidden"
        return tag in {"button", "select", "textarea"}


def les_side(html: str) -> Sideleser:
    leser = Sideleser()
    leser.feed(html)
    return leser


def test_sidetittel_monster() -> None:
    assert sidetittel("Logg inn") == "Logg inn – Nabolagshelten"
    assert sidetittel("Registrering", feil=True) == "Feil: Registrering – Nabolagshelten"


def test_logg_inn_har_sideramme(klient: TestClient) -> None:
    """UX-DR2: lang, tittel, landemerker, én h1 og «Hopp til innholdet» først."""
    svar = klient.get("/logg-inn")
    assert svar.status_code == 200
    side = les_side(svar.text)
    assert side.html_lang == "nb"
    assert "<title>Logg inn – Nabolagshelten</title>" in svar.text
    tagger = [t for t, _ in side.tagger]
    assert tagger.count("header") == 1
    assert tagger.count("main") == 1
    assert tagger.count("h1") == 1
    main = next(a for t, a in side.tagger if t == "main")
    assert main.get("tabindex") == "-1"
    assert main.get("id") == "innhold"

    tag, attrs, tekst = side.forste_fokuserbare
    assert (tag, attrs.get("href"), tekst) == ("a", "#innhold", "Hopp til innholdet")


def test_topplinje_uten_innlogging_har_bare_logoen(klient: TestClient) -> None:
    svar = klient.get("/logg-inn")
    topplinje = re.search(r"<header.*?</header>", svar.text, re.S).group(0)
    assert "Nabolagshelten" in topplinje
    assert "<nav" not in svar.text  # ingen meny uten innlogging
    assert "<a " not in topplinje  # ingen lenker til sider som ikke finnes ennå
    assert 'aria-hidden="true"' in topplinje  # logo-ikonet er dekorativt (UX-DR6)


def test_logg_inn_skjema_har_csrf_og_felttyper(klient: TestClient) -> None:
    svar = klient.get("/logg-inn")
    side = les_side(svar.text)
    form = next(a for t, a in side.tagger if t == "form")
    assert form["method"] == "post"
    assert form["action"] == "/logg-inn"
    assert "novalidate" in form
    felt = {a.get("name"): a for t, a in side.tagger if t == "input"}
    assert felt["csrf_token"]["type"] == "hidden" and felt["csrf_token"]["value"]
    assert (felt["epost"]["type"], felt["epost"]["autocomplete"]) == ("email", "email")
    assert (felt["passord"]["type"], felt["passord"]["autocomplete"]) == (
        "password",
        "current-password",
    )
    etiketter = re.findall(r'<label for="(\w+)">([^<]+)</label>', svar.text)
    assert etiketter == [("epost", "E-post"), ("passord", "Passord")]


def test_autoescape_er_pa() -> None:
    from app.core.render import miljo

    assert miljo.autoescape is True
    mal = miljo.from_string("{{ tekst }}")
    assert mal.render(tekst="<script>alert(1)</script>") == "&lt;script&gt;alert(1)&lt;/script&gt;"


# ---------- filtre (AD-9, AD-10) ----------


def test_filteret_tidspunkt(sett_na) -> None:
    """AD-9: `tidspunkt` viser norsk tid med `klokke.na()` som «i dag»."""
    sett_na(datetime(2026, 11, 24, 12, 0, tzinfo=timezone.utc))
    mal = miljo.from_string("{{ t|tidspunkt }}")
    assert mal.render(t=datetime(2026, 11, 25, 6, 0, tzinfo=timezone.utc)) == "I morgen kl. 07:00"
    assert mal.render(t=datetime(2026, 11, 28, 11, 0, tzinfo=timezone.utc)) == "Lørdag 28. nov. kl. 12:00"


@pytest.mark.parametrize(
    ("belop", "forventet"),
    [(None, "Uten betaling"), (1, "1\u00a0kr"), (200, "200\u00a0kr"), (1000, "1\u00a0000\u00a0kr"),
     (10000, "10\u00a0000\u00a0kr")],
)
def test_filteret_kr(belop: int | None, forventet: str) -> None:
    """EXPERIENCE.md § Formater: «1 000 kr» med NBSP som tusenskille og før «kr»."""
    assert miljo.from_string("{{ b|kr }}").render(b=belop) == forventet
    assert domene.kr(belop) == forventet


def test_filtrene_kategori_tekst_og_status_tekst() -> None:
    """AD-10: kategori og status lagres som kode og vises bare med filtrene."""
    mal = miljo.from_string("{{ k|kategori_tekst }} / {{ s|status_tekst }}")
    assert mal.render(k="baerehjelp-flytting", s="hjelper_valgt") == "Bærehjelp/flytting / Hjelper valgt"
    assert [domene.kategori_tekst(kode) for kode, _ in domene.KATEGORIER] == [
        "Snømåking", "Hage", "Bærehjelp/flytting", "Dyrepass", "Teknologihjelp", "Annet",
    ]
    assert [domene.status_tekst(kode) for kode, _ in domene.STATUSER] == [
        "Åpen", "Hjelper valgt", "Utført", "Avbrutt",
    ]
    assert all(kode.isascii() for kode in domene.KATEGORIKODER | domene.STATUSKODER)
    with pytest.raises(ValueError):
        domene.kategori_tekst("Snømåking")
    with pytest.raises(ValueError):
        domene.status_tekst("open")


def test_filtrene_escaper_tekst() -> None:
    """AD-11: filtrene gir vanlig tekst, som autoescape escaper."""
    assert "<" not in miljo.from_string("{{ b|kr }}").render(b=None)


def _request(app, sporring: bytes = b"") -> Request:
    return Request({"type": "http", "method": "GET", "path": "/", "headers": [], "app": app,
                    "query_string": sporring, "state": {}})


def _filterlenke(app, sporring: bytes, mal: str) -> str:
    return miljo.from_string(mal).render(request=_request(app, sporring))


def test_filterlenke_beholder_andre_parametre(app) -> None:
    """AR-27, FR-11: `filterlenke` endrer én parameter og beholder de andre i samme rekkefølge."""
    assert _filterlenke(app, b"postnummer=5006&kategori=hage", "{{ filterlenke(kategori='alle') }}") == (
        "/?postnummer=5006&amp;kategori=alle"
    )
    assert _filterlenke(app, b"", "{{ filterlenke(kategori='hage') }}") == "/?kategori=hage"
    assert _filterlenke(app, b"kategori=hage", "{{ filterlenke(postnummer='5006') }}") == (
        "/?kategori=hage&amp;postnummer=5006"
    )


def test_filterlenke_utelater_none_og_vist_postnummer(app) -> None:
    """AR-27: `None` fjerner parameteren, og `vist_postnummer` følger aldri med."""
    sporring = b"postnummer=5006&kategori=hage&vist_postnummer=0571"
    assert _filterlenke(app, sporring, "{{ filterlenke(postnummer=None) }}") == "/?kategori=hage"
    assert _filterlenke(app, sporring, "{{ filterlenke(kategori=None, postnummer=None) }}") == "/"
    assert "vist_postnummer" not in _filterlenke(app, sporring, "{{ filterlenke() }}")


def test_filterlenke_utelater_ukjente_parametre(app) -> None:
    """AR-27, FR-11: ukjente parametre fra adressen følger ikke med i filterlenkene."""
    sporring = b"utm=x&kategori=hage&postnummer=5006&soppel=" + b"a" * 3000
    html = _filterlenke(app, sporring, "{{ filterlenke(kategori='alle') }}")
    assert html == "/?kategori=alle&amp;postnummer=5006"
    assert "utm" not in html and "soppel" not in html


def test_filterlenke_koder_verdiene(app) -> None:
    """NFR-12: verdier fra adressen kodes i lenken og escapes i HTML."""
    html = _filterlenke(app, b"postnummer=%22%3E%3Cscript%3E", "{{ filterlenke(kategori='hage') }}")
    assert "<script>" not in html and '"' not in html
    assert html == "/?postnummer=%22%3E%3Cscript%3E&amp;kategori=hage"


@pytest.mark.parametrize(
    ("snitt", "antall", "forventet"),
    [(None, 0, "Ingen vurderinger ennå"), (4.3, 7, "4,3 av 5, 7 vurderinger"), (5.0, 1, "5,0 av 5, 1 vurdering"),
     (4.25, 4, "4,3 av 5, 4 vurderinger"), (4.45, 2, "4,5 av 5, 2 vurderinger"), (4, 3, "4,0 av 5, 3 vurderinger"),
     (4.0, 0, "Ingen vurderinger ennå")],
)
def test_filteret_vurdering(snitt: float | None, antall: int, forventet: str) -> None:
    """FR-21, EXPERIENCE.md § Formater: snittet som «4,3 av 5, 7 vurderinger»."""
    erfaring = domene.Erfaring(fullforte=0, per_kategori=(), snitt=snitt, antall_vurderinger=antall)
    assert miljo.from_string("{{ e|vurdering }}").render(e=erfaring) == forventet


@pytest.mark.parametrize(
    ("antall", "forventet"),
    [(0, "Ingen fullførte oppdrag ennå"), (1, "1 fullført oppdrag"), (12, "12 fullførte oppdrag")],
)
def test_filteret_fullforte(antall: int, forventet: str) -> None:
    """FR-21: «Ingen fullførte oppdrag ennå», «1 fullført oppdrag» eller «12 fullførte oppdrag»."""
    assert miljo.from_string("{{ n|fullforte }}").render(n=antall) == forventet


INNLOGGET = Innlogget(bruker_id=1, visningsnavn="Test", postnummer="0571")


def test_feil_i_tittel_uten_feiloppsummering(app) -> None:
    """UX-DR2: `feil_i_tittel=True` gir «Feil: » i tittelen, men ingen feiloppsummering."""
    request = Request({"type": "http", "method": "GET", "path": "/x", "headers": [], "app": app,
                       "query_string": b"", "state": {"innlogget": INNLOGGET, "csrf": "n"}})
    html = render(request, "core/feil.html", tittel="T", aktiv_meny=None, feil_i_tittel=True,
                  overskrift="O").body.decode()
    assert "<title>Feil: T – Nabolagshelten</title>" in html
    assert "feiloppsummering" not in html


def test_underside_gir_aria_current_true(app) -> None:
    """UX-DR3: på en underside får menyvalget `aria-current="true"`, og ingen har `"page"`."""
    request = Request({"type": "http", "method": "GET", "path": "/x", "headers": [], "app": app,
                       "query_string": b"", "state": {"innlogget": INNLOGGET, "csrf": "n"}})
    html = render(request, "core/feil.html", tittel="T", aktiv_meny="profil", underside=True,
                  overskrift="O").body.decode()
    assert 'href="/profil" aria-current="true"' in html
    assert 'aria-current="page"' not in html
    html = render(request, "core/feil.html", tittel="T", aktiv_meny="profil", overskrift="O").body.decode()
    assert 'href="/profil" aria-current="page"' in html


def test_meldinger_er_fjerde_menyvalg_og_uten_tall_pa_feilsider(app) -> None:
    """FR-29, NFR-11, UX-DR3 (story 7.1): Oppdrag · Mine oppdrag · Meldinger · Profil i begge menyene, med
    snakkeboble i bunnmenyen. «Meldinger» har `aria-current="page"` på lista og `"true"` på en samtale
    (underside), og ingen tall eller skjult tekst med `med_menytall=False`."""
    from app.core.render import MENYVALG

    assert MENYVALG == (None, "oppdrag", "mine_oppdrag", "meldinger", "profil")
    request = Request({"type": "http", "method": "GET", "path": "/x", "headers": [], "app": app,
                       "query_string": b"", "state": {"innlogget": INNLOGGET, "csrf": "n"}})
    html = render(request, "core/feil.html", tittel="T", aktiv_meny="meldinger", med_menytall=False,
                  overskrift="O").body.decode()
    for variant in ("topp", "bunn"):
        nav = re.search(rf'<nav class="meny meny--{variant}" aria-label="Hovedmeny">(.*?)</nav>', html, re.S)
        assert re.findall(r'href="([^"]+)"', nav.group(1)) == ["/", "/mine-oppdrag", "/meldinger", "/profil"]
        meldinger = re.search(r'<a class="meny__valg" href="/meldinger"[^>]*>(.*?)</a>', nav.group(1), re.S)
        assert "<span>Meldinger</span>" in meldinger.group(1)
        assert "menytall" not in meldinger.group(1) and "skjult-tekst" not in meldinger.group(1)
        assert ("meny__ikon" in meldinger.group(1)) is (variant == "bunn")
    assert html.count('href="/meldinger" aria-current="page"') == 2
    html = render(request, "core/feil.html", tittel="T", aktiv_meny="meldinger", underside=True,
                  med_menytall=False, overskrift="O").body.decode()
    assert html.count('href="/meldinger" aria-current="true"') == 2


def test_stilarket_har_fire_valg_i_bunnmenyen_og_meldingene() -> None:
    """DESIGN.md § bottom-nav, § samtale-rad og § melding (story 7.1): fire like brede kolonner,
    miniatyren 72 × 72 px med `object-fit: cover`, egne meldinger med stripe til venstre, og linjeskift
    beholdt med `pre-line`."""
    css = (Path(__file__).resolve().parents[2] / "app/core/static/css/app.css").read_text(encoding="utf-8")
    assert "grid-template-columns: repeat(4, minmax(0, 1fr));" in css
    assert "repeat(3, minmax(0, 1fr))" not in css.split(".meny--bunn .meny__liste", 1)[1].split("}", 1)[0]
    for regel in ("width: 4.5rem;", "height: 4.5rem;", "object-fit: cover;",
                  "border-left: 4px solid var(--color-primary);", "white-space: pre-line;"):
        assert regel in css, regel


# ---------- menykroken (NFR-11, AD-3, spinen § Rendring) ----------


class Kroken:
    """Spion for menykroken: gir `Menytall(antall, uleste)` og noterer hvert kall."""

    def __init__(self, antall: int, uleste: int = 0) -> None:
        self.antall = antall
        self.uleste = uleste
        self.kall: list[tuple[object, int]] = []

    def __call__(self, db, bruker_id: int) -> Menytall:
        self.kall.append((db, bruker_id))
        return Menytall(mine_oppdrag=self.antall, meldinger=self.uleste)


@pytest.fixture
def spion_app(sesjonsfabrikk):
    kroken = Kroken(2)
    app = lag_app(menykrok=kroken)
    app.state.sesjonsfabrikk = sesjonsfabrikk
    return app, kroken


def _side(app, state: dict, **kw) -> str:
    request = Request({"type": "http", "method": "GET", "path": "/x", "headers": [], "app": app,
                       "query_string": b"", "state": state})
    return render(request, "core/feil.html", tittel="T", aktiv_meny=None, overskrift="O", **kw).body.decode()


def test_kroken_gir_tallet_i_begge_menyene(spion_app) -> None:
    """NFR-11, UX-DR3: tallet (aria-hidden) og den skjulte teksten ved «Mine oppdrag»."""
    app, kroken = spion_app
    html = _side(app, {"innlogget": INNLOGGET, "csrf": "n"})
    assert html.count('<span class="menytall" aria-hidden="true">2</span>') == 2
    assert html.count('<span class="skjult-tekst">, 2 trenger handling</span>') == 2
    assert [bruker_id for _, bruker_id in kroken.kall] == [1]  # én telling per side
    assert "uleste" not in html  # ingen uleste: intet tall ved «Meldinger»


def _menyvalg(html: str, variant: str, href: str) -> str:
    nav = re.search(rf'<nav class="meny meny--{variant}" aria-label="Hovedmeny">(.*?)</nav>', html, re.S)
    return re.search(rf'<a class="meny__valg" href="{href}"[^>]*>(.*?)</a>', nav.group(1), re.S).group(1)


def test_kroken_gir_uleste_ved_meldinger_i_begge_menyene(sesjonsfabrikk) -> None:
    """FR-29, NFR-11, UX-DR3 (story 7.2): tallet for uleste (aria-hidden) og «, 2 uleste» ved
    «Meldinger» i topp- og bunnmenyen, og tallet ved «Mine oppdrag» uendret ved siden av."""
    kroken = Kroken(3, uleste=2)
    app = lag_app(menykrok=kroken)
    app.state.sesjonsfabrikk = sesjonsfabrikk
    html = _side(app, {"innlogget": INNLOGGET, "csrf": "n"})
    for variant in ("topp", "bunn"):
        meldinger = _menyvalg(html, variant, "/meldinger")
        assert '<span class="menytall" aria-hidden="true">2</span>' in meldinger
        assert '<span class="skjult-tekst">, 2 uleste</span>' in meldinger
        assert "trenger handling" not in meldinger
        mine = _menyvalg(html, variant, "/mine-oppdrag")
        assert '<span class="menytall" aria-hidden="true">3</span>' in mine and "uleste" not in mine
    assert len(kroken.kall) == 1


def test_bare_uleste_gir_tall_bare_ved_meldinger(sesjonsfabrikk) -> None:
    """Story 7.2: 0 trenger handling og 1 ulest gir tallet bare ved «Meldinger»."""
    app = lag_app(menykrok=Kroken(0, uleste=1))
    app.state.sesjonsfabrikk = sesjonsfabrikk
    html = _side(app, {"innlogget": INNLOGGET, "csrf": "n"})
    assert html.count('class="menytall"') == 2 and html.count(", 1 ulest<") == 2
    assert "menytall" not in _menyvalg(html, "topp", "/mine-oppdrag")


def test_kroken_bruker_foresporselens_sesjon(spion_app) -> None:
    """AD-3: med `request.state.db` (fra `hent_db`) får kroken den sesjonen, ikke en ny."""
    app, kroken = spion_app
    sesjon = object()
    _side(app, {"innlogget": INNLOGGET, "csrf": "n", "db": sesjon})
    assert kroken.kall == [(sesjon, 1)]


def test_kroken_far_egen_sesjon_uten_rutesesjon(spion_app) -> None:
    """Uten `request.state.db` åpner `render` en kort sesjon fra `sesjonsfabrikk`."""
    from sqlalchemy.orm import Session

    app, kroken = spion_app
    _side(app, {"innlogget": INNLOGGET, "csrf": "n"})
    assert isinstance(kroken.kall[0][0], Session)


def test_kroken_kalles_ikke_uten_innlogging_feilside_eller_fragment(spion_app) -> None:
    """Spinen § Rendring: bare når noen er innlogget, aldri med `med_menytall=False` eller i fragmenter."""
    app, kroken = spion_app
    html = _side(app, {"csrf": "n"})
    assert "menytall" not in html
    html = _side(app, {"innlogget": INNLOGGET, "csrf": "n"}, med_menytall=False)
    assert "menytall" not in html and "trenger handling" not in html and "uleste" not in html
    request = Request({"type": "http", "method": "GET", "path": "/x", "headers": [], "app": app,
                       "query_string": b"", "state": {"innlogget": INNLOGGET, "csrf": "n"}})
    render_fragment(request, "core/logg_inn_igjen_fragment.html", innlogging_url="/logg-inn")
    assert kroken.kall == []


def test_tallet_0_gir_verken_tall_eller_skjult_tekst(sesjonsfabrikk) -> None:
    app = lag_app(menykrok=lambda db, bruker_id: Menytall(mine_oppdrag=0, meldinger=0))
    app.state.sesjonsfabrikk = sesjonsfabrikk
    html = _side(app, {"innlogget": INNLOGGET, "csrf": "n"})
    assert "menytall" not in html and "trenger handling" not in html and "uleste" not in html


def test_handlingsmerke_har_skjult_tekst_og_pilikon() -> None:
    """UX-DR10: «Må gjøres: » foran og «.» etter, skjult for øyet; ikonet er dekorativt."""
    html = miljo.from_string(
        '{% import "core/makroer.html" as m %}{{ m.handlingsmerke("Tidspunktet er passert") }}'
    ).render()
    assert (
        '<span><span class="skjult-tekst">Må gjøres: </span>Tidspunktet er passert'
        '<span class="skjult-tekst">.</span></span>'
    ) in html
    assert '<span class="handlingsmerke">' in html
    assert 'aria-hidden="true" focusable="false"' in html


def test_handlingsmerke_med_annen_skjult_tekst_foran() -> None:
    """UX-DR34, UX-DR35 (story 7.2): «Ulest: » foran «2 nye meldinger», og ingen skjult tekst foran «Ny»."""
    html = miljo.from_string(
        '{% import "core/makroer.html" as m %}{{ m.handlingsmerke("2 nye meldinger", skjult_foran="Ulest: ") }}'
    ).render()
    assert '<span><span class="skjult-tekst">Ulest: </span>2 nye meldinger<span class="skjult-tekst">.</span></span>' in html
    html = miljo.from_string('{% import "core/makroer.html" as m %}{{ m.handlingsmerke("Ny", skjult_foran="") }}').render()
    assert '<span>Ny<span class="skjult-tekst">.</span></span>' in html and "Må gjøres" not in html


def test_feiloppsummeringen_lenker_gruppefeil_til_forste_felt() -> None:
    """UX-DR12: `meldinger(lenker=...)` sender lenken for «nar» til «dato»."""
    mal = miljo.from_string(
        '{% import "core/makroer.html" as m with context %}{{ m.meldinger(lenker={"nar": "dato"}) }}'
    )
    html = mal.render(feil=[("nar", "Velg et nytt tidspunkt fram i tid"), ("tittel", "Skriv en tittel.")],
                      kvittering=None, fokusmal="feiloppsummering")
    assert '<a href="#dato">Velg et nytt tidspunkt fram i tid</a>' in html
    assert '<a href="#tittel">Skriv en tittel.</a>' in html


# ---------- stilark ----------


def _frontmatter_blokk(navn: str) -> dict[str, str]:
    """Leser en enkel `navn:`-blokk (nøkkel: verdi) fra frontmatter i DESIGN.md."""
    tekst = DESIGN_MD.read_text(encoding="utf-8").split("---")[1]
    blokk = re.search(rf"^{navn}:\n((?:[ ]{{2}}.*\n|\s*#.*\n)+)", tekst, re.M).group(1)
    verdier = {}
    for linje in blokk.splitlines():
        treff = re.match(r"\s+'?([\w-]+)'?:\s*(?:'([^']*)'|([^#\s]+))", linje)
        if treff:
            verdier[treff.group(1)] = treff.group(2) if treff.group(2) is not None else treff.group(3)
    return verdier


def test_stilarket_har_alle_fargetokenene_fra_design_md() -> None:
    """UX-DR1: hver farge i DESIGN.md er en CSS-variabel med samme verdi."""
    css = CSS.read_text(encoding="utf-8").lower()
    farger = _frontmatter_blokk("colors")
    assert len(farger) >= 37  # alle fargene i DESIGN.md per 2026-11-08
    for navn, verdi in farger.items():
        assert f"--color-{navn}: {verdi.lower()};" in css, f"--color-{navn} mangler eller er feil"


def test_stilarket_har_hjorner_og_avstander_fra_design_md() -> None:
    css = CSS.read_text(encoding="utf-8")
    for navn in _frontmatter_blokk("rounded"):
        assert f"--rounded-{navn}:" in css
    for navn in _frontmatter_blokk("spacing"):
        assert f"--spacing-{navn}:" in css


def test_stilarket_har_lyst_tema_systemskrifter_og_fokusring() -> None:
    """UX-DR1 og UX-DR4."""
    css = CSS.read_text(encoding="utf-8")
    assert "color-scheme: light;" in css
    assert "prefers-color-scheme" not in css
    assert "ui-rounded" in css and "system-ui" in css
    assert "@font-face" not in css and "fonts.googleapis" not in css
    assert "--focus-width: 3px;" in css and "--focus-offset: 3px;" in css
    assert "outline: var(--focus-width) solid var(--color-focus);" in css
    assert '[tabindex="-1"]:not(main):focus {' in css  # ring også ved trykk (UX-DR4)
    assert 'main[tabindex="-1"]:focus-visible {' in css  # main bare ved tastatur
    assert "@media (forced-colors: active)" in css
    assert "outline: none" not in css and "outline:none" not in css
    for forbudt in ("#fff;", "#ffffff", "#000;", "#000000"):
        assert forbudt not in css.lower()


def test_stilarket_har_listerad_handlingsmerke_og_menytall() -> None:
    """UX-DR9, UX-DR10, NFR-7: lenkeraden, merket og tallet etter DESIGN.md.

    Merket brytes uten line-clamp og ellipse, og i forced-colors får merket og tallet kant.
    `.oppdragsliste` fra 2.1 er fjernet.
    """
    css = CSS.read_text(encoding="utf-8")
    assert ".oppdragsliste" not in css
    for klasse in (".listerad__hoved {", ".listerad__lenke::after {", ".handlingsmerke {", ".menytall {"):
        assert klasse in css, klasse
    assert not re.search(r"line-clamp\s*:", css) and "text-overflow: ellipsis" not in css
    tvungne = re.findall(r"@media \(forced-colors: active\) \{(.*?)\n\}", css, re.S)
    assert any(".handlingsmerke" in blokk and ".menytall" in blokk and "border:" in blokk for blokk in tvungne)


def test_stilarket_bruker_rem_for_tekst() -> None:
    css = CSS.read_text(encoding="utf-8")
    assert "--text-body: 1.125rem;" in css
    assert not re.search(r"font-size:\s*\d+px", css)


# ---------- story 2.5: feilmelding, dialog og fokus ----------


def test_fokusmal_rekkefolge() -> None:
    """UX-DR27: feiloppsummering > feilmelding > kvittering > sidens eget mål."""
    from app.core.render import fokusmal

    assert fokusmal(feil=True, kvittering=True, fokus="x", feilmelding=True) == "feiloppsummering"
    assert fokusmal(feil=False, kvittering=True, fokus="x", feilmelding=True) == "feilmelding"
    assert fokusmal(feil=False, kvittering=True, fokus="x", feilmelding=False) == "kvittering"
    assert fokusmal(feil=False, kvittering=False, fokus="x") == "x"


def test_feilmeldingen_har_last_siden_pa_nytt() -> None:
    """§4.0, UX-DR22: `melding--feil` med teksten og lenken til siden selv (button-secondary)."""
    mal = miljo.from_string('{% import "core/makroer.html" as m with context %}{{ m.meldinger() }}')
    html = mal.render(feil=[], kvittering=None, feilmelding="Oppdraget er endret. Last siden på nytt.",
                      fokusmal="feilmelding", gjeldende_url="/oppdrag/7")
    assert '<div class="melding melding--feil" id="feilmelding" tabindex="-1" autofocus>' in html
    assert "<span>Oppdraget er endret. Last siden på nytt.</span>" in html
    assert '<a class="knapp knapp--sekundar melding__knapp" href="/oppdrag/7">Last siden på nytt</a>' in html
    assert "role=" not in html


def test_feilmeldingen_om_passert_tidspunkt_har_ikke_last_siden_pa_nytt() -> None:
    """FR-13, story 3.1: «Tidspunktet er passert.» står som feilmelding i fokus, uten «Last siden på nytt»."""
    mal = miljo.from_string('{% import "core/makroer.html" as m with context %}{{ m.meldinger() }}')
    html = mal.render(feil=[], kvittering=None, feilmelding="Tidspunktet er passert.",
                      fokusmal="feilmelding", gjeldende_url="/oppdrag/7")
    assert '<div class="melding melding--feil" id="feilmelding" tabindex="-1" autofocus>' in html
    assert "<span>Tidspunktet er passert.</span>" in html
    assert "Last siden på nytt" not in html


def test_bekreft_dialog_makroen() -> None:
    """NFR-8, UX-DR18: navn fra spørsmålet, beskrivelse, CSRF, skjulte felt, primær- og angreknapp."""
    mal = miljo.from_string(
        '{% import "core/makroer.html" as m with context %}'
        '{{ m.bekreft_dialog("d1", sporsmal, "Det kan ikke angres.", "/oppdrag/1/avbryt", '
        '"Ja, avbryt oppdraget", "Behold oppdraget", skjulte={"fra": "mine"}) }}'
    )
    html = mal.render(csrf_token="nokkel", sporsmal="Avbryte «<b>x</b>»?")
    assert '<dialog class="dialog" id="d1" aria-labelledby="d1-sporsmal" aria-describedby="d1-forklaring">' in html
    assert '<h2 class="dialog__sporsmal" id="d1-sporsmal" tabindex="-1">Avbryte «&lt;b&gt;x&lt;/b&gt;»?</h2>' in html
    assert '<form method="post" action="/oppdrag/1/avbryt">' in html
    assert '<input type="hidden" name="csrf_token" value="nokkel">' in html
    assert '<input type="hidden" name="fra" value="mine">' in html
    assert '<button class="knapp knapp--primar" type="submit">Ja, avbryt oppdraget</button>' in html
    assert '<button class="tekstknapp" type="button" data-lukk-dialog>Behold oppdraget</button>' in html
    assert "<a " not in html


def test_stilarket_har_dialog_og_snarveier() -> None:
    """UX-DR18, NFR-6: dialogen etter DESIGN.md § dialog, og snarveiene under en skillelinje."""
    css = CSS.read_text(encoding="utf-8")
    dialog = re.search(r"\n\.dialog \{(.*?)\n\}", css, re.S).group(1)
    for regel in ("max-width: 480px;", "width: calc(100% - 32px);", "max-height: calc(100dvh - 32px);",
                  "overflow-y: auto;", "box-shadow: var(--shadow-dialog);", "border-radius: var(--rounded-xl);"):
        assert regel in dialog, regel
    assert ".dialog::backdrop {\n  background: rgba(47, 48, 45, .55);" in css
    handlinger = re.search(r"\n\.listerad__handlinger \{(.*?)\n\}", css, re.S).group(1)
    assert "border-top: 1px solid var(--color-border);" in handlinger and "flex-wrap: wrap;" in handlinger
    tvungne = re.findall(r"@media \(forced-colors: active\) \{(.*?)\n\}", css, re.S)
    assert any(".dialog" in blokk and "border:" in blokk for blokk in tvungne)
