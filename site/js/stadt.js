// Startseite: kleine Animation „die Stadt geht aus“.
// Ein Gitter aus Lichtpunkten (Haushalte) fällt gestuft aus, wie im Grundszenario S1;
// einige Punkte bleiben gelb (KAT-Leuchttürme mit Notstrom). Rein dekorativ (aria-hidden).
// Bei „Bewegung reduzieren“ wird nur ein ruhiges Standbild gezeichnet.
(function () {
  const c = document.querySelector("canvas.stadt");
  if (!c) return;
  const ctx = c.getContext("2d");
  const ruhig = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  let punkte = [], b = 0, h = 0, t0 = performance.now();
  function aufbauen() {
    const dpr = window.devicePixelRatio || 1;
    b = c.clientWidth; h = c.clientHeight;
    c.width = b * dpr; c.height = h * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    punkte = [];
    const abstand = 22;
    // Zufallszahlen mit festem Startwert, damit das Bild bei jedem Besuch gleich aussieht
    let s = 7; const zufall = () => (s = (s * 16807) % 2147483647) / 2147483647;
    for (let y = abstand / 2; y < h; y += abstand)
      for (let x = abstand / 2; x < b; x += abstand) {
        // Ausfall-Stufe hängt von der Lage ab (Netzgebiete), plus etwas Zufall
        const gebiet = Math.floor((x / b) * 3) + Math.floor((y / h) * 2) * 3;
        // Hinter dem Text (linke zwei Drittel) die Punkte dämpfen, damit die Schrift gut lesbar bleibt
        const daempfung = x < b * 0.72 ? 0.28 : 1;
        punkte.push({ x, y, daempfung, aus: 1.2 + gebiet * 0.55 + zufall() * 0.5,
                      leuchtturm: zufall() < 0.012, r: 1.4 + zufall() * 0.9 });
      }
  }
  function zeichnen(sek) {
    ctx.clearRect(0, 0, b, h);
    const zyklus = 9; // Sekunden: Licht an → Ausfall → Leuchttürme → von vorn
    const z = ruhig ? 6 : (sek % zyklus);
    for (const p of punkte) {
      let a;
      if (p.leuchtturm) { a = 1; ctx.fillStyle = "rgba(242,169,0,1)"; }
      else {
        a = z < p.aus ? 0.85 : Math.max(0.08, 0.85 - (z - p.aus) * 2);
        if (z > zyklus - 1) a = Math.min(0.85, a + (z - (zyklus - 1)) * 0.8); // Licht kommt zurück
        ctx.fillStyle = `rgba(255,236,190,${a * p.daempfung})`;
      }
      ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, 6.283); ctx.fill();
      if (p.leuchtturm && z > 2) {
        ctx.strokeStyle = `rgba(242,169,0,${0.35 + 0.25 * Math.sin(sek * 3)})`;
        ctx.beginPath(); ctx.arc(p.x, p.y, 7 + 2 * Math.sin(sek * 3), 0, 6.283); ctx.stroke();
      }
    }
  }
  function schleife(jetzt) { zeichnen((jetzt - t0) / 1000); if (!ruhig) requestAnimationFrame(schleife); }
  aufbauen(); window.addEventListener("resize", () => { aufbauen(); if (ruhig) zeichnen(0); });
  requestAnimationFrame(schleife);
})();
