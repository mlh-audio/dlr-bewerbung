# Mehrtägiger Stromausfall im Winter – Präregistrierung Teil 2

**Festlegungen nach der Vorprüfung, vor jeder Auswertung des Hauptlaufs (Design A)**

Ergänzt die Registrierung Teil 1: https://osf.io/kb58w/ (registriert 20.12.2026). Teil 2 ändert nichts an Hypothesen, Maßen, Gruppen, Entscheidungs- oder Streichregel (Teil 1, Abschnitt 11). Alle Daten sind simuliert.

| | |
|---|---|
| Stand | Final, 20.12.2026 (Git-Tag `v2.0-rc`) |
| Vorprüfung | `validierung/05_vorpruefung_v2.py`, 19 Zellen × 30 Läufe = 570, Seeds 9000–9029, Modellstand `d428c76` |
| Ausgaben der Vorprüfung | `vorpruefung_v2_streichung.csv`, `vorpruefung_v2_effekte.csv`, `vorpruefung_v2_kennwerte.json` (Commit `ce0eb4a`) |

## 1 Ergebnis der Vorprüfung und endgültige Faktorliste

| Faktor | Intervalle innerhalb ±δ_v | Urteil |
|---|---|---|
| K Kältewelle | 3 von 18 | bleibt (nie gestrichen) |
| W späte Warnung | 8 von 12 | bleibt |
| H Herdenverhalten | 7 von 12 | bleibt |
| **F Feuerwehr knapp** | **12 von 12** | **gestrichen** |
| N Nachbarschaftshilfe schwach | 9 von 12 | bleibt |
| M Mobilfunk großflächig | 4 von 12 | bleibt |
| A Wasserausfall | 6 von 12 | bleibt |
| S Winter-Kopplungen | 11 von 12 | bleibt (nie gestrichen) |

**Design A = 3 × 2⁶ = 192 Zellen** (K, W, H, N, M, A, S). „Alle an“ und der Gesamt-Compound IC (Teil 1, 6.1) umfassen damit sechs Stressoren (K = 1, W, H, N, M, A).

**H-F** (vorab erwarteter Nullbefund, Teil 1, 6.3) ist mit den Daten der Vorprüfung beantwortet: Äquivalenz in beiden Lagen, Stadtmittel und G1, Y1, Y2 und Y5c. F wird in Design S weiter variiert.

## 2 Mindestrelevanz δ

- Grundniveau aus der Vorprüfung (Zellmittel „alle an“, G1; kein Kontrast angesehen).
- **δ_Y1 = 2,0 Prozentpunkte** (Regel max(2 pp; 10 % von Y1_G1)).
- **δ_Y2 = 4,61 h** (Regel max(2 h; 10 % von Y2_G1 = 46,1 h)).
- **δ_B (Modul B)** wird vor dem Lauf von Modul B in einem Nachtrag (Teil 2b) aus dem Pilot (nur α = 10 %) festgelegt. Modul B wird nicht gerechnet, bevor Teil 2b registriert ist.

## 3 Laufzahl

- σ_Δ verblindet (nur Standardabweichung über die 30 Seeds der Vorprüfung, mit den sechs verbleibenden Faktoren): Y1 1,35 pp, Y2 1,26 h.
- Regel 2,50 · σ_Δ / √n ≤ δ/2 ist bei n = 30 erfüllt (Y1: 0,62 ≤ 1,0; Y2: 0,57 ≤ 2,3). **n_H = 30**; damit **30 Läufe in allen 192 Zellen**, Seeds 0–29 in allen Zellen gleich. Hauptlauf 5.760 Läufe.
- Modul B: Laufzahl in Teil 2b.

## 4 Code- und Datenstand

| Datei | SHA-256 |
|---|---|
| `abm.py` (Commit `d428c76`, mit Platzhalter-Test) | fe9520b1f6db4d223b7631290f26c0ddc7a5e3dab1f82bfdd660867e0bb968ae |
| `daten/szenario.json` (unverändert gegenüber Teil 1) | e3cbf03d5abd4e9386e5fd5f107ed10641afe0c2cad0e706dc4a637de4ce10db |
| `validierung/06_hauptlauf_v2.py` (Commit `ce0eb4a`) | 35a3a808a6def86f02970c0b472686748fc596fac463025c654bf1fbb619d1f6 |
| `validierung/07_auswertung_v2.py` (Auswertungsskript) | 61119190a0a96ab9b18043ce77f1b147dfb807d5ebb7cc8825bc119a7af2695f |
| `bevoelkerung/agenten/*` | unverändert gegenüber Teil 1 (`praeregistrierung_v2_sha256.txt`) |
| Rohläufe Hauptlauf `hauptlauf_v2_laeufe.csv.gz` (versiegelt 20.12.2026 08:50) | 04dc7e5a3922800d744ebc1995ae7ff596090f0dd97d20551edcbd74587e7afd |
| Kennzahlen Hauptlauf `hauptlauf_v2_kennzahlen.csv.gz` (versiegelt) | d32be41b227d55e62e7c38e7ed8dc83cb5982ae883827bbb37b286cd0a364b23 |

Git-Tag `v2.0-rc` auf dem Commit mit diesem Text.

## 5 Hebel (7.3)

Gebaut und im Szenario-Set: D1 Vorsorge nach BBK, D4 besonnene Bevölkerung. L1 (Nachsehen bei Alleinlebenden ab 75), L2 (Wärmebus) und L3 (Entlastung der Feuerwehr am Leuchtturm) sind nicht gebaut und entfallen (Abweichung 16). L3 entfällt zudem inhaltlich, weil F gestrichen ist.

## 6 Abweichungen (Fortsetzung von Teil 1, Abschnitt 12)

| Nr. | Abweichung | Grund |
|---|---|---|
| 13 | **Hauptlauf vor der Registrierung von Teil 2 gerechnet**, aber versiegelt: Lauf 20.12.2026 02:17–08:50 (erster Versuch bei 5.300 von 5.760 Läufen durch Ende der Sitzung abgebrochen, Neustart mit Zwischenspeicher, kein Lauf doppelt gezählt). Die Rohläufe wurden direkt nach dem Lauf gzip-komprimiert, gehasht (`hauptlauf_v2_versiegelt.sha256`) und nicht geöffnet. Das Auswertungsskript öffnet sie nur mit dem Link dieses Teils und nach Hash-Prüfung. Geöffnet werden sie erst nach Registrierung dieses Teils. | Rechenzeit in der Nacht genutzt; die Festlegungen von Teil 1 und dieses Teils standen vor dem Lauf fest (Commit `ce0eb4a`, 20.12.2026 02:15) |
| 14 | **Platzhalter-Test erst nach der Vorprüfung gebaut** (Commit `d428c76`), nicht davor. Die Vorprüfungsläufe enthalten keine Pseudogruppen. Hinweis: Die Mitte stellt ~85 % des Pools G1 ∪ Mitte; die Pseudogruppen liegen darum nahe der Mitte. Das wird bei der Deutung von Δ_pseudo berichtet. | Fehlte im Modell; die Änderung lässt echte Gruppen und Laufkennzahlen bitgleich (geprüft) |
| 15 | **Einheitenfehler in der ersten Auswertung der Vorprüfung:** Y1 wurde als Anteil (0–1) statt in Prozentpunkten mit den Grenzen verglichen. Korrigiert (×100) und die Vorprüfung vollständig neu gerechnet (mit `d428c76`). Das Urteil (nur F gestrichen) war in beiden Fassungen gleich; σ_Δ für Y1 1,35 pp. Gesehen wurde in der fehlerhaften Fassung nur dieselbe Art von Ausgabe (Einzeleffekte, Streichtabelle, σ_Δ), kein Kontrast der Haupthypothese. | Programmierfehler |
| 16 | Hebel L1–L3 entfallen | nicht gebaut (Teil 1, 7.3 sieht das vor) |
| 17 | Ergänzung aus dem OSF-Formular: Fallen in einer Zelle mehr als 10 % der Seeds technisch aus, wird die Zelle als unzuverlässig gekennzeichnet und die Ursache vor jeder Auswertung behoben und berichtet. | Konvergenzfeld der Simulationsvorlage |
