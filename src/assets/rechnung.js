(function () {
  const STORAGE_KEY = "rechnerei.absender.v1";
  const root = document.getElementById("calc");
  const itemsEl = document.getElementById("items");
  const invoiceEl = document.getElementById("invoice");
  const msg = document.getElementById("msg");
  const $ = (id) => document.getElementById(id);
  const e = R.esc;

  function addItem(desc = "", qty = "1", unit = "Std.", price = "", vat = "19") {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td><input class="i-desc" value="${e(desc)}" placeholder="Leistung"></td>
      <td><input class="i-qty" inputmode="decimal" value="${e(qty)}" style="width:70px"></td>
      <td><input class="i-unit" value="${e(unit)}" style="width:80px"></td>
      <td><input class="i-price" inputmode="decimal" value="${e(price)}" style="width:110px"></td>
      <td class="vat-col"><select class="i-vat" style="width:80px">
        <option value="19"${vat === "19" ? " selected" : ""}>19 %</option>
        <option value="7"${vat === "7" ? " selected" : ""}>7 %</option>
        <option value="0"${vat === "0" ? " selected" : ""}>0 %</option>
      </select></td>
      <td><button type="button" class="del" aria-label="Position entfernen">×</button></td>`;
    tr.querySelector(".del").addEventListener("click", () => {
      tr.remove();
      render();
    });
    itemsEl.appendChild(tr);
  }

  function readItems() {
    return [...itemsEl.querySelectorAll("tr")]
      .map((tr) => ({
        desc: tr.querySelector(".i-desc").value.trim(),
        qty: R.parseNum(tr.querySelector(".i-qty").value),
        unit: tr.querySelector(".i-unit").value.trim(),
        price: R.parseNum(tr.querySelector(".i-price").value),
        vat: Number(tr.querySelector(".i-vat").value),
      }))
      .filter((it) => it.desc || isFinite(it.price));
  }

  function fmtDate(iso) {
    if (!iso) return "";
    const [y, m, d] = iso.split("-");
    return `${d}.${m}.${y}`;
  }

  function round2(n) {
    return Math.round(n * 100) / 100;
  }

  function render() {
    const ku = $("ku").checked;
    document.querySelectorAll(".vat-col").forEach((el) => (el.style.display = ku ? "none" : ""));

    const items = readItems();
    let netto = 0;
    const vatGroups = {};
    const rows = items
      .map((it, i) => {
        const qty = isFinite(it.qty) ? it.qty : 0;
        const price = isFinite(it.price) ? it.price : 0;
        const sum = round2(qty * price);
        netto += sum;
        if (!ku) vatGroups[it.vat] = (vatGroups[it.vat] || 0) + sum;
        return `<tr><td>${i + 1}</td><td>${e(it.desc)}</td><td class="r">${R.num(qty)} ${e(it.unit)}</td>
          <td class="r">${R.eur(price)}</td>${ku ? "" : `<td class="r">${it.vat} %</td>`}<td class="r">${R.eur(sum)}</td></tr>`;
      })
      .join("");

    let totals = "";
    let brutto = netto;
    if (ku) {
      totals = `<tr class="sum"><td>Gesamtbetrag</td><td class="r">${R.eur(netto)}</td></tr>`;
    } else {
      totals = `<tr><td>Summe netto</td><td class="r">${R.eur(netto)}</td></tr>`;
      for (const rate of Object.keys(vatGroups).sort((a, b) => b - a)) {
        const tax = round2((vatGroups[rate] * Number(rate)) / 100);
        brutto += tax;
        totals += `<tr><td>zzgl. ${rate} % USt. auf ${R.eur(vatGroups[rate])}</td><td class="r">${R.eur(tax)}</td></tr>`;
      }
      totals += `<tr class="sum"><td>Gesamtbetrag brutto</td><td class="r">${R.eur(brutto)}</td></tr>`;
    }

    const datum = $("datum").value;
    const ziel = parseInt($("ziel").value, 10);
    let faellig = "";
    if (datum && ziel >= 0) {
      const d = new Date(datum + "T00:00:00");
      d.setDate(d.getDate() + ziel);
      faellig = d.toLocaleDateString("de-DE", { day: "2-digit", month: "2-digit", year: "numeric" });
    }

    const v = (id) => e($(id).value.trim());
    const senderLine = [v("s_name"), v("s_street"), v("s_city")].filter(Boolean).join(" · ");

    invoiceEl.innerHTML = `
      <div class="inv-head">
        <div>
          <div class="sender-line">${senderLine}</div>
          <div>${v("r_name")}<br>${v("r_street")}<br>${v("r_city")}</div>
        </div>
        <div style="text-align:right">
          <strong>${v("s_name")}</strong><br>${v("s_street")}<br>${v("s_city")}<br>${v("s_contact")}
        </div>
      </div>
      <div style="text-align:right">
        Rechnungsnummer: <strong>${v("nr")}</strong><br>
        Rechnungsdatum: ${fmtDate(datum)}<br>
        Leistungsdatum: ${v("leistung")}
      </div>
      <h2>Rechnung</h2>
      <table>
        <thead><tr><th>Pos.</th><th>Beschreibung</th><th class="r">Menge</th><th class="r">Einzelpreis</th>${ku ? "" : '<th class="r">USt.</th>'}<th class="r">Gesamt</th></tr></thead>
        <tbody>${rows}</tbody>
      </table>
      <table class="totals" style="width:auto;margin-left:auto;min-width:300px">${totals}</table>
      ${ku ? "<p>Gemäß § 19 UStG wird keine Umsatzsteuer berechnet.</p>" : ""}
      <p>Bitte überweisen Sie den Betrag von <strong>${R.eur(brutto)}</strong>${faellig ? ` bis zum <strong>${faellig}</strong>` : ""} unter Angabe der Rechnungsnummer auf das unten genannte Konto.</p>
      ${$("notiz").value.trim() ? `<p>${e($("notiz").value.trim()).replace(/\n/g, "<br>")}</p>` : ""}
      <div class="foot">
        ${senderLine}<br>
        ${[
          v("s_tax") && "Steuernummer/USt-IdNr.: " + v("s_tax"),
          v("s_iban") && "IBAN: " + v("s_iban"),
          v("s_bank") && "Bank: " + v("s_bank"),
        ].filter(Boolean).join(" · ")}
      </div>`;
  }

  function save() {
    const data = {};
    root.querySelectorAll("[data-save]").forEach((el) => {
      data[el.id] = el.type === "checkbox" ? el.checked : el.value;
    });
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(data));
      msg.textContent = "Absenderdaten wurden in diesem Browser gespeichert.";
    } catch (err) {
      msg.textContent = "Speichern ist in diesem Browser nicht möglich.";
    }
  }

  function load() {
    try {
      const data = JSON.parse(localStorage.getItem(STORAGE_KEY) || "null");
      if (!data) return;
      for (const [id, value] of Object.entries(data)) {
        const el = $(id);
        if (!el) continue;
        if (el.type === "checkbox") el.checked = !!value;
        else el.value = value;
      }
    } catch (err) {
      /* ignore */
    }
  }

  function clear() {
    try {
      localStorage.removeItem(STORAGE_KEY);
    } catch (err) {
      /* ignore */
    }
    root.querySelectorAll("[data-save]").forEach((el) => {
      if (el.type === "checkbox") el.checked = false;
      else el.value = "";
    });
    msg.textContent = "Gespeicherte Daten wurden gelöscht.";
    render();
  }

  $("datum").value = new Date().toISOString().slice(0, 10);
  $("nr").value = new Date().getFullYear() + "-001";
  addItem("Beratung", "4", "Std.", "75,00");
  addItem();
  load();

  $("add").addEventListener("click", () => {
    addItem();
    render();
  });
  $("print").addEventListener("click", () => window.print());
  $("save").addEventListener("click", save);
  $("clear").addEventListener("click", clear);

  R.onInput(root, render);
})();
