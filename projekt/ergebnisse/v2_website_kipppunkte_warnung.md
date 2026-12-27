# Website-Block: Kipppunkte und Warnkette auf Version 2

Alle Zahlen sind simuliert. Grundlage: V2-Basis, synthetische Bevölkerung Sankt Augustin (56.060), 20 Replikate. Die Auswertung ist erkundend und nicht präregistriert.
Quellen: `13_v2_kipppunkte.py` → `v2_kipppunkte.json`, `26_v2_kipppunkte.png`; `14_v2_warnung.py` → `v2_warnung.json`, `27_v2_warnung.png`.

## Kipppunkte (4 Kernsätze)
1. **Kein Kipppunkt, sondern Schwellen.** Wir haben den sozialen Einfluss vom 0- bis zum 3-Fachen des geschätzten Effekts variiert. Dabei kippt das Modell nirgends in einen zweiten Zustand. Die Läden sind in jedem Lauf überlastet, der Leuchtturm in keinem. Die Mangelstunden steigen fast linear, von 16,8 auf 28,5 h je Person (Stadt, Grundszenario).
2. **Der Rettungsdienst hat einen Überlastbereich.** Die Wartezeit steigt fließend; die Grenze von 1 h ist gesetzt. Ab 4 Rettungswagen für die Stadt liegt die mittlere Wartezeit unter 1 h (0,96 h). Mit 3 Wagen sind es 4,0 h, mit 2 Wagen 7,8 h. Die Stunden mit offenem schwerem Notfall steigen dann von 17 auf 29 je 1.000 Einwohner, mit 1 Wagen auf 56.
3. **Der Leuchtturm hat Reserve.** Er ist erst überlastet, wenn er unter etwa 45 % seiner geplanten Kapazität fällt (bei allen Stressoren ohne Herdenverhalten unter 35 %). Selbst dann ändern sich die Mangelstunden um weniger als 0,1 h.
4. **Das System erholt sich nicht vollständig.** Die Versorgung fällt im Tiefpunkt auf 45 % der Bevölkerung, mit allen Stressoren zusammen auf 26 %. Der Schutz (Wärme, Medikamente, Notfallhilfe) sinkt bei allen Stressoren bis Stunde 72 auf 17 % und erholt sich innerhalb des Szenarios nicht.

## Warnkette (3 Kernsätze)
1. **Das Modell warnt zu schnell (Muster M10 rot).** Mit den Kanälen von 2005 sind im Modell nach 5 h 93 % gewarnt, in Münsterland war es etwa die Hälfte. Schon in der ersten Stunde sind es 57 %: 24 % über die Sirene und 25 % über das soziale Netz.
2. **Treiber ist das soziale Netz.** Ohne die Weitergabe im Haushalt sinkt der Wert auf 80 %. Ohne die ganze Netz-Schicht, also wie in Version 1, liegt er bei 75 %. Ohne alle Netz-Wege sind es 62 %, das wäre grün.
3. **Das Problem steckt in der Struktur, nicht in einem einzelnen Wert.** Auch am unteren Rand der plausiblen Spannen bleibt das Modell über 80 %. Prüfbedürftig sind der Sirenen-Sprung in Stunde 1 (Abdeckung 2005) und die sofortige Weitergabe im Haushalt. An M10 wurde nichts eingestellt.
