(function () {
  const out = document.getElementById("out");

  function calc() {
    const satzWahl = R.radio("satz");
    document.getElementById("eigen-box").style.display = satzWahl === "eigen" ? "" : "none";
    const satz = (satzWahl === "eigen" ? R.val("eigen") : Number(satzWahl)) / 100;
    const betrag = R.val("betrag");
    const art = R.radio("art");

    if (!isFinite(betrag) || !isFinite(satz) || satz < 0) {
      out.innerHTML = "<p>Bitte gib einen gültigen Betrag ein.</p>";
      return;
    }

    let netto, brutto;
    if (art === "netto") {
      netto = betrag;
      brutto = Math.round(betrag * (1 + satz) * 100) / 100;
    } else {
      brutto = betrag;
      netto = Math.round((betrag / (1 + satz)) * 100) / 100;
    }
    const steuer = Math.round((brutto - netto) * 100) / 100;
    const pct = R.num(satz * 100);

    out.innerHTML = `
      <div class="label">${art === "netto" ? "Bruttobetrag" : "Nettobetrag"}</div>
      <div class="big">${R.eur(art === "netto" ? brutto : netto)}</div>
      <table>
        <tr><td>Nettobetrag</td><td class="num">${R.eur(netto)}</td></tr>
        <tr><td>+ Mehrwertsteuer (${pct} %)</td><td class="num">${R.eur(steuer)}</td></tr>
        <tr><td>= Bruttobetrag</td><td class="num">${R.eur(brutto)}</td></tr>
      </table>`;
  }

  R.onInput(document.getElementById("calc"), calc);
})();
