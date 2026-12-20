"""
Pflegestatistik 2025 (Destatis) einlesen → daten/pflegestatistik_2025.csv
=========================================================================

Quelle (geprüft, abgerufen 18.12.2026):
  Statistisches Bundesamt (Destatis), Statistischer Bericht „Pflege – Deutschlandergebnisse 2025“,
  Tabelle 22421-b02 „Pflegebedürftige und Pflegequote zum Jahresende 2025 nach Art der Versorgung,
  Altersgruppen und Geschlecht“.
  https://www.destatis.de/DE/Themen/Gesellschaft-Umwelt/Gesundheit/Pflege/Publikationen/Downloads-Pflege/statistischer-bericht-pflege-deutschlandergebnisse-5224001259005.xlsx
  Lizenz: Datenlizenz Deutschland – Namensnennung – Version 2.0 (dl-de/by-2-0).
  Die Rohdatei liegt in rohdaten/pflegestatistik/ (nicht in git, wird nicht verändert).

Was die Tabelle enthält (je 5-Jahres-Altersgruppe, für alle / männlich / weiblich):
  gesamt            Pflegebedürftige insgesamt
  zu_hause          davon zu Hause versorgt, aufgeteilt in
    angehoerige       allein durch Angehörige (Pflegegeld)
    ambulant          zusammen mit/durch ambulante Pflegedienste
    pg1_ohne          Pflegegrad 1, nur landesrechtliche oder ohne Leistungen
    pg1_teilstat      Pflegegrad 1 mit teilstationärer Pflege (sehr wenige)
  vollstationaer    in Heimen versorgt
  quote_prozent     Pflegequote = gesamt / Bevölkerung der Gruppe × 100

Was wir daraus ableiten (Methode, Plan 1.2):
  bev       = gesamt / quote × 100   (Bevölkerung der Gruppe; die Tabelle nennt sie nicht direkt)
  p_privat  = zu_hause / (bev − vollstationaer)
            = Anteil Pflegebedürftiger unter den Menschen, die NICHT im Heim leben.
              Genau das brauchen wir für Personen in Privathaushalten der synthetischen
              Bevölkerung (Heimbewohner stecken dort in den Gemeinschaftsunterkünften, gu = 1).
  Anteile der Versorgungsarten unter den zu Hause Versorgten (für pflegeart):
            anteil_angehoerige, anteil_ambulant, anteil_pg1 (= pg1_ohne + pg1_teilstat)
Einschränkung: Bundeswerte.  NRW liegt etwas höher (Pflegequote 8,8 % statt 7,7 %, IT.NRW
Pressemitteilung 340/26); das ist nur eine Sensitivität (Faktor in merkmale_annahmen.json).

xlsx ohne openpyxl: Eine xlsx-Datei ist ein ZIP mit XML-Dateien.  Wir lesen nur die
gemeinsamen Texte (sharedStrings.xml) und das Blatt „22421-b02“ mit der Standardbibliothek
(zipfile + xml.etree).  So braucht das Projekt keine zusätzliche Abhängigkeit.

Aufruf:  .venv/bin/python bevoelkerung/pflegestatistik.py
"""
import re
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

import pandas as pd

ORDNER = Path(__file__).resolve().parent
ROH = ORDNER / "rohdaten" / "pflegestatistik" / "statistischer-bericht-pflege-deutschlandergebnisse-5224001259005.xlsx"
ZIEL = ORDNER / "daten" / "pflegestatistik_2025.csv"
URL = ("https://www.destatis.de/DE/Themen/Gesellschaft-Umwelt/Gesundheit/Pflege/Publikationen/"
       "Downloads-Pflege/statistischer-bericht-pflege-deutschlandergebnisse-5224001259005.xlsx")
QUELLE = ("Statistisches Bundesamt (Destatis), Pflegestatistik 2025, Tabelle 22421-b02, "
          f"{URL}, Abruf 18.12.2026, Datenlizenz Deutschland – Namensnennung 2.0")
BLATT = "22421-b02"
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
SPALTEN = ["gesamt", "zu_hause", "angehoerige", "ambulant", "pg1_ohne", "pg1_teilstat",
           "vollstationaer", "quote_prozent"]


def blatt_lesen(pfad, blatt):
    """Alle Zeilen eines Tabellenblatts als Listen von Texten."""
    z = zipfile.ZipFile(pfad)
    texte = []
    if "xl/sharedStrings.xml" in z.namelist():
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", NS):
            texte.append("".join(t.text or "" for t in si.iter(f"{{{NS['m']}}}t")))
    # Blattname → interne Datei über workbook.xml und die Beziehungsdatei
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    rid = next(s.get(f"{{{NS['r']}}}id") for s in wb.find("m:sheets", NS) if s.get("name") == blatt)
    rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
    ziel = next(r.get("Target") for r in rels if r.get("Id") == rid)
    xml = ET.fromstring(z.read("xl/" + ziel.lstrip("/").removeprefix("xl/")))
    zeilen = []
    for r in xml.iter(f"{{{NS['m']}}}row"):
        werte = []
        for c in r.findall("m:c", NS):
            v = c.find("m:v", NS)
            werte.append("" if v is None else (texte[int(v.text)] if c.get("t") == "s" else v.text))
        zeilen.append(werte)
    return zeilen


def zahl(t):
    """'-' (nichts vorhanden) → 0; sonst Zahl."""
    t = (t or "").strip()
    return 0.0 if t in ("", "-") else float(t)


def tabelle():
    zeilen = blatt_lesen(ROH, BLATT)
    daten = []
    for z in zeilen:
        if not z or "Altersgruppe:" not in z[0]:
            continue                               # Kopf, Summenzeilen, Fußnoten
        kopf = z[0]
        geschlecht = "alle" if kopf.startswith("Insgesamt") else ("m" if "männlich" in kopf else "w")
        gruppe = kopf.split("Altersgruppe:")[1].strip()
        if gruppe.startswith("unter"):
            von, bis = 0, int(re.findall(r"\d+", gruppe)[0])
        elif "und mehr" in gruppe:
            von, bis = int(re.findall(r"\d+", gruppe)[0]), 999
        else:
            von, bis = map(int, re.findall(r"\d+", gruppe)[:2])
        werte = [zahl(t) for t in z[1:9]]
        daten.append({"geschlecht": geschlecht, "alter_von": von, "alter_bis": bis,
                      **dict(zip(SPALTEN, werte))})
    d = pd.DataFrame(daten)
    for c in SPALTEN[:-1]:
        d[c] = d[c].astype(int)
    # Plausibilität der Quelle: zu Hause = Summe der vier Unterarten; 20 Altersgruppen × 3
    teil = d[["angehoerige", "ambulant", "pg1_ohne", "pg1_teilstat"]].sum(axis=1)
    assert (teil == d.zu_hause).all(), "zu Hause ≠ Summe der Versorgungsarten"
    assert (d.zu_hause + d.vollstationaer == d.gesamt).all(), "gesamt ≠ zu Hause + vollstationär"
    assert len(d) == 60, f"erwartet 60 Zeilen (20 Altersgruppen × 3), gelesen {len(d)}"
    # Abgeleitete Größen (siehe Modulkopf)
    d["bev"] = d.gesamt / (d.quote_prozent / 100)
    d["p_privat"] = d.zu_hause / (d.bev - d.vollstationaer)
    d["anteil_heim"] = d.vollstationaer / d.bev
    d["anteil_angehoerige"] = d.angehoerige / d.zu_hause
    d["anteil_ambulant"] = d.ambulant / d.zu_hause
    d["anteil_pg1"] = (d.pg1_ohne + d.pg1_teilstat) / d.zu_hause
    d["quelle"] = QUELLE
    return d


def lade():
    """Die aufbereitete Tabelle (liest die CSV; schreibt sie bei Bedarf aus der Rohdatei)."""
    if not ZIEL.exists():
        main()
    return pd.read_csv(ZIEL)


def main():
    d = tabelle()
    d.to_csv(ZIEL, index=False, float_format="%.6g")
    ab75 = d[(d.geschlecht == "alle") & (d.alter_von >= 75)]
    print(f"{ZIEL.name}: {len(d)} Zeilen.  Kontrolle (alle, ab 75):")
    print(ab75[["alter_von", "quote_prozent", "p_privat", "anteil_heim"]].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
