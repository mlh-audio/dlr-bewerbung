// Labor: Bayes-Lagebild, Stunde für Stunde.
(async function () {
  const B = window.B72;
  const wahlZiel = document.getElementById("lage-wahl"), reglerZiel = document.getElementById("lage-regler"),
        kennZiel = document.getElementById("lage-kenn"), g1 = document.getElementById("lage-theta"), g2 = document.getElementById("lage-p");
  let lb;
  try { lb = await d3.csv(B.basis(wahlZiel) + "/daten/lagebild_bayes.csv", d3.autoType); }
  catch (e) { B.fehler(wahlZiel, "lagebild_bayes.csv konnte nicht geladen werden."); return; }
  const lagen = Array.from(new Set(lb.map(d => d.lage)));
  let lage = lagen[0], stunde = 12;
  const reihe = () => lb.filter(d => d.lage === lage);
  function zeichnen() {
    const r = reihe(), maxH = d3.max(r, d => d.stunde), j = r.find(d => d.stunde === stunde) || r[0];
    kennZiel.innerHTML = B.kennzahlen([
      { wert: B.zahl(j.theta_mittel), titel: "geschätzte Anspannung θ",
        erklaerung: `90-%-Intervall ${B.zahl(j.theta_5)} bis ${B.zahl(j.theta_95)} · wahr: ${B.zahl(j.theta_wahr)}` },
      { wert: B.pr(j.p_kipp_6h), titel: "kritisch in 6 h?",
        erklaerung: `nur mit Vorwissen: ${B.pr(j.p_kipp_6h_nur_prior)} · tatsächlich: ${B.wahr(j.kipp_6h_eingetreten) ? "ja" : "nein"}` },
      { wert: j.anstehend_einkaufen_meldung ?? "–", titel: "gemeldet: anstehend an Läden",
        erklaerung: "wahr: " + (j.anstehend_einkaufen_wahr ?? "–") }
    ]);
    const bis = r.filter(d => d.stunde <= stunde);
    B.zeichne(g1, {
      height: 330, marginLeft: 50,
      x: { label: "Stunde →", domain: [0, maxH] }, y: { label: "↑ Anspannung θ", grid: true },
      marks: [
        Plot.areaY(bis, { x: "stunde", y1: "theta_5", y2: "theta_95", fill: B.farben.versorgt, fillOpacity: 0.18 }),
        Plot.line(bis, { x: "stunde", y: "theta_mittel", stroke: B.farben.versorgt, strokeWidth: 2.5 }),
        Plot.line(r, { x: "stunde", y: "theta_wahr", stroke: B.farben.kritisch, strokeDasharray: "5,4" }),
        Plot.ruleX([stunde], { stroke: B.farben.akzent, strokeWidth: 2 })
      ],
      ariaLabel: "Geschätzte Anspannung mit Unsicherheitsband bis zur gewählten Stunde; wahre Lage gestrichelt"
    });
    B.zeichne(g2, {
      height: 200, marginLeft: 50,
      x: { label: "Stunde →", domain: [0, maxH] }, y: { label: "↑ P(kritisch in 6 h)", percent: true, domain: [0, 100], grid: true },
      marks: [
        Plot.line(bis, { x: "stunde", y: "p_kipp_6h", stroke: B.farben.akzent, strokeWidth: 2.5 }),
        Plot.line(r, { x: "stunde", y: "p_kipp_6h_nur_prior", stroke: B.farben.grau, strokeDasharray: "3,3" }),
        Plot.dot(r.filter(d => B.wahr(d.kipp_6h_eingetreten)), { x: "stunde", y: () => 1, fill: B.farben.kritisch, r: 3 }),
        Plot.ruleX([stunde], { stroke: B.farben.akzent })
      ],
      ariaLabel: "Wahrscheinlichkeit, dass die Lage in sechs Stunden kritisch ist"
    });
  }
  B.radio(wahlZiel, { label: "Lage", optionen: lagen, wert: lage, beiAenderung: v => { lage = v; zeichnen(); } });
  B.regler(reglerZiel, { label: "Stunde", min: 0, max: d3.max(lb, d => d.stunde), schritt: 1, wert: stunde,
    format: x => x + " h", beiAenderung: v => { stunde = v; zeichnen(); } });
  zeichnen(); window.addEventListener("resize", zeichnen);
})();
