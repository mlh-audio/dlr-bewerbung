"""
Fragebogen nach SoSci Survey bringen
====================================

Die SoSci-API v1 kann (Stand 12/2026, siehe OpenAPI-Datei
https://www.soscisurvey.de/templates/sosci-survey-api.yaml) KEINE Projekte,
Rubriken, Fragen oder Seiten anlegen, sondern nur Items in bestehenden Fragen
anlegen/ändern und Daten lesen. Deshalb zwei Schritte:

  1. XML erzeugen:   .venv/bin/python survey/sosci_hochladen.py xml
     -> survey/sosci_projekt.xml. Marvin importiert sie in SoSci
        (neues Projekt -> "Upload survey project (XML file)").
        Das XML-Format ist nicht dokumentiert; es wird aus einer echten
        SoSci-Exportdatei abgeleitet (survey/sosci_vorlage.xml).
  2. Prüfen per API: .venv/bin/python survey/sosci_hochladen.py pruefen <Projekt-ID>
     -> vergleicht, ob jede Frage aus survey/sosci_fragen.py im Projekt existiert
        und die richtige Anzahl Items hat. Fehlende Items legt
        "pruefen --items-ergaenzen" per API an (idempotent: vorhandene Items werden
        per PATCH aktualisiert statt doppelt angelegt).

Der API-Key wird NUR aus der Umgebungsvariable SOSCI_API_KEY oder der Datei
survey/.sosci_key gelesen (steht in .gitignore). Er wird nie ausgegeben.
Das Skript ändert ausschließlich das angegebene Projekt und löscht nichts.
"""
import json
import time
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

SURVEY = Path(__file__).parent
sys.path.insert(0, str(SURVEY))
import sosci_fragen as spez  # noqa: E402

API = "https://www.soscisurvey.de/admin/api/v1"


# ---------------------------------------------------------------------------
# API-Zugang
# ---------------------------------------------------------------------------
def api_key():
    key = os.environ.get("SOSCI_API_KEY", "").strip()
    datei = SURVEY / ".sosci_key"
    if not key and datei.exists():
        key = datei.read_text().strip()
    if not key:
        sys.exit("Kein API-Key: bitte SOSCI_API_KEY setzen oder survey/.sosci_key anlegen.")
    return key


def anfrage(methode, pfad, daten=None):
    """Eine API-Anfrage. Gibt (HTTP-Status, JSON oder Text) zurück.
    Fehlermeldungen enthalten nie den Key."""
    body = json.dumps(daten).encode() if daten is not None else None
    req = urllib.request.Request(API + pfad, data=body, method=methode, headers={
        "Authorization": f"Bearer {api_key()}", "Accept": "application/json",
        **({"Content-Type": "application/json"} if body else {})})
    # HTTP 429 = zu viele Anfragen: warten und erneut versuchen (5 s, 15 s, 45 s, 135 s).
    # Bleibt es bei 429, bricht das Skript ab. Früher wurde 429 als „Frage fehlt“ gelesen,
    # so entstanden am 17.12.2026 Dutzende falsche FEHLT-Meldungen.
    for warte in (5, 15, 45, 135, None):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                roh = r.read().decode()
                return r.status, (json.loads(roh) if roh.strip().startswith(("{", "[")) else roh)
        except urllib.error.HTTPError as e:
            if e.code == 429 and warte is not None:
                time.sleep(warte)
                continue
            if e.code == 429:
                sys.exit("Abbruch: SoSci-API meldet weiter HTTP 429 (zu viele Anfragen). Später erneut prüfen.")
            return e.code, e.read().decode(errors="replace")[:300]


# ---------------------------------------------------------------------------
# Prüfen: ist der Fragenkatalog vollständig im Projekt?
# ---------------------------------------------------------------------------
def _text(feld):
    """TranslatableText {'ger': '…'} -> deutscher (oder erster vorhandener) Text."""
    feld = feld or {}
    return (feld.get("ger") or next(iter(feld.values()), "") or "").strip()


def pruefen(projekt_id, items_ergaenzen=False):
    """Vergleicht das SoSci-Projekt mit survey/sosci_fragen.py: Rubriken, Fragetyp,
    Fragetext, jedes Item (bzw. jede Auswahloption) samt Text, keine Zusatz-Items
    und keine Zusatzfragen. Was die API NICHT zeigt: Skalenbeschriftungen (Spalten
    der Vignetten-Matrix), Seitenablauf und PHP-Code – die prüft der Testlauf."""
    from sosci_xml import KLASSE
    status, projekt = anfrage("GET", f"/projects/{projekt_id}")
    if status != 200:
        sys.exit(f"Projekt {projekt_id} nicht lesbar (HTTP {status}).")
    print(f"Projekt {projekt_id}: {projekt.get('title')} (Ordner {projekt.get('folder')})")
    abw = []
    for sid, (titel, fragen) in spez.rubriken_nach_kennung().items():
        status, elemente = anfrage("GET", f"/projects/{projekt_id}/contents/sections/{sid}")
        vorhanden = {e["eid"]: e for e in elemente} if status == 200 else {}
        for f in fragen:
            e = vorhanden.get(f["kennung"])
            if not e:
                abw.append(f"FEHLT        {f['kennung']} ({titel})"); continue
            if e["type"] != KLASSE[f["typ"]]:
                abw.append(f"TYP          {f['kennung']}: SoSci {e['type']}, erwartet {KLASSE[f['typ']]}")
            # random und intern haben in SoSci keinen sichtbaren Fragetext (API liefert leer)
            if f["typ"] not in ("random", "intern") and _text(e.get("question")) != f["text"].strip():
                abw.append(f"FRAGETEXT    {f['kennung']}: {_text(e.get('question'))[:60]}")
            # Bei Einfachauswahl sind die Optionen in SoSci Items, sonst die Zeilen
            soll = f["optionen"] if f["typ"] == "select" else f["items"]
            iid = int(f["kennung"][2:])
            for nr, text in enumerate(soll, 1):
                pfad = f"/projects/{projekt_id}/contents/sections/{sid}/{iid}/{nr}"
                st, item = anfrage("GET", pfad)
                if st == 200 and item == []:      # API antwortet bei leeren Fragen mit 200 und []
                    st = 404
                if st != 200:
                    if items_ergaenzen:
                        st2, _ = anfrage("POST", pfad, {"text": {"ger": text}})
                        if st2 == 409:            # Item existiert schon, aber leer (GET lieferte [])
                            st2, _ = anfrage("PATCH", pfad, {"text": {"ger": text}})
                        print(f"   angelegt {f['kennung']}_{nr:02d} (HTTP {st2})")
                    else:
                        abw.append(f"ITEM FEHLT   {f['kennung']}_{nr:02d}")
                    continue
                item = item[0] if isinstance(item, list) else item
                if _text(item.get("text")) != text.strip():
                    if items_ergaenzen:
                        st2, _ = anfrage("PATCH", pfad, {"text": {"ger": text}})
                        print(f"   aktualisiert {f['kennung']}_{nr:02d} (HTTP {st2})")
                    else:
                        abw.append(f"ITEMTEXT     {f['kennung']}_{nr:02d}: {_text(item.get('text'))[:50]}")
            st_z, item_z = (anfrage("GET", f"/projects/{projekt_id}/contents/sections/{sid}/{iid}/{len(soll) + 1}")
                            if soll else (404, None))
            if st_z == 200 and item_z != []:
                abw.append(f"ZUSATZ-ITEM  {f['kennung']}_{len(soll) + 1:02d}")
        extra = set(vorhanden) - {f["kennung"] for f in fragen}
        if extra:
            abw.append(f"ZUSATZFRAGEN {sid}: {', '.join(sorted(extra))}")
    status, texte = anfrage("GET", f"/projects/{projekt_id}/contents/sections/TX")
    n_tx = len(texte) if status == 200 else 0
    soll_tx = len(spez.TEXTE) + (spez.MIT_DEMO_HINWEIS and "demo" not in spez.TEXTE)
    if n_tx != soll_tx:
        abw.append(f"TEXTE        TX: {n_tx} Textbausteine, erwartet {soll_tx}")
    for a in abw:
        print("   " + a)
    print("OK: Rubriken, Fragetypen, Fragetexte und alle Items stimmen überein." if not abw
          else f"{len(abw)} Abweichung(en).")
    return len(abw)


def projekte():
    """Listet die Projekte im Konto (nur lesen), damit Marvin die ID findet."""
    status, liste = anfrage("GET", "/projects")
    if status != 200:
        sys.exit(f"API nicht erreichbar oder Key ungültig (HTTP {status}).")
    for p in liste:
        print(f"   {p['id']:>8}  {p['folder']:<20} {p['title']}")


def main():
    befehl = sys.argv[1] if len(sys.argv) > 1 else "hilfe"
    if befehl == "projekte":
        projekte()
    elif befehl == "pruefen" and len(sys.argv) > 2:
        sys.exit(1 if pruefen(int(sys.argv[2]), "--items-ergaenzen" in sys.argv) else 0)
    elif befehl == "xml":
        from sosci_xml import schreibe_projekt_xml  # wird aus der Vorlage abgeleitet
        schreibe_projekt_xml(SURVEY / "sosci_projekt.xml")
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
