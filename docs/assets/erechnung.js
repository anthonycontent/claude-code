(function () {
  const out = document.getElementById("out");

  function daysUntil(dateStr) {
    const ms = new Date(dateStr + "T00:00:00") - new Date();
    return Math.ceil(ms / 86400000);
  }

  function countdown(dateStr) {
    const d = daysUntil(dateStr);
    if (d <= 0) return "<strong>Diese Pflicht gilt bereits.</strong>";
    return `Das ist in <strong>${d} Tagen</strong>.`;
  }

  const EMPFANG = "<li><strong>Empfangen:</strong> Seit dem 1. Januar 2025 musst du E-Rechnungen von anderen Unternehmen empfangen und aufbewahren können. Ein E-Mail-Postfach reicht dafür aus.</li>";

  function calc() {
    const kunden = R.radio("kunden");
    const ku = R.radio("ku") === "ja";
    const gross = R.radio("umsatz") === "gross";
    const kleinbetrag = R.radio("betrag") === "klein";

    let cls, verdict, details;

    if (kunden === "b2c") {
      cls = "yes";
      verdict = "Du musst keine E-Rechnungen verschicken.";
      details = `<ul><li>Die Pflicht gilt nur für Rechnungen an andere Unternehmen. Privatkunden darfst du weiter Papier- oder PDF-Rechnungen schicken.</li>${EMPFANG}</ul>`;
    } else if (ku) {
      cls = "yes";
      verdict = "Als Kleinunternehmer musst du keine E-Rechnungen verschicken.";
      details = `<ul><li>Kleinunternehmer sind von der Pflicht zum Ausstellen ausgenommen. Du darfst aber freiwillig E-Rechnungen schicken, was manche Geschäftskunden schätzen.</li>${EMPFANG}<li><strong>Achtung:</strong> Wenn du die Kleinunternehmergrenze überschreitest, gilt die Pflicht für dich ab 2028 (bzw. 2027 über 800.000 €). Prüfe deine Grenze mit dem <a href="../kleinunternehmer-rechner/">Kleinunternehmer-Check</a>.</li></ul>`;
    } else if (kleinbetrag) {
      cls = "maybe";
      verdict = "Für Rechnungen bis 250 € gilt die Pflicht nicht.";
      details = `<ul><li>Kleinbetragsrechnungen bis 250 € (brutto) sind dauerhaft ausgenommen.</li><li>Sobald eine Rechnung an ein Unternehmen über 250 € liegt, gilt die Pflicht ab <strong>${gross ? "1. Januar 2027" : "1. Januar 2028"}</strong>. ${countdown(gross ? "2027-01-01" : "2028-01-01")}</li>${EMPFANG}</ul>`;
    } else if (gross) {
      cls = "no";
      verdict = "Pflicht ab 1. Januar 2027";
      details = `<ul><li>Mit mehr als 800.000 € Vorjahresumsatz musst du ab dem <strong>1. Januar 2027</strong> E-Rechnungen (XRechnung oder ZUGFeRD) an inländische Geschäftskunden schicken. ${countdown("2027-01-01")}</li><li>Maßgeblich ist der Umsatz des Jahres 2026. Lag er unter 800.000 €, hast du noch bis Ende 2027 Zeit.</li>${EMPFANG}</ul>`;
    } else {
      cls = "maybe";
      verdict = "Pflicht ab 1. Januar 2028";
      details = `<ul><li>Bis Ende 2027 darfst du noch Papierrechnungen und (mit Zustimmung des Kunden) PDF-Rechnungen schicken.</li><li>Ab dem <strong>1. Januar 2028</strong> musst du an inländische Geschäftskunden E-Rechnungen (XRechnung oder ZUGFeRD) schicken. ${countdown("2028-01-01")}</li><li>Voraussetzung: Dein Umsatz 2026 liegt bei höchstens 800.000 €. Sonst gilt die Pflicht schon ab 2027.</li>${EMPFANG}</ul>`;
    }

    out.innerHTML = `<p class="verdict ${cls}">${verdict}</p>${details}`;
  }

  R.onInput(document.getElementById("calc"), calc);
})();
