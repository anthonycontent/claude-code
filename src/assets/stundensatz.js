(function () {
  const out = document.getElementById("out");

  function calc() {
    const netto = R.val("netto");
    const kosten = R.val("kosten");
    const vers = R.val("vers");
    const steuer = R.val("steuer") / 100;
    const urlaub = R.val("urlaub");
    const krank = R.val("krank");
    const feiertage = R.val("feiertage");
    const stunden = R.val("stunden");
    const quote = R.val("quote") / 100;

    const values = [netto, kosten, vers, steuer, urlaub, krank, feiertage, stunden, quote];
    if (values.some((v) => !isFinite(v) || v < 0) || steuer >= 1 || quote <= 0) {
      out.innerHTML = "<p>Bitte gib in allen Feldern gültige Zahlen ein.</p>";
      return;
    }

    const nettoJahr = netto * 12;
    const versJahr = vers * 12;
    const kostenJahr = kosten * 12;
    // Gewinn P so, dass P - Steuer(P - Versicherung) - Versicherung = Wunsch-Netto.
    // Versicherungsbeiträge werden vereinfacht als voll abzugsfähig angenommen.
    const gewinn = nettoJahr / (1 - steuer) + versJahr;
    const steuerJahr = (gewinn - versJahr) * steuer;
    const umsatz = gewinn + kostenJahr;

    const tage = 52 * 5 - urlaub - krank - feiertage;
    const abrechenbar = tage * stunden * quote;
    if (tage <= 0 || abrechenbar <= 0) {
      out.innerHTML = "<p>Mit diesen Angaben bleiben keine Arbeitstage übrig.</p>";
      return;
    }

    const satz = umsatz / abrechenbar;
    const tagessatz = satz * stunden;

    out.innerHTML = `
      <div class="label">Dein Mindest-Stundensatz (netto)</div>
      <div class="big">${R.eur(satz)}</div>
      <div class="label">${R.eur(satz * 1.19)} inkl. 19 % USt · Tagessatz (${R.num(stunden)} Std.): ${R.eur(tagessatz)} netto</div>
      <table>
        <tr><td>Benötigter Jahresumsatz (netto)</td><td class="num">${R.eur(umsatz)}</td></tr>
        <tr><td>davon Betriebskosten</td><td class="num">${R.eur(kostenJahr)}</td></tr>
        <tr><td>davon Kranken- &amp; Rentenversicherung</td><td class="num">${R.eur(versJahr)}</td></tr>
        <tr><td>davon Einkommensteuer (geschätzt)</td><td class="num">${R.eur(steuerJahr)}</td></tr>
        <tr><td>davon dein Netto</td><td class="num">${R.eur(nettoJahr)}</td></tr>
        <tr><td>Arbeitstage pro Jahr</td><td class="num">${R.num(tage)}</td></tr>
        <tr><td>Abrechenbare Stunden pro Jahr</td><td class="num">${R.num(Math.round(abrechenbar))}</td></tr>
        <tr><td>Monatsumsatz, den du brauchst</td><td class="num">${R.eur(umsatz / 12)}</td></tr>
      </table>`;
  }

  R.onInput(document.getElementById("calc"), calc);
})();
