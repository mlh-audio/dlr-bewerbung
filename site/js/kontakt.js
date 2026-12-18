// E-Mail-Adresse erst im Browser zusammensetzen, damit einfache Sammel-Roboter sie nicht im
// HTML finden. Die Teile stehen in data-Attributen (benutzer, domain), gepflegt in einstellungen.yml.
// Ist keine Adresse eingetragen, verschwindet die Zeile.
document.querySelectorAll("[data-mail-benutzer]").forEach(el => {
  const benutzer = (el.dataset.mailBenutzer || "").trim(), domain = (el.dataset.mailDomain || "").trim();
  if (!benutzer || !domain) { (el.closest("li") || el).remove(); return; }
  const adresse = benutzer + "@" + domain;
  const a = document.createElement("a");
  a.href = "mailto:" + adresse; a.textContent = adresse;
  el.replaceChildren(a);
});
