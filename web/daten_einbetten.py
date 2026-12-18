"""
Bettet die geschätzten Parameter und die (simulierten) Befragten in web/index.html ein.
=====================================================================================

Warum? Die Web-Demo soll OHNE Installation und ohne Server laufen: einfach index.html
doppelklicken. Ein Browser darf aus einer lokal geöffneten Datei aber keine anderen
Dateien nachladen (fetch auf file:// ist gesperrt). Deshalb stehen alle Daten direkt in
der HTML-Datei, in einem Block

    <script id="daten" type="application/json"> ... </script>

Dieses Skript schreibt den Block neu. Es liest
  - daten/parameter.json        (Schätzungen aus 02_auswertung.py)
  - daten/personen_skalen.csv   (800 simulierte Befragte, aus denen die Agenten gezogen werden)
  - STANDARD_SZENARIO aus abm.py (die gesetzten Annahmen: Kapazitäten, Vorräte, Geduld ...)

Aufruf (nach jedem neuen Lauf von 02_auswertung.py):
    .venv/bin/python web/daten_einbetten.py
"""
import json
import re
import sys
from datetime import date
from pathlib import Path

WEB = Path(__file__).parent
PROJEKT = WEB.parent
sys.path.insert(0, str(PROJEKT))          # damit "import abm" funktioniert

import pandas as pd                        # noqa: E402
from abm import STANDARD_SZENARIO          # noqa: E402
try:                                       # Abhängigkeitstabelle (seit Nachtrag 2 von Paket C)
    from abm import ABHAENGIGKEITEN        # noqa: E402
except ImportError:
    ABHAENGIGKEITEN = []
try:                                       # Kipp-Definition (seit Nachtrag 9: nur die Anlaufstelle)
    from abm import KIPP_SERVICES, KIPP_MIN_STUNDEN   # noqa: E402
except ImportError:
    KIPP_SERVICES, KIPP_MIN_STUNDEN = None, 3
try:                                       # gemeinsame Szenarien S1–S8 aus daten/szenario.json
    from abm import szenarien_laden        # noqa: E402
    SZENARIEN = szenarien_laden()
except (ImportError, FileNotFoundError):
    SZENARIEN = {}

param = json.loads((PROJEKT / "daten" / "parameter.json").read_text())
personen = pd.read_csv(PROJEKT / "daten" / "personen_skalen.csv")

# Nur die Spalten, die abm.py für die Agenten braucht – spaltenweise gespeichert (kompakter).
# Seit 17.12.2026 zusätzlich medikamente und heizung_ohne_strom (0/1). Sie gehen über das
# multinomiale Logit in die Zielwahl ein. Fehlen sie (alte Daten), lässt die Web-Demo sie weg
# und behandelt sie wie abm.py als 0 = "nein".
# Seit der PMT/PADM-Umstellung (17.12.2026) kommen alle Spalten aus abm.PERSON_SPALTEN dazu:
# Bedrohung, Bewältigung, Vertrauen, Warnkanäle, Informationsquellen, Förderer/Hindernisse.
# Fehlende Werte (NaN) werden wie in abm.py zu 0.
try:
    from abm import PERSON_SPALTEN     # noqa: E402
except ImportError:
    PERSON_SPALTEN = ["medikamente", "heizung_ohne_strom"]
SPALTEN = ["schwere_c", "selbstwirksamkeit_c", "vorrat_tage", "kinder", "auto", "alter_10"]
SPALTEN += [s for s in PERSON_SPALTEN if s not in SPALTEN]
pool = {s: [round(float(v), 5) for v in personen[s].fillna(0)] for s in SPALTEN if s in personen}

# Lagebild-Beispiele aus 08_lagebild_bayes.py (Bayes-Update, inspiriert von ERIMap), falls vorhanden.
# Sie werden NICHT im Browser gerechnet, sondern nur angezeigt.
lagebild = None
lagebild_pfad = PROJEKT / "ergebnisse" / "lagebild_bayes.csv"
if lagebild_pfad.exists():
    lb = pd.read_csv(lagebild_pfad)
    spalten = ["stunde", "theta_wahr", "theta_mittel", "theta_5", "theta_95", "p_kipp_6h", "kipp_6h_eingetreten"]
    lagebild = {name: {sp: [None if pd.isna(v) else (bool(v) if isinstance(v, (bool,)) else round(float(v), 4))
                           for v in g[sp]] for sp in spalten}
                for name, g in lb.groupby("lage", sort=False)}

daten = {
    "hinweis": "Alle Daten sind simuliert (Lern- und Demonstrationsmodell).",
    "erzeugt_am": date.today().isoformat(),
    "parameter": param,
    "standard_szenario": STANDARD_SZENARIO,   # None wird in JSON zu null
    "personen": pool,
    "abhaengigkeiten": ABHAENGIGKEITEN,
    "lagebild": lagebild,
    # Seit Nachtrag 9: Szenarien S1–S8 (Name, Kontext, Abweichungen vom Standard) und Kipp-Definition
    "szenarien": SZENARIEN,
    "kipp_services": KIPP_SERVICES,
    "kipp_min_stunden": KIPP_MIN_STUNDEN,
}
block = json.dumps(daten, ensure_ascii=False, separators=(",", ":"))

html_pfad = WEB / "index.html"
html = html_pfad.read_text()
muster = re.compile(r'(<script id="daten" type="application/json">)(.*?)(</script>)', re.S)
if not muster.search(html):
    sys.exit("Fehler: In web/index.html fehlt der Block <script id=\"daten\" ...>.")
html = muster.sub(lambda m: m.group(1) + "\n" + block + "\n" + m.group(3), html, count=1)
html_pfad.write_text(html)
print(f"Daten eingebettet: {len(personen)} Personen, {len(block) / 1024:.0f} KB -> {html_pfad}")
