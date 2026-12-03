// Shared helpers for all calculators. Everything runs locally in the browser.
(function () {
  const eur = new Intl.NumberFormat("de-DE", { style: "currency", currency: "EUR" });
  const num = new Intl.NumberFormat("de-DE", { maximumFractionDigits: 2 });

  // Accepts "1.234,56", "1234,56", "1234.56" and "1 234".
  function parseNum(value) {
    if (typeof value === "number") return value;
    let s = String(value || "").trim().replace(/\s|€|%/g, "");
    if (!s) return NaN;
    if (s.includes(",")) {
      s = s.replace(/\./g, "").replace(",", ".");
    } else if (/^\d{1,3}(\.\d{3})+$/.test(s)) {
      s = s.replace(/\./g, "");
    }
    return Number(s);
  }

  function val(id) {
    const el = document.getElementById(id);
    return el ? parseNum(el.value) : NaN;
  }

  function radio(name) {
    const el = document.querySelector(`input[name="${name}"]:checked`);
    return el ? el.value : null;
  }

  function onInput(root, fn) {
    root.addEventListener("input", fn);
    root.addEventListener("change", fn);
    fn();
  }

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, (c) => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
    })[c]);
  }

  window.R = { eur: (n) => eur.format(n), num: (n) => num.format(n), parseNum, val, radio, onInput, esc };
})();
