"""
reference_docx_bauen.py – erzeugt eine Word-Vorlage (reference.docx) für pandoc,
die die Formatregeln von APA 7 umsetzt.

Wozu?
    pandoc übersetzt Markdown nach Word. Wie das Word-Dokument aussieht (Schrift,
    Ränder, Zeilenabstand, Überschriften, Kopfzeile), nimmt pandoc NICHT aus dem
    Markdown, sondern aus einer Vorlage, der sogenannten "reference.docx"
    (pandoc-Handbuch, Option --reference-doc: https://pandoc.org/MANUAL.html#option--reference-doc).
    Dieses Skript baut diese Vorlage reproduzierbar per Code statt per Hand in Word.

Ablauf:
    1. pandocs eigene Standardvorlage holen (pandoc --print-default-data-file reference.docx)
    2. Formatvorlagen (Styles) mit python-docx auf APA 7 umstellen
    3. Seitenränder, Papierformat und Kopfzeile (Running Head + Seitenzahl) setzen

Aufruf (aus dem Projektordner):
    .venv/bin/python paper/vorlagen/reference_docx_bauen.py
    .venv/bin/python paper/vorlagen/reference_docx_bauen.py --running-head "TIPPING POINTS IN A BLACKOUT" --sprache en-US
    .venv/bin/python paper/vorlagen/reference_docx_bauen.py --student   (nur Seitenzahl, kein Running Head)

Jede Regel ist im Leitfaden paper/APA7_leitfaden.md mit Quelle belegt; die
Abschnittsnummern dort stehen hier in Klammern, z. B. (Leitfaden 2.2).
"""

import argparse
import copy
import subprocess
import tempfile
from pathlib import Path

import pypandoc
from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor

HIER = Path(__file__).resolve().parent

# ---------------------------------------------------------------------------
# Kommandozeile
# ---------------------------------------------------------------------------
ap = argparse.ArgumentParser(description="APA-7-Vorlage (reference.docx) für pandoc bauen")
ap.add_argument("--running-head", default="KURZTITEL DES PAPERS",
                help="Kurztitel für die Kopfzeile, wird in GROSSBUCHSTABEN gesetzt, max. 50 Zeichen (Leitfaden 2.3)")
ap.add_argument("--student", action="store_true",
                help="Student Paper: Kopfzeile nur mit Seitenzahl, ohne Running Head (Leitfaden 2.3)")
ap.add_argument("--schrift", default="Times New Roman",
                help="Schriftart; APA erlaubt u. a. Times New Roman 12, Calibri 11, Arial 11, Georgia 11 (Leitfaden 2.2)")
ap.add_argument("--groesse", type=float, default=12,
                help="Schriftgröße in Punkt (zur Schrift passend, s. o.)")
ap.add_argument("--papier", choices=["a4", "letter"], default="a4",
                help="Papierformat; APA nennt US-Letter, in Deutschland ist A4 üblich (Leitfaden 2.2)")
ap.add_argument("--sprache", default="en-US",
                help="Sprachkennung für die Rechtschreibprüfung in Word, z. B. en-US oder de-DE")
ap.add_argument("--ausgabe", default=str(HIER / "reference.docx"))
args = ap.parse_args()

running_head = args.running_head.upper()
if len(running_head) > 50:
    raise SystemExit(f"Running Head hat {len(running_head)} Zeichen, APA erlaubt höchstens 50.")

# ---------------------------------------------------------------------------
# 1. Standardvorlage von pandoc holen
# ---------------------------------------------------------------------------
# pypandoc bringt ein eigenes pandoc mit; wir rufen genau dieses auf,
# damit Vorlage und pandoc-Version zusammenpassen.
pandoc = pypandoc.get_pandoc_path()
tmp = Path(tempfile.mkdtemp()) / "default_reference.docx"
subprocess.run([pandoc, "-o", str(tmp), "--print-default-data-file", "reference.docx"], check=True)
doc = Document(str(tmp))
styles = doc.styles

DOPPELT = 2.0          # doppelter Zeilenabstand (Leitfaden 2.2)
EINZUG = Inches(0.5)   # 0,5 Zoll = 1,27 cm: Erstzeileneinzug, Blockzitat, hängender Einzug
SCHWARZ = RGBColor(0, 0, 0)


def schrift_setzen(stil, fett=None, kursiv=None, groesse=None):
    """Schriftart, Größe, Farbe für einen Stil festlegen.
    Word speichert die Schrift getrennt für westliche, asiatische und
    'komplexe' Schriften; wir setzen alle vier Einträge, sonst greift
    teilweise die Designschrift (z. B. Cambria/Calibri) der Vorlage."""
    f = stil.font
    f.name = args.schrift
    rpr = stil.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(attr), args.schrift)
    for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if rfonts.get(qn(attr)) is not None:
            del rfonts.attrib[qn(attr)]
    f.size = Pt(groesse or args.groesse)
    f.color.rgb = SCHWARZ
    if fett is not None:
        f.bold = fett
    if kursiv is not None:
        f.italic = kursiv


def absatz_setzen(stil, ausrichtung=WD_ALIGN_PARAGRAPH.LEFT, erstzeile=None, links=None,
                  haengend=False, abstand=DOPPELT, vor=0, nach=0, mit_naechstem=False):
    """Absatzformat: Ausrichtung, Einzüge, Zeilenabstand, Abstände davor/danach.
    APA: linksbündig (kein Blocksatz), doppelter Zeilenabstand, KEINE
    zusätzlichen Abstände vor oder nach Absätzen (Leitfaden 2.2)."""
    pf = stil.paragraph_format
    pf.alignment = ausrichtung
    pf.line_spacing = abstand
    pf.space_before = Pt(vor)
    pf.space_after = Pt(nach)
    pf.left_indent = links if links is not None else Inches(0)
    pf.first_line_indent = erstzeile if erstzeile is not None else Inches(0)
    if haengend:
        # Hängender Einzug = Einzug links + negativer Erstzeileneinzug
        pf.left_indent = EINZUG
        pf.first_line_indent = -EINZUG
    pf.keep_with_next = mit_naechstem
    pf.widow_control = True


def stil(name, typ=WD_STYLE_TYPE.PARAGRAPH, basis="Normal"):
    """Vorhandenen Stil holen oder neu anlegen (für eigene Stile wie 'Table Note')."""
    try:
        return styles[name]
    except KeyError:
        s = styles.add_style(name, typ)
        s.base_style = styles[basis]
        s.quick_style = True
        return s


# ---------------------------------------------------------------------------
# 2. Formatvorlagen
# ---------------------------------------------------------------------------
# Grundschrift für das ganze Dokument (docDefaults), damit auch Fußnoten,
# Tabellen usw. nicht auf eine Designschrift zurückfallen.
defaults_rpr = doc.styles.element.find(qn("w:docDefaults")).find(qn("w:rPrDefault")).find(qn("w:rPr"))
rf = defaults_rpr.find(qn("w:rFonts"))
if rf is None:
    rf = OxmlElement("w:rFonts")
    defaults_rpr.insert(0, rf)
for k in list(rf.attrib):
    del rf.attrib[k]
for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
    rf.set(qn(attr), args.schrift)
lang = defaults_rpr.find(qn("w:lang"))
if lang is None:
    lang = OxmlElement("w:lang")
    defaults_rpr.append(lang)
lang.set(qn("w:val"), args.sprache)

# Normal: Grundlage aller anderen Stile
schrift_setzen(styles["Normal"], fett=False, kursiv=False)
absatz_setzen(styles["Normal"])

# Fließtext: pandoc nutzt "First Paragraph" für den ersten Absatz nach einer
# Überschrift und "Body Text" für alle weiteren. APA rückt JEDEN Absatz ein,
# also bekommen beide denselben Erstzeileneinzug von 0,5 Zoll (Leitfaden 2.2).
for name in ("Body Text", "First Paragraph"):
    schrift_setzen(styles[name])
    absatz_setzen(styles[name], erstzeile=EINZUG)

# Compact: so formatiert pandoc Tabellenzellen und "enge" Listen.
# APA erlaubt im Tabellenkörper einfachen, 1,5-fachen oder doppelten Abstand
# (Leitfaden 6.1). Wir nehmen einfachen Abstand. Listen im Fließtext deshalb
# "locker" schreiben (Leerzeile zwischen den Punkten), dann sind sie doppelt.
schrift_setzen(styles["Compact"])
absatz_setzen(styles["Compact"], abstand=1.0)

# Titelseite (Leitfaden 2.1): Titel fett, zentriert, 3–4 Zeilen unter dem
# oberen Rand; danach eine doppelt gesetzte Leerzeile, dann Autor*innen.
schrift_setzen(styles["Title"], fett=True, kursiv=False)
absatz_setzen(styles["Title"], WD_ALIGN_PARAGRAPH.CENTER, vor=72)  # 72 pt ≈ 3 doppelte Zeilen
schrift_setzen(styles["Subtitle"], fett=True, kursiv=False)
absatz_setzen(styles["Subtitle"], WD_ALIGN_PARAGRAPH.CENTER)
for name in ("Author", "Date"):
    schrift_setzen(styles[name], fett=False, kursiv=False)
    absatz_setzen(styles[name], WD_ALIGN_PARAGRAPH.CENTER)
# Eine Leerzeile (24 pt bei 12-pt-Schrift doppelt) zwischen Titelblock und Byline
styles["Author"].paragraph_format.space_before = Pt(0)

# Abstract (Leitfaden 4): Label "Abstract" fett zentriert auf neuer Seite,
# Text als EIN Absatz OHNE Einzug.
schrift_setzen(styles["Abstract Title"], fett=True, kursiv=False)
absatz_setzen(styles["Abstract Title"], WD_ALIGN_PARAGRAPH.CENTER)
styles["Abstract Title"].paragraph_format.page_break_before = True
schrift_setzen(styles["Abstract"], fett=False, kursiv=False)
absatz_setzen(styles["Abstract"])

# Überschriften Ebene 1–5 (Leitfaden 3): alle in Textgröße, schwarz, doppelt,
# keine Zusatzabstände, nicht nummeriert.
ueberschriften = {
    "Heading 1": dict(fett=True, kursiv=False, ausr=WD_ALIGN_PARAGRAPH.CENTER, einzug=None),
    "Heading 2": dict(fett=True, kursiv=False, ausr=WD_ALIGN_PARAGRAPH.LEFT, einzug=None),
    "Heading 3": dict(fett=True, kursiv=True, ausr=WD_ALIGN_PARAGRAPH.LEFT, einzug=None),
    # Ebene 4 und 5 sind bei APA eigentlich "Run-in"-Überschriften (Text läuft
    # in derselben Zeile weiter). pandoc kann das nicht; die Stile hier sind
    # nur Rückfallebene. Empfohlen wird im Leitfaden die Schreibweise
    # **Überschrift.** Text bzw. ***Überschrift.*** Text im normalen Absatz.
    "Heading 4": dict(fett=True, kursiv=False, ausr=WD_ALIGN_PARAGRAPH.LEFT, einzug=EINZUG),
    "Heading 5": dict(fett=True, kursiv=True, ausr=WD_ALIGN_PARAGRAPH.LEFT, einzug=EINZUG),
}
for name, o in ueberschriften.items():
    s = styles[name]
    schrift_setzen(s, fett=o["fett"], kursiv=o["kursiv"])
    absatz_setzen(s, o["ausr"], erstzeile=o["einzug"], mit_naechstem=True)

# Blockzitat (Leitfaden 5.6): ganzer Block 0,5 Zoll eingerückt, doppelt, ohne
# Anführungszeichen, ohne Zusatzabstand. pandoc nutzt dafür "Block Text".
schrift_setzen(styles["Block Text"], fett=False, kursiv=False)
absatz_setzen(styles["Block Text"], links=EINZUG)
# pandocs Vorlage rückt Blockzitate auch rechts ein; APA sieht nur den linken
# Einzug vor → rechten Einzug auf 0 setzen.
styles["Block Text"].paragraph_format.right_indent = Pt(0)

# Literaturverzeichnis (Leitfaden 7.1): doppelt, hängender Einzug 0,5 Zoll.
schrift_setzen(styles["Bibliography"])
absatz_setzen(styles["Bibliography"], haengend=True)

# Beschriftungen von Tabellen und Abbildungen (Leitfaden 6.1, 6.3):
# Nummer fett, darunter Titel kursiv – beides schreiben wir im Markdown
# selbst; der Stil selbst ist daher NICHT kursiv, linksbündig, ohne Einzug.
for s in [x for x in styles if x.style_id in ("TableCaption", "ImageCaption", "Caption")]:
    # (über die style_id gesucht: python-docx übersetzt den Namen "Caption" intern)
    schrift_setzen(s, fett=False, kursiv=False)
    absatz_setzen(s, mit_naechstem=True)
# Abbildung selbst: linksbündig, kein Einzug, bleibt bei der Anmerkung.
for name in ("Figure", "Captioned Figure"):
    schrift_setzen(styles[name])
    absatz_setzen(styles[name], abstand=1.0)

# Eigene Stile für Anmerkungen unter Tabellen/Abbildungen und für Textteile
# der Titelseite. Im Markdown: ::: {custom-style="Table Note"} … :::
schrift_setzen(stil("Table Note"))
absatz_setzen(stil("Table Note"))
schrift_setzen(stil("Centered"))
absatz_setzen(stil("Centered"), WD_ALIGN_PARAGRAPH.CENTER)
schrift_setzen(stil("Centered Bold"), fett=True)
absatz_setzen(stil("Centered Bold"), WD_ALIGN_PARAGRAPH.CENTER)
schrift_setzen(stil("Flush Left"))
absatz_setzen(stil("Flush Left"))
# Keywords-Zeile: wie Fließtext eingerückt (Leitfaden 4)
schrift_setzen(stil("Keywords"))
absatz_setzen(stil("Keywords"), erstzeile=EINZUG)
# Literaturverzeichnis-Überschrift auf neuer Seite: Überschrift Ebene 1 + Umbruch
ref_head = stil("References Heading", basis="Heading 1")
schrift_setzen(ref_head, fett=True, kursiv=False)
absatz_setzen(ref_head, WD_ALIGN_PARAGRAPH.CENTER, mit_naechstem=True)
ref_head.paragraph_format.page_break_before = True

# Fußnoten: APA erlaubt die Standardeinstellung des Textprogramms (Leitfaden 2.2)
schrift_setzen(styles["Footnote Text"], groesse=max(args.groesse - 2, 10))
absatz_setzen(styles["Footnote Text"], abstand=1.0)

# Links: APA erlaubt Standarddarstellung oder schlichten Text (Leitfaden 7.4).
# Wir nehmen schlichten schwarzen Text ohne Unterstreichung (druckfreundlich).
schrift_setzen(styles["Hyperlink"])
styles["Hyperlink"].font.underline = False

# ---------------------------------------------------------------------------
# Tabellenstil "Table": nur waagrechte Linien (Leitfaden 6.1)
#   Linie oben, Linie unter der Kopfzeile, Linie unten; keine senkrechten Linien.
# ---------------------------------------------------------------------------
tbl = styles["Table"].element
tblpr = tbl.find(qn("w:tblPr"))
if tblpr is None:
    tblpr = OxmlElement("w:tblPr")
    tbl.append(tblpr)
for alt in tblpr.findall(qn("w:tblBorders")):
    tblpr.remove(alt)


def linie(eltern, seite, art="single"):
    el = OxmlElement(f"w:{seite}")
    el.set(qn("w:val"), art)
    if art != "nil":
        el.set(qn("w:sz"), "4")      # 1/2 pt
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "000000")
    eltern.append(el)


borders = OxmlElement("w:tblBorders")
linie(borders, "top")
linie(borders, "left", "nil")
linie(borders, "bottom")
linie(borders, "right", "nil")
linie(borders, "insideH", "nil")
linie(borders, "insideV", "nil")
tblpr.append(borders)
# Bedingte Formatierung für die Kopfzeile: Linie darunter
for alt in tbl.findall(qn("w:tblStylePr")):
    if alt.get(qn("w:type")) == "firstRow":
        tbl.remove(alt)
first = OxmlElement("w:tblStylePr")
first.set(qn("w:type"), "firstRow")
tcpr = OxmlElement("w:tcPr")
tcb = OxmlElement("w:tcBorders")
linie(tcb, "top")
linie(tcb, "bottom")
tcpr.append(tcb)
first.append(tcpr)
tbl.append(first)

# ---------------------------------------------------------------------------
# 3. Seite: Format, Ränder (2,54 cm = 1 Zoll), Kopfzeile
# ---------------------------------------------------------------------------
sec = doc.sections[0]
if args.papier == "a4":
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
else:
    sec.page_width, sec.page_height = Inches(8.5), Inches(11)
for seite in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
    setattr(sec, seite, Inches(1))
sec.header_distance = Inches(0.5)
sec.different_first_page_header_footer = False  # Running Head auch auf Seite 1

kopf = sec.header
kopf.is_linked_to_previous = False
p = kopf.paragraphs[0] if kopf.paragraphs else kopf.add_paragraph()
for r in list(p.runs):
    r._element.getparent().remove(r._element)
p.style = styles["Normal"]
p.paragraph_format.line_spacing = 1.0
p.paragraph_format.first_line_indent = Inches(0)
# Rechter Tabstopp am rechten Textrand: Running Head links, Seitenzahl rechts
textbreite = sec.page_width - sec.left_margin - sec.right_margin
p.paragraph_format.tab_stops.add_tab_stop(textbreite, WD_TAB_ALIGNMENT.RIGHT)
if not args.student:
    p.add_run(running_head)
p.add_run("\t")


def feld(absatz, befehl):
    """Word-Feld (z. B. PAGE = aktuelle Seitenzahl) einfügen."""
    run = absatz.add_run()
    for typ, text in (("begin", None), (None, befehl), ("separate", None), (None, "1"), ("end", None)):
        if typ:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), typ)
            run._element.append(el)
        elif text == befehl:
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = f" {befehl} "
            run._element.append(el)
        else:
            el = OxmlElement("w:t")
            el.text = text
            run._element.append(el)


feld(p, "PAGE")
for r in p.runs:
    r.font.name = args.schrift
    r.font.size = Pt(args.groesse)

ziel = Path(args.ausgabe)
doc.save(str(ziel))
print(f"Vorlage gespeichert: {ziel}")
print(f"  Schrift {args.schrift} {args.groesse:g} pt, Papier {args.papier}, Sprache {args.sprache}")
print("  Kopfzeile:", "nur Seitenzahl (Student Paper)" if args.student else f"'{running_head}' + Seitenzahl")
