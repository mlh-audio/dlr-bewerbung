"""
fragebogen.md aus Vorlage + sosci_fragen.py erzeugen
====================================================

Warum? Früher gab es den Fragebogen doppelt: als Text in fragebogen.md und als
Datenstruktur in sosci_fragen.py (daraus das SoSci-XML). Beide mussten von Hand
synchron gehalten werden. Jetzt stehen die Erklärungen in fragebogen_vorlage.md,
und ALLE Fragetexte und Antwortoptionen werden aus sosci_fragen.py eingesetzt.
Damit sind fragebogen.md, sosci_projekt.xml und das Live-Projekt wortgleich.

Platzhalter in der Vorlage:
  {{TAB:SW01 VU01}}   Tabelle der genannten Fragen (Kennung, Text, Format, Werte)
  {{TEXT:name}}       Textbaustein aus TEXTE (HTML wird grob in Markdown übersetzt)
  {{LIKERT}}          Beschriftung der Zustimmungsskala
  {{AKTIONEN}}        Antwortoptionen der Zeiträume (Codes 0–6)
  {{BAUSTEINE}}       Tabelle der Vignetten-Textbausteine
  {{WARNWEG}} {{NETZ}} {{KAELTE}}   Compound-Textbausteine

Aufruf:  .venv/bin/python survey/fragebogen_erzeugen.py
"""
import re
import sys
from pathlib import Path

SURVEY = Path(__file__).parent
sys.path.insert(0, str(SURVEY))
import sosci_fragen as s  # noqa: E402

FRAGEN = {f["kennung"]: f for _, fs in s.RUBRIKEN.values() for f in fs}
FILTER = {"netz": "nur bei Netzausfall", "kaelte": "nur bei Frost", "auto": "nur mit Auto (MA04 = 1)"}


def zelle(t):
    return str(t).replace("|", "\\|").replace("\n", " ")


def format_und_werte(f):
    """Antwortformat und Wertekodierung einer Frage als (Format, Werte)."""
    zusatz = f" ({FILTER[f['filter']]})" if f.get("filter") else ""
    if f["typ"] == "scale":
        if f["optionen"] == s.LIKERT:
            return "Zustimmung 5-stufig" + (" + weiß nicht" if f.get("weiss_nicht") else "") + zusatz, \
                "1–5" + (", −9" if f.get("weiss_nicht") else "")
        if f["optionen"] == s.JA_NEIN:
            return "ja / nein" + (" / weiß nicht" if f.get("weiss_nicht") else "") + zusatz, \
                "1 = ja → 1, 2 = nein → 0" + (", −9" if f.get("weiss_nicht") else "")
        return "Skala 5-stufig" + zusatz, " · ".join(f"{i} = {o}" for i, o in enumerate(f["optionen"], 1))
    if f["typ"] == "select":
        return "Einfachauswahl" + zusatz, " · ".join(f"{i} = {o}" for i, o in enumerate(f["optionen"], 1))
    if f["typ"] == "text":
        if f.get("zeichensatz") == "digits":
            return "Text, Ziffern" + zusatz, f"genau {f.get('max')} Ziffern"
        if f.get("zeichensatz") in ("number", "decimal"):
            return "Zahl" + zusatz, f"{f.get('min', '')}–{f.get('max', '')}"
        return "offener Text, optional", "Text"
    if f["typ"] == "intern":
        return "interne Variable (nicht sichtbar, per PHP gesetzt)", "6 Zeichen, siehe Teilnahmecode"
    return f["typ"], ""


def tabelle(kennungen):
    z = ["| Kennung | Frage / Item | Antwortformat | Werte (SoSci) |", "|---|---|---|---|"]
    for k in kennungen:
        f = FRAGEN[k]
        fmt, werte = format_und_werte(f)
        if f["typ"] == "scale" and len(f["items"]) > 1 or (f["typ"] == "scale" and f["text"] != f["items"][0]):
            z.append(f"| `{k}` | *{zelle(f['text'])}* | {fmt} | {zelle(werte)} |")
            z += [f"| `{k}_{i:02d}` | {zelle(t)} | ″ | ″ |" for i, t in enumerate(f["items"], 1)]
        else:
            z.append(f"| `{k}` | {zelle(f['text'])} | {fmt} | {zelle(werte)} |")
    return "\n".join(z)


def html_zu_md(html):
    t = re.sub(r"<div.*?</div>", "", html, flags=re.S)
    t = re.sub(r"</?b>", "**", t)
    t = re.sub(r"<h[23]>(.*?)</h[23]>", r"**\1**\n", t)
    t = re.sub(r"<li>", "\n- ", t)
    t = re.sub(r"<br\s*/?>", "\n", t)
    t = re.sub(r"</p>", "\n", t)
    t = re.sub(r"<[^>]+>", "", t)
    zeilen = [z.strip() for z in t.splitlines()]
    while zeilen and not zeilen[0]:
        zeilen.pop(0)
    while zeilen and not zeilen[-1]:
        zeilen.pop()
    aus = []
    for z in zeilen:   # doppelte Leerzeilen zusammenfassen
        if z or (aus and aus[-1] != ">"):
            aus.append("> " + z if z else ">")
    return "\n".join(aus)


def bausteine():
    z = ["| Faktor | Stufe | Text |", "|---|---|---|"]
    namen = {0: "keine", 1: "app", 2: "sirene", 3: "nachbar"}
    z += [f"| `warnkanal` | {k} = {namen[k]} | {zelle(v)} |" for k, v in s.WARNKANAL.items()]
    z += [f"| `umwelt` | {k} | {zelle(v)} |" for k, v in s.UMWELT.items()]
    z += [f"| `nachbarn` | {[0, .25, .5, .75][k]} | {zelle(v)} |" for k, v in s.NACHBARN.items()]
    return "\n".join(z)


def main():
    v = (SURVEY / "fragebogen_vorlage.md").read_text(encoding="utf-8")
    v = re.sub(r"\{\{TAB:([^}]+)\}\}", lambda m: tabelle(m.group(1).split()), v)
    v = re.sub(r"\{\{TEXT:([^}]+)\}\}", lambda m: html_zu_md(s.TEXTE[m.group(1)]), v)
    v = v.replace("{{LIKERT}}", " · ".join(f"{i} = {t}" for i, t in enumerate(s.LIKERT, 1)) + " (−9 = weiß nicht)")
    v = v.replace("{{AKTIONEN}}", "\n".join(
        ["| Code (SoSci − 1) | Antwort | `handeln` | `aktion` |", "|---|---|---|---|"] +
        [f"| {i} | {t} | {0 if i == 0 else 1} | {['–', 'einkaufen', 'tanken', 'apotheke_arzt', 'anlaufstelle', 'gebiet_verlassen', 'anderes'][i]} |"
         for i, t in enumerate(s.AKTIONEN)]))
    v = v.replace("{{BAUSTEINE}}", bausteine())
    v = v.replace("{{WARNWEG}}", " / ".join(f"*{k}:* {t}" for k, t in s.WARNWEG_COMPOUND.items()))
    v = v.replace("{{NETZ}}", " / ".join(f"*{k}:* {t}" for k, t in s.NETZ.items()))
    v = v.replace("{{KAELTE}}", " / ".join(f"*{k}:* {t}" for k, t in s.KAELTE.items()))
    rest = re.findall(r"\{\{[^}]+\}\}", v)
    if rest:
        sys.exit(f"Nicht ersetzte Platzhalter: {rest}")
    kopf = "<!-- Automatisch erzeugt aus fragebogen_vorlage.md + sosci_fragen.py durch fragebogen_erzeugen.py. Nicht von Hand ändern. -->\n"
    (SURVEY / "fragebogen.md").write_text(kopf + v, encoding="utf-8")
    print("Geschrieben: survey/fragebogen.md")


if __name__ == "__main__":
    main()
