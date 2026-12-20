# Mehrtägiger Stromausfall im Winter – Präregistrierung Nachtrag 2b

**Modul B „Herdenschutz durch Vorsorge“: Festlegungen nach dem Pilot, vor dem Hauptlauf von Modul B**

Ergänzt Teil 1 (https://osf.io/kb58w/, Abschnitt 7.4) und Teil 2 (https://osf.io/b6zva/). Nachtrag 2b ändert nichts an Hypothesen, Maß, Gruppen und Entscheidungsregeln von Modul B. Alle Daten sind simuliert.

| | |
|---|---|
| Pilot | `validierung/08_modulb_pilot_v2.py`, R0, sozial geklumpt, Arm 1, α = 10 % und 80 %, Seeds 9100–9129 (60 Läufe) |
| Was im Pilot angesehen wurde | Grundniveau Y2_G1 der Nicht-Vorsorgenden bei α = 10 % (Zellmittel) und die Standardabweichung von IE_G1(80 %) über die Seeds. Der Mittelwert von IE wurde nicht ausgegeben. |
| Modellstand | `abm.py` Commit `41fe919` (Schalter für Modul B) |

## 1 Mindestrelevanz δ_B

- Grundniveau Y2_G1 (nicht vorsorgende Mitglieder von G1, α = 10 %): **28,5 h**.
- Regel max(2 h; 10 % des Grundniveaus) ergibt **δ_B = 2,85 h** (genau 2,8515 h).
- Y1-Sensitivität: δ = max(2 pp; 10 % des Grundniveaus) = 2 pp.

## 2 Laufzahl

- Standardabweichung von IE_G1(80 %) über 30 Seeds (verblindet): **0,40 h**.
- Regel 2,24 · σ / √n ≤ δ_B/2 (97,5-%-KI) ist bei n = 30 erfüllt (0,16 ≤ 1,43). **n_B = 30 Läufe je Zelle**, Seeds 8000–8029, in allen Zellen gleich.

## 3 Zellen des Hauptlaufs (183 Zellen × 30 = 5.490 Läufe)

| Block | Inhalt | Zellen |
|---|---|---|
| A | α (21 Stufen 0–100 %) × Last (R0, „alle an“) × Verteilung (gleichmäßig, sozial geklumpt), Arm 1 | 84 |
| B | α × „nah am Rand“, nur R0, Arm 1 | 21 |
| C | α × Last, sozial geklumpt, Arm 2 (Haushalte mit G1–G4 fest) | 42 |
| D | Wege-Knockouts (7 Kombinationen aus Kapazität, Hilfe, Information) bei α = 10, 50, 80, 90 %, R0, geklumpt, Arm 1 | 28 |
| E | Bündel „nur Vorräte“ und „nur Information“ bei α = 10, 50, 80, 90 %, R0, geklumpt, Arm 1 | 8 |

„Alle an“ = Design A nach der Vorprüfung (K = 1, W, H, N, M, A, S; F gestrichen). R0 mit Winter-Kopplungen (S = 1). Die Zelle „keiner aus, Bündel alles“ kommt aus Block A.

## 4 Auswertung

Festgelegt im Skript `validierung/10_modulb_auswertung_v2.py` (Hash unten). Es öffnet die versiegelten Rohläufe nur mit dem Link dieses Nachtrags und nach Prüfung der Hashes.

- **H-B1 (primär):** IE_G1(80 %), R0, geklumpt, Arm 1; 97,5-%-Bootstrap-KI (10.000 Ziehungen über Seeds) gegen δ_B.
- **Sekundäre Familie** (Holm in Intervallen, 0,05; nur wenn H-B1 entschieden ist): H-B1 für G2, G3, G4 (Arm 2), H-B2 (ein Knick, Gitter für ψ, Bootstrap über ganze Kurven), H-B3, H-B4, H-B5 Kapazität × Hilfe und Kapazität × Information.
- **Beschreibend:** Kurven IE(α) je Gruppe, Last und Verteilung; Shapley-Beitrag je Weg und ein **Restweg** (Wirkung, die bei abgeschalteten drei Wegen bleibt); Bündel; Moran's I der Klumpung; Y1-Sensitivität; H-B2-Sensitivität linear gegen ein Knick (Kreuzvalidierung über Seeds).

## 5 Code- und Datenstand

| Datei | SHA-256 |
|---|---|
| `abm.py` (Commit `41fe919`) | ab9c644343b66f39881d777082bd303329b95e77738e7456fd68c25c372af317 |
| `daten/szenario.json` | cfcf73830cd47aee6b285151e120fea3dea6f19cfc1d9c89401173c17da13f9d (gegenüber Teil 2 nur um die Schalter für Modul B ergänzt, Commit `41fe919`) |
| `validierung/08_modulb_pilot_v2.py` | f125c32481c58d863d60b34b5e0619d9c174327746698da2f827574ecee6f919 |
| `validierung/09_modulb_hauptlauf_v2.py` | 70c248967d7d92b8224bc2176bf14be1295a4d513f2e617e259430526441388a |
| `validierung/10_modulb_auswertung_v2.py` | d2865167993d125e5ebaffad34638f0a9ec88905255f186bc0733c85dbd31964 |
| Rohläufe Pilot `modulb_pilot_laeufe.csv.gz` (versiegelt) | 6131e6b04af526d33660c1a8920de38fbdac8f207f06d88e2a84599f8a65679d |
| `bevoelkerung/agenten/*` | unverändert gegenüber Teil 1 |

## 6 Abweichungen (Fortsetzung von Teil 2, Abschnitt 6)

| Nr. | Abweichung | Grund |
|---|---|---|
| 18 | **Teilweise Entblindung:** Der Rauchtest beim Bau der Schalter (4 Seeds, Modell-Team) gab IE-Werte aus (Y2_G1 bei α 10 % etwa 28 h, bei 90 % etwa 22 h). H-B1 ist damit nicht mehr vollständig verblindet. | Ausgabe des Rauchtests war nicht auf Umfang beschränkt. Wird offen berichtet; δ_B folgt der vorab festen Regel, die Hypothesen bleiben unverändert. |
| 19 | Wege-Knockouts bei α = 10, 50, **80** und 90 % (Teil 1: 10, 50, 90 %). | H-B5 ist bei 80 % definiert; ohne 80 % wäre H-B5 nicht prüfbar. |
| 20 | Arm 2 nur mit sozial geklumpter Verteilung; „nah am Rand“ nur R0, Arm 1 (wie Teil 1). Bündel bei α = 10, 50, 80, 90 %. | Teil 1 legte das nicht fest; Hauptfall ist geklumpt. |
| 21 | H-B2-Sensitivität nur linear gegen ein Knick; logistisch und zwei Knicke entfallen. | Bei 21 Stufen und 30 Seeds zu wenig Information für zwei Knicke; das Hauptmodell ist unverändert. |
| 22 | Grenzen des Modells für Modul B: Die Neigung zur Vorsorge in der Klumpung nutzt kein Wohneigentum (Merkmal fehlt in der Bevölkerung, = 0). „Phantomnachfrage“ beim Knockout des Kapazitätswegs ist eine Mittelwert-Näherung. Ein Teil der Wirkung läuft über Wege außerhalb der drei Knockouts (Abreise, Schlangen als Signal, Nachsehen); er wird als Restweg berichtet. | Vom Modell-Team beim Bau gemeldet. |
| 23 | Der Status quo der Vorsorge nach der strengen BBK-Schwelle liegt im Modell bei etwa 0,4 % (Teil 1 nannte 10 %). G1 behält in Arm 1 seinen Status aus R0; die Quote α gilt nur für die übrigen Haushalte. | Vom Modell-Team beim Bau gemeldet. |

Git-Tag `v2.0-rc2` auf dem Commit mit diesem Text.
