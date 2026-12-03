(() => {
  const kontroll = document.querySelector("[data-ki-url]");
  if (!kontroll) return;

  const skjema = kontroll.closest("form");
  const beskrivelse = skjema.elements.beskrivelse;
  const knapp = kontroll.querySelector("button");
  const terskel = document.getElementById("ki-terskel");
  const status = document.getElementById("ki-status");
  const beholdere = new Map(
    [...skjema.querySelectorAll("[data-ki-beholder]")].map((node) => [node.dataset.kiBeholder, node]),
  );
  const minimum = Number(kontroll.dataset.kiMinimum);
  const maksimum = Number(beskrivelse.dataset.maks);
  const knappetekst = knapp.textContent;
  const ventetekst = "Lager forslag …";
  let venter = false;

  function oppdaterKnapp() {
    const lengde = [...beskrivelse.value.replaceAll("\x00", "").normalize("NFC").trim()].length;
    terskel.hidden = lengde >= minimum;
    knapp.disabled = lengde < minimum || lengde > maksimum;
    knapp.setAttribute("aria-disabled", String(venter || knapp.disabled));
  }

  function visMelding(melding) {
    const varsel = document.createElement("p");
    varsel.className = "melding melding--feil";
    varsel.setAttribute("role", "alert");
    varsel.textContent = melding;
    beholdere.get("beskrivelse").replaceChildren(varsel);
  }

  knapp.addEventListener("click", async () => {
    if (venter || knapp.disabled) return;
    const data = new FormData();
    data.set("csrf_token", skjema.elements.csrf_token.value);
    data.set("beskrivelse", beskrivelse.value);
    knapp.focus();
    venter = true;
    oppdaterKnapp();
    knapp.textContent = ventetekst;
    status.classList.add("skjult-tekst");
    status.textContent = ventetekst;
    for (const beholder of beholdere.values()) beholder.replaceChildren();

    try {
      const svar = await fetch(kontroll.dataset.kiUrl, {
        method: "POST",
        headers: { "X-Fragment": "1" },
        body: data,
        signal: AbortSignal.timeout(15_000),
      });
      if (!svar.ok && svar.status !== 401) throw new Error();

      const fragment = new DOMParser().parseFromString(await svar.text(), "text/html");
      const forslag = fragment.querySelectorAll("[data-ki-felt]");
      status.textContent = "";
      if (forslag.length) {
        for (const boks of forslag) beholdere.get(boks.dataset.kiFelt).append(boks);
        status.textContent = "Forslagene er klare.";
      } else if (svar.status === 401) {
        const melding = fragment.querySelector(".melding");
        melding.setAttribute("role", "alert");
        const lenke = melding.querySelector("a");
        const innlogging = new URL(lenke.getAttribute("href"), window.location.origin);
        innlogging.searchParams.set("neste", new URL(skjema.action).pathname);
        lenke.href = innlogging.pathname + innlogging.search;
        beholdere.get("beskrivelse").append(melding);
      } else {
        const melding = fragment.querySelector('[role="alert"]');
        visMelding(melding.textContent);
      }
    } catch {
      status.textContent = "";
      visMelding("Vi fikk ikke laget forslag akkurat nå. Du kan fylle inn selv.");
    } finally {
      venter = false;
      knapp.textContent = knappetekst;
      status.classList.remove("skjult-tekst");
      oppdaterKnapp();
    }
  });

  skjema.addEventListener("click", (hendelse) => {
    const valg = hendelse.target.closest("[data-ki-bruk], [data-ki-avvis]");
    if (!valg) return;

    const boks = valg.closest("[data-ki-felt]");
    const verdi = boks.querySelector(".ki-forslag__verdi");
    const felt = boks.dataset.kiFelt;
    const bruk = valg.hasAttribute("data-ki-bruk");
    let fokus;
    if (felt === "kategori") {
      const foreslatt = document.getElementById("kategori-" + verdi.dataset.kode);
      fokus = bruk ? foreslatt : skjema.querySelector('[name="kategori"]:checked') || foreslatt;
      if (bruk) foreslatt.checked = true;
    } else {
      fokus = skjema.elements[felt];
      if (bruk) fokus.value = verdi.textContent;
    }
    if (bruk) {
      fokus.dispatchEvent(new Event("input", { bubbles: true }));
      fokus.dispatchEvent(new Event("change", { bubbles: true }));
    }
    boks.remove();
    fokus.focus();
  });

  beskrivelse.addEventListener("input", oppdaterKnapp);
  oppdaterKnapp();
  kontroll.hidden = false;
})();
