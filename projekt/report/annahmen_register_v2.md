# Annahmen-Register Version 2 (erzeugt)

*Automatisch erzeugt aus `daten/szenario.json` und `abm.STANDARD_SZENARIO` durch `report/skripte/register_v2.py`. Nicht von Hand ändern.*

Ergänzt [annahmen_register.md](annahmen_register.md) (Version 1). Ampel: 🟢 Daten, 🟡 Literatur (Größenordnung), 🔴 eigene Annahme. **Spanne** = Bereich, über den Design S (Sensitivität) die Annahme variiert. „Standard“ ist der Wert in `abm.STANDARD_SZENARIO`; die V2-Basis schaltet die Module ein (`szenario.json → v2_basis`). Alle Modellergebnisse sind simuliert.

## Soziales Netz, Hilfe, Nachsehen, Pflegedienst (Paket 2b/2c) (`netz_v2`)

| Schlüssel | Standard | Spanne | Typ | Begründung | Quelle |
|---|---|---|---|---|---|
| `netz_haus_rate` | 0.5 | [0.3, 0.9] | 🔴 Annahme | Im selben Haus erfährt man es fast sofort (Treppenhaus, Klopfen). | eigene Annahme |
| `netz_telefon_rate` | 0.3 | [0.1, 0.6] | 🔴 Annahme | Familie und Bekannte weiter als 1 km rufen an oder schreiben, wenn beide Netz haben. | eigene Annahme |
| `netz_gruppe_rate` | 0.3 | [0.1, 0.6] | 🔴 Annahme | Digitale Nachbarschaftsgruppen (Messenger) leiten Warnungen weiter; nur mit Netz und Akku. | eigene Annahme |
| `geruechte_anteil` | 0.0 | [0.0, 0.3] | 🔴 Annahme (Sensitivität, Standard 0) | Ein Teil der Warnungen über das Netz ist falsch oder unvollständig; man hält sich für informiert, kennt aber den Leuchtturm nicht. | eigene Annahme |
| `hilfe_schwelle_tage` | 2.0 | [1, 4] | 🔴 Annahme | Abgeben kann, wer selbst noch mehr als 2 Tage Vorrat hat. | eigene Annahme |
| `hilfe_menge_h` | 24.0 | [12, 48] | 🔴 Annahme | Eine Hilfe deckt einen Tag Essen und Trinken einer Person. | eigene Annahme |
| `hilfe_budget_h` | 48.0 | [24, 96] | 🔴 Annahme | Ein Haushalt gibt insgesamt höchstens 48 Personenstunden Essen und Wasser ab; das Budget bindet je Helfer (mehrere Bedürftige teilen es). Faktor N halbiert. | eigene Annahme |
| `nachsehen_abstand_h` | 24 | [12, 48] | 🔴 Annahme | Danach wieder frühestens nach einem Tag. | eigene Annahme |
| `pflegedienst_besuch_h` | 24 | [12, 48] | 🔴 Annahme | Ambulant Gepflegte (pflegeart 2) brauchen mindestens einen Besuch je Tag. Der Dienst bringt keine Vorräte, er setzt Notrufe ab und meldet Bedarf an die Nachbar… | eigene Annahme |
| `pflegedienst_sprit_h` | 48 | [24, 72] | 🔴 Annahme | Die Dienste fahren zwei Tage mit vollem Tank, danach ohne Tankstelle nur noch die Hälfte der Touren. | eigene Annahme; Diesel-Kaskade im Modell |
| `pflegedienst_rest` | 0.5 | [0.2, 0.8] | 🔴 Annahme | Anteil der Touren ohne Nachtanken. | eigene Annahme |
| `abreise_mit_ziel` | – | "–" | 🟢 Daten (Netz) + Annahme | Abreisen kann nur, wer Verwandte außerhalb hat (verwandte_ausserhalb, p = 0,7 je Haushalt). | bevoelkerung/netz_annahmen.json |
| `hilfe_rate_tag` | 0.3 | [0.0, 0.8] | 🔴 Annahme | Seit Gegencheck 2b je BEDÜRFTIGEM Haushalt mit mindestens einem möglichen Helfer: Wahrscheinlichkeit, an einem Tag Hilfe von Haus, Nachbarn oder Familie zu bek… | eigene Annahme; Messung geplant |
| `hilfe_stunden_tag` | 14 | "–" | 🔴 Annahme | Hilfe nur tagsüber. | eigene Annahme |
| `nachsehen_rate_tag` | 0.5 | [0.1, 0.9] | 🔴 Annahme | Seit Gegencheck 2b je älterem Haushalt (ab 75, allein) mit mindestens einem Kontakt, der vom Ausfall weiß: Wahrscheinlichkeit für einen Besuch je Tag (× Kontak… | eigene Annahme; Messung über Survey-Modul geplant |
| `festnetz_usv_anteil` | 0.0 | [0.0, 0.1] | 🔴 Annahme | Festnetz läuft heute fast nur über IP-Router mit Netzteil; ohne Strom fällt es aus. Nur Anschlüsse mit Batterie/USV gehen. Standard 0. | eigene Annahme (Anteil zu prüfen) |

## KRITIS Gesundheit: Kliniken, Heime, Dialyse (Paket 2b) (`kritis_v2`)

| Schlüssel | Standard | Spanne | Typ | Begründung | Quelle |
|---|---|---|---|---|---|
| `rd_referenz_dauer` | 1.0 | [0.75, 1.5] | 🔴 Annahme | Version 1 hat implizit 1 RTW-Stunde je Einsatz angenommen; rettungsdienst_pro_stunde wird damit zu RTW-Stunden je Stunde. Mit Fahrzeit zur Klinik kostet ein Ei… | eigene Annahme |
| `rd_uebergabe_min` | 30.0 | [20, 45] | 🔴 Annahme | Versorgung vor Ort, Transport-Vorbereitung und Übergabe in der Notaufnahme. | eigene Annahme |
| `kinderklinik_nur_kinder` | True | "–" | 🟢 Daten | Die Asklepios Kinderklinik versorgt nur Kinder und Jugendliche; Erwachsene fahren zur nächsten Notaufnahme (Siegburg, Sankt Josef Bonn-Beuel, Uniklinik Bonn). | st_augustin/daten/kritis.json; schließt Ketten-Prüfung K26 |
| `heim_vorrat_tage` | 7.0 | [3, 14] | 🔴 Annahme | Pflegeheime halten Lebensmittel, Getränke und Medikamente für mehrere Tage vor; Bewohner gehen nicht selbst einkaufen. Seit Gegencheck 2b unter Schalter kritis… | eigene Annahme (Vorratshaltung in Heimen zu prüfen) |
| `heim_tau_faktor` | 1.5 | [1.0, 2.0] | 🔴 Annahme | Große, massive Gebäude kühlen langsamer aus als Wohnungen; ohne Notstrom fällt die Heizung trotzdem aus (notstrom_pflegeheim = nein). | eigene Annahme; kritis.json annahmen.notstrom_pflegeheim |
| `dialyse_anteil` | 0.0011 | [0.0008, 0.0014] | 🟡 Literatur (Größenordnung) | Rund 95.000 Dialysepatienten in Deutschland auf 83 Mio. Einwohner, also etwa 0,11 %. | Größenordnung zu prüfen (QuaSi-Niere/G-BA-Jahresbericht Dialyse) |
| `dialyse_intervall` | 56.0 | "–" | 🟡 Literatur | Hämodialyse üblich 3× je Woche, also im Mittel alle 56 h. | Standard der Hämodialyse (zu prüfen) |
| `dialyse_toleranz` | 24.0 | [12, 48] | 🟡 Literatur (Richtung) + Annahme | Verpasste Sitzungen führen zu Krankenhausaufnahmen (≥ 3 verpasste Sitzungen nach Katrina/Sandy); im Modell wird eine um 24 h verspätete Sitzung zum schweren Ak… | Davis & Kopp 2015, doi:10.2215/CJN.07340715 |

## Rettungsdienst, Feuerwehr, Pflegedienst als Kräfte-Pools (Paket 2d) (`kraefte_v2`)

| Schlüssel | Standard | Spanne | Typ | Begründung | Quelle |
|---|---|---|---|---|---|
| `notfall_je_1000_jahr` | 88.3 | "–" | 🟢 Daten | Bundesschnitt 88,3 Notfälle je 1.000 Ew. und Jahr; für Sankt Augustin rund 0,56 je Stunde. | Rhein-Sieg-Kreis, Rettungsdienstbedarfsplan 2023, S. 17–18 |
| `notfall_ausfall_faktor` | 2.0 | [1, 4] | 🔴 Annahme | Mehr Notfälle im Ausfall. Berlin 2026: rund 4 Feuerwehr-Einsätze je Stunde und 100.000 Ew. (alle Arten, etwa 4× Normallast); für schwere medizinische Fälle 2×. | Expertenkommission 'Resilienz in Berlin' 2026; Feuerwehrprotokoll nach Tagesspiegel-Podca… |
| `geraet_lebenserhaltend_anteil` | 0.03 | [0.01, 0.1] | 🔴 Annahme | Anteil der Geräte-Nutzer mit lebenserhaltendem Gerät (O2, Beatmung): leerer Akku wird Notfall RD1. Berlin 2026: 40 O2-Einsätze je 100.000 Ew. in 104 h, für San… | Expertenkommission 'Resilienz in Berlin' 2026; Feuerwehrprotokoll nach Tagesspiegel-Podca… |
| `rtw_tag` | 4 | [2, 6] | 🔴 Annahme | RTW der Wache Sankt Augustin tags (nachts rtw_nacht = 3). Die echte Vorhaltung steht in RDBP Anlage B.16 (S. 201), noch nicht gelesen. | Rhein-Sieg-Kreis, Rettungsdienstbedarfsplan 2023 Anlage B.16 (prüfen) |
| `rtw_verstaerkung` | 2 | [0, 6] | 🔴 Annahme | Zusätzliche RTW von Kreis und Hilfsorganisationen ab Stunde 6. | eigene Annahme |
| `rd_anfahrt_min` | 8.0 | "–" | 🟢 Daten | Hilfsfrist 8 min (90 %). | Rhein-Sieg-Kreis, Rettungsdienstbedarfsplan 2023 |
| `rd_versorgung_min` | 20.0 | [10, 40] | 🔴 Annahme | Versorgung vor Ort. | eigene Annahme |
| `fahrzeit_faktor_ausfall` | 1.25 | [1.0, 1.5] | 🔴 Annahme | Ampeln aus, Dunkelheit: Fahrzeiten länger. | eigene Annahme |
| `rtw_sprit` | – | [0.5, 1.0] | 🔴 Annahme | RTW fahren 24 h mit eigenem Tank; danach ohne öffentliche Tankstelle 80 % einsatzbereit (Reserve der Wache). Gatter im Stil von DISruptionMap (Schneider et al.… | eigene Annahme |
| `fw_kraefte_je_2500` | 11.0 | [7, 18] | 🔴 Annahme | Einsatzkräfte von Feuerwehr und Hilfsorganisationen je 2.500 Ew. (für die Stadt rund 250). Berlin 2026: über 350 Feuerwehrleute am ersten Tag für rund 100.000 … | Expertenkommission 'Resilienz in Berlin' 2026; Feuerwehrprotokoll nach Tagesspiegel-Podca… |
| `fw_betroffen` | 0.2 | [0.1, 0.3] | 🔴 Annahme | Selbst betroffen oder nicht erreichbar; Pendler kamen in Berlin spät oder gar nicht. | Expertenkommission Berlin 2026, S. 41–42 |
| `fw_alarm_h` | 2 | [1, 4] | 🔴 Annahme | Anlauf der Alarmierung; ohne Mobilfunk doppelt so lange. | eigene Annahme |
| `fw_schicht_ab_h` | 24 | [12, 36] | 🔴 Annahme | Ab Tag 2 24/7-Betrieb: die Hälfte gleichzeitig im Dienst. In Berlin konnten Stäbe zeitweise keinen 24/7-Betrieb halten. | Expertenkommission Berlin 2026, S. 41 |
| `fw_brand_je_h_100k` | 0.5 | [0.2, 2.0] | 🔴 Annahme | Brand- und CO-Einsätze (Kerzen, Öfen) je Stunde und 100.000 Ew., × (1 + 2 · mittlerer Kältegrad); je Einsatz 6 Kräfte für 1,5 h. | Casey et al. 2020 (Richtung), doi:10.1007/s40572-020-00295-0 |
| `fw_notstrom_heime` | – | {"ab_h": [12, 72], "diesel_h": [12, 48], "ausfall_je_h": [0, 0.05]} | 🔴 Annahme | Nachprüfung R3: Heime aus st_augustin/daten/kritis.json (Pflegeheime mit notstrom 'nein', heute 4). Bewohner nach den Bewohnerzahlen aus kritis.json verteilt (… | Expertenkommission Berlin 2026, S. 6–7 (Heime in 72 h; Klinik mit 1.800 l Diesel rund 20 … |
| `fw_vorrang` | – | "–" | 🔴 Annahme | Vorrangfolge: 1) Lebensrettung/Brand, 2) Notstrom Heime, 3) Leuchtturm (Rest, bestimmt Kapazität und Notrufannahme), 4) technische Hilfe, 5) Wärmestube. | report/feuerwehr_pflege_modellierung.md 4.3 |
| `pflege_besuche_je_kraft_tag` | 10.0 | [6, 14] | 🔴 Annahme | Besuche je Pflegekraft und Tag; Kräfte je Dienst = Klienten × 1,15 / 10. | eigene Annahme; AUPIK Working Paper 1 (67 Klienten je Dienst) |
| `pflege_betroffen` | 0.2 | [0.1, 0.3] | 🔴 Annahme | Pflegekräfte selbst betroffen; dazu ab 24 h 10 % Kinderbetreuung (Kita/Schule zu) und ab 48 h Erschöpfung × 0,85. | AUPIK Working Paper 1 (28 % Vollzeit, 86 % Frauen); eigene Annahme |
| `pflege_mehraufwand` | 0.25 | [0.0, 0.5] | 🟡 Literatur (Größe) + Annahme | Besuche dauern im Ausfall länger (Treppen, Dunkelheit, kein Wasser): +25 %, dazu +25 % × Kältegrad; Fahrzeitanteil 30 % × fahrzeit_faktor_ausfall. | Rest & Hirsch 2021, doi:10.1007/s10100-021-00770-5 (bis +50 %) |
| `pflege_ohne_netz` | 0.8 | [0.6, 1.0] | 🔴 Annahme | Ohne Mobilfunk keine Umplanung und keine Anrufe: Effizienz 80 % bei 0 % Netz. | DRK Köpenick 2019 (Kontakt zu Diensten gestört); eigene Annahme |
| `pflege_triage` | – | "–" | 🔴 Annahme | P1 stromabhängige Geräte, P2 allein lebend, P3 Rest; P3-Besuche alle 48 h. Verpasst je Klient ab 6 h (P1) bzw. 12 h (P2/P3) Verspätung. Besuch bringt Dauermedi… | report/feuerwehr_pflege_modellierung.md 4.4–4.6 |
| `geraet_akku` | – | {"laufzeit_h": [4, 24], "ersatz_anteil": [0.3, 0.8]} | 🔴 Annahme | Nachprüfung R1 (Artefaktkorrektur, kein Tuning): Akkulaufzeit je Gerät gleichverteilt 4–24 h statt überall 8 h; 50 % haben Ersatzakku bzw. O2-Flasche (Laufzeit… | eigene Annahme (zu prüfen); DRK Köpenick 2019 (Akkus als Engpass) |
| `fw_diesel_nachschub` | True | {"kraefte_je_heim": [0.25, 1.0], "nachschub": [true, false]} | 🔴 Annahme | Abschlussprüfung 2d: Öffentliche Tankstellen sind im Ausfall praktisch nie offen. Feuerwehr/THW bringen Diesel aus eigener Reserve zu den Heim-Aggregaten; das … | Expertenkommission Berlin 2026, S. 6 (Mangel an Diesel, keine Treibstofflogistik) |
| `rd_transporte` | – | {"je_h_100k": [0.5, 2.6], "dauer_h": [1.0, 2.5]} | 🔴 Annahme mit Anker | Abschlussprüfung V2: Verlegungen und Krankentransporte als Grundlast im RTW-Pool, damit der RTW nicht nur an Notrufen hängt. Berlin 2026: 136 Transporte bis 8.… | Abgeordnetenhaus Berlin, Schriftliche Anfrage 19/25204 (2.3.2026) |

## Prüfbedürftig nach den Ergebnissen

Diese Annahmen erklären einen Befund, der nicht zu den Validierungsmustern passt. Sie wurden **nicht** nachgestellt, weil an Validierungsmustern nicht kalibriert wird.

| Schlüssel | Standard | Spanne | Typ | Warum verdächtig | Was zu prüfen ist | Ergebnis |
|---|---|---|---|---|---|---|
| `sirene.reichweite` | 0.6 | – (nicht unter den Faktoren der Sensitivität) | 🔴 Annahme | Erklärt mit M10 (rot): In der Münsterland-Variante sind in Stunde 1 schon 24 % über die Sirene gewarnt. Der Wert gilt dort wie heute; für 2005 ist er vermutlich zu hoch. | Sirenenbestand und Hörbereich im Münsterland 2005 und in Sankt Augustin heute; ob 2005 überhaupt Sirenen ausgelöst wurden. Quelle: Kreis bzw. Stadt (zu prüfen). | `ergebnisse/v2_warnung.json` (`kanaele_stunde_5`), Abb. 27 |
| `netz_haus_rate` | 0.5 | [0.3, 0.9] | 🔴 Annahme | Erklärt mit M10: Die Weitergabe im Haus wirkt ab Stunde 1 mit 0,5 je Stunde, also praktisch sofort. Ohne sie sinkt der Anteil Gewarnter nach 5 h von 93 % auf 80 % (−12,7 Pp); über die Spanne 0,3–0,9 bleibt er bei 91–94 %. | Wie schnell erfahren Nachbarn im selben Haus von einer Warnung? Survey-Netzmodul (Block H) und Befunde zu Mundpropaganda bei Warnungen (zu prüfen). | `ergebnisse/v2_warnung_knockout.csv`, `v2_warnung_spannen.csv`, Abb. 27 |

## Schalter der V2-Basis (`v2_basis.begruendung`)

| Schalter | Typ | Begründung | Quelle |
|---|---|---|---|
| `feuerwehr_geteilt` | 🟡 Literatur + Annahme | Leuchttürme werden von Feuerwehr und Hilfsorganisationen besetzt, die zugleich Einsätze fahren (geografische Kopplung nach Rinaldi et al. 2001). Ohne die Kopplung wäre das Personal am Leuchtturm unabhängig vom Einsatzge… | Rinaldi, Peerenboom & Kelly 2001, doi:10.1109/37.969131; report/kritis_karte_compound.md … |
| `mast_redundanz` | 🟢 Daten + Annahme | Die 22 Masten der EMF-Zählung stehen für 40 Standorte; eine Zelle mit mehreren Standorten fällt erst aus, wenn alle ausfallen. Mit Redundanz ändert sich Y1 um −0,3 bis −0,4 pp (Paket 2a). | BNetzA EMF-Datenbank (Zählung je 1-km-Zelle); ergebnisse/mast_vergleich.csv |
| `bevoelkerung` | 🟢 Daten | merkmale v2: Pflegebedarf nach Pflegestatistik 2025; koordinaten zelle: korrigiert die Rundung der V1-Koordinaten; emf_1km: öffentliche Mastvariante. | bevoelkerung/README.md, bevoelkerung/STAND.md |
| `netz_v2` | 🟢 Daten (Netz der Bevölkerung) + Annahmen | Soziales Mehrschichtennetz statt k = 8 räumlicher Nachbarn; Raten in netz_v2. | bevoelkerung/netz_schnittstelle.md |
| `komplexe_ansteckung` | 🟡 Literatur | Verhalten, das Kosten oder Risiko hat, verbreitet sich oft erst bei mehreren Kontakten (komplexe Ansteckung). | Centola & Macy 2007, doi:10.1086/521848 |
| `kritis_gesundheit` | 🟢 Daten (Karte) + Annahmen | Siehe kritis_v2. | st_augustin/daten/kritis.json |
| `kritis_heime` | 🔴 Annahme | Seit Gegencheck 2b getrennt von kritis_gesundheit: Heimbewohner werden aus dem Heimlager versorgt; das ist eine Definitionsänderung (sie fallen aus den Mängeln), darum eigener Schalter und eigener Knockout. | kritis.json; report/gegencheck_2b.md 4 |
| `n_isoliert` | 🔴 Annahme | Isolierte Haushalte haben auch zu Nachbarn kaum Kontakt: Gewicht der Haus- und Nachbarschaftskanten × 0,25 (Review-Punkt P1-b). n_alter bleibt 'flach', weil Ältere eher mehr Nachbarkontakt haben (Cornwell et al. 2008); … | Cornwell & Waite 2009 (DEAS/SHARE zu prüfen); bevoelkerung/netz_annahmen.json |
| `y1_kaelte_grad` | 🔴 Messentscheidung | Kettenprüfung V2 K11: Ab 12 °C war der Kälte-Mangel schon in Kältestufe 1 bei 83 % erreicht (Sättigung, Stufe 2 änderte Y1 nicht). Ab Kältegrad 2 (unter 8 °C) trennt Y1 die Kältestufen. Ko-primär: Y2 und Kältestunden je… | report/ketten_pruefung_v2.md 5.1 |
| `y1_info` | 🔴 Messentscheidung | Kettenprüfung V2 K19: 'ohne Information' = nicht gewarnt UND kennt keine Anlaufstelle. Vorab festgelegte Sensitivität: Y1_ohne_info (Y1 ganz ohne Info-Mangel). | report/ketten_pruefung_v2.md 5.1 |
| `notruf_vorrang` | 🔴 Annahme | Am Leuchtturm wird ein schwerer Notfall sofort gesehen und per Funk gemeldet, er wartet nicht in der Schlange der Infosuchenden und Handy-Lader. Macht Faktor F prüfbar (K9). | report/ketten_pruefung_v2.md K9; Leuchtturm-Konzept (Notruf-Meldestelle) |
| `leitung_frost` | 🔴 Annahme | Kettenprüfung V2 K12: Leitungen frieren in Außenwänden und Kellern erst nach längerem Frost. Modell: erst wenn die Frost-Gradstunden außen (Summe der Kelvin unter 0 °C) 200 erreichen UND die Wohnung unter 8 °C ist. Erse… | eigene Annahme; Texas 2021 (Busby et al. 2021, prüfen) |
| `tank_modul` | 🔴 Annahme | 60 % der Auto-Haushalte haben genug Sprit für die Fahrt zu Verwandten (Spanne 40–80 %); die übrigen müssen erst tanken, bei geschlossener Tankstelle bleiben sie. Nachprüfung: 0,6 eher niedrig, 0,75–0,85 plausibel. Der S… | eigene Annahme (Tankfüllstand-Verteilung zu prüfen) |
| `kraefte_2d` | 🔴 Annahmen mit Quelle | Paket 2d: Rettungsdienst, Feuerwehr und Pflegedienst können knapp werden (report/feuerwehr_pflege_modellierung.md). Details in kraefte_v2. | report/feuerwehr_pflege_modellierung.md |
