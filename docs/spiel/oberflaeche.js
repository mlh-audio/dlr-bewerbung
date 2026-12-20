/*
  72 STUNDEN OHNE STROM – OBERFLÄCHE FÜR DEN BROWSER
  ==================================================
  Zeichnet das Spiel auf ein <canvas> (1200 × 780 Punkte, wie das PyGame-Fenster) und
  reagiert auf Maus, Finger und Tastatur. Die Regeln stehen in logik.js.

  Aufbau wie in game/spiel.py: Jede Szene hat
      zeichnen(ctx)   malt sich
      klick(x, y)     Maus/Finger (Koordinaten im 1200×780-Raster)
      taste(e)        Tastatur
      update(dt)      Animation (dt in Sekunden)
      bot()           was der Bot tun würde (nur mit ?bot=1)
  Szenen: Einwilligung → Codeeingabe → Fragebogen → Einfuehrung → Spiel → Ende

  Adresse-Parameter (alle optional):
      ?code=K7M2Q7   Teilnahmecode aus dem Online-Fragebogen vorausfüllen (Link aus SoSci)
      ?bot=1         ein Bot spielt (nur Tests; Logs gelten als Test)
      ?schnell=1     ohne Animation zwischen den Stunden
      ?seed=5        Zufallsstartwert (Bot-Tests reproduzierbar)
      ?bis=28        Bot hält in dieser Stunde an (für Bildschirmfotos)

  Datenschutz: Das Spiel schickt nichts ins Netz. Die Logs liegen nur im Speicher dieser
  Seite und gehen verloren, wenn man sie am Ende nicht herunterlädt.
*/
(function () {
  "use strict";
  const L = globalThis.Logik72;
  const BREITE = 1200, HOEHE = 780;
  const WEISS = "rgb(245,245,240)", SCHWARZ = "rgb(20,20,25)", GRAU = "rgb(120,125,135)",
    HELLGRAU = "rgb(200,203,210)", DUNKEL = "rgb(35,38,48)", PANEL = "rgb(48,52,64)", ROT = "rgb(200,45,45)",
    GELB = "rgb(250,200,80)", GRUEN = "rgb(80,170,110)", BLAU = "rgb(70,130,200)", ORANGE = "rgb(230,140,50)",
    FEHLER = "rgb(255,120,120)";
  const SCHRIFT = '"Helvetica Neue", Helvetica, Arial, "DejaVu Sans", sans-serif';
  const SPIELFELD = { x: 20, y: 20, w: 700, h: 540 };
  const SEITE = { x: 740, y: 20, w: 440, h: 540 };
  const UEBERGANG_S = 1.1;

  const param = new URLSearchParams(location.search);
  const ARG = { bot: param.get("bot") === "1", schnell: param.get("schnell") === "1",
    seed: param.has("seed") ? Number(param.get("seed")) : null, bis: param.has("bis") ? Number(param.get("bis")) : null,
    code: param.get("code") || "" };

  const canvas = document.getElementById("spiel");
  const ctx = canvas.getContext("2d");
  const eingabe = document.getElementById("eingabe");   // echtes Textfeld (Handy-Tastatur)
  const huelle = document.getElementById("huelle");
  let maus = { x: -1, y: -1 };

  // ------------------------------------------------------------------------
  // Zeichenhilfen (entsprechen text/umbrechen/textblock in spiel.py)
  // ------------------------------------------------------------------------
  const font = (g, fett) => `${fett ? "bold " : ""}${g}px ${SCHRIFT}`;
  function text(inhalt, x, y, g = 20, farbe = WEISS, fett = false, zentriert = false) {
    ctx.font = font(g, fett);
    ctx.fillStyle = farbe;
    ctx.textAlign = zentriert ? "center" : "left";
    ctx.textBaseline = zentriert ? "middle" : "top";
    ctx.fillText(inhalt, x, y);
    return ctx.measureText(inhalt).width;
  }
  function breite(inhalt, g, fett = false) { ctx.font = font(g, fett); return ctx.measureText(inhalt).width; }
  function umbrechen(inhalt, g, max, fett = false) {
    const zeilen = []; let akt = "";
    for (const wort of inhalt.split(/\s+/)) {
      const probe = (akt + " " + wort).trim();
      if (breite(probe, g, fett) <= max) akt = probe; else { zeilen.push(akt); akt = wort; }
    }
    if (akt) zeilen.push(akt);
    return zeilen;
  }
  function textblock(inhalt, x, y, max, g = 20, farbe = WEISS, fett = false, abstand = 1.3) {
    for (const z of umbrechen(inhalt, g, max, fett)) { text(z, x, y, g, farbe, fett); y += Math.trunc(g * abstand); }
    return y;
  }
  function rechteck(x, y, w, h, farbe, radius = 0) {
    ctx.fillStyle = farbe;
    ctx.beginPath();
    if (radius) ctx.roundRect(x, y, w, h, radius); else ctx.rect(x, y, w, h);
    ctx.fill();
  }
  function kreis(x, y, r, farbe) { ctx.fillStyle = farbe; ctx.beginPath(); ctx.arc(x, y, r, 0, 2 * Math.PI); ctx.fill(); }
  function vieleck(punkte, farbe) {
    ctx.fillStyle = farbe; ctx.beginPath();
    punkte.forEach(([px, py], i) => (i ? ctx.lineTo(px, py) : ctx.moveTo(px, py)));
    ctx.closePath(); ctx.fill();
  }
  const rgb = (c) => `rgb(${c.map(Math.trunc).join(",")})`;
  const heller = (farbe) => farbe.replace(/\d+/g, (z) => Math.min(255, +z + 30));
  const innen = (r, x, y) => x >= r.x && x <= r.x + r.w && y >= r.y && y <= r.y + r.h;

  // Knopf mit optionaler Taste (wie Knopf in spiel.py)
  class Knopf {
    constructor(x, y, w, h, beschriftung, wert, taste = null, farbe = BLAU) {
      Object.assign(this, { x, y, w, h, beschriftung, wert, taste, farbe });
    }
    zeichnen(aktiv = true, gewaehlt = false) {
      let farbe = aktiv ? this.farbe : GRAU;
      if (aktiv && innen(this, maus.x, maus.y)) farbe = heller(farbe);
      rechteck(this.x, this.y, this.w, this.h, farbe, 10);
      if (gewaehlt) { ctx.strokeStyle = GELB; ctx.lineWidth = 3; ctx.beginPath(); ctx.roundRect(this.x, this.y, this.w, this.h, 10); ctx.stroke(); }
      const zeilen = umbrechen(this.beschriftung, 20, this.w - 16, true);
      const y0 = this.y + this.h / 2 - (zeilen.length - 1) * 12;
      if (this.taste && this.taste !== this.beschriftung) text(this.taste, this.x + 10, this.y + 6, 15, HELLGRAU);
      zeilen.forEach((z, i) => text(z, this.x + this.w / 2, y0 + i * 24, 20, WEISS, true, true));
    }
    getroffen(x, y) { return innen(this, x, y); }
    taste_passt(e) { return !!this.taste && e.key.toLowerCase() === this.taste.toLowerCase(); }
  }

  // Textfeld über dem Canvas (damit Handys ihre Tastatur zeigen)
  function feldZeigen(x, y, w, h, groesse, wert, maxlen, modus) {
    const s = huelle.clientWidth / BREITE;
    Object.assign(eingabe.style, { display: "block", left: x * s + "px", top: y * s + "px", width: w * s + "px",
      height: h * s + "px", fontSize: groesse * s + "px" });
    eingabe.maxLength = maxlen;
    eingabe.inputMode = modus;
    eingabe.dataset.pos = JSON.stringify([x, y, w, h, groesse]);
    if (eingabe.value !== wert) eingabe.value = wert;
    if (!ARG.bot) eingabe.focus({ preventScroll: true });
  }
  function feldVerbergen() { eingabe.style.display = "none"; eingabe.blur(); }

  // ------------------------------------------------------------------------
  // Szene 1: Einwilligung
  // ------------------------------------------------------------------------
  class Einwilligung {
    constructor(app) { this.app = app; this.weiter = new Knopf(BREITE / 2 - 170, 620, 340, 60, "Einverstanden, weiter", true, "Enter", GRUEN); }
    klick(x, y) { if (this.weiter.getroffen(x, y)) this.app.wechsel(new Codeeingabe(this.app)); }
    taste(e) { if (e.key === "Enter") this.app.wechsel(new Codeeingabe(this.app)); }
    update() {}
    zeichnen() {
      ctx.fillStyle = DUNKEL; ctx.fillRect(0, 0, BREITE, HOEHE);
      text("72 Stunden ohne Strom", BREITE / 2, 110, 52, WEISS, true, true);
      text("Ein Serious-Game-Prototyp zur Erhebung von Verhalten in einer Krise", BREITE / 2, 170, 22, HELLGRAU, false, true);
      const absaetze = [
        "Du erlebst einen großflächigen Stromausfall Stunde für Stunde. In jeder Spielstunde entscheidest du, " +
        "was du tust: abwarten, einkaufen, tanken, zur Apotheke oder zum Arzt gehen, einen Notfall-Infopunkt " +
        "aufsuchen oder das Gebiet verlassen.",
        "Vorher gibst du den Teilnahmecode ein, den du am Ende des Online-Fragebogens bekommen hast, und beantwortest " +
        "zehn kurze Fragen zu deinem Haushalt. Über den Code werden deine Fragebogen-Antworten und deine " +
        "Spielentscheidungen zusammengeführt. Gespeichert werden deine Entscheidungen und wie lange du für jede " +
        "brauchst (Reaktionszeit). Kein Name, keine E-Mail.",
        "Diese Browser-Version sendet nichts. Die Daten bleiben in diesem Browserfenster; am Ende kannst du sie als " +
        "ZIP-Datei herunterladen. Ohne Download sind sie beim Schließen weg.",
      ];
      let y = 240;
      for (const a of absaetze) y = textblock(a, 200, y, BREITE - 400, 21, WEISS) + 16;
      this.weiter.zeichnen();
    }
    bot() { this.app.wechsel(new Codeeingabe(this.app)); }
  }

  // ------------------------------------------------------------------------
  // Szene 2a: Teilnahmecode
  // ------------------------------------------------------------------------
  class Codeeingabe {
    constructor(app) {
      this.app = app; this.fehler = "";
      this.weiter = new Knopf(BREITE / 2 - 110, 470, 220, 60, "Weiter", "weiter", "Enter", GRUEN);
      this.demo = new Knopf(BREITE / 2 - 280, 640, 560, 50, "Ohne Code spielen (Demo, wird nicht ausgewertet)", "demo", null, GRAU);
      feldZeigen(BREITE / 2 - 170, 340, 340, 80, 44, L.normalisieren(ARG.code).slice(0, L.LAENGE), L.LAENGE, "text");
      eingabe.style.textTransform = "uppercase";
      eingabe.style.letterSpacing = "0.3em";
    }
    bestaetigen() {
      this.fehler = L.fehlertext(eingabe.value);
      if (!this.fehler) { const c = L.normalisieren(eingabe.value); this.ende(); this.app.codeFertig(c); }
    }
    ende() { feldVerbergen(); eingabe.style.textTransform = ""; eingabe.style.letterSpacing = ""; }
    klick(x, y) {
      if (this.demo.getroffen(x, y)) { this.ende(); this.app.codeFertig(null); }
      else if (this.weiter.getroffen(x, y)) this.bestaetigen();
    }
    taste(e) { if (e.key === "Enter") this.bestaetigen(); }
    update() {}
    zeichnen() {
      ctx.fillStyle = DUNKEL; ctx.fillRect(0, 0, BREITE, HOEHE);
      text("Dein Teilnahmecode", BREITE / 2, 150, 40, WEISS, true, true);
      textblock("Am Ende des Online-Fragebogens hast du einen Code aus sechs Zeichen bekommen (z. B. K7M2Q7). " +
        "Gib ihn hier ein. Groß- und Kleinschreibung ist egal.", 260, 210, BREITE - 520, 21, HELLGRAU);
      rechteck(BREITE / 2 - 170, 340, 340, 80, WEISS, 10);
      if (this.fehler) text(this.fehler, BREITE / 2, 440, 20, FEHLER, false, true);
      this.weiter.zeichnen();
      this.demo.zeichnen();
    }
    bot() { eingabe.value = L.neuerCode(this.app.rng); this.bestaetigen(); }
  }

  // ------------------------------------------------------------------------
  // Szene 2b: kurze Angaben für den Spielablauf
  // ------------------------------------------------------------------------
  class Fragebogen {
    constructor(app) {
      this.app = app; this.nr = 0; this.antworten = {}; this.fehler = "";
      this.zurueck = new Knopf(60, HOEHE - 90, 150, 50, "Zurück", "zurück", null, GRAU);
      this.vorbereiten();
    }
    get frage() { return L.FRAGEN_SPIEL[this.nr]; }
    vorbereiten() {
      // Zahlenfragen bekommen ein echtes Textfeld; beim Zurückgehen steht die alte Antwort drin
      if (this.frage.typ === "zahl") {
        const alt = this.antworten[this.frage.spalte];
        feldZeigen(BREITE / 2 - 120, 390, 240, 64, 34, alt === undefined ? "" : String(alt).replace(".", ","), 5, "decimal");
      } else feldVerbergen();
    }
    knoepfe() {
      const typ = this.frage.typ;
      if (typ === "janein") return [new Knopf(BREITE / 2 - 230, 420, 200, 70, "Ja", 1, "J"), new Knopf(BREITE / 2 + 30, 420, 200, 70, "Nein", 0, "N")];
      if (typ === "auswahl") {
        const opt = this.frage.optionen, b = 200, l = 20, x0 = BREITE / 2 - (opt.length * b + (opt.length - 1) * l) / 2;
        return opt.map(([lab, w], i) => new Knopf(x0 + i * (b + l), 420, b, 80, lab, w, String(i + 1)));
      }
      return [new Knopf(BREITE / 2 - 100, 480, 200, 60, "Weiter", "weiter", "Enter", GRUEN)];
    }
    beantworten(wert) {
      this.antworten[this.frage.spalte] = wert; this.fehler = "";
      if (this.nr + 1 < L.FRAGEN_SPIEL.length) { this.nr += 1; this.vorbereiten(); }
      else { feldVerbergen(); this.app.fragebogenFertig(this.antworten); }
    }
    zahlBestaetigen() {
      const [wert, fehler] = L.pruefeZahl(this.frage, eingabe.value);
      this.fehler = fehler;
      if (wert !== null) this.beantworten(wert);
    }
    klick(x, y) {
      if (this.nr > 0 && this.zurueck.getroffen(x, y)) { this.nr -= 1; this.fehler = ""; this.vorbereiten(); return; }
      for (const k of this.knoepfe()) if (k.getroffen(x, y)) {
        if (this.frage.typ === "zahl") this.zahlBestaetigen(); else this.beantworten(k.wert);
        return;
      }
    }
    taste(e) {
      if (this.frage.typ === "zahl") { if (e.key === "Enter") this.zahlBestaetigen(); return; }
      for (const k of this.knoepfe()) if (k.taste_passt(e)) { this.beantworten(k.wert); return; }
    }
    update() {}
    zeichnen() {
      ctx.fillStyle = DUNKEL; ctx.fillRect(0, 0, BREITE, HOEHE);
      const n = L.FRAGEN_SPIEL.length;
      rechteck(60, 40, BREITE - 120, 12, PANEL, 6);
      if (this.nr) rechteck(60, 40, (BREITE - 120) * this.nr / n, 12, GRUEN, 6);
      text(`Frage ${this.nr + 1} von ${n}  –  kurze Angaben für den Spielablauf`, 60, 62, 18, HELLGRAU);
      textblock(this.frage.text, 160, 240, BREITE - 320, 32, WEISS, true);
      if (this.frage.typ === "zahl") {
        rechteck(BREITE / 2 - 120, 390, 240, 64, WEISS, 8);
        if (this.fehler) text(this.fehler, BREITE / 2, 570, 20, FEHLER, false, true);
      }
      for (const k of this.knoepfe()) k.zeichnen();
      if (this.nr > 0) this.zurueck.zeichnen();
      text("Tastatur: Zahlen / J / N / Enter", BREITE - 330, HOEHE - 76, 16, GRAU);
    }
    bot() {
      const w = this.app.bot.antwort(this.frage);
      if (this.frage.typ === "zahl") { eingabe.value = String(w).replace(".", ","); this.zahlBestaetigen(); }
      else this.beantworten(w);
    }
  }

  // ------------------------------------------------------------------------
  // Szene 3: Einführung
  // ------------------------------------------------------------------------
  class Einfuehrung {
    constructor(app) { this.app = app; this.los = new Knopf(BREITE / 2 - 150, 650, 300, 60, "Spiel starten", true, "Enter", GRUEN); }
    klick(x, y) { if (this.los.getroffen(x, y)) this.app.wechsel(new Spiel(this.app)); }
    taste(e) { if (e.key === "Enter") this.app.wechsel(new Spiel(this.app)); }
    update() {}
    zeichnen() {
      ctx.fillStyle = SCHWARZ; ctx.fillRect(0, 0, BREITE, HOEHE);
      text(`Dienstag, ${L.START_UHRZEIT % 24}:00 Uhr, Januar.`, BREITE / 2, 140, 40, WEISS, true, true);
      const absaetze = [
        "Du bist zu Hause, draußen ist es noch dunkel. Plötzlich geht das Licht aus, der Kühlschrank verstummt, " +
        "die Heizung bleibt kalt. Im ganzen Viertel sind die Fenster dunkel.",
        "Du siehst dein Haus in der Mitte und die acht Häuser deiner Nachbarn darum herum. Wenn ein Auto vor einem " +
        "Haus fehlt, sind die Nachbarn losgefahren.",
        "Rechts siehst du die Uhr, dein Handy (Akku und Netz), Bargeld, Vorräte, Temperatur, die Warn-App und das " +
        "Radio. Geschäfte haben ihre normalen Öffnungszeiten, aber nur wenige haben Notstrom.",
        "In jeder Spielstunde entscheidest du, was du in der nächsten Stunde tust. Es gibt keine richtigen oder " +
        "falschen Antworten. Entscheide so, wie du dich wirklich verhalten würdest.",
        "Tasten 1–6, Mausklick oder Finger.",
      ];
      let y = 220;
      for (const a of absaetze) y = textblock(a, 220, y, BREITE - 440, 22, HELLGRAU) + 14;
      this.los.zeichnen();
    }
    bot() { this.app.wechsel(new Spiel(this.app)); }
  }

  // ------------------------------------------------------------------------
  // Szene 4: das eigentliche Spiel
  // ------------------------------------------------------------------------
  function himmelsfarbe(st) {
    // Nachts dunkelblau, tagsüber hellblau, dazwischen 1,5 h Übergang (wie spiel.py)
    const von = L.TEMP.tag_von_uhr, bis = L.TEMP.tag_bis_uhr;
    const hell = Math.min(1, Math.max(0, Math.min(st - (von - 1), bis - st) / 1.5));
    const nacht = [15, 20, 45], tag = [140, 180, 220];
    return [rgb(nacht.map((c, i) => c + (tag[i] - c) * hell)), hell];
  }

  class Spiel {
    constructor(app) {
      this.app = app;
      this.stand = L.neuerStand(app.bedingung, app.antworten);
      const n = L.ENTSCHEIDUNGEN.length, b = 180, l = 12, y = 640, x0 = (BREITE - (n * b + (n - 1) * l)) / 2;
      this.knoepfe = L.ENTSCHEIDUNGEN.map((w, i) => new Knopf(x0 + i * (b + l), y, b, 70, L.BESCHRIFTUNG[w], w, String(i + 1),
        w === "abwarten" ? GRUEN : BLAU));
      this.uebergang = 0; this.neuWeg = []; this.letzteWahl = null; this.bereitSeit = null;
      this.reaktion = ["", ""]; this.frageOffen = false;
      this.reaktionKnoepfe = L.REAKTION_OPTIONEN.map(([t, w], i) =>
        new Knopf(SPIELFELD.x + 40, 150 + i * 72, BREITE - 2 * (SPIELFELD.x + 40), 60, t, w, String(i + 1)));
    }
    eingabeErlaubt() { return this.uebergang === 0 && this.bereitSeit !== null; }
    klick(x, y) {
      if (!this.eingabeErlaubt()) return;
      if (this.frageOffen) { for (const k of this.reaktionKnoepfe) if (k.getroffen(x, y)) return this.reaktionBeantworten(k.wert); return; }
      const gesperrt = this.stand.gesperrt();
      for (const k of this.knoepfe) if (!(k.wert in gesperrt) && k.getroffen(x, y)) return this.waehlen(k.wert);
    }
    taste(e) {
      if (!this.eingabeErlaubt()) return;
      if (this.frageOffen) { for (const k of this.reaktionKnoepfe) if (k.taste_passt(e)) return this.reaktionBeantworten(k.wert); return; }
      const gesperrt = this.stand.gesperrt();
      for (const k of this.knoepfe) if (!(k.wert in gesperrt) && k.taste_passt(e)) return this.waehlen(k.wert);
    }
    reaktionBeantworten(wert) {
      const rt = (performance.now() - this.bereitSeit) / 1000;
      this.reaktion = wert; this.frageOffen = false;
      this.app.logbuch.reaktionMerken(this.stand.stunde, wert, rt);
      this.bereitSeit = performance.now();
    }
    waehlen(wahl) {
      // Reaktionszeit = Zeit von „Knöpfe aktiv“ bis zur Eingabe (Untergrenze 0,01 s wie in Python)
      const rt = Math.max(0.01, (performance.now() - this.bereitSeit) / 1000);
      const log = this.app.logbuch, s = this.stand;
      log.entscheidung(s, wahl, rt, ...this.reaktion);
      const vorher = s.nachbarnWeg();
      s.entscheiden(wahl, this.app.rng);
      log.ergebnis(s);
      s.verlauf.push([s.stunde - 1, wahl]);
      const nachher = s.stunde <= L.STUNDEN_GESAMT ? s.nachbarnWeg() : vorher;
      this.neuWeg = s.bedingung.nachbarn_reihenfolge.slice(vorher, nachher);
      this.letzteWahl = wahl; this.bereitSeit = null;
      this.uebergang = ARG.schnell ? 0 : UEBERGANG_S;
      if (this.uebergang === 0) this.stundeFertig();
    }
    stundeFertig() { this.neuWeg = []; if (this.stand.vorbei()) this.app.spielFertig(this.stand); }
    update(dt) {
      if (this.uebergang > 0) {
        this.uebergang -= dt;
        if (this.uebergang <= 0) { this.uebergang = 0; this.stundeFertig(); }
      } else if (this.bereitSeit === null && !this.stand.vorbei()) {
        this.bereitSeit = performance.now();
        if (this.stand.warnung() && this.reaktion[0] === "") this.frageOffen = true;
      }
    }
    zeichnen() {
      const s = this.stand;
      ctx.fillStyle = DUNKEL; ctx.fillRect(0, 0, BREITE, HOEHE);
      this.zeichneNachbarschaft();
      this.zeichneSeite();
      if (s.meldung) {
        // Lange Rückmeldungen werden kleiner statt abgeschnitten
        let g = 19; while (g > 13 && breite(s.meldung, g) > BREITE - 80) g -= 1;
        if (breite(s.meldung, g) > BREITE - 80) textblock(s.meldung, 40, 568, BREITE - 80, 13, HELLGRAU, false, 1.15);
        else text(s.meldung, 40, 575, g, HELLGRAU);
      }
      text(this.uebergang === 0 ? "Was tust du in der nächsten Stunde?" : "Eine Stunde vergeht ...", BREITE / 2, 612, 24, WEISS, true, true);
      const h = Math.min(s.stunde, L.STUNDEN_GESAMT), gesperrt = s.gesperrt(h);
      for (const k of this.knoepfe) {
        k.zeichnen(this.uebergang === 0 && !(k.wert in gesperrt) && !this.frageOffen, this.uebergang > 0 && k.wert === this.letzteWahl);
        let hinweis = gesperrt[k.wert];
        if (k.wert === "apotheke_arzt" && s.oeffnung(k.wert) === "notdienst") hinweis = "nur Notdienst";
        if (hinweis) text(hinweis, k.x + k.w / 2, k.y + k.h - 17, 14, HELLGRAU, false, true);
      }
      if (this.frageOffen) this.zeichneReaktionsfrage();
    }
    zeichneReaktionsfrage() {
      ctx.fillStyle = "rgba(15,18,25,0.88)"; ctx.fillRect(0, 0, BREITE, HOEHE);
      const kanal = { app: "Die Warn-App", radio: "Das Radio", autoradio: "Das Autoradio", lautsprecher: "Ein Lautsprecherwagen" }[this.stand.warnkanal()] || "Die Warn-App";
      text(`${kanal} meldet eine amtliche Warnung.`, BREITE / 2, 60, 26, WEISS, true, true);
      text("Welche Aussage beschreibt am besten, wie du jetzt insgesamt reagierst?", BREITE / 2, 102, 22, HELLGRAU, false, true);
      for (const k of this.reaktionKnoepfe) k.zeichnen();
    }
    zeichneNachbarschaft() {
      const s = this.stand;
      const fortschritt = this.uebergang > 0 ? 1 - this.uebergang / UEBERGANG_S : 1;
      const hTag = ((s.tageszeitStunde() - (1 - fortschritt)) % 24 + 24) % 24;
      const [himmel, hell] = himmelsfarbe(hTag);
      rechteck(SPIELFELD.x, SPIELFELD.y, SPIELFELD.w, SPIELFELD.h, himmel, 12);
      ctx.save();
      ctx.beginPath(); ctx.roundRect(SPIELFELD.x, SPIELFELD.y, SPIELFELD.w, SPIELFELD.h, 12); ctx.clip();
      if (hell < 0.3) {   // Sterne
        const r = new L.Zufall(7);
        for (let i = 0; i < 40; i++) kreis(SPIELFELD.x + r.integers(0, SPIELFELD.w), SPIELFELD.y + r.integers(0, 120), 1, "rgb(200,200,220)");
      }
      for (const y of [SPIELFELD.y + 205, SPIELFELD.y + 375]) rechteck(SPIELFELD.x, y, SPIELFELD.w, 26, "rgb(60,60,68)");
      const reihenfolge = s.bedingung.nachbarn_reihenfolge;
      const weg = new Set(reihenfolge.slice(0, s.nachbarnWeg()));
      if (this.uebergang > 0) for (const n of this.neuWeg) weg.delete(n);
      let nr = 0;
      for (let zeile = 0; zeile < 3; zeile++) for (let spalte = 0; spalte < 3; spalte++) {
        const x = SPIELFELD.x + 40 + spalte * 220, y = SPIELFELD.y + 60 + zeile * 170;
        if (zeile === 1 && spalte === 1) { this.zeichneHaus(x, y, true, s.hat_auto && s.zuhause, hell, 0); continue; }
        const n = nr++;
        const fahrt = this.uebergang > 0 && this.neuWeg.includes(n) ? fortschritt : 0;
        this.zeichneHaus(x, y, false, !weg.has(n), hell, fahrt);
      }
      // Lautsprecherwagen (Nachtrag 10): fährt in dieser Stunde durch die obere Straße
      const hJetzt = Math.min(s.stunde, L.STUNDEN_GESAMT);
      if (s.offeneKanaele(hJetzt).has("lautsprecher")) {
        const wx = SPIELFELD.x + 470, wy = SPIELFELD.y + 196;
        rechteck(wx, wy, 86, 34, "rgb(235,235,235)", 6);
        rechteck(wx, wy + 20, 86, 5, "rgb(200,40,40)");
        vieleck([[wx + 30, wy], [wx + 22, wy - 12], [wx + 50, wy - 12], [wx + 42, wy]], "rgb(90,90,90)");
        ctx.strokeStyle = WEISS; ctx.lineWidth = 2;
        for (let i = 0; i < 3; i++) {
          const bx = wx + 46 + i * 8, by = wy - 22 - i * 4, bw = 14 + i * 8, bh = 22 + i * 8;
          ctx.beginPath(); ctx.ellipse(bx + bw / 2, by + bh / 2, bw / 2, bh / 2, 0, -1.0, 1.0); ctx.stroke();
        }
        for (const rx of [wx + 16, wx + 70]) kreis(rx, wy + 34, 7, "rgb(25,25,25)");
      }
      ctx.restore();
      text(`Nachbarn unterwegs: ${s.nachbarnWeg()} von ${L.N_NACHBARN}`, SPIELFELD.x + 14, SPIELFELD.y + SPIELFELD.h - 30, 18, WEISS, true);
      if (s.akuterBedarf(hJetzt)) {
        rechteck(SPIELFELD.x + 10, SPIELFELD.y + 10, SPIELFELD.w - 20, 34, ORANGE, 8);
        let g = 18; const t = "Notfall: " + s.akutText();
        while (g > 13 && breite(t, g, true) > SPIELFELD.w - 44) g -= 1;
        text(t, SPIELFELD.x + 22, SPIELFELD.y + 17 + (18 - g) / 2, g, SCHWARZ, true);
      }
    }
    zeichneHaus(x, y, du, autoDa, hell, fahrt) {
      const s = this.stand, h = Math.min(s.stunde, L.STUNDEN_GESAMT);
      const wandRoh = du ? [210, 120, 90] : [190, 170, 140];
      const wand = wandRoh.map((c) => c * (0.45 + 0.55 * hell));
      vieleck([[x - 8, y + 30], [x + 55, y - 15], [x + 118, y + 30]], rgb(wand.map((c) => c * 0.7)));
      const reif = rgb([225, 235, 245].map((c) => c * (0.55 + 0.45 * hell)));
      if (s.aussentemperatur(h) <= 0) {   // Raureif auf dem Dach; in der Kältewelle dicker
        ctx.strokeStyle = reif; ctx.lineWidth = s.kaeltewelle(h) ? 6 : 2;
        ctx.beginPath(); ctx.moveTo(x - 8, y + 30); ctx.lineTo(x + 55, y - 15); ctx.lineTo(x + 118, y + 30); ctx.stroke();
      }
      rechteck(x, y + 30, 110, 75, rgb(wand));
      if (s.kaeltewelle(h)) for (let ex = x + 2; ex < x + 110; ex += 14) {   // Eiszapfen
        const laenge = 6 + (ex * 7) % 9;
        vieleck([[ex, y + 30], [ex + 5, y + 30], [ex + 2, y + 30 + laenge]], reif);
      }
      for (const fx of [x + 14, x + 68]) rechteck(fx, y + 45, 28, 24, hell < 0.5 ? "rgb(25,28,40)" : "rgb(90,110,130)");
      rechteck(x + 46, y + 70, 20, 35, "rgb(80,55,40)");
      if (du) text("DU", x + 55, y + 8, 18, WEISS, true, true);
      if (autoDa) {
        const ax = x + 122 + Math.trunc(fahrt * 500), farbe = du ? "rgb(180,50,50)" : "rgb(70,90,160)";
        rechteck(ax, y + 80, 62, 22, farbe, 6);
        rechteck(ax + 10, y + 68, 38, 16, farbe, 5);
        for (const rx of [ax + 12, ax + 50]) kreis(rx, y + 104, 7, SCHWARZ);
        if (fahrt > 0) kreis(ax + 62, y + 88, 4, GELB);
      } else if (!du) text("weg", x + 140, y + 85, 16, HELLGRAU);
    }
    zeichneSeite() {
      const s = this.stand;
      rechteck(SEITE.x, SEITE.y, SEITE.w, SEITE.h, PANEL, 12);
      const x = SEITE.x + 22; let y = SEITE.y + 18;
      const h = Math.min(s.stunde, L.STUNDEN_GESAMT), [tag, uhr] = s.uhrzeit(h);
      text(tag, x, y, 22, HELLGRAU);
      text(uhr, x, y + 26, 64, WEISS, true);
      text(`Stunde ${h} von ${L.STUNDEN_GESAMT} ohne Strom`, x, y + 100, 19, HELLGRAU);
      const rechts = SEITE.x + SEITE.w - 22, netz = s.netz(h);
      const netzFarbe = netz ? GRUEN : ROT;
      const netzTxt = `Akku ${Math.round(s.akku * 100)} %  ·  ${netz ? "Netz" : "kein Netz"}`;
      text(netzTxt, rechts - breite(netzTxt, 18, true), y + 40, 18, netzFarbe, true);
      for (let i = 0; i < 4; i++) { const bh = 6 + 5 * i; rechteck(rechts - 46 + i * 12, y + 32 - bh, 8, bh, netz ? netzFarbe : GRAU); }
      const geld = `Bargeld: ${Math.round(s.bargeld_euro)} €`;
      text(geld, rechts - breite(geld, 18), y + 68, 18, WEISS);
      y += 132;
      const tage = (v) => v.toFixed(1).replace(".", ",") + " Tage";
      const balken = (name, wert, max, beschr, farbe, namensfarbe = WEISS) => {
        text(name, x, y, 17, namensfarbe);
        text(beschr, rechts - breite(beschr, 17), y, 17, WEISS);
        rechteck(x, y + 22, SEITE.w - 44, 10, DUNKEL, 5);
        const anteil = Math.max(0, Math.min(1, wert / max));
        if (anteil > 0) rechteck(x, y + 22, (SEITE.w - 44) * anteil, 10, farbe, 5);
        y += 40;
      };
      const v = s.vorrat_tage;
      balken("Essen", v, 7, tage(v), v < 1 ? ROT : GRUEN);
      const w = s.wasser_tage;
      if (s.leitungswasser(h)) balken("Trinkwasser  ·  Leitung läuft", w, 7, tage(w), BLAU);
      else balken("Trinkwasser  ·  Leitung trocken!", w, 7, tage(w), w < 1 ? ROT : BLAU, ORANGE);
      if (s.hat_auto) balken("Tank", s.tank_prozent, 100, `${Math.round(s.tank_prozent)} %`, ORANGE);
      else { text("Kein Auto im Haushalt", x, y, 17, HELLGRAU); y += 26; }
      if (s.braucht_medikamente) { const m = s.medikamente_tage; balken("Medikamente", m, 7, tage(m), m < 1 ? ROT : GRUEN); }
      const t = s.raumtemperatur();
      const farbe = { warm: BLAU, kuehl: ORANGE, kalt: ROT }[s.temperaturStufe(t)];
      const aussen = s.aussentemperatur(h);
      balken(`Innen${s.heizung_ohne_strom ? "  (Holzofen)" : ""}  ·  draußen ${Math.round(aussen)} °C${aussen <= 0 ? "  Frost!" : ""}`.replace("-", "−"),
        t - 5, 17, `${Math.round(t)} °C`.replace("-", "−"), farbe, aussen <= 0 ? "rgb(170,210,255)" : WEISS);
      y += 6;
      const box = { x, y, w: SEITE.w - 44, h: Math.min(130, SEITE.y + SEITE.h - y - 60) };
      const kanal = s.warnkanal(h);
      if (kanal) {
        const r = 170 + Math.trunc(30 * Math.sin(performance.now() / 1000 * 4));
        rechteck(box.x, box.y, box.w, box.h, `rgb(${r},35,35)`, 10);
        const titel = { app: "! Warn-App", radio: "! Warnung im Radio", autoradio: "! Warnung im Autoradio", lautsprecher: "! Lautsprecherwagen" }[kanal];
        text(titel, box.x + 12, box.y + 8, 18, WEISS, true);
        textblock(L.WARNTEXT, box.x + 12, box.y + 32, box.w - 24, 15, WEISS);
      } else {
        rechteck(box.x, box.y, box.w, box.h, DUNKEL, 10);
        text("Warn-App", box.x + 12, box.y + 8, 18, HELLGRAU, true);
        const leer = !s.netz(h) ? "Kein Netz: Die App empfängt nichts." : (s.akku <= 0 ? "Handy-Akku leer." : "Keine aktuellen Warnungen.");
        text(leer, box.x + 12, box.y + 40, 17, GRAU);
      }
      let meldung;
      if (s.radioHoeren(h)) {
        meldung = L.radiomeldung(h, !!s.kaeltewelle(h));
        if (!s.hat_radio) meldung = "Im Auto: " + meldung;
      } else meldung = s.hat_auto ? "Kein Radio im Haus. Nachrichten hörst du nur im Auto."
        : "Kein Radio ohne Steckdose im Haushalt: Du hörst keine Nachrichten.";
      textblock(meldung, x, box.y + box.h + 12, SEITE.w - 44, 16, HELLGRAU);
    }
    bot() {
      if (!this.eingabeErlaubt()) return;
      if (ARG.bis !== null && this.stand.stunde >= ARG.bis) return;   // für Bildschirmfotos anhalten
      if (this.frageOffen) this.reaktionBeantworten(this.app.bot.reaktion(this.stand, this.app.antworten));
      else this.waehlen(this.app.bot.entscheidung(this.stand, this.app.antworten, this.reaktion));
    }
  }

  // ------------------------------------------------------------------------
  // Szene 5: Ende, Rückmeldung, Download
  // ------------------------------------------------------------------------
  function passendeSzenarien(b) {
    // Welche Modellszenarien (daten/szenario.json) ähneln der eigenen Spielbedingung?
    const name = (id) => (L.DATEN.szenarien || []).find((s) => s.id === id);
    const ids = [];
    const spaet = b.warnung_ab !== null && b.warnung_ab >= 12;
    if (b.warnung_ab === null) ids.push("X1");
    else if (spaet && b.kaeltewelle) ids.push("C1");
    else if (spaet) ids.push("B2");
    else if (b.kaeltewelle) ids.push("B1");
    else ids.push("R0");
    return ids.map(name).filter(Boolean);
  }

  class Ende {
    constructor(app, stand) {
      this.app = app; this.stand = stand;
      this.laden = new Knopf(BREITE / 2 - 320, HOEHE - 110, 300, 60, "Daten herunterladen (ZIP)", "laden", "D", BLAU);
      this.neu = new Knopf(BREITE / 2 + 20, HOEHE - 110, 300, 60, "Noch einmal spielen", "neu", "Enter", GRUEN);
      this.geladen = false;
    }
    klick(x, y) {
      if (this.laden.getroffen(x, y)) { this.app.herunterladen(); this.geladen = true; }
      else if (this.neu.getroffen(x, y)) location.reload();
    }
    taste(e) {
      if (this.laden.taste_passt(e)) { this.app.herunterladen(); this.geladen = true; }
      else if (e.key === "Enter") location.reload();
    }
    update() {}
    zeichnen() {
      ctx.fillStyle = DUNKEL; ctx.fillRect(0, 0, BREITE, HOEHE);
      const s = this.stand, meta = this.app.logbuch.meta;
      text(s.zuhause ? "Der Strom ist wieder da." : "Du hast das Gebiet verlassen.", BREITE / 2, 80, 44, WEISS, true, true);
      let y = 140;
      const h1 = meta.erste_handlung_stunde;
      y = textblock(h1 ? `Du hast zum ersten Mal in Stunde ${h1} gehandelt (${L.BESCHRIFTUNG[meta.erste_handlung]}).`
        : "Du bist die ganzen 72 Stunden zu Hause geblieben und hast abgewartet.", 180, y, BREITE - 360, 24, WEISS) + 10;
      const v = L.DATEN.vergleich;
      if (v) {
        const z = h1 ? `Zum Vergleich: Von ${v.n} SIMULIERTEN Spielern hatten bis Stunde ${h1} ${Math.round(v.anteil_bis[h1 - 1] * 100)} % gehandelt.`
          : `Zum Vergleich: ${Math.round(v.anteil_bis[71] * 100)} % von ${v.n} SIMULIERTEN Spielern handelten innerhalb von 72 h.`;
        y = textblock(z + " (Künstliche Daten aus 01_survey_simulieren.py, keine echten Menschen.)", 180, y, BREITE - 360, 20, HELLGRAU) + 14;
      }
      const b = s.bedingung;
      const bed = `Deine Spielbedingung: Warnung ${b.warnung_ab !== null ? "ab Stunde " + b.warnung_ab : "kam nie"}` +
        `${b.kaeltewelle ? ", Kältewelle ab Stunde " + L.KAELTE.ab_stunde : ""}, Nachbarn fuhren ${b.nachbarn_tempo} los. ` +
        "Andere bekommen zufällig andere Bedingungen. So lassen sich die Wirkungen statistisch trennen.";
      y = textblock(bed, 180, y, BREITE - 360, 20, HELLGRAU) + 6;
      const sz = passendeSzenarien(b);
      if (sz.length) y = textblock(`Im agentenbasierten Modell entspricht das am ehesten Szenario ${sz.map((x) => x.id + " (" + x.name + ")").join(", ")}.`,
        180, y, BREITE - 360, 20, HELLGRAU) + 14;
      text("Deine Handlungen:", 180, y, 20, WEISS, true); y += 30;
      const handlungen = s.verlauf.filter(([, w]) => w !== "abwarten");
      for (const [h, w] of handlungen.slice(0, 7)) {
        const [tag, uhr] = s.uhrzeit(h);
        text(`Stunde ${String(h).padStart(2, " ")}  (${tag}, ${uhr})  –  ${L.BESCHRIFTUNG[w]}`, 200, y, 19, HELLGRAU); y += 26;
      }
      if (handlungen.length > 7) text(`… und ${handlungen.length - 7} weitere`, 200, y, 19, GRAU);
      if (!handlungen.length) text("keine", 200, y, 19, HELLGRAU);
      const modus = meta.modus === "demo" ? "Demo ohne Code: wird nicht ausgewertet." : `Teilnahmecode ${meta.teilnahmecode}.`;
      text((this.geladen ? "Heruntergeladen. " : "Noch nicht gespeichert. ") + modus, BREITE / 2, HOEHE - 140, 17, GRAU, false, true);
      this.laden.zeichnen(); this.neu.zeichnen();
    }
    bot() {}
  }

  // ------------------------------------------------------------------------
  // Die App: Szenenwechsel, Hauptschleife, Eingaben
  // ------------------------------------------------------------------------
  const app = {
    rng: new L.Zufall(ARG.seed),
    logbuch: null, bedingung: null, antworten: null, teilnahmecode: null, szene: null,
    start() {
      this.logbuch = new L.Logbuch(ARG.bot);
      this.bedingung = L.zieheBedingung(this.rng);
      this.bot = new L.Bot(this.rng);
      this.szene = new Einwilligung(this);
    },
    wechsel(s) { this.szene = s; },
    codeFertig(code) { this.teilnahmecode = code; this.wechsel(new Fragebogen(this)); },
    fragebogenFertig(a) {
      this.antworten = a;
      this.logbuch.sitzungBeginnen(this.teilnahmecode, a, this.bedingung);
      this.wechsel(new Einfuehrung(this));
    },
    spielFertig(stand) { this.logbuch.abschliessen(true); this.wechsel(new Ende(this, stand)); },
    zipBlob() { return L.zip(this.logbuch.dateien()); },
    herunterladen() {
      const blob = this.zipBlob();
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = `sitzung_${this.logbuch.person}.zip`;
      document.body.appendChild(a); a.click(); a.remove();
      setTimeout(() => URL.revokeObjectURL(a.href), 5000);
    },
  };
  globalThis.Spiel72App = app;   // für Tests in der Browser-Konsole

  function punkt(e) {
    const r = canvas.getBoundingClientRect();
    return [(e.clientX - r.left) * BREITE / r.width, (e.clientY - r.top) * HOEHE / r.height];
  }
  canvas.addEventListener("pointerdown", (e) => { const [x, y] = punkt(e); maus = { x, y }; app.szene.klick(x, y); });
  canvas.addEventListener("pointermove", (e) => { const [x, y] = punkt(e); maus = { x, y }; });
  canvas.addEventListener("pointerleave", () => { maus = { x: -1, y: -1 }; });
  window.addEventListener("keydown", (e) => {
    if (e.target === eingabe && e.key !== "Enter") return;   // Tippen ins Textfeld
    if (["1", "2", "3", "4", "5", "6", "Enter", "j", "n", "J", "N", "d", "D"].includes(e.key)) e.preventDefault();
    app.szene.taste(e);
  });
  // Textfeld mitskalieren, wenn sich die Größe ändert
  function groesse() {
    const dpr = window.devicePixelRatio || 1, w = huelle.clientWidth;
    canvas.width = Math.round(w * dpr); canvas.height = Math.round(w * HOEHE / BREITE * dpr);
    document.getElementById("leiste").style.fontSize = Math.max(9, 13 * w / BREITE) + "px";
    ctx.setTransform(canvas.width / BREITE, 0, 0, canvas.height / HOEHE, 0, 0);
    if (eingabe.style.display === "block" && eingabe.dataset.pos) {
      const [x, y, fw, fh, g] = JSON.parse(eingabe.dataset.pos), s = w / BREITE;
      Object.assign(eingabe.style, { left: x * s + "px", top: y * s + "px", width: fw * s + "px", height: fh * s + "px", fontSize: g * s + "px" });
    }
  }
  window.addEventListener("resize", groesse);

  app.start();
  groesse();
  function malen() {
    ctx.setTransform(canvas.width / BREITE, 0, 0, canvas.height / HOEHE, 0, 0);
    app.szene.zeichnen();
  }
  let zuletzt = performance.now();
  function schleife(jetzt) {
    const dt = Math.min(0.1, (jetzt - zuletzt) / 1000); zuletzt = jetzt;
    if (!ARG.bot) app.szene.update(dt);
    malen();
    requestAnimationFrame(schleife);
  }
  requestAnimationFrame(schleife);
  // Bot (nur Tests): läuft über Zeitgeber statt über Bildwechsel, damit er auch in
  // verborgenen Tabs und in Chrome ohne Fenster (Bildschirmfotos) durchläuft.
  if (ARG.bot) {
    const takt = () => {
      for (let i = 0; i < 10; i++) { app.szene.bot(); app.szene.update(1 / 60); }
      malen();
      setTimeout(takt, 0);
    };
    takt();
  }
})();
