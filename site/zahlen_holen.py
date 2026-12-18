"""
Website-Daten holen: kopiert die fertigen Ergebnisse des Projekts in den Ordner site/
und schreibt alle Kennzahlen in site/_variables.yml.

Warum? Die Website rechnet nichts selbst. Sie zeigt genau den Stand, der in ergebnisse/,
web/, st_augustin/ und survey/ liegt. Nach jedem neuen Gesamtlauf (./alles_ausfuehren.sh)
genügt:

    .venv/bin/python site/zahlen_holen.py
    quarto render site          # oder: quarto preview site

Das Skript braucht nur die Python-Standardbibliothek, damit es auch in der GitHub-Action
ohne numpy/pandas läuft. Fehlt eine Datei, gibt es eine Warnung und die Seite zeigt
einen Platzhalter statt abzubrechen.
"""
import csv
import html
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path

SITE = Path(__file__).resolve().parent
PROJEKT = SITE.parent
warnungen = []


def kopieren(quelle, ziel):
    """Eine Datei aus dem Projekt nach site/ kopieren (Ordner werden angelegt)."""
    q, z = PROJEKT / quelle, SITE / ziel
    if not q.exists():
        warnungen.append(f"fehlt: {quelle}")
        return False
    z.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(q, z)
    return True


def lies_csv(name):
    """CSV aus ergebnisse/ als Liste von Zeilen (dict). Leere Liste, wenn sie fehlt."""
    p = PROJEKT / "ergebnisse" / name
    if not p.exists():
        warnungen.append(f"fehlt: ergebnisse/{name}")
        return []
    with open(p, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def zahl(text, stellen=2):
    """Zahl im deutschen Format (Komma), leer → „–“."""
    try:
        return f"{float(text):.{stellen}f}".replace(".", ",")
    except (TypeError, ValueError):
        return "–"


def prozent(text, stellen=0):
    try:
        return f"{float(text) * 100:.{stellen}f}".replace(".", ",") + " %"
    except (TypeError, ValueError):
        return "–"


def yaml_wert(w):
    """Wert sicher für YAML schreiben (immer als Zeichenkette in Anführungszeichen)."""
    return '"' + str(w).replace("\\", "\\\\").replace('"', '\\"') + '"'


# ---------------------------------------------------------------------------
# 1) Dateien kopieren
# ---------------------------------------------------------------------------
APPS = {"web/index.html": "apps/simulation.html",
        "st_augustin/sankt_augustin_karte.html": "apps/karte.html"}
CSV = ["kipppunkte.csv", "resilienz_kennzahlen.csv", "lagebild_bayes.csv", "warnreichweite.csv",
       "notstrom_hebel.csv", "padm_szenarien.csv", "parameter_recovery.csv", "skalen_reliabilitaet.csv",
       "kapazitaetsbedarf.csv", "verkehrsnachfrage.csv", "bayes_netz_kanten.csv", "verlauf_szenarien.csv",
       "bayes_netz_kalibrierung.csv", "lagebild_kalibrierung.csv"]
BILDER = ["02_verlauf.png", "03_nachfrage.png", "13_resilienzkurve.png", "14_notstrom_hebel.png",
          "15_skalen_korrelation.png", "16_parameter_recovery.png", "17_warnreichweite.png",
          "19_padm_szenarien.png", "20_kipppunkt_unsicherheit.png", "lagebild_bayes.png",
          "bayes_netz_struktur.png", "21_kapazitaetsbedarf.png", "18_reaktionen.png",
          "bayes_netz_kalibrierung.png", "lagebild_kalibrierung.png", "11_abhaengigkeiten.png"]

for q, z in APPS.items():
    kopieren(q, z)
for name in CSV:
    if (PROJEKT / "ergebnisse" / name).exists():
        kopieren(f"ergebnisse/{name}", f"daten/{name}")
    elif name == "verlauf_szenarien.csv":
        # noch nicht vorhanden: Zeitreihe Versorgungsgrad je Szenario (für die Startseite gewünscht)
        warnungen.append("fehlt (gewünscht): ergebnisse/verlauf_szenarien.csv – Startseite zeigt Ersatzgrafik")
    else:
        warnungen.append(f"fehlt: ergebnisse/{name}")
for name in BILDER:
    kopieren(f"ergebnisse/{name}", f"bilder/ergebnisse/{name}")
kopieren("st_augustin/ergebnisse/F1_luftlinie_vs_strassennetz.png", "bilder/ergebnisse/F1_luftlinie_vs_strassennetz.png")
kopieren("report/bilder/pmt_padm_kette.png", "bilder/pmt_padm_kette.png")
kopieren("daten/parameter.json", "daten/parameter.json")
kopieren("daten/szenario.json", "daten/szenario.json")
kopieren("survey/fragebogen_sosci.pdf", "downloads/fragebogen_sosci.pdf")
for bild in sorted((PROJEKT / "game" / "bilder").glob("*.png")):
    kopieren(f"game/bilder/{bild.name}", f"bilder/spiel/{bild.name}")

# Annahmen-Register in den Anhang übernehmen (erste Überschrift entfernen: die Seite hat eine eigene)
reg = PROJEKT / "report" / "annahmen_register.md"
(SITE / "_teile").mkdir(exist_ok=True)
if reg.exists():
    zeilen = reg.read_text(encoding="utf-8").splitlines()
    if zeilen and zeilen[0].startswith("# "):
        zeilen = zeilen[1:]
    # Überschriften um eine Ebene absenken, damit sie unter „Annahmen-Register“ hängen
    zeilen = ["#" + z if z.startswith("#") else z for z in zeilen]
    (SITE / "_teile" / "annahmen_register.md").write_text("\n".join(zeilen), encoding="utf-8")
else:
    warnungen.append("fehlt: report/annahmen_register.md")
    (SITE / "_teile" / "annahmen_register.md").write_text(
        "::: {.platzhalter}\nAnnahmen-Register (report/annahmen_register.md)\n:::\n", encoding="utf-8")

# ---------------------------------------------------------------------------
# 2) Fragebogen-Ansicht aus dem Codebook erzeugen
# ---------------------------------------------------------------------------
BLOCKNAMEN = {
    "E": "Einleitung", "D": "Datenschutz und Einwilligung", "M": "Merkmale, Förderer, Hindernisse, Vorsorge",
    "P": "PMT-Skalen (Bedrohung, Bewältigung, Furcht)", "W": "PADM: Warnungen, Akteure, Informationssuche",
    "V": "Kern-Vignetten (faktorieller Survey)", "A": "Verhalten unterwegs und danach",
    "K": "Compound-Vignetten: Handynetz × Kältewelle", "S": "Serious Game", "Z": "Abschluss",
    "Game-Log": "Aus dem Serious Game (kein Fragebogen-Item)",
}
cb = PROJEKT / "survey" / "codebook.csv"
teile = []
if cb.exists():
    with open(cb, encoding="utf-8") as f:
        items = list(csv.DictReader(f, delimiter=";"))
    reihenfolge = [b for b in BLOCKNAMEN if any(i["block"] == b for i in items)]
    for block in reihenfolge:
        teile.append(f'<section class="fb-block" id="block-{html.escape(block.lower())}">')
        teile.append(f'<h3>Block {html.escape(block)}: {html.escape(BLOCKNAMEN[block])}</h3>')
        for i in (x for x in items if x["block"] == block):
            e = {k: html.escape((v or "").strip()) for k, v in i.items()}
            marke = f'<span class="fb-marke">{e["theorie"]}</span>' if e["theorie"] not in ("", "-") else ""
            theorie = "".join(
                f"<dt>{t}</dt><dd>{e[k]}</dd>" for k, t in
                [("konstrukt", "Konstrukt"), ("theorie", "Theorie"), ("pipeline_variable", "Variable"),
                 ("modellparameter", "Modellparameter"), ("messniveau", "Messniveau"), ("hinweis", "Hinweis")]
                if e.get(k) and e[k] != "-")
            teile.append(
                f'<div class="fb-item"><div class="fb-kennung">{e["kennung"]}{marke}</div>'
                f'<div class="fb-frage">{e["fragetext"]}</div>'
                f'<div class="fb-antwort">{e["antwortformat"]}{" · " + e["werte"] if e["werte"] not in ("", "-") else ""}</div>'
                f'<div class="fb-theorie"><dl>{theorie}</dl></div></div>')
        teile.append("</section>")
    n_items = len(items)
else:
    warnungen.append("fehlt: survey/codebook.csv")
    teile.append('<div class="platzhalter">Fragebogen-Ansicht (survey/codebook.csv)</div>')
    n_items = 0
(SITE / "_teile" / "fragebogen_ansicht.html").write_text(
    "```{=html}\n" + "\n".join(teile) + "\n```\n", encoding="utf-8")

# ---------------------------------------------------------------------------
# 3) Kennzahlen → _variables.yml  (im Text: {{< var kipp.S1 >}})
# ---------------------------------------------------------------------------
v = {}
# Stand: jüngste Änderung in ergebnisse/
csvs = list((PROJEKT / "ergebnisse").glob("*.csv"))
stand = max((p.stat().st_mtime for p in csvs), default=None)
v["stand"] = datetime.fromtimestamp(stand).strftime("%d.%m.%Y, %H:%M Uhr") if stand else "unbekannt"

# Kipppunkte: Seit Nachtrag 10 kippt die Anlaufstelle in keinem Szenario mehr an einer
# Schwelle des sozialen Einflusses. Berichtet wird deshalb P(Überlastung) bei Faktor 1
# mit 95-%-Intervall (Wilson) und, falls vorhanden, eine Schwelle.
for z in lies_csv("kipppunkte.csv"):
    sid = z["szenario"].split()[0]
    k = z.get("kipppunkt_sozialer_faktor", "")
    v[f"kipp.{sid}"] = zahl(k) if k else "keine Schwelle bis Faktor 3"
    v[f"kipp_p.{sid}"] = prozent(z.get("p_kipp_bei_faktor_1"))
    v[f"kipp_p_ki.{sid}"] = (f"{prozent(z.get('p_kipp_ki95_unten'))} bis {prozent(z.get('p_kipp_ki95_oben'))}"
                             if z.get("p_kipp_ki95_unten") else "–")

for z in lies_csv("padm_szenarien.csv"):
    sid = z.get("id") or ""
    if not sid:
        continue
    v[f"szen.{sid}.name"] = z["variante"]
    v[f"szen.{sid}.gewarnt24"] = prozent(z.get("gewarnt_24h"))
    v[f"szen.{sid}.verstanden24"] = prozent(z.get("verstanden_24h"))
    v[f"szen.{sid}.luecke"] = zahl(z.get("flaeche_versorgungsgrad"), 1) + " h"
    v[f"szen.{sid}.abgereist"] = prozent(z.get("abgereist_72h"))

# Versorgungsverlust (Fläche über dem Versorgungsgrad) aus dem Endlauf – maßgeblich
for z in lies_csv("resilienz_kennzahlen.csv"):
    if z.get("leistungsmass") != "versorgungsgrad":
        continue
    sid = z["szenario"].split()[0]
    if "voller Notstrom" in z["szenario"]:
        sid = "notstrom_voll"
    v[f"szen.{sid}.luecke"] = zahl(z.get("flaeche_h"), 1) + " h"
    v[f"szen.{sid}.tiefe"] = prozent(z.get("tiefe"))

for z in lies_csv("kapazitaetsbedarf.csv"):
    v[f"kap.{z['id']}.ohne12h"] = prozent(z.get("ohne_versorgung_12h"))
    v[f"kap.{z['id']}.versorgungsgrad"] = prozent(z.get("versorgungsgrad_mittel"))
    v[f"kap.{z['id']}.je_leuchtturm_h"] = zahl(z.get("bedarf_je_leuchtturm_h"), 0)
    v[f"kap.{z['id']}.kraefte"] = zahl(z.get("kraefte_je_leuchtturm"), 0)
    v[f"kap.{z['id']}.spitze"] = zahl(z.get("k_max_hergeleitet"), 2)

# Bayes-Netz (10): Vorhersage Versorgungslücke, Netz gegen Tabelle
for z in lies_csv("bayes_netz_kalibrierung.csv"):
    if z.get("teil") == "vorwaerts" and z.get("kurz") in ("netz", "hand", "tabelle"):
        k = z["kurz"]
        v[f"bn.{k}.bss"] = zahl(z.get("brier_skill"), 2)
        v[f"bn.{k}.ki"] = f"{zahl(z.get('bss_lo90'), 2)}; {zahl(z.get('bss_hi90'), 2)}"
        v[f"bn.{k}.auc"] = zahl(z.get("auc"), 3)
    elif z.get("teil") == "vergleich":
        v["bn.diff"] = zahl(z.get("brier_skill"), 3)
        v["bn.diff_ki"] = f"{zahl(z.get('bss_lo90'), 3)}; {zahl(z.get('bss_hi90'), 3)}"

# Lagebild (08): Brier-Skill für „Versorgungsgrad < 50 % in 12 h“
lk = lies_csv("lagebild_kalibrierung.csv")
if lk:
    v["lage.bss"] = zahl(lk[0].get("brier_skill_gesamt"), 2)
    v["lage.bss_ki"] = f"{zahl(lk[0].get('brier_skill_gesamt_lo90'), 2)}; {zahl(lk[0].get('brier_skill_gesamt_hi90'), 2)}"
    v["lage.abdeckung"] = prozent(lk[-1].get("abdeckung_90"))



rec = lies_csv("parameter_recovery.csv")
if rec:
    treffer = sum(r.get("im_95_intervall") == "True" for r in rec)
    v["recovery.treffer"] = str(treffer)
    v["recovery.gesamt"] = str(len(rec))
rel = lies_csv("skalen_reliabilitaet.csv")
if rel:
    om = [float(r["omega"]) for r in rel if r.get("omega")]
    v["omega.min"], v["omega.max"] = zahl(min(om)), zahl(max(om))
    v["n_befragte"] = rel[0].get("n_vollstaendig", "–")
v["fragebogen.items"] = str(n_items)

# Hand-Einstellungen (Kontakt) übernehmen
ein = SITE / "einstellungen.yml"
for zeile in ein.read_text(encoding="utf-8").splitlines() if ein.exists() else []:
    if zeile.strip() and not zeile.lstrip().startswith("#") and ":" in zeile:
        k, _, w = zeile.partition(":")
        v[f"einst.{k.strip()}"] = w.strip()

# Verschachtelt schreiben: "a.b.c" → a: b: c:
baum = {}
for schluessel, wert in v.items():
    knoten = baum
    teile_k = schluessel.split(".")
    for t in teile_k[:-1]:
        knoten = knoten.setdefault(t, {})
    knoten[teile_k[-1]] = wert


def schreiben(knoten, tiefe=0):
    zeilen = []
    for k, w in knoten.items():
        if isinstance(w, dict):
            zeilen.append("  " * tiefe + f"{k}:")
            zeilen.extend(schreiben(w, tiefe + 1))
        else:
            zeilen.append("  " * tiefe + f"{k}: {yaml_wert(w)}")
    return zeilen


(SITE / "_variables.yml").write_text(
    "# AUTOMATISCH erzeugt von site/zahlen_holen.py – nicht von Hand ändern.\n"
    + "\n".join(schreiben(baum)) + "\n", encoding="utf-8")

print(f"Website-Daten geholt (Stand Ergebnisse: {v['stand']}), {len(v)} Kennzahlen.")
for w in warnungen:
    print("  Warnung:", w)
sys.exit(0)
