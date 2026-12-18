// Große eingebettete Apps (Karte 1,3 MB) erst auf Klick laden: spart Datenvolumen auf dem Handy.
document.addEventListener("click", e => {
  const knopf = e.target.closest("[data-app-laden]");
  if (!knopf) return;
  const rahmen = knopf.closest(".app-rahmen");
  const iframe = rahmen.querySelector("iframe[data-src]");
  iframe.src = iframe.dataset.src; iframe.removeAttribute("data-src"); iframe.hidden = false;
  rahmen.querySelector(".app-laden").remove();
  iframe.focus();
});
