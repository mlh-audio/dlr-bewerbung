// Labor: Szenario-Explorer S1–S8 und Warnkanäle.
(async function () {
  const B = window.B72;
  const wahlZiel = document.getElementById("szen-wahl"), kennZiel = document.getElementById("szen-kenn"),
        grafZiel = document.getElementById("szen-grafik"), tabZiel = document.getElementById("szen-tabelle"),
        warnWahl = document.getElementById("warn-wahl"), warnGraf = document.getElementById("warn-grafik");
  const basis = B.basis(wahlZiel);
  let padm, kap = [], warn = [], verlauf = [];
  const verlaufZiel = document.getElementById("szen-verlauf");
  try {
    padm = await d3.csv(basis + "/daten/padm_szenarien.csv", d3.autoType);
    kap = await d3.csv(basis + "/daten/kapazitaetsbedarf.csv", d3.autoType).catch(() => []);
    warn = await d3.csv(basis + "/daten/warnreichweite.csv", d3.autoType).catch(() => []);
    verlauf = await d3.csv(basis + "/daten/verlauf_szenarien.csv", d3.autoType).catch(() => []);
  } catch (e) { B.fehler(wahlZiel, "Daten konnten nicht geladen werden."); return; }
  const alle = padm.filter(d => d.id && /^S[1-8]$/.test(d.id));
  let wahl = "S1";

  function aktualisieren() {
    const s = alle.find(d => d.id === wahl), k = kap.find(d => d.id === wahl) || {};
    kennZiel.innerHTML = B.kennzahlen([
      { wert: B.h(s.flaeche_versorgungsgrad), titel: "Versorgungslücke", erklaerung: "Fläche unter dem Versorgungsgrad über 72 h" },
      { wert: B.pr(k.ohne_versorgung_12h), titel: "≥ 12 h unversorgt", erklaerung: "Anteil der Haushalte" },
      { wert: B.pr(s.gewarnt_24h), titel: "nach 24 h gewarnt", erklaerung: "davon verstanden: " + B.pr(s.verstanden_24h) },
      { wert: B.pr(s.abgereist_72h), titel: "abgereist", erklaerung: "bis Stunde 72" }
    ]) + `<p><strong>${B.esc(s.variante)}.</strong> ${B.esc(s.kontext)}</p>`;
    // Verlauf des gewählten Szenarios gegen S1 (wenn verlauf_szenarien.csv vorliegt)
    if (verlaufZiel && verlauf.length) {
      const reihe = verlauf.filter(d => String(d.szenario).split(" ")[0] === wahl || String(d.szenario).split(" ")[0] === "S1")
        .filter(d => !/Vergleich/.test(d.szenario));
      const farbe = n => String(n).startsWith("S1 ") ? B.farben.akzent : B.farben.versorgt;
      B.zeichne(verlaufZiel, {
        height: 300, marginLeft: 50,
        x: { label: "Stunde →", domain: [0, 72], ticks: [0, 12, 24, 36, 48, 60, 72] },
        y: { label: "↑ Versorgungsgrad", percent: true, domain: [0, 100], grid: true },
        marks: [
          Plot.areaY(reihe, { x: "stunde", y1: "versorgungsgrad_p05", y2: "versorgungsgrad_p95", z: "szenario", fill: d => farbe(d.szenario), fillOpacity: 0.18 }),
          Plot.line(reihe, { x: "stunde", y: "versorgungsgrad", z: "szenario", stroke: d => farbe(d.szenario), strokeWidth: 2.5 }),
          Plot.text(reihe.filter(d => d.stunde === 72), { x: "stunde", y: "versorgungsgrad", text: "szenario", fill: d => farbe(d.szenario), textAnchor: "end", dy: -9, fontWeight: 700 })
        ],
        ariaLabel: "Versorgungsgrad über 72 Stunden: gewähltes Szenario gegen S1"
      });
    }
    B.zeichne(grafZiel, {
      marginLeft: 230, height: 300,
      x: { label: "Versorgungslücke in Stunden →", grid: true },
      y: { label: null, domain: alle.map(d => d.variante) },
      marks: [Plot.barX(alle, { y: "variante", x: "flaeche_versorgungsgrad", fill: d => d.id === wahl ? B.farben.akzent : B.farben.grau }),
              Plot.ruleX([0])],
      ariaLabel: "Versorgungslücke je Szenario, gewähltes Szenario hervorgehoben"
    });
  }
  B.radio(wahlZiel, { label: "Szenario", optionen: alle.map(d => d.id), wert: wahl,
    format: id => alle.find(d => d.id === id).variante, beiAenderung: v => { wahl = v; aktualisieren(); } });
  aktualisieren();
  window.addEventListener("resize", aktualisieren);
  tabZiel.innerHTML = B.tabelle(alle, [
    { feld: "id", titel: "ID" }, { feld: "variante", titel: "Szenario" },
    { feld: "gewarnt_24h", titel: "gewarnt 24 h", format: B.pr }, { feld: "verstanden_24h", titel: "verstanden 24 h", format: B.pr },
    { feld: "flaeche_versorgungsgrad", titel: "Lücke", format: B.h }, { feld: "abgereist_72h", titel: "abgereist", format: B.pr }]);

  // Warnkanäle
  if (!warn.length) { B.fehler(warnGraf, "warnreichweite.csv fehlt"); return; }
  const kanaele = { sirene: "Sirene", batterieradio: "Batterieradio", radio: "Radio", cb: "Cell Broadcast",
                    app: "App", social: "soziale Medien", nachbarn: "Nachbarn", info: "Aushang/Info" };
  const stunden = Array.from(new Set(warn.map(d => d.stunde)));
  let stunde = stunden.includes(24) ? 24 : stunden[0];
  function warnZeichnen() {
    const lang = warn.filter(d => d.stunde === stunde).flatMap(d =>
      Object.entries(kanaele).filter(([k]) => k in d).map(([k, n]) => ({ szenario: d.szenario.split(":")[0], kanal: n, anteil: d[k] })));
    B.zeichne(warnGraf, {
      marginLeft: 200, height: 170, color: { legend: true, scheme: "tableau10" },
      x: { label: "Anteil der Haushalte, die über diesen Kanal gewarnt wurden →", percent: true },
      y: { label: null },
      marks: [Plot.barX(lang, Plot.stackX({ y: "szenario", x: "anteil", fill: "kanal", title: d => `${d.kanal}: ${B.pr(d.anteil)}` }))],
      ariaLabel: "Gestapelte Balken: Warnkanäle je Szenario"
    });
  }
  B.radio(warnWahl, { label: "Nach Stunde", optionen: stunden, wert: stunde, format: x => x + " h",
    beiAenderung: v => { stunde = v; warnZeichnen(); } });
  warnZeichnen(); window.addEventListener("resize", warnZeichnen);
})();
