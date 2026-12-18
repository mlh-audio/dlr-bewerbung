// Geführte Tour: Scroll-Erzählung ohne Fremdbibliothek.
// Jeder Textschritt (.tour-schritt) nennt in data-grafik die Grafik, die rechts stehen soll.
// Ein IntersectionObserver merkt, welcher Schritt in der Bildschirmmitte ist, und schaltet um.
(function () {
  const schritte = [...document.querySelectorAll(".tour-schritt")];
  const grafiken = new Map([...document.querySelectorAll(".tour-grafik figure")].map(f => [f.id, f]));
  const balken = document.querySelector(".tour-fortschritt");
  if (!schritte.length) return;
  function aktivieren(schritt) {
    schritte.forEach(s => s.classList.toggle("aktiv", s === schritt));
    const ziel = schritt.dataset.grafik;
    grafiken.forEach((f, id) => {
      const an = id === ziel;
      f.classList.toggle("aktiv", an);
      f.setAttribute("aria-hidden", an ? "false" : "true");
      // iframes (Karte) erst laden, wenn ihr Schritt erreicht ist
      if (an) f.querySelectorAll("iframe[data-src]").forEach(i => { i.src = i.dataset.src; i.removeAttribute("data-src"); });
    });
  }
  const beobachter = new IntersectionObserver(eintraege => {
    eintraege.forEach(e => { if (e.isIntersecting) aktivieren(e.target); });
  }, { rootMargin: "-45% 0px -45% 0px" });
  schritte.forEach(s => beobachter.observe(s));
  aktivieren(schritte[0]);
  if (balken) {
    const tour = document.querySelector(".tour");
    window.addEventListener("scroll", () => {
      const r = tour.getBoundingClientRect();
      const anteil = Math.min(1, Math.max(0, -r.top / (r.height - window.innerHeight)));
      balken.style.width = (anteil * 100) + "%";
    }, { passive: true });
  }
})();
