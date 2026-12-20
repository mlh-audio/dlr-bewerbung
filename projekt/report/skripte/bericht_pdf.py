"""Technischer Bericht als PDF im Stil von APA 7 (Fassung für Fachleute).

Fügt Bericht, ODD+D/TRACE, STRESS-ABS, Validierung, Annahmen-Register und CHERRIES zu einem
Dokument zusammen: Titelseite, Autorenhinweis, Inhaltsverzeichnis, Hauptteil, Anhänge A bis E.
Satz nach APA 7: Serifenschrift 12 pt, doppelter Zeilenabstand im Fließtext, Seitenzahl oben
rechts, Überschriften-Ebenen 1 bis 3 nach APA. Tabellen einzeilig und kleiner, damit sie passen.

Braucht pandoc (≥ 3) und Node mit Playwright (Chromium). Aufruf aus dem Ordner projekt/:
    python3 report/skripte/bericht_pdf.py            # schreibt docs/downloads/technischer_bericht.pdf
"""
import re
import subprocess
import tempfile
from pathlib import Path

WURZEL = Path(__file__).resolve().parents[2]
REPORT = WURZEL / "report"
ZIEL = WURZEL.parent / "docs" / "downloads" / "technischer_bericht.pdf"

TITEL = "Bevölkerungsverhalten bei einem mehrtägigen Stromausfall im Winter"
UNTERTITEL = "Technischer Bericht zu Version 2.0 des Projekts in Sankt Augustin"
AUTOR = "Marvin Hannas"
DATUM = "20. Dezember 2026"
REPO = "https://github.com/mlh-audio/dlr-bewerbung"
SEITE = "https://mlh-audio.github.io/dlr-bewerbung/"

# (Datei, Überschrift im Gesamtdokument oder None für den Hauptteil)
TEILE = [
    ("report.md", None),
    ("odd.md", "Anhang A: Modellbeschreibung nach ODD+D, mit TRACE"),
    ("stress.md", "Anhang B: Simulationsexperimente nach STRESS-ABS"),
    ("validierung.md", "Anhang C: Validierung und Sensitivitätsanalyse"),
    ("annahmen_register_v2.md", "Anhang D: Annahmen-Register Version 2"),
    ("cherries.md", "Anhang E: Geplante Online-Befragung nach CHERRIES"),
]

CSS = """
@page { size: A4; margin: 2.54cm; }
html { font-family: 'Liberation Serif', 'Times New Roman', Times, serif; font-size: 12pt; color: #000; }
body { margin: 0; }
p, li { line-height: 2; text-align: left; orphans: 3; widows: 3; }
p { margin: 0; text-indent: 0.5in; }
li p, td p, th p, blockquote p, .titel p, .hinweis p, figure p { text-indent: 0; }
h1, h2, h3, h4 { line-height: 2; margin: 0; page-break-after: avoid; break-after: avoid; }
h1 { font-size: 12pt; font-weight: bold; text-align: center; margin-top: 1.2em; }
h2 { font-size: 12pt; font-weight: bold; text-align: left; margin-top: 0.8em; }
h3 { font-size: 12pt; font-weight: bold; font-style: italic; text-align: left; margin-top: 0.6em; }
h4, h5 { font-size: 12pt; font-weight: bold; text-align: left; margin-left: 0.5in; }
.teil { page-break-before: always; break-before: page; }
.titel { text-align: center; padding-top: 3in; page-break-after: always; break-after: page; }
.titel .haupt { font-weight: bold; font-size: 12pt; line-height: 2; }
.titel p { line-height: 2; text-align: center; }
.hinweis { page-break-after: always; break-after: page; }
.hinweis h1 { margin-top: 0; }
table { border-collapse: collapse; width: 100%; margin: 0.8em 0 1.2em; font-size: 9.5pt; line-height: 1.3;
        border-top: 1px solid #000; border-bottom: 1px solid #000; page-break-inside: auto; }
thead th { border-bottom: 1px solid #000; text-align: left; font-weight: normal; }
th, td { padding: 3px 6px; vertical-align: top; overflow-wrap: break-word; hyphens: auto; }
code { overflow-wrap: anywhere; }
tr { page-break-inside: avoid; break-inside: avoid; }
td p, th p, li { line-height: inherit; }
td li { line-height: 1.3; }
pre, code { font-family: 'DejaVu Sans Mono', monospace; font-size: 8.5pt; }
pre { white-space: pre-wrap; line-height: 1.3; background: none; border-left: 2px solid #999; padding-left: 8px; }
img { max-width: 100%; max-height: 7.5in; display: block; margin: 0.6em auto; }
figure { margin: 0.8em 0; page-break-inside: avoid; break-inside: avoid; }
figcaption { font-style: italic; font-size: 11pt; line-height: 1.5; }
blockquote { margin: 0.5em 0.5in; }
nav#TOC { page-break-after: always; break-after: page; }
nav#TOC ul { list-style: none; padding-left: 0; }
nav#TOC li.e2 { padding-left: 1.5em; }
nav#TOC li { line-height: 1.6; }
nav#TOC a { color: #000; text-decoration: none; }
a { color: #000; }
hr { display: none; }
"""


def fragment(datei: Path, verschiebung: int) -> str:
    """Markdown -> HTML-Fragment; erster Titel entfällt, Bilder mit absolutem Pfad."""
    text = datei.read_text(encoding="utf-8")
    text = re.sub(r"\A# [^\n]*\n", "", text, count=1)
    html = subprocess.run(
        ["pandoc", "-f", "gfm", "-t", "html5", f"--shift-heading-level-by={verschiebung}",
         "--wrap=none", "--id-prefix=" + datei.stem + "-"],
        input=text, capture_output=True, text=True, check=True).stdout

    def bild(m):
        src = m.group(2)
        if not src.startswith(("http", "file:", "data:")):
            src = (datei.parent / src).resolve().as_uri()
        return m.group(1) + src + m.group(3)
    return re.sub(r'(<img[^>]*src=")([^"]+)(")', bild, html)


def main():
    teile = []
    for name, ueberschrift in TEILE:
        if ueberschrift is None:
            teile.append(fragment(REPORT / name, -1))
        else:
            teile.append(f'<section class="teil"><h1 id="{Path(name).stem}">{ueberschrift}</h1>\n'
                         + fragment(REPORT / name, 1) + "</section>")
    titel = f"""<div class="titel">
<p class="haupt">{TITEL}</p><p class="haupt">{UNTERTITEL}</p><p>&nbsp;</p>
<p>{AUTOR}</p><p>Eigenständiges Projekt</p><p>{DATUM}</p></div>
<div class="hinweis"><h1>Hinweis des Autors</h1>
<p>Alle Verhaltensdaten in diesem Bericht sind simuliert. Echt sind die Orte (OpenStreetMap),
die Einwohnerverteilung und Haushaltsstruktur von Sankt Augustin (Zensus 2022) und die
Haushaltsstichprobe des Mikrozensus-Campus-Files 2010, aus der die synthetische Bevölkerung gebaut ist.</p>
<p>Hypothesen und Auswertung der Simulationsstudie wurden vor den Hauptläufen auf OSF präregistriert:
Teil 1 (https://osf.io/kb58w/), Teil 2 (https://osf.io/b6zva/), Nachtrag 2b (https://osf.io/9xpf7/).
Code, Daten und Prüfsummen: {REPO} (Version 2.0). Projektseite: {SEITE}.</p>
<p>Mit KI-Unterstützung (Claude Code) gebaut; Fragestellung, Design und Prüfung: {AUTOR}.
Der Bericht ist aus den Markdown-Dateien in report/ zusammengesetzt; bei Abweichungen gilt das Repository.</p>
</div>"""
    with tempfile.TemporaryDirectory() as tmp:
        rumpf = "\n".join(teile)
        # Inhaltsverzeichnis aus den Überschriften der Ebenen 1 und 2 (eigene, eindeutige Anker)
        eintraege, zaehler = [], [0]

        def anker(m):
            zaehler[0] += 1
            ebene, inhalt = m.group(1), m.group(3)
            ziel = f"k{zaehler[0]}"
            if ebene in "12":
                text = re.sub(r"<[^>]+>", "", inhalt)
                eintraege.append(f'<li class="e{ebene}"><a href="#{ziel}">{text}</a></li>')
            return f'<h{ebene} id="{ziel}"{m.group(2)}>{inhalt}</h{ebene}>'
        rumpf = re.sub(r'<h([1-6])(?: id="[^"]*")?([^>]*)>(.*?)</h\1>', anker, rumpf, flags=re.S)
        inhalt = '<nav id="TOC"><h1>Inhalt</h1><ul>' + "".join(eintraege) + "</ul></nav>"
        html = (f'<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>{TITEL}</title>'
                f"<style>{CSS}</style></head><body>{titel}{inhalt}{rumpf}</body></html>")
        seite = Path(tmp) / "bericht.html"
        seite.write_text(html, encoding="utf-8")
        ZIEL.parent.mkdir(parents=True, exist_ok=True)
        js = f"""
const {{ chromium }} = require('playwright');
(async () => {{
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('{seite.as_uri()}', {{ waitUntil: 'networkidle' }});
  await p.pdf({{ path: {str(ZIEL)!r}, format: 'A4', printBackground: false,
    displayHeaderFooter: true,
    headerTemplate: '<div style="width:100%;font-size:12pt;font-family:Liberation Serif,Times New Roman,serif;text-align:right;padding:0 2.54cm;margin-top:1.2cm"><span class="pageNumber"></span></div>',
    footerTemplate: '<div></div>',
    margin: {{ top: '2.54cm', bottom: '2.54cm', left: '2.54cm', right: '2.54cm' }} }});
  await b.close();
}})();"""
        subprocess.run(["node", "-e", js], check=True)
    print("geschrieben:", ZIEL.relative_to(WURZEL.parent))


if __name__ == "__main__":
    main()
