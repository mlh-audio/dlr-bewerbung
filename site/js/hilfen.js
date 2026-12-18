// Gemeinsame Hilfsfunktionen für die interaktiven Grafiken (ohne Fremddienste).
// Braucht d3 und Plot aus js/vendor/. Daten kommen aus daten/*.csv (von zahlen_holen.py kopiert).
window.B72 = (function () {
  const pr = (x, st = 0) => (x == null || isNaN(x)) ? "–" : (x * 100).toFixed(st).replace(".", ",") + " %";
  const h = x => (x == null || isNaN(x)) ? "–" : x.toFixed(1).replace(".", ",") + " h";
  const zahl = (x, st = 2) => (x == null || isNaN(x)) ? "–" : (+x).toFixed(st).replace(".", ",");
  const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]));
  const farben = { akzent: "#f2a900", versorgt: "#2b6cb0", kritisch: "#c0392b", grau: "#9aa5b1" };

  // Basis-Pfad der Seite (Wurzel oder labor/): steht am Container als data-basis
  // CSV-Wahrheitswerte kommen als Text ("True"/"False")
  const wahr = v => v === true || v === 1 || String(v).toLowerCase() === "true";

  const basis = el => (el && el.dataset.basis) || ".";

  // Auswahlknöpfe (Radio) – tastaturbedienbar, mit Beschriftung für Screenreader
  function radio(ziel, { label, optionen, wert, format = x => x, beiAenderung }) {
    const name = "r" + Math.random().toString(36).slice(2, 8);
    const box = document.createElement("fieldset");
    box.className = "b72-radio";
    box.innerHTML = `<legend>${esc(label)}</legend>` + optionen.map(o =>
      `<label><input type="radio" name="${name}" value="${esc(o)}" ${o == wert ? "checked" : ""}> ${esc(format(o))}</label>`).join("");
    box.addEventListener("change", e => beiAenderung(optionen.find(o => String(o) === e.target.value)));
    ziel.appendChild(box);
    return box;
  }

  // Schieberegler mit Wertanzeige
  function regler(ziel, { label, min, max, schritt, wert, format = x => x, beiAenderung }) {
    const id = "s" + Math.random().toString(36).slice(2, 8);
    const box = document.createElement("div");
    box.className = "b72-regler";
    box.innerHTML = `<label for="${id}">${esc(label)}</label>
      <input type="range" id="${id}" min="${min}" max="${max}" step="${schritt}" value="${wert}">
      <output for="${id}">${esc(format(wert))}</output>`;
    const inp = box.querySelector("input"), out = box.querySelector("output");
    inp.addEventListener("input", () => { const v = +inp.value; out.textContent = format(v); beiAenderung(v); });
    ziel.appendChild(box);
    return box;
  }

  // Kennzahlen-Kacheln
  const kennzahlen = liste => `<div class="kennzahlen">` + liste.map(k =>
    `<div class="kennzahl"><div class="wert">${k.wert}</div><div class="titel">${esc(k.titel)}</div>` +
    (k.erklaerung ? `<div class="erklaerung">${k.erklaerung}</div>` : "") + `</div>`).join("") + `</div>`;

  // Einfache Tabelle (Textfassung einer Grafik)
  function tabelle(zeilen, spalten) {
    return `<div class="table-responsive"><table class="table table-sm"><thead><tr>` +
      spalten.map(s => `<th scope="col">${esc(s.titel)}</th>`).join("") + `</tr></thead><tbody>` +
      zeilen.map(z => "<tr>" + spalten.map(s => `<td>${esc(s.format ? s.format(z[s.feld]) : z[s.feld])}</td>`).join("") + "</tr>").join("") +
      `</tbody></table></div>`;
  }

  // Grafik in einen Container setzen (ersetzt den alten Inhalt); Breite folgt dem Container
  function zeichne(ziel, optionen) {
    const breite = Math.max(320, ziel.clientWidth || 800);
    // x-Achsentitel mittig unter die Zahlen setzen (sonst überlappt er die letzte Zahl)
    const x = { labelAnchor: "center", labelOffset: 40, ...(optionen.x || {}) };
    const g = Plot.plot({ width: breite, marginBottom: 50, style: { fontSize: "13px", background: "transparent" }, ...optionen, x });
    ziel.replaceChildren(g);
    return g;
  }

  function fehler(ziel, text) {
    ziel.innerHTML = `<div class="platzhalter">${esc(text)}</div>`;
  }

  return { wahr, pr, h, zahl, esc, farben, basis, radio, regler, kennzahlen, tabelle, zeichne, fehler };
})();
