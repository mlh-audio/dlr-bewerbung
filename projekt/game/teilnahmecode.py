"""
Teilnahmecode: Verknüpfung von Online-Survey und Serious Game
=============================================================

Ablauf einer echten Erhebung:
  1. Die Person füllt den Online-Fragebogen aus (SoSci Survey, Projekt aus survey/).
  2. Die letzte Seite zeigt einen Teilnahmecode, z. B. „K7M2Q7“.
  3. Die Person startet das Spiel und gibt den Code ein.
  4. In der Auswertung (02_auswertung.py --spiel-logs) werden Survey-Antworten und
     Spielentscheidungen über den Code zusammengeführt.

So stehen alle Personenmerkmale aus dem Survey (PMT, PADM, Warnkanäle …) auch für
die Spieldaten zur Verfügung, ohne dass das Spiel dieselben Fragen noch einmal stellt.
Der Code ist ein Pseudonym: Er enthält keine Information über die Person.

Aufbau des Codes
----------------
6 Zeichen aus einem Alphabet von 32 Zeichen OHNE leicht verwechselbare Zeichen
(kein I, O, 0, 1). Die ersten 5 Zeichen sind zufällig (32^5 ≈ 33 Mio. Möglichkeiten),
das 6. ist eine PRÜFZIFFER:

    pruef = ALPHABET[ (1·k1 + 3·k2 + 5·k3 + 7·k4 + 9·k5) mod 32 ]

wobei k_i die Position des i-ten Zeichens im Alphabet ist. Die Gewichte sind
ungerade, also teilerfremd zu 32: Darum fällt JEDER einzelne Tippfehler auf
(bei geraden Gewichten wie 2 oder 4 würde ein Fehler um 16 Positionen durchrutschen).
Vertauschungen benachbarter Zeichen fallen in etwa 97 % der Fälle auf
(Prinzip wie bei ISBN-Prüfziffern). Dieselbe Rechnung
läuft in SoSci (PHP) beim Erzeugen und hier beim Prüfen.
"""
import numpy as np

ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"   # 32 Zeichen, ohne I, O, 0, 1
LAENGE = 6


def pruefzeichen(fuenf):
    """Prüfzeichen für die ersten fünf Zeichen."""
    summe = sum((2 * i + 1) * ALPHABET.index(c) for i, c in enumerate(fuenf))   # Gewichte 1,3,5,7,9
    return ALPHABET[summe % len(ALPHABET)]


def normalisieren(eingabe):
    """Großbuchstaben, ohne Leerzeichen/Bindestriche; häufige Verwechsler korrigieren
    (O → 0 gibt es nicht im Alphabet, also O wie Null ist ungültig; wir lassen das
    Prüfen entscheiden und ändern nur Schreibweise)."""
    return "".join(eingabe.upper().split()).replace("-", "")


def ist_gueltig(code):
    """True, wenn der Code das richtige Format und die richtige Prüfziffer hat."""
    code = normalisieren(code)
    if len(code) != LAENGE or any(c not in ALPHABET for c in code):
        return False
    return pruefzeichen(code[:5]) == code[5]


def fehlertext(code):
    """Verständliche Meldung, was an einem Code nicht stimmt (leer = gültig)."""
    code = normalisieren(code)
    if len(code) != LAENGE:
        return f"Der Code hat {LAENGE} Zeichen."
    falsch = [c for c in code if c not in ALPHABET]
    if falsch:
        return f"Das Zeichen „{falsch[0]}“ kommt im Code nicht vor (es gibt kein I, O, 0 oder 1)."
    if not ist_gueltig(code):
        return "Der Code stimmt nicht. Bitte noch einmal genau abtippen."
    return ""


def neuer_code(rng=None):
    """Erzeugt einen gültigen Code (für Tests und den Bot; echte Codes kommen aus SoSci)."""
    rng = rng or np.random.default_rng()
    fuenf = "".join(ALPHABET[i] for i in rng.integers(0, len(ALPHABET), 5))
    return fuenf + pruefzeichen(fuenf)


if __name__ == "__main__":
    # Kleiner Selbsttest: Wie viele einfache Tippfehler und Vertauschungen fallen auf?
    rng = np.random.default_rng(1)
    tipp = vertauscht = n_t = n_v = 0
    for _ in range(2000):
        c = neuer_code(rng)
        assert ist_gueltig(c)
        i = rng.integers(6)
        ersatz = rng.choice([z for z in ALPHABET if z != c[i]])
        tipp += not ist_gueltig(c[:i] + ersatz + c[i + 1:]); n_t += 1
        j = rng.integers(5)
        if c[j] != c[j + 1]:
            v = c[:j] + c[j + 1] + c[j] + c[j + 2:]
            vertauscht += not ist_gueltig(v); n_v += 1
    print(f"Beispielcode: {neuer_code(rng)}")
    print(f"Erkannte Tippfehler (ein Zeichen falsch): {tipp / n_t:.1%}")
    print(f"Erkannte Vertauschungen benachbarter Zeichen: {vertauscht / n_v:.1%}")
