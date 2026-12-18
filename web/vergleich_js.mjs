// Führt das Modell aus web/index.html in Node.js aus (ohne Browser) und gibt Kennzahlen als JSON aus.
// Wird von web/vergleich.py aufgerufen. Es wird GENAU der Code aus dem script-Block "modell" benutzt,
// damit der Vergleich das prüft, was auch im Browser läuft.
import { readFileSync } from "node:fs";

const html = readFileSync(new URL("./index.html", import.meta.url), "utf8");
const modellCode = html.match(/<script id="modell">([\s\S]*?)<\/script>/)[1];
const datenText = html.match(/<script id="daten" type="application\/json">([\s\S]*?)<\/script>/)[1];
const daten = JSON.parse(datenText);

// Den Modell-Code als Funktion ausführen; er legt seine Funktionen in module.exports ab.
// (new Function statt vm-Sandbox: in einer Sandbox läuft der Code etwa 15-mal langsamer.)
const modul = { exports: {} };
new Function("module", modellCode)(modul);
const { monteCarlo, kippAuswertung, servicesMitKapazitaet, resilienzKennzahlen } = modul.exports;

// Szenarien und Anzahl Läufe kommen als JSON über die Kommandozeile
const { szenarien, laeufe } = JSON.parse(process.argv[2]);
// Nur die 4 Ziele mit Kapazität haben Schlangen und Kritikalität (gebiet_verlassen nicht)
const services = servicesMitKapazitaet(daten.parameter.aktionen);
const mittel = a => a.reduce((s, v) => s + v, 0) / a.length;
const ergebnis = {};
for (const [name, wunsch] of Object.entries(szenarien)) {
  const t0 = Date.now();
  const r = monteCarlo(daten, wunsch, laeufe, 0);
  const e = { ms_pro_lauf: (Date.now() - t0) / laeufe };
  for (const h of [6, 12, 18, 24, 48, 72]) e[`los_${h}h`] = mittel(r.map(v => v.anteil_los[h - 1]));
  e.versorgt_72h = mittel(r.map(v => v.anteil_versorgt[71]));
  e.abgereist_72h = mittel(r.map(v => v.anteil_abgereist[71]));
  e.ohne_vorrat_max = mittel(r.map(v => Math.max(...v.anteil_ohne_vorrat)));
  for (const a of services) {
    // größte mittlere Schlange (wie 03_simulation.py: erst über Läufe mitteln, dann Maximum)
    const mittelKurve = r[0].stunde.map((_, t) => mittel(r.map(v => v["schlange_" + a][t])));
    e[`max_schlange_${a}`] = Math.max(...mittelKurve);
    e[`max_K_${a}`] = mittel(r.map(v => Math.max(...v["kritikalitaet_" + a])));
  }
  // Resilienzkurve: Kennzahlen je Lauf, dann gemittelt (wie 07_abhaengigkeiten.py)
  for (const mass of ["servicegrad", "versorgungsgrad"]) {
    const k = r.map(v => resilienzKennzahlen(v[mass]));
    e[`flaeche_${mass}`] = mittel(k.map(x => x.flaeche));
    e[`tiefe_${mass}`] = mittel(k.map(x => x.tiefe));
  }
  e.autofahrten_summe = mittel(r.map(v => v.autofahrten.reduce((a, b) => a + b, 0)));
  e.p_kippen = mittel(r.map(v => (kippAuswertung(v, services).gekippt ? 1 : 0)));
  // PADM-Kette und Reaktionen (seit der PMT/PADM-Umstellung)
  for (const k of ["gewarnt", "beachtet", "verstanden"]) e[`${k}_24h`] = mittel(r.map(v => v["anteil_" + k][23]));
  const summe = a => a.reduce((s, x) => s + x, 0);
  for (const k of ["reaktion_informieren", "reaktion_abwarten", "reaktion_horten", "reaktion_verdraengen",
                   "nachfrage_maladaptiv", "info_anlaufstelle"]) e[`${k}_summe`] = mittel(r.map(v => summe(v[k])));
  // Nachtrag 6: Lager (Rest Supermarkt nach 72 h) und Abgewiesene (Ladenschluss, ausverkauft)
  e.lager_einkaufen_72h = mittel(r.map(v => v.lager_einkaufen[71]));
  e.abgewiesen_summe = services.reduce((s, a) => s + mittel(r.map(v => summe(v["abgewiesen_" + a]))), 0);
  e.anteil_abwarten_24h = mittel(r.map(v => v.anteil_abwarten[23]));
  ergebnis[name] = e;
}
console.log(JSON.stringify(ergebnis));
