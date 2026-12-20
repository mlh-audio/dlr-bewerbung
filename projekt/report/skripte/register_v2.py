"""Annahmen-Register Version 2: Tabelle aus daten/szenario.json erzeugen.

Liest die V2-Blöcke (netz_v2, kritis_v2, kraefte_v2 und die Begründungen der V2-Basis)
und den Standardwert aus abm.STANDARD_SZENARIO. Schreibt report/annahmen_register_v2.md.
So bleibt das Register mit der Szenariodatei gleich, ohne Abschreiben von Hand.
Ändert keine Daten. Aufruf: .venv/bin/python report/skripte/register_v2.py
"""
import json
import sys
from pathlib import Path

WURZEL = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(WURZEL))
import abm  # noqa: E402  (nur für die Standardwerte)

SZ = json.loads((WURZEL / "daten" / "szenario.json").read_text(encoding="utf-8"))
STD = abm.STANDARD_SZENARIO
BLOECKE = [("netz_v2", "Soziales Netz, Hilfe, Nachsehen, Pflegedienst (Paket 2b/2c)"),
           ("kritis_v2", "KRITIS Gesundheit: Kliniken, Heime, Dialyse (Paket 2b)"),
           ("kraefte_v2", "Rettungsdienst, Feuerwehr, Pflegedienst als Kräfte-Pools (Paket 2d)")]


# Prüfbedürftige Annahmen: von Hand gepflegt, weil sie aus Ergebnissen folgen, nicht aus der
# Szenariodatei. Jede Zeile nennt, welches Ergebnis die Annahme verdächtig macht und was zu prüfen ist.
# Die Werte (Standard, Spanne) werden trotzdem live aus szenario.json bzw. abm gelesen.
PRUEFBEDUERFTIG = [
    {"schluessel": "sirene.reichweite",
     "standard": lambda: str(SZ["sirene"]["reichweite"]),
     "spanne": "– (nicht unter den Faktoren der Sensitivität)",
     "befund": "Erklärt mit M10 (rot): In der Münsterland-Variante sind in Stunde 1 schon 24 % über die "
               "Sirene gewarnt. Der Wert gilt dort wie heute; für 2005 ist er vermutlich zu hoch.",
     "pruefen": "Sirenenbestand und Hörbereich im Münsterland 2005 und in Sankt Augustin heute; ob "
                "2005 überhaupt Sirenen ausgelöst wurden. Quelle: Kreis bzw. Stadt (zu prüfen).",
     "ergebnis": "`ergebnisse/v2_warnung.json` (`kanaele_stunde_5`), Abb. 27"},
    {"schluessel": "netz_haus_rate",
     "standard": lambda: wert("netz_haus_rate"),
     "spanne": json.dumps(SZ["netz_v2"].get("netz_haus_rate", {}).get("spanne", "–")),
     "befund": "Erklärt mit M10: Die Weitergabe im Haus wirkt ab Stunde 1 mit 0,5 je Stunde, also "
               "praktisch sofort. Ohne sie sinkt der Anteil Gewarnter nach 5 h von 93 % auf 80 % "
               "(−12,7 Pp); über die Spanne 0,3–0,9 bleibt er bei 91–94 %.",
     "pruefen": "Wie schnell erfahren Nachbarn im selben Haus von einer Warnung? Survey-Netzmodul "
                "(Block H) und Befunde zu Mundpropaganda bei Warnungen (zu prüfen).",
     "ergebnis": "`ergebnisse/v2_warnung_knockout.csv`, `v2_warnung_spannen.csv`, Abb. 27"},
]


def ampel(typ):
    """Grobe Ampel wie im V1-Register: Daten grün, Literatur gelb, Annahme rot."""
    t = typ.lower()
    if t.startswith("daten"):
        return "🟢"
    if t.startswith("literatur"):
        return "🟡"
    return "🔴"


def zelle(text, n=160):
    text = str(text).replace("|", "/").replace("\n", " ")
    return text if len(text) <= n else text[: n - 1] + "…"


def wert(schluessel):
    v = STD.get(schluessel, "–")
    return json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else str(v)


def main():
    z = ["# Annahmen-Register Version 2 (erzeugt)", "",
         "*Automatisch erzeugt aus `daten/szenario.json` und `abm.STANDARD_SZENARIO` durch "
         "`report/skripte/register_v2.py`. Nicht von Hand ändern.*", "",
         "Ergänzt [annahmen_register.md](annahmen_register.md) (Version 1). Ampel: 🟢 Daten, 🟡 Literatur "
         "(Größenordnung), 🔴 eigene Annahme. **Spanne** = Bereich, über den Design S (Sensitivität) die "
         "Annahme variiert. „Standard“ ist der Wert in `abm.STANDARD_SZENARIO`; die V2-Basis schaltet die "
         "Module ein (`szenario.json → v2_basis`). Alle Modellergebnisse sind simuliert.", ""]
    for block, titel in BLOECKE:
        z += [f"## {titel} (`{block}`)", "",
              "| Schlüssel | Standard | Spanne | Typ | Begründung | Quelle |",
              "|---|---|---|---|---|---|"]
        for k, e in SZ[block].items():
            if k.startswith("_") or not isinstance(e, dict):
                continue
            sp = json.dumps(e.get("spanne", "–"), ensure_ascii=False)
            typ = e.get("typ", "")
            z.append(f"| `{k}` | {zelle(wert(k), 60)} | {zelle(sp, 70)} | {ampel(typ)} {zelle(typ, 40)} | "
                     f"{zelle(e.get('begruendung', ''))} | {zelle(e.get('quelle', ''), 90)} |")
        z.append("")
    z += ["## Prüfbedürftig nach den Ergebnissen", "",
          "Diese Annahmen erklären einen Befund, der nicht zu den Validierungsmustern passt. Sie wurden "
          "**nicht** nachgestellt, weil an Validierungsmustern nicht kalibriert wird.", "",
          "| Schlüssel | Standard | Spanne | Typ | Warum verdächtig | Was zu prüfen ist | Ergebnis |",
          "|---|---|---|---|---|---|---|"]
    for e in PRUEFBEDUERFTIG:
        z.append(f"| `{e['schluessel']}` | {e['standard']()} | {e['spanne']} | 🔴 Annahme | {e['befund']} | "
                 f"{e['pruefen']} | {e['ergebnis']} |")
    z.append("")
    z += ["## Schalter der V2-Basis (`v2_basis.begruendung`)", "",
          "| Schalter | Typ | Begründung | Quelle |", "|---|---|---|---|"]
    for k, e in SZ["v2_basis"]["begruendung"].items():
        if isinstance(e, dict):
            typ = e.get("typ", "")
            z.append(f"| `{k}` | {ampel(typ)} {zelle(typ, 40)} | {zelle(e.get('begruendung', ''), 220)} | "
                     f"{zelle(e.get('quelle', ''), 90)} |")
    z.append("")
    ziel = WURZEL / "report" / "annahmen_register_v2.md"
    ziel.write_text("\n".join(z), encoding="utf-8")
    zahl = sum(1 for b, _ in BLOECKE for k, e in SZ[b].items() if not k.startswith("_") and isinstance(e, dict))
    print(f"{ziel} geschrieben ({zahl} Annahmen)")


if __name__ == "__main__":
    main()
