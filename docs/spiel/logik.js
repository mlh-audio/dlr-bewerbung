/*
  72 STUNDEN OHNE STROM – SPIEL-LOGIK FÜR DEN BROWSER
  ===================================================
  JavaScript-Port von game/szenario.py, game/teilnahmecode.py, game/fragebogen.py,
  game/logbuch.py und dem Bot aus game/spiel.py. OHNE Grafik: gezeichnet wird in
  oberflaeche.js. Dieselbe Datei läuft auch in Node.js, damit man
  die Logs der Browser-Version mit game/pruefe_logs.py prüfen kann.

  Regel für Änderungen: Das Python-Spiel ist die Referenz. Wer dort eine Regel ändert,
  ändert sie hier mit (gleiche Namen, gleiche Reihenfolge der Abschnitte).
  Die Szenario-Werte kommen aus daten.js (erzeugt aus
  daten/szenario.json). Die Rückfallwerte unten sind dieselben wie in szenario.py.

  Ein Unterschied zum Python-Spiel: Die Zufallszahlen kommen aus einem eigenen kleinen
  Generator (mulberry32) statt aus numpy. Gleicher Seed ergibt darum einen anderen
  Verlauf als in Python, aber dieselben Verteilungen.

  Alle Daten sind simuliert bzw. gesetzte Annahmen.
*/
(function () {
  "use strict";
  const DATEN = globalThis.DATEN72 || (typeof require !== "undefined" ? require("./daten.js") : {});
  const SZ = DATEN.szenario || {};

  // --------------------------------------------------------------------------
  // Zufallszahlen mit Seed (für Bot-Tests reproduzierbar)
  // --------------------------------------------------------------------------
  function Zufall(seed) {
    // mulberry32: kleiner, schneller Generator mit 32-Bit-Zustand. Für ein Spiel reicht das.
    let a = (seed === undefined || seed === null) ? (Math.random() * 2 ** 32) >>> 0 : (seed >>> 0);
    this.random = function () {
      a = (a + 0x6D2B79F5) >>> 0;
      let t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  Zufall.prototype.integers = function (lo, hi) { return lo + Math.floor(this.random() * (hi - lo)); };  // [lo, hi)
  Zufall.prototype.uniform = function (lo, hi) { return lo + (hi - lo) * this.random(); };
  Zufall.prototype.normal = function (mu = 0, sd = 1) {
    // Box-Muller
    const u = 1 - this.random(), v = this.random();
    return mu + sd * Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v);
  };
  Zufall.prototype.gamma2 = function (skala) {
    // Gamma mit Form 2 = Summe zweier Exponentialverteilungen (wie rng.gamma(2, skala))
    return -skala * (Math.log(1 - this.random()) + Math.log(1 - this.random()));
  };
  Zufall.prototype.auswahl = function (liste, p) {
    if (!p) return liste[this.integers(0, liste.length)];
    let u = this.random(), s = 0;
    for (let i = 0; i < liste.length; i++) { s += p[i]; if (u < s) return liste[i]; }
    return liste[liste.length - 1];
  };
  Zufall.prototype.permutation = function (n) {
    const a = Array.from({ length: n }, (_, i) => i);
    for (let i = n - 1; i > 0; i--) { const j = this.integers(0, i + 1); [a[i], a[j]] = [a[j], a[i]]; }
    return a;
  };

  const clip = (x, lo, hi) => Math.min(hi, Math.max(lo, x));
  // Wie round() in Python: genau halbe Werte zur geraden Zahl (Referenz ist das Python-Spiel)
  const rundGerade = (x) => { const u = Math.floor(x), d = x - u;
    return d === 0.5 ? (u % 2 === 0 ? u : u + 1) : Math.round(x); };
  const rund = (x, n) => { const f = 10 ** n; return Math.round(x * f) / f; };

  // --------------------------------------------------------------------------
  // Szenario-Werte (wie oben in szenario.py)
  // --------------------------------------------------------------------------
  const RUECKFALL_TEMP = { aussen_tag: 3.0, aussen_nacht: 0.0, tag_von_uhr: 8, tag_bis_uhr: 17, innen_start: 20.0,
    tau_stunden_min: 60.0, tau_stunden_max: 150.0, innen_mit_ofen: 18.0, warm_schwelle: 16.0, kalt_schwelle: 12.0 };
  const aus = (schluessel, rueckfall) => ({ ...rueckfall, ...(SZ[schluessel] || {}) });
  const TEMP = aus("temperatur", RUECKFALL_TEMP);
  const KAELTE = aus("kaeltewelle", { ab_stunde: 36, aussen_tag: -8.0, aussen_nacht: -12.0 });
  const OEFFNUNG = aus("oeffnungszeiten", { einkaufen: [7, 21], tanken: [6, 22], apotheke_arzt: [8, 20] });
  const GESCHLOSSEN_REST = aus("geschlossen_rest", { einkaufen: 0.0, tanken: 0.0, apotheke_arzt: 0.2, anlaufstelle: 1.0 });
  const NETZ = aus("netz", { verfuegbarkeit: [[0, 1.0], [1, 0.5], [2, 0.25], [8, 0.1]] });
  const NOTSTROM = aus("notstrom", { anteil: { einkaufen: 0.15, tanken: 0.08, apotheke_arzt: 0.25, anlaufstelle: 1.0 },
    diesel_stunden: 48 });
  NOTSTROM.rest_ohne_strom = { einkaufen: 0.15, tanken: 0.0, apotheke_arzt: 0.2, anlaufstelle: 0.5,
    ...(NOTSTROM.rest_ohne_strom || {}) };
  const LAUTSPRECHER = aus("lautsprecher", { empfang_pro_stunde: 0.05, ab_stunden_nach_warnung: 2, nur_tags: true });
  const ABM = SZ.abm_annahmen || {};
  const abm = (k, r) => (ABM[k] === undefined || ABM[k] === null) ? r : ABM[k];
  const AKUT_HAUSAPOTHEKE_LOEST = abm("akut_hausapotheke_loest", 0.5);
  const AKUT_SCHWER_ANTEIL = abm("akut_schwer_anteil", 0.3);
  const AUTORADIO_RATE = abm("autoradio_rate", 0.05);
  const AUTO_LADEN = abm("auto_laden_pro_fahrt", 0.3);
  const LEUCHTTURM_LADEN = abm("leuchtturm_laden", 0.5);
  const RETTUNG_WARTEZEIT = [1, 4];        // Annahme Spiel: Stunden bis der Rettungsdienst kommt
  const GESCHAEFTE_IN_REICHWEITE = 3;      // Annahme: so viele Geschäfte einer Art in einer Stunde
  const WASSER = aus("wasser", { verfuegbarkeit: [[0, 1.0], [24, 0.6], [36, 0.4]] });
  const BARGELD = aus("bargeld", { einkauf_euro: 40, karte_braucht_netz: true, ohne_bargeld_erfolg: 0.3 });

  function stufe(kurve, h) {
    // Wert einer Stufenkurve [[ab_stunde, wert], ...] in Stunde h
    let wert = kurve[0][1];
    for (const [ab, w] of kurve) if (h >= ab) wert = w;
    return wert;
  }
  const WASSER_AB = (WASSER.verfuegbarkeit.find(([, w]) => w < 1.0) || [null])[0];
  const grad = (w) => (Number.isInteger(w) ? w.toFixed(0) : w.toFixed(1).replace(".", ",")) + " °C";

  const ENTSCHEIDUNGEN = ["abwarten", "einkaufen", "tanken", "apotheke_arzt", "anlaufstelle", "gebiet_verlassen"];
  const BESCHRIFTUNG = { abwarten: "Abwarten", einkaufen: "Einkaufen", tanken: "Tanken",
    apotheke_arzt: "Apotheke / Arzt", anlaufstelle: "Notfall-Infopunkt", gebiet_verlassen: "Gebiet verlassen" };

  const STUNDEN_GESAMT = 72;
  const N_NACHBARN = 8;
  const WARNUNG_AB_OPTIONEN = [3, 6, 12, 24, null];
  const MEDIKAMENTE_START_OPTIONEN = [1.0, 3.0, 7.0];
  const AKUT_AB_OPTIONEN = [18, 36, null];
  const KAELTEWELLE_AB = Math.trunc(KAELTE.ab_stunde);
  const KAELTE_RADIO = `Radio: Kältewelle! Strenger Frost bis ${grad(KAELTE.aussen_nacht)}. ` +
    "Halten Sie mindestens einen Raum warm.";
  const NACHBARN_TEMPO_OPTIONEN = { langsam: 0.5, mittel: 1.0, schnell: 1.5 };
  const START_UHRZEIT = Math.trunc(SZ.start_uhr === undefined ? 7 : SZ.start_uhr) - 1;
  const WOCHENTAGE = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"];
  const START_WOCHENTAG = 1;  // Dienstag

  function zieheBedingung(rng) {
    // Zufällige Between-Subjects-Bedingung (siehe Kopf von szenario.py)
    const warnung_ab = rng.auswahl(WARNUNG_AB_OPTIONEN);
    const tempo = rng.auswahl(Object.keys(NACHBARN_TEMPO_OPTIONEN));
    const reihenfolge = rng.permutation(N_NACHBARN);
    const medikamente_start = rng.auswahl(MEDIKAMENTE_START_OPTIONEN);
    const akut_ab = rng.auswahl(AKUT_AB_OPTIONEN);
    const kaeltewelle = rng.random() < 0.5;
    const tau = rund(rng.uniform(TEMP.tau_stunden_min, TEMP.tau_stunden_max), 1);
    const netz_schwelle = rund(rng.random(), 3);
    const wasser_schwelle = rund(rng.random(), 3);
    // Nachtrag 10: Informationskette und Akutfall (alle Zufallszüge HIER)
    const autoradio_stunden = [], lautsprecher_stunden = [];
    for (let h = 1; h <= STUNDEN_GESAMT; h++) if (rng.random() < AUTORADIO_RATE) autoradio_stunden.push(h);
    for (let h = 1; h <= STUNDEN_GESAMT; h++) if (rng.random() < LAUTSPRECHER.empfang_pro_stunde) lautsprecher_stunden.push(h);
    return {
      akku_start: rund(rng.uniform(NETZ.akku_start_min ?? 0.3, NETZ.akku_start_max ?? 1.0), 2),
      autoradio_stunden, lautsprecher_stunden,
      akut_schwer: rng.random() < AKUT_SCHWER_ANTEIL,
      akut_hausapotheke_u: rund(rng.random(), 3),
      rettung_wartezeit: rng.integers(RETTUNG_WARTEZEIT[0], RETTUNG_WARTEZEIT[1] + 1),
      tau_stunden: tau, netz_schwelle, wasser_schwelle, warnung_ab, nachbarn_tempo: tempo,
      medikamente_start, akut_ab, kaeltewelle, nachbarn_reihenfolge: reihenfolge,
    };
  }

  // --------------------------------------------------------------------------
  // Spielstand: alles, was sich während eines Durchlaufs ändert (wie Spielstand in Python)
  // --------------------------------------------------------------------------
  class Spielstand {
    constructor(o) {
      this.bedingung = o.bedingung;
      this.hat_auto = !!o.hat_auto;
      this.vorrat_tage = +o.vorrat_tage;
      this.braucht_medikamente = !!o.braucht_medikamente;
      this.hat_kinder = !!o.hat_kinder;
      this.heizung_ohne_strom = !!o.heizung_ohne_strom;
      this.hat_radio = o.hat_radio === undefined ? true : !!o.hat_radio;
      this.bargeld_euro = +(o.bargeld_euro || 0);
      this.wasser_tage = +(o.wasser_tage || 0);
      this.gang_erfolg = "";
      this.hat_hausapotheke = !!o.hat_hausapotheke;
      this.hat_powerbank = !!o.hat_powerbank;
      this.powerbank_genutzt = false;
      this.im_auto = false;
      this.kanaele = {};
      this.akut_zu_hause = false;
      this.notruf_stunde = null;
      this.medikamente_tage = this.braucht_medikamente ? +this.bedingung.medikamente_start : 0.0;
      this.akut_erledigt = false;
      this.stunde = 1;
      this.tank_prozent = 40.0;       // gesetzte Annahme
      this.zuhause = true;
      this.hat_gehandelt = false;
      this.meldung = "";
      this.verlauf = [];
      this.akku = +(this.bedingung.akku_start ?? 1.0);
      this.stundeBeginnen();
    }

    appGeht(h = this.stunde) { return !!(this.netz(h) && this.akku > 0); }
    melden(t) { this.meldung = (this.meldung + " " + t).trim(); }

    stundeBeginnen() {
      // Beginn jeder Stunde: offene Informationskanäle festhalten, Akutfall fortschreiben
      const h = this.stunde;
      if (h > STUNDEN_GESAMT) return;
      const offen = new Set();
      if (this.appGeht()) offen.add("app");
      if (this.hat_radio) offen.add("radio");
      if (this.hat_auto && (this.im_auto || (this.bedingung.autoradio_stunden || []).includes(h))) offen.add("autoradio");
      const ab = this.bedingung.warnung_ab;
      if (ab !== null && h >= ab + LAUTSPRECHER.ab_stunden_nach_warnung &&
          (this.bedingung.lautsprecher_stunden || []).includes(h) &&
          (this.istTag(h) || !(LAUTSPRECHER.nur_tags ?? true))) offen.add("lautsprecher");
      this.kanaele[h] = offen;
      if (this.bedingung.akut_ab === h) {
        const schwer = !!this.bedingung.akut_schwer;
        if (!schwer && this.hat_hausapotheke && (this.bedingung.akut_hausapotheke_u ?? 1.0) < AKUT_HAUSAPOTHEKE_LOEST) {
          this.akut_zu_hause = true;
          this.akut_erledigt = true;
          this.melden("Notfall: " + this.akutText() + " Mit deiner Hausapotheke kannst du es selbst versorgen.");
        } else if (schwer && this.appGeht()) {
          this.notruf_stunde = h;
          this.melden("Du rufst 112 an. Der Rettungsdienst ist unterwegs, aber es kann dauern.");
        }
      }
      if (this.notruf_stunde !== null && !this.akut_erledigt &&
          h >= this.notruf_stunde + (this.bedingung.rettung_wartezeit ?? 2)) {
        this.akut_erledigt = true;
        this.melden("Der Rettungsdienst ist da und kümmert sich um den Notfall.");
      }
    }

    offeneKanaele(h = this.stunde) { return this.kanaele[h] || new Set(); }
    radioHoeren(h = this.stunde) { const k = this.offeneKanaele(h); return k.has("radio") || k.has("autoradio"); }
    netz(h = this.stunde) { return +((this.bedingung.netz_schwelle ?? 0) < stufe(NETZ.verfuegbarkeit, h)); }
    leitungswasser(h = this.stunde) { return +((this.bedingung.wasser_schwelle ?? 0) < stufe(WASSER.verfuegbarkeit, h)); }

    warnkanal(h = this.stunde) {
      // Weg der amtlichen Warnung: app, radio, autoradio, lautsprecher oder "" (die Sirene fehlt absichtlich)
      const ab = this.bedingung.warnung_ab;
      if (ab === null || h < ab) return "";
      for (let t = ab; t <= h; t++) {
        const offen = this.offeneKanaele(t);
        for (const k of ["app", "radio", "autoradio", "lautsprecher"]) if (offen.has(k)) return k;
      }
      return "";
    }
    warnung(h = this.stunde) { return +(this.warnkanal(h) !== ""); }

    oeffnung(aktion, h = this.stunde) {
      const zeiten = OEFFNUNG[aktion];
      if (!zeiten) return "offen";
      const u = (START_UHRZEIT + h) % 24;
      const [auf, zu] = zeiten;
      const offen = auf < zu ? (auf <= u && u < zu) : (u >= auf || u < zu);
      if (offen) return "offen";
      return (GESCHLOSSEN_REST[aktion] || 0) > 0 ? "notdienst" : "zu";
    }

    gesperrt(h = this.stunde) {
      const grund = {};
      if (!this.hat_auto) grund.tanken = "kein Auto";
      for (const a of ["einkaufen", "tanken"])
        if (!(a in grund) && this.oeffnung(a, h) === "zu") grund[a] = `zu bis ${OEFFNUNG[a][0]} Uhr`;
      return grund;
    }

    pErfolg(aktion, h = this.stunde) {
      // 1 − (1 − wirksamer Anteil)^Geschäfte; wirksam = Notstrom + (1 − Notstrom) · Restbetrieb
      let anteil = NOTSTROM.anteil[aktion] ?? 1.0;
      const diesel = NOTSTROM.diesel_stunden;
      if (diesel !== null && diesel !== undefined && h > diesel &&
          !(NOTSTROM.diesel_nachschub || ["anlaufstelle"]).includes(aktion)) anteil = 0.0;
      const rest = NOTSTROM.rest_ohne_strom[aktion] ?? 0.0;
      const wirksam = anteil + (1 - anteil) * rest;
      return 1 - (1 - wirksam) ** GESCHAEFTE_IN_REICHWEITE;
    }

    bezahlen(rng) {
      if (this.netz() || !(BARGELD.karte_braucht_netz ?? true)) return 1.0;
      const preis = +BARGELD.einkauf_euro;
      let anteil = preis > 0 ? Math.min(1.0, this.bargeld_euro / preis) : 1.0;
      this.bargeld_euro = Math.max(0.0, this.bargeld_euro - preis * anteil);
      if (anteil < 1.0 && rng.random() < (BARGELD.ohne_bargeld_erfolg ?? 0.0)) anteil = 1.0;
      return anteil;
    }

    nachbarnWeg(h = this.stunde) {
      const tempo = NACHBARN_TEMPO_OPTIONEN[this.bedingung.nachbarn_tempo];
      return rundGerade(Math.min(0.75, tempo * h / 96) * N_NACHBARN);
    }
    nachbarnAnteil(h = this.stunde) { return rund(this.nachbarnWeg(h) / N_NACHBARN, 3); }

    akuterBedarf(h = this.stunde) {
      const ab = this.bedingung.akut_ab;
      return +(ab !== null && h >= ab && !this.akut_erledigt);
    }

    akutText() {
      if (this.bedingung.akut_schwer) {
        return this.hat_kinder ? "Dein Kind hat hohes Fieber und bekommt kaum Luft."
          : "Du bist im Dunkeln auf der Treppe gestürzt. Das Handgelenk ist wohl gebrochen.";
      }
      return this.hat_kinder ? "Dein Kind hat hohes Fieber, und der Fiebersaft ist leer."
        : "Du hast dich an einer Scherbe tief geschnitten. Die Wunde blutet immer wieder.";
    }

    kaeltewelle(h = this.stunde) { return +(!!this.bedingung.kaeltewelle && h >= KAELTEWELLE_AB); }
    istTag(h = this.stunde) { const u = (START_UHRZEIT + h) % 24; return TEMP.tag_von_uhr <= u && u < TEMP.tag_bis_uhr; }
    aussentemperatur(h = this.stunde) {
      const w = this.kaeltewelle(h) ? KAELTE : TEMP;
      return +(this.istTag(h) ? w.aussen_tag : w.aussen_nacht);
    }
    raumtemperatur(hEnde = this.stunde) {
      // Newtonsche Abkühlung wie im ABM: T(h) = T_außen + (T(h−1) − T_außen) · exp(−1/τ)
      const tau = +(this.bedingung.tau_stunden ?? (TEMP.tau_stunden_min + TEMP.tau_stunden_max) / 2);
      const halten = this.heizung_ohne_strom ? TEMP.innen_mit_ofen : -Infinity;
      let t = +TEMP.innen_start;
      for (let h = 1; h <= hEnde; h++) {
        const a = this.aussentemperatur(h);
        t = Math.max(a + (t - a) * Math.exp(-1.0 / tau), Math.min(halten, t));
      }
      return t;
    }
    temperaturStufe(t = this.raumtemperatur()) {
      if (t >= TEMP.warm_schwelle) return "warm";
      return t >= TEMP.kalt_schwelle ? "kuehl" : "kalt";
    }
    uhrzeit(h = this.stunde) {
      const g = START_UHRZEIT + h;
      return [WOCHENTAGE[(START_WOCHENTAG + Math.floor(g / 24)) % 7], String(g % 24).padStart(2, "0") + ":00"];
    }
    tageszeitStunde() { return (START_UHRZEIT + this.stunde) % 24; }
    vorbei() { return this.stunde > STUNDEN_GESAMT || !this.zuhause; }

    entscheiden(wahl, rng) {
      // Führt die Entscheidung der aktuellen Stunde aus und rückt die Uhr vor (wie in Python)
      const voll = this.nachbarnAnteil();
      this.gang_erfolg = "";
      if (wahl in this.gesperrt()) wahl = "abwarten";
      if (["einkaufen", "tanken", "apotheke_arzt"].includes(wahl)) this.gang_erfolg = +(rng.random() < this.pErfolg(wahl));
      const z1 = (x) => x.toFixed(1).replace(".", ",");
      if (wahl === "abwarten") {
        this.meldung = "Du bleibst zu Hause und wartest ab.";
      } else if (wahl === "einkaufen" && !this.gang_erfolg) {
        this.meldung = "Alle Supermärkte in der Nähe sind dunkel und geschlossen. Du kommst ohne Einkäufe zurück.";
      } else if (wahl === "einkaufen") {
        const bezahlt = this.bezahlen(rng);
        const plus = rund(rng.uniform(1.0, 3.0) * (1 - 0.6 * voll) * bezahlt, 1);
        this.vorrat_tage += plus;
        const schlange = voll < 0.3 ? "eine kurze" : "eine lange";
        if (bezahlt === 0) {
          this.meldung = `Ein Markt mit Notstrom hat offen (${schlange} Schlange), aber ohne Netz geht keine ` +
            "Kartenzahlung, und du hast kein Bargeld.";
        } else {
          const zahl = this.netz() ? "mit Karte" : "bar";
          this.wasser_tage += rund(bezahlt, 1);
          this.meldung = `Supermarkt: ${schlange} Schlange, du zahlst ${zahl}. +${z1(plus)} Tage Essen, dazu etwas Trinkwasser.`;
        }
      } else if (wahl === "tanken" && !this.gang_erfolg) {
        this.meldung = "Ohne Strom laufen die Zapfsäulen nicht. Du findest keine Tankstelle mit Notstrom.";
      } else if (wahl === "tanken") {
        const bezahlt = this.bezahlen(rng);
        const plus = rng.uniform(15, 35) * (1 - 0.5 * voll) * bezahlt;
        this.tank_prozent = Math.min(100.0, this.tank_prozent + plus);
        // Kein voller Tank: Notstrom-Tankstellen geben pro Auto nur eine Teilmenge ab
        // (gesetzte Spielannahme wie in szenario.py, 15–35 %, bei langer Schlange weniger)
        if (bezahlt <= 0) this.meldung = "Die Notstrom-Tankstelle nimmt nur Bargeld, und du hast keins.";
        else if (bezahlt < 1) this.meldung = `Notstrom-Tankstelle: +${plus.toFixed(0)} % Tank, mehr reicht dein Bargeld nicht.`;
        else this.meldung = `Notstrom-Tankstelle: +${plus.toFixed(0)} % Tank. Mehr gibt es nicht, die Abgabe pro Auto ist begrenzt.`;
      } else if (wahl === "apotheke_arzt" && !this.gang_erfolg) {
        this.meldung = "Apotheke und Praxis in der Nähe sind ohne Strom geschlossen. Du kommst unversorgt zurück.";
      } else if (wahl === "apotheke_arzt") {
        const art = this.oeffnung("apotheke_arzt") === "notdienst" ? "Die Notdienst-Apotheke" : "Eine Apotheke mit Notstrom";
        const teile = [`${art} hat offen, die Wartezeit ist lang.`];
        if (this.braucht_medikamente) { this.medikamente_tage += 7; teile.push("+7 Tage Medikamente."); }
        if (this.akuterBedarf() && this.bedingung.akut_schwer) {
          teile.push("Für deinen Notfall braucht es den Rettungsdienst. Man schickt dich zum Notruf.");
        } else if (this.akuterBedarf()) {
          this.akut_erledigt = true;
          teile.push("Du bekommst, was du für den Notfall brauchst.");
        }
        this.meldung = teile.join(" ");
      } else if (wahl === "anlaufstelle") {
        const teile = ["Am Notfall-Infopunkt ist es warm, es gibt Informationen und man kann einen Notruf absetzen."];
        if (!this.leitungswasser()) { this.wasser_tage += 1.0; teile.push("Du bekommst Trinkwasser für einen Tag."); }
        this.akku = Math.min(1.0, this.akku + LEUCHTTURM_LADEN);
        teile.push("Dein Handy lädt etwas.");
        if (this.akuterBedarf() && this.bedingung.akut_schwer) {
          if (this.notruf_stunde === null) {
            this.notruf_stunde = this.stunde;
            teile.push("Von hier wird der Rettungsdienst gerufen. Er kommt zu dir nach Hause.");
          }
        } else if (this.akuterBedarf()) {
          this.akut_erledigt = true;
          teile.push("Sanitäter kümmern sich um deinen Notfall.");
        }
        this.meldung = teile.join(" ");
      } else if (wahl === "gebiet_verlassen") {
        this.meldung = "Du fährst zu Verwandten außerhalb des Ausfallgebiets.";
        this.zuhause = false;
      }
      if (wahl !== "abwarten") this.hat_gehandelt = true;
      // Eine Stunde vergeht
      this.vorrat_tage = Math.max(0.0, this.vorrat_tage - 1 / 24);
      if (!this.leitungswasser()) this.wasser_tage = Math.max(0.0, this.wasser_tage - 1 / 24);
      if (this.braucht_medikamente) {
        const vorher = this.medikamente_tage;
        this.medikamente_tage = Math.max(0.0, this.medikamente_tage - 1 / 24);
        if (vorher > 0 && this.medikamente_tage === 0) this.meldung += " Die Medikamente sind aufgebraucht.";
      }
      if (["einkaufen", "apotheke_arzt", "gebiet_verlassen"].includes(wahl) && this.hat_auto)
        this.tank_prozent = Math.max(0.0, this.tank_prozent - 4);
      this.im_auto = this.hat_auto && ["einkaufen", "tanken", "apotheke_arzt", "anlaufstelle"].includes(wahl);
      if (this.im_auto) this.akku = Math.min(1.0, this.akku + AUTO_LADEN);
      const verbrauch = this.netz() ? (NETZ.akku_verbrauch_pro_h ?? 0.02) : (NETZ.akku_verbrauch_ohne_netz_pro_h ?? 0.03);
      this.akku = Math.max(0.0, this.akku - verbrauch);
      if (this.akku === 0 && this.hat_powerbank && !this.powerbank_genutzt) {
        this.akku = 1.0; this.powerbank_genutzt = true;
        this.meldung += " Dein Handy war leer, du lädst es mit der Powerbank.";
      }
      this.stunde += 1;
      this.stundeBeginnen();
    }
  }

  // Neutrale Radiomeldungen (für alle Bedingungen gleich)
  const RADIO = {
    1: "Radio (Batterie): Störung im Stromnetz, Ursache wird geprüft.",
    4: "Radio: Betroffen sind mehrere Stadtteile. Techniker sind unterwegs.",
    9: `Radio: Tagsüber um ${grad(TEMP.aussen_tag)}, nachts um ${grad(TEMP.aussen_nacht)}, Glättegefahr.`,
    16: "Radio: Ampeln sind ausgefallen, bitte vorsichtig fahren.",
    20: "Radio: Mobilfunk ist in weiten Teilen ausgefallen. Notruf über Infopunkte.",
    30: "Radio: Die Wiederherstellung dauert voraussichtlich länger.",
    40: "Radio: Bitte achten Sie auf ältere Nachbarinnen und Nachbarn.",
    52: "Radio: Ein Ende des Ausfalls ist noch nicht absehbar.",
    64: "Radio: Die Reparaturen dauern an. Bitte halten Sie durch und helfen Sie einander.",
  };
  RADIO[WASSER_AB ?? 999] = "Radio: In vielen Haushalten kommt kein Leitungswasser mehr. Trinkwasser an den Infopunkten.";
  function radiomeldung(stunde, kaeltewelle = false) {
    if (kaeltewelle && KAELTEWELLE_AB <= stunde && stunde < KAELTEWELLE_AB + 16) return KAELTE_RADIO;
    const s = Object.keys(RADIO).map(Number).filter((h) => h <= stunde);
    return s.length ? RADIO[Math.max(...s)] : "";
  }
  const WARNTEXT = "AMTLICHE WARNUNG: Großflächiger Stromausfall, Dauer unbestimmt. " +
    "Bleiben Sie möglichst zu Hause, legen Sie Wasser und Lebensmittel bereit, Notruf nur in echten Notfällen.";

  // --------------------------------------------------------------------------
  // Teilnahmecode (wie teilnahmecode.py): 6 Zeichen, Prüfzeichen mit Gewichten 1,3,5,7,9 mod 32
  // --------------------------------------------------------------------------
  const ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
  const LAENGE = 6;
  const pruefzeichen = (f) => ALPHABET[[...f].reduce((s, c, i) => s + (2 * i + 1) * ALPHABET.indexOf(c), 0) % ALPHABET.length];
  const normalisieren = (e) => e.toUpperCase().split(/\s+/).join("").replace(/-/g, "");
  function istGueltig(code) {
    code = normalisieren(code);
    if (code.length !== LAENGE || [...code].some((c) => !ALPHABET.includes(c))) return false;
    return pruefzeichen(code.slice(0, 5)) === code[5];
  }
  function fehlertext(code) {
    code = normalisieren(code);
    if (code.length !== LAENGE) return `Der Code hat ${LAENGE} Zeichen.`;
    const falsch = [...code].filter((c) => !ALPHABET.includes(c));
    if (falsch.length) return `Das Zeichen „${falsch[0]}“ kommt im Code nicht vor (es gibt kein I, O, 0 oder 1).`;
    if (!istGueltig(code)) return "Der Code stimmt nicht. Bitte noch einmal genau abtippen.";
    return "";
  }
  function neuerCode(rng) {
    let f = "";
    for (let i = 0; i < 5; i++) f += ALPHABET[rng.integers(0, ALPHABET.length)];
    return f + pruefzeichen(f);
  }

  // --------------------------------------------------------------------------
  // Spielangaben (wie FRAGEN_SPIEL in fragebogen.py, gleiche Reihenfolge)
  // --------------------------------------------------------------------------
  const FRAGEN_SPIEL = [
    { spalte: "kinder", typ: "janein", text: "Leben Kinder in deinem Haushalt?" },
    { spalte: "auto", typ: "janein", text: "Hat dein Haushalt ein Auto?" },
    { spalte: "vorrat_tage", typ: "zahl", min: 0, max: 21, dezimal: true,
      text: "Für wie viele Tage hättest du zu Hause genug Lebensmittel, die man ohne Strom essen kann " +
            "(ohne Kühlschrank und Herd)? (z. B. 2,5)" },
    { spalte: "medikamente", typ: "janein",
      text: "Braucht jemand in deinem Haushalt regelmäßig Medikamente, die nach wenigen Tagen ausgehen würden?" },
    { spalte: "heizung_ohne_strom", typ: "janein",
      text: "Hast du eine Heizmöglichkeit, die ohne Strom funktioniert (z. B. Kamin- oder Holzofen)?" },
    { spalte: "kanal_batterieradio", typ: "janein",
      text: "Hast du ein Radio, das ohne Steckdose funktioniert (Batterie, Kurbel, Solar, Autoradio)?" },
    { spalte: "bargeld", typ: "auswahl", optionen: [["unter 50 €", 1], ["50–150 €", 2], ["150–300 €", 3], ["über 300 €", 4]],
      text: "Wie viel Bargeld hast du ungefähr zu Hause?" },
    { spalte: "wasser_tage", typ: "zahl", min: 0, max: 21, dezimal: true,
      text: "Für wie viele Tage hättest du Trinkwasser in Flaschen oder Kanistern (etwa 2 Liter pro Person und Tag)?" },
    { spalte: "vorsorge_hausapotheke", typ: "janein",
      text: "Hast du eine Hausapotheke mit Fiebermittel, Schmerzmittel und Verbandszeug?" },
    { spalte: "vorsorge_powerbank", typ: "janein", text: "Hast du eine geladene Powerbank für dein Handy?" },
  ];
  const BARGELD_KLASSENMITTE = { 1: 25, 2: 100, 3: 225, 4: 400 };
  function pruefeZahl(frage, eingabe) {
    const roh = eingabe.trim().replace(",", ".");
    if (!roh) return [null, "Bitte eine Zahl eingeben."];
    const wert = Number(roh);
    if (!Number.isFinite(wert)) return [null, "Das ist keine Zahl."];
    if (!frage.dezimal && wert !== Math.trunc(wert)) return [null, "Bitte eine ganze Zahl eingeben."];
    if (wert < frage.min || wert > frage.max) return [null, `Bitte einen Wert zwischen ${frage.min} und ${frage.max} eingeben.`];
    return [frage.dezimal ? rund(wert, 1) : Math.trunc(wert), ""];
  }

  // Gesamtreaktion nach der ersten Warnung (Wortlaut wie RK01 im Fragebogen, Du-Form)
  const REAKTION_OPTIONEN = [
    ["Ich tue gezielt das Nötige: gut versorgt zu Hause bleiben oder gezielt besorgen, was fehlt.", ["adaptiv", ""]],
    ["Ich suche zuerst weitere Informationen, bevor ich etwas unternehme.", ["informieren", ""]],
    ["Ich warte erst einmal ab, wie sich die Lage entwickelt.", ["abwarten", ""]],
    ["Ich besorge so viel wie möglich, solange es noch etwas gibt.", ["maladaptiv", "horten"]],
    ["Ich versuche, nicht weiter daran zu denken.", ["maladaptiv", "verdraengen"]],
  ];

  // --------------------------------------------------------------------------
  // Logbuch: dieselben Dateien und Spalten wie game/logbuch.py, aber im Speicher.
  // Am Ende lädt man sie als ZIP herunter (nichts verlässt den Rechner von selbst).
  // --------------------------------------------------------------------------
  const VERSION = "0.7-web";
  const SPALTEN_CODE = ["person", "teilnahmecode"];
  const SPALTEN_SETUP = ["person", "kinder", "auto", "vorrat_tage", "medikamente", "heizung_ohne_strom",
    "kanal_batterieradio", "bargeld", "wasser_tage", "vorsorge_hausapotheke", "vorsorge_powerbank"];
  const SPALTEN_GAME = ["person", "stunde", "warnung", "nachbarn", "handeln", "aktion", "reaktionszeit_s",
    "reaktion", "reaktion_detail"];
  const SPALTEN_VERLAUF = SPALTEN_GAME.concat(["wahl", "wochentag", "uhrzeit", "vorrat_tage", "tank_prozent",
    "raumtemperatur", "medikamente_tage", "akuter_bedarf", "kaeltewelle", "warnung_ab", "nachbarn_tempo",
    "medikamente_start", "akut_ab", "kaeltewelle_zugeteilt", "aussentemperatur", "tau_stunden", "netz", "warnkanal",
    "leitungswasser", "wasser_tage", "bargeld_euro", "gesperrt", "gang_erfolg", "netz_schwelle", "wasser_schwelle",
    "akku", "radio_hoeren", "kanaele", "akut_schwer", "akut_zu_hause", "notruf_stunde"]);

  const zeitstempel = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")} ` +
    `${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}:${String(d.getSeconds()).padStart(2, "0")}`;

  class Logbuch {
    constructor(test = false, jetzt = new Date()) {
      this.test = test;
      const p = (n) => String(n).padStart(2, "0");
      // Spiel-ID JJMMTTHHMMSS wie in Python
      this.person = Number(`${p(jetzt.getFullYear() % 100)}${p(jetzt.getMonth() + 1)}${p(jetzt.getDate())}` +
        `${p(jetzt.getHours())}${p(jetzt.getMinutes())}${p(jetzt.getSeconds())}`);
      this.meta = { person: this.person, version: VERSION, test, start: zeitstempel(jetzt), abgebrochen: true,
        hinweis: "Browser-Version (site/apps/spiel). Prototyp; Personendaten kommen über den Teilnahmecode aus dem Online-Survey." };
      this.code = null; this.setup = null; this.game = []; this.verlauf = [];
      this.gameOffen = true; this.verlaufOffen = null;
    }
    sitzungBeginnen(teilnahmecode, antworten, bedingung) {
      this.meta.teilnahmecode = teilnahmecode;
      this.meta.modus = this.test ? "test" : (teilnahmecode === null ? "demo" : "echt");
      if (teilnahmecode !== null) this.code = { person: this.person, teilnahmecode };
      this.setup = { person: this.person, ...antworten };
      this.meta.bedingung = { ...bedingung };
    }
    reaktionMerken(stunde, wert, rt) {
      this.meta.reaktion = { stunde, reaktion: wert[0], reaktion_detail: wert[1], reaktionszeit_s: rund(rt, 2) };
    }
    entscheidung(s, wahl, rt, reaktion = "", detail = "") {
      // VOR s.entscheiden() aufrufen, damit die Zeile den gezeigten Reiz beschreibt
      const handeln = +(wahl !== "abwarten");
      const zeile = { person: this.person, stunde: s.stunde, warnung: s.warnung(), nachbarn: s.nachbarnAnteil(),
        handeln, aktion: handeln ? wahl : "", reaktionszeit_s: rund(rt, 2), reaktion, reaktion_detail: detail };
      if (this.gameOffen) {
        this.game.push(zeile);
        if (handeln) { this.gameOffen = false; this.meta.erste_handlung_stunde = s.stunde; this.meta.erste_handlung = wahl; }
      }
      const [tag, uhr] = s.uhrzeit();
      const b = s.bedingung;
      this.verlaufOffen = { ...zeile, wahl, wochentag: tag, uhrzeit: uhr, vorrat_tage: rund(s.vorrat_tage, 2),
        tank_prozent: rund(s.tank_prozent, 1), raumtemperatur: rund(s.raumtemperatur(), 1),
        medikamente_tage: s.braucht_medikamente ? rund(s.medikamente_tage, 2) : "",
        akuter_bedarf: s.akuterBedarf(), kaeltewelle: s.kaeltewelle(), kaeltewelle_zugeteilt: +!!b.kaeltewelle,
        warnung_ab: b.warnung_ab, nachbarn_tempo: b.nachbarn_tempo, medikamente_start: b.medikamente_start,
        akut_ab: b.akut_ab, aussentemperatur: s.aussentemperatur(), tau_stunden: b.tau_stunden ?? "",
        netz: s.netz(), warnkanal: s.warnkanal(), leitungswasser: s.leitungswasser(),
        wasser_tage: rund(s.wasser_tage, 2), bargeld_euro: Math.round(s.bargeld_euro),
        gesperrt: Object.keys(s.gesperrt()).sort().join("|"), gang_erfolg: "",
        netz_schwelle: b.netz_schwelle ?? "", wasser_schwelle: b.wasser_schwelle ?? "",
        akku: rund(s.akku, 2), radio_hoeren: +s.radioHoeren(), kanaele: [...s.offeneKanaele()].sort().join("|"),
        akut_schwer: +!!b.akut_schwer, akut_zu_hause: +s.akut_zu_hause,
        notruf_stunde: s.notruf_stunde === null ? "" : s.notruf_stunde };
    }
    ergebnis(s) {
      if (!this.verlaufOffen) return;
      this.verlaufOffen.gang_erfolg = s.gang_erfolg;
      this.verlauf.push(this.verlaufOffen);
      this.verlaufOffen = null;
    }
    abschliessen(regulaer = true, jetzt = new Date()) {
      this.meta.abgebrochen = !regulaer;
      this.meta.ende = zeitstempel(jetzt);
      if (!this.setup) this.meta.abbruch_im_fragebogen = true;
    }
    // CSV wie Pythons csv.DictWriter (Komma, Anführungszeichen nur wenn nötig)
    static csv(spalten, zeilen) {
      const feld = (v) => {
        if (v === null || v === undefined) return "";
        if (typeof v === "boolean") return v ? "True" : "False";
        const t = String(v);
        return /[",\n\r]/.test(t) ? `"${t.replace(/"/g, '""')}"` : t;
      };
      return [spalten.join(","), ...zeilen.map((z) => spalten.map((k) => feld(z[k])).join(","))].join("\r\n") + "\r\n";
    }
    dateien() {
      // {Dateiname: Inhalt} – dieselben Namen wie game/logs/sitzung_<id>_*.csv
      const p = `sitzung_${this.person}`;
      const d = {};
      if (this.code) d[`${p}_code.csv`] = Logbuch.csv(SPALTEN_CODE, [this.code]);
      if (this.setup) {
        d[`${p}_setup.csv`] = Logbuch.csv(SPALTEN_SETUP, [this.setup]);
        d[`${p}_game_long.csv`] = Logbuch.csv(SPALTEN_GAME, this.game);
        d[`${p}_verlauf.csv`] = Logbuch.csv(SPALTEN_VERLAUF, this.verlauf);
      }
      d[`${p}_meta.json`] = JSON.stringify(this.meta, null, 2);
      return d;
    }
  }

  // --------------------------------------------------------------------------
  // Bot (nur Tests): wie App._bot_merkmale / bot_reaktion / bot_entscheidung in spiel.py,
  // mit den „wahren“ Parametern aus daten/wahre_parameter.json. Kein Modell eines Menschen.
  // --------------------------------------------------------------------------
  class Bot {
    constructor(rng) { this.rng = rng; this.w = DATEN.bot; this.u = null; this.person = null; }
    antwort(frage) {
      const r = this.rng, sp = frage.spalte;
      if (sp === "vorrat_tage" || sp === "wasser_tage") return rund(clip(r.gamma2(1.5), 0, 21), 1);
      if (sp === "bargeld") return r.auswahl([1, 1, 2, 2, 3, 4]);
      const p = { kinder: 0.3, auto: 0.75, medikamente: 0.3, heizung_ohne_strom: 0.15, kanal_batterieradio: 0.5,
        vorsorge_hausapotheke: 0.6, vorsorge_powerbank: 0.4 }[sp];
      return +(r.random() < p);
    }
    merkmale(s, antworten, reaktion = ["", ""]) {
      const w = this.w, r = this.rng;
      if (this.u === null) {
        this.u = r.normal(0, w.sd_person);
        this.person = { bedrohung: r.normal(), bewaeltigung: r.normal(), furcht_c: r.normal(0, 0.7),
          beachten_c: r.normal(), alter: Math.trunc(clip(r.normal(48, 17), 18, 88)) };
      }
      const bp = this.person, a = antworten, [re, detail] = reaktion;
      return { Intercept: 1.0, log_stunde: Math.log(s.stunde), warnung: s.warnung(), nachbarn: s.nachbarnAnteil(),
        umwelt: 0.0, warnkanal_app: +(s.warnkanal() === "app"), bedrohung: bp.bedrohung, bewaeltigung: bp.bewaeltigung,
        bedrohung_x_bewaeltigung: bp.bedrohung * bp.bewaeltigung, furcht_c: bp.furcht_c,
        warnung_x_beachten: s.warnung() * bp.beachten_c, vorrat_tage: a.vorrat_tage, kinder: a.kinder, auto: a.auto,
        alter_10: bp.alter / 10, medikamente: a.medikamente, heizung_ohne_strom: a.heizung_ohne_strom,
        reaktion_informieren: +(re === "informieren"), reaktion_abwarten: +(re === "abwarten"),
        reaktion_horten: +(re === "maladaptiv" && detail === "horten"),
        reaktion_verdraengen: +(re === "maladaptiv" && detail === "verdraengen") };
    }
    static linear(k, x) { return Object.entries(k).reduce((s, [n, w]) => s + w * (x[n] || 0), 0); }
    static softmax(nutzen) {
      const m = Math.max(...nutzen), e = nutzen.map((u) => Math.exp(u - m)), s = e.reduce((a, b) => a + b, 0);
      return e.map((v) => v / s);
    }
    reaktion(s, antworten) {
      const x = this.merkmale(s, antworten), w = this.w;
      const reaktionen = ["adaptiv", ...Object.keys(w.reaktion)];
      const nutzen = [0, ...reaktionen.slice(1).map((r) => Bot.linear(w.reaktion[r], x))];
      const r = this.rng.auswahl(reaktionen, Bot.softmax(nutzen));
      if (r !== "maladaptiv") return [r, ""];
      return ["maladaptiv", this.rng.random() < w.reaktion_detail.horten ? "horten" : "verdraengen"];
    }
    entscheidung(s, antworten, reaktion) {
      const x = this.merkmale(s, antworten, reaktion), w = this.w;
      const eta = Bot.linear(w.handeln, x) + w.game_verschiebung + this.u;
      const p = w.link === "cloglog" ? 1 - Math.exp(-Math.exp(eta)) : 1 / (1 + Math.exp(-eta));
      const notfall = !!(s.akuterBedarf() && s.notruf_stunde === null);
      if (!notfall && this.rng.random() >= p) return "abwarten";
      const gesperrt = s.gesperrt();
      const nutzen = ["einkaufen" in gesperrt || notfall ? -Infinity : 0.0];
      for (const akt of ENTSCHEIDUNGEN.slice(2)) {
        const k = w.aktion[akt];
        if (!k || akt in gesperrt) { nutzen.push(-Infinity); continue; }
        let bonus = 0.0;
        if (notfall && (akt === "apotheke_arzt" || akt === "anlaufstelle")) bonus = 2.0;
        if (notfall && s.bedingung.akut_schwer && akt === "apotheke_arzt") bonus = 0.0;
        nutzen.push(Bot.linear(k, x) + bonus);
      }
      return this.rng.auswahl(ENTSCHEIDUNGEN.slice(1), Bot.softmax(nutzen));
    }
  }

  // Ein kompletter Bot-Durchlauf ohne Grafik
  function botDurchlauf(seed, jetzt) {
    const rng = new Zufall(seed);
    const log = new Logbuch(true, jetzt);
    const bedingung = zieheBedingung(rng);
    const bot = new Bot(rng);
    const code = neuerCode(rng);
    const antworten = {};
    for (const f of FRAGEN_SPIEL) antworten[f.spalte] = bot.antwort(f);
    log.sitzungBeginnen(code, antworten, bedingung);
    const s = neuerStand(bedingung, antworten);
    let reaktion = ["", ""];
    while (!s.vorbei()) {
      if (s.warnung() && reaktion[0] === "") {
        reaktion = bot.reaktion(s, antworten);
        log.reaktionMerken(s.stunde, reaktion, 0.5 + rng.random() * 3);
      }
      const wahl = bot.entscheidung(s, antworten, reaktion);
      log.entscheidung(s, wahl, Math.max(0.01, rng.uniform(0.4, 6)), ...reaktion);
      s.entscheiden(wahl, rng);
      log.ergebnis(s);
    }
    log.abschliessen(true, jetzt);
    return log;
  }

  function neuerStand(bedingung, a) {
    return new Spielstand({ bedingung, hat_auto: !!a.auto, vorrat_tage: +a.vorrat_tage,
      braucht_medikamente: !!a.medikamente, hat_kinder: !!a.kinder, heizung_ohne_strom: !!a.heizung_ohne_strom,
      hat_radio: !!(a.kanal_batterieradio ?? 1), bargeld_euro: BARGELD_KLASSENMITTE[a.bargeld] || 0,
      wasser_tage: +(a.wasser_tage || 0), hat_hausapotheke: !!a.vorsorge_hausapotheke, hat_powerbank: !!a.vorsorge_powerbank });
  }

  // --------------------------------------------------------------------------
  // ZIP ohne Bibliothek (Methode „stored“, ohne Kompression; die CSV-Dateien sind klein)
  // --------------------------------------------------------------------------
  const CRC = (() => { const t = new Uint32Array(256); for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
  const crc32 = (b) => { let c = 0xFFFFFFFF; for (const x of b) c = CRC[(c ^ x) & 0xFF] ^ (c >>> 8); return (c ^ 0xFFFFFFFF) >>> 0; };
  function zip(dateien) {
    const enc = new TextEncoder(), teile = [], zentral = []; let pos = 0;
    const kopf = (n) => new DataView(new ArrayBuffer(n));
    for (const [name, inhalt] of Object.entries(dateien)) {
      const nb = enc.encode(name), db = enc.encode(inhalt), crc = crc32(db);
      const lokal = kopf(30);
      lokal.setUint32(0, 0x04034b50, true); lokal.setUint16(4, 20, true); lokal.setUint16(6, 0x0800, true);
      lokal.setUint32(14, crc, true); lokal.setUint32(18, db.length, true); lokal.setUint32(22, db.length, true);
      lokal.setUint16(26, nb.length, true);
      teile.push(lokal, nb, db);
      const z = kopf(46);
      z.setUint32(0, 0x02014b50, true); z.setUint16(4, 20, true); z.setUint16(6, 20, true); z.setUint16(8, 0x0800, true);
      z.setUint32(16, crc, true); z.setUint32(20, db.length, true); z.setUint32(24, db.length, true);
      z.setUint16(28, nb.length, true); z.setUint32(42, pos, true);
      zentral.push(z, nb);
      pos += 30 + nb.length + db.length;
    }
    const groesse = zentral.reduce((s, t) => s + (t.byteLength ?? t.length), 0);
    const ende = kopf(22);
    ende.setUint32(0, 0x06054b50, true); ende.setUint16(8, zentral.length / 2, true); ende.setUint16(10, zentral.length / 2, true);
    ende.setUint32(12, groesse, true); ende.setUint32(16, pos, true);
    return new Blob([...teile, ...zentral, ende].map((t) => (t instanceof DataView ? t.buffer : t)), { type: "application/zip" });
  }

  const L = { DATEN, Zufall, TEMP, KAELTE, OEFFNUNG, NOTSTROM, WASSER, LAUTSPRECHER, STUNDEN_GESAMT, N_NACHBARN,
    ENTSCHEIDUNGEN, BESCHRIFTUNG, START_UHRZEIT, WARNTEXT, REAKTION_OPTIONEN, FRAGEN_SPIEL, BARGELD_KLASSENMITTE,
    ALPHABET, LAENGE, zieheBedingung, Spielstand, neuerStand, radiomeldung, pruefeZahl, istGueltig, fehlertext,
    normalisieren, neuerCode, Logbuch, Bot, botDurchlauf, zip, VERSION };
  globalThis.Logik72 = L;
  if (typeof module !== "undefined") module.exports = L;
})();
