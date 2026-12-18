// Startseite: Resilienzkurven (Versorgungsgrad über 72 h) – Grundszenario S1 gegen ein wählbares Szenario.
// Daten: daten/verlauf_szenarien.csv (Mittel über die Läufe, Band = 5. bis 95. Perzentil).
// Fehlt die Datei, zeigt die Seite ersatzweise die Versorgungslücke je Szenario als Balken.
(async function () {
  const ziel = document.getElementById("grafik-start"), wahlZiel = document.getElementById("grafik-start-wahl");
  if (!ziel) return;
  const B = window.B72, basis = B.basis(ziel);
  const id = s => String(s).split(" ")[0];
  let verlauf = null;
  try { verlauf = await d3.csv(basis + "/daten/verlauf_szenarien.csv", d3.autoType); } catch (e) { verlauf = null; }

  if (verlauf && verlauf.length) {
    const namen = Array.from(new Set(verlauf.map(d => d.szenario))).filter(n => /^S\d+ /.test(n) && !/Vergleich/.test(n));
    const s1 = namen.find(n => id(n) === "S1");
    let vergleich = namen.find(n => id(n) === "S7") || namen[1];
    const zeichnen = () => {
      const daten = verlauf.filter(d => d.szenario === s1 || d.szenario === vergleich)
        .map(d => ({ ...d, kurz: d.szenario === s1 ? s1 : vergleich }));
      const farbe = n => n === s1 ? B.farben.akzent : B.farben.versorgt;
      const tage = [0, 24, 48, 72];
      B.zeichne(ziel, {
        height: 360, marginLeft: 50, marginRight: 20,
        x: { label: "Stunden nach Beginn des Stromausfalls →", domain: [0, 72], ticks: [0, 12, 24, 36, 48, 60, 72] },
        y: { label: "↑ Versorgungsgrad (Anteil der Haushalte mit Lebensmitteln und Wasser)", percent: true, domain: [0, 100], grid: true },
        marks: [
          // Nächte (18–6 Uhr bei Beginn um 6 Uhr: Stunde 12–24, 36–48, 60–72) als graue Bänder
          Plot.rectX([12, 36, 60], { x1: d => d, x2: d => d + 12, y1: 0, y2: 1, fill: "currentColor", fillOpacity: 0.05 }),
          Plot.areaY(daten, { x: "stunde", y1: "versorgungsgrad_p05", y2: "versorgungsgrad_p95", z: "kurz", fill: d => farbe(d.kurz), fillOpacity: 0.2 }),
          Plot.line(daten, { x: "stunde", y: "versorgungsgrad", z: "kurz", stroke: d => farbe(d.kurz), strokeWidth: 3 }),
          Plot.text(daten.filter(d => d.stunde === 72), { x: "stunde", y: "versorgungsgrad", text: d => d.kurz, z: "kurz",
            fill: d => farbe(d.kurz), textAnchor: "end", dy: -10, fontWeight: 700 }),
          Plot.ruleY([0])
        ],
        ariaLabel: `Linien: Versorgungsgrad über 72 Stunden für ${s1} und ${vergleich}, mit 90-Prozent-Band.`
      });
    };
    if (wahlZiel) B.radio(wahlZiel, { label: "Vergleichen mit", optionen: namen.filter(n => n !== s1), wert: vergleich,
      format: n => n, beiAenderung: v => { vergleich = v; zeichnen(); } });
    zeichnen(); window.addEventListener("resize", zeichnen);
    return;
  }

  // Ersatz: Balken aus padm_szenarien.csv
  try {
    const padm = await d3.csv(basis + "/daten/padm_szenarien.csv", d3.autoType);
    const szen = padm.filter(d => d.id && /^S[1-8]$/.test(d.id));
    const zeichnen = () => B.zeichne(ziel, {
      marginLeft: 230, marginRight: 60, height: 320,
      x: { label: "Versorgungslücke in Stunden (Fläche unter dem Versorgungsgrad) →", grid: true },
      y: { label: null, domain: szen.map(d => d.variante) },
      marks: [
        Plot.barX(szen, { y: "variante", x: "flaeche_versorgungsgrad",
          fill: d => d.id === "S7" ? B.farben.versorgt : (d.id === "S1" ? B.farben.akzent : B.farben.grau) }),
        Plot.text(szen, { y: "variante", x: "flaeche_versorgungsgrad", text: d => B.h(d.flaeche_versorgungsgrad), dx: 6, textAnchor: "start" }),
        Plot.ruleX([0])
      ],
      ariaLabel: "Balkendiagramm: Versorgungslücke je Szenario in Stunden."
    });
    zeichnen(); window.addEventListener("resize", zeichnen);
  } catch (e) { B.fehler(ziel, "Daten konnten nicht geladen werden."); }
})();
