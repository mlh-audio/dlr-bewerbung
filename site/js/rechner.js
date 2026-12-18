// Labor: Entscheidungsrechner. p = 1 − exp(−exp(η)) je Stunde (cloglog-Hazard),
// η aus den geschätzten Koeffizienten in daten/parameter.json → handeln.
(async function () {
  const B = window.B72;
  const reglerZiel = document.getElementById("rechner-regler"), kennZiel = document.getElementById("rechner-kenn"),
        grafZiel = document.getElementById("rechner-grafik"), tabZiel = document.getElementById("rechner-tabelle");
  let b;
  try { b = (await d3.json(B.basis(reglerZiel) + "/daten/parameter.json")).handeln; }
  catch (e) { B.fehler(reglerZiel, "parameter.json konnte nicht geladen werden."); return; }
  const z = { bedr: 0, bew: 0, vorrat: 3, nach: 0.1, warn: "keine" };
  const k = n => b[n] ?? 0;   // fehlender Term = 0 (robust gegen Modelländerungen)
  const kanal = () => ({ "keine": 0, "Sirene": k("warnkanal_sirene"), "App/Radio": k("warnkanal_app"), "Nachbarn": k("warnkanal_nachbar") })[z.warn];
  const eta = h => k("Intercept") + k("log_stunde") * Math.log(h) + k("bedrohung") * z.bedr + k("bewaeltigung") * z.bew
    + k("bedrohung_x_bewaeltigung") * z.bedr * z.bew + k("vorrat_tage") * z.vorrat + k("nachbarn") * z.nach + kanal();
  function rechnen() {
    let ueberlebt = 1; const r = [];
    for (let h = 1; h <= 72; h++) { const p = 1 - Math.exp(-Math.exp(eta(h))); ueberlebt *= 1 - p; r.push({ stunde: h, p, kumuliert: 1 - ueberlebt }); }
    kennZiel.innerHTML = B.kennzahlen([
      { wert: B.pr(r[11].p, 1), titel: "p(Handeln) in Stunde 12" },
      { wert: B.pr(r[23].kumuliert), titel: "bis Stunde 24 gehandelt" },
      { wert: B.pr(r[71].kumuliert), titel: "bis Stunde 72 gehandelt" }]);
    B.zeichne(grafZiel, {
      height: 320, marginLeft: 50,
      x: { label: "Stunde nach Beginn des Ausfalls →" }, y: { label: "↑ hat bis dahin gehandelt", percent: true, domain: [0, 100], grid: true },
      marks: [Plot.areaY(r, { x: "stunde", y: "kumuliert", fill: B.farben.versorgt, fillOpacity: 0.15 }),
              Plot.line(r, { x: "stunde", y: "kumuliert", stroke: B.farben.versorgt, strokeWidth: 2.5 }), Plot.ruleY([0])],
      ariaLabel: "Kumulierte Wahrscheinlichkeit, bis zu einer Stunde gehandelt zu haben"
    });
  }
  const f1 = x => (x > 0 ? "+" : "") + B.zahl(x, 1) + " SD";
  B.regler(reglerZiel, { label: "Bedrohung", min: -2, max: 2, schritt: 0.1, wert: 0, format: f1, beiAenderung: v => { z.bedr = v; rechnen(); } });
  B.regler(reglerZiel, { label: "Bewältigung", min: -2, max: 2, schritt: 0.1, wert: 0, format: f1, beiAenderung: v => { z.bew = v; rechnen(); } });
  B.regler(reglerZiel, { label: "Vorrat zu Beginn", min: 0, max: 14, schritt: 0.5, wert: 3, format: x => B.zahl(x, 1) + " Tage", beiAenderung: v => { z.vorrat = v; rechnen(); } });
  B.regler(reglerZiel, { label: "Handelnde Nachbarn", min: 0, max: 1, schritt: 0.05, wert: 0.1, format: x => B.pr(x), beiAenderung: v => { z.nach = v; rechnen(); } });
  B.radio(reglerZiel, { label: "Warnung empfangen", optionen: ["keine", "Sirene", "App/Radio", "Nachbarn"], wert: "keine", beiAenderung: v => { z.warn = v; rechnen(); } });
  rechnen(); window.addEventListener("resize", rechnen);
  tabZiel.innerHTML = B.tabelle(Object.entries(b).map(([t, w]) => ({ t, w })), [{ feld: "t", titel: "Term" }, { feld: "w", titel: "Koeffizient", format: x => B.zahl(x, 3) }]);
})();
