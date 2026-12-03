(function () {
  const VORJAHR_GRENZE = 25000;
  const LAUFEND_GRENZE = 100000;
  const out = document.getElementById("out");
  const jahrSel = document.getElementById("jahr");

  const now = new Date().getFullYear();
  for (const y of [now - 1, now, now + 1]) {
    if (y < 2025) continue;
    const o = document.createElement("option");
    o.value = y;
    o.textContent = y;
    if (y === now) o.selected = true;
    jahrSel.appendChild(o);
  }

  function bar(value, limit) {
    const pct = Math.min(100, (value / limit) * 100);
    const color = pct >= 100 ? "#a33a1f" : pct >= 80 ? "#c98a00" : "#1f6f4a";
    return `<div style="background:#fff;border-radius:6px;height:12px;overflow:hidden;margin:6px 0 2px">
      <div style="width:${pct}%;height:100%;background:${color}"></div></div>
      <div class="label">${R.eur(value)} von ${R.eur(limit)} (${Math.round((value / limit) * 100)} %)</div>`;
  }

  function calc() {
    const jahr = Number(jahrSel.value);
    const gruendung = R.radio("gruendung") === "ja";
    document.getElementById("vorjahr-box").style.display = gruendung ? "none" : "";
    const vorjahr = gruendung ? 0 : R.val("vorjahr");
    const aktuell = R.val("aktuell");

    if (!isFinite(vorjahr) || !isFinite(aktuell) || vorjahr < 0 || aktuell < 0) {
      out.innerHTML = "<p>Bitte gib gültige Umsätze ein.</p>";
      return;
    }

    let verdict, cls, text, bars;
    const limitAktuell = gruendung ? VORJAHR_GRENZE : LAUFEND_GRENZE;

    if (!gruendung && vorjahr > VORJAHR_GRENZE) {
      cls = "no";
      verdict = `Nein, ${jahr} bist du kein Kleinunternehmer.`;
      text = `Dein Umsatz ${jahr - 1} lag mit ${R.eur(vorjahr)} über der Grenze von ${R.eur(VORJAHR_GRENZE)}. Damit musst du für das ganze Jahr ${jahr} Umsatzsteuer auf deine Rechnungen schreiben, egal wie hoch dein Umsatz ${jahr} ist.`;
      bars = `<p><strong>Vorjahr ${jahr - 1}</strong></p>${bar(vorjahr, VORJAHR_GRENZE)}`;
    } else if (aktuell > limitAktuell) {
      cls = "no";
      verdict = `Achtung: Die Regelung endet ${jahr} mitten im Jahr.`;
      text = `Mit ${R.eur(aktuell)} überschreitest du die Grenze von ${R.eur(limitAktuell)}${gruendung ? " für das Gründungsjahr" : ""}. Die Kleinunternehmerregelung endet <strong>sofort mit dem Umsatz, durch den die Grenze überschritten wird</strong>. Ab dieser Rechnung musst du Umsatzsteuer ausweisen. Plane das rechtzeitig ein und sprich am besten mit einem Steuerberater.`;
      bars = `<p><strong>Umsatz ${jahr}</strong></p>${bar(aktuell, limitAktuell)}`;
    } else {
      const rest = limitAktuell - aktuell;
      const knapp = aktuell / limitAktuell >= 0.8;
      cls = knapp ? "maybe" : "yes";
      verdict = knapp ? `Ja, aber es wird knapp.` : `Ja, ${jahr} bist du Kleinunternehmer.`;
      text = `Du kannst ${jahr} noch <strong>${R.eur(rest)}</strong> Umsatz machen, bevor die Grenze von ${R.eur(limitAktuell)} erreicht ist.`;
      bars = gruendung ? "" : `<p><strong>Vorjahr ${jahr - 1}</strong></p>${bar(vorjahr, VORJAHR_GRENZE)}`;
      bars += `<p><strong>Umsatz ${jahr}</strong></p>${bar(aktuell, limitAktuell)}`;
    }

    // Ausblick auf das Folgejahr
    let next = "";
    if (aktuell > VORJAHR_GRENZE) {
      next = `<div class="note"><strong>Ausblick ${jahr + 1}:</strong> Weil dein Umsatz ${jahr} über ${R.eur(VORJAHR_GRENZE)} liegt, bist du ${jahr + 1} <strong>kein Kleinunternehmer mehr</strong>. Ab 1. Januar ${jahr + 1} musst du Umsatzsteuer berechnen und Voranmeldungen abgeben. Tipp: Prüfe, ob du deine Preise netto + Umsatzsteuer anpassen kannst.</div>`;
    } else {
      next = `<div class="note"><strong>Ausblick ${jahr + 1}:</strong> Bleibst du ${jahr} bei höchstens ${R.eur(VORJAHR_GRENZE)}, kannst du ${jahr + 1} weiter Kleinunternehmer sein (sofern du ${jahr + 1} unter ${R.eur(LAUFEND_GRENZE)} bleibst).</div>`;
    }

    out.innerHTML = `<p class="verdict ${cls}">${verdict}</p><p>${text}</p>${bars}${next}`;
  }

  R.onInput(document.getElementById("calc"), calc);
})();
