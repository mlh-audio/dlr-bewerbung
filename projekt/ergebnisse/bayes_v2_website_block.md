# Website-Block: Bayes-Lagebild (Modell V2)

Alle Daten sind simuliert (Modell V2, synthetische Bevölkerung Sankt Augustin, 56.060 Agenten).
Die Bayes-Auswertungen sind erkundend und nicht präregistriert. Die Idee ist von ERIMap inspiriert
(Schneider, Halekotte, Comes, Lichte & Fiedrich 2025); nachgebaut wird nichts.

## Kernaussagen

1. **Stündliches Bayes-Update** (`08_lagebild_bayes.py`): Aus ungenauen Lagemeldungen über Schlangen
   am Supermarkt und am Leuchtturm schätzt das Lagebild, wie stark sich die Bevölkerung gegenseitig
   mitreißt. Nach 12 Stunden ist der Wert auf etwa ±0,2 eingegrenzt. Die Vorhersage, ob in den nächsten
   12 Stunden mehr als die Hälfte der Stadt unversorgt ist, wird dadurch deutlich besser
   (Brier Skill Score 0,85, Intervall 0,79–0,91).
2. **Ehrlicher Stresstest:** Hat der Supermarkt in Wahrheit weniger Kapazität, als das Modell annimmt,
   deutet das Update die längeren Schlangen falsch. Die Intervalle für den Parameter treffen dann nur zu 52 %.
   Die Vorhersage bleibt aber brauchbar (0,70). Die Vorhersage ist also robuster als ihre Deutung.
3. **Bayes-Netz** (`10_bayes_netz.py`): Es wurde aus den 5.760 versiegelten Läufen des Hauptversuchs
   (Design A) gelernt und verbindet sieben Stressoren, vier Lagemeldungen und die Folgen für die Stadt
   und die Randgruppe G1 (allein lebend ab 75).
   - **Vorwärts:** Bei bekannten Szenarien sagt es eine hohe Deprivation sehr gut voraus
     (Skill Score 0,95). Bei nie simulierten Kombinationen erreicht es 0,85; eine einfache Tabelle
     fällt dort auf 0.
   - **Bester Konkurrent:** Eine additive Regression ist bei neuen Kombinationen noch besser (0,94).
     Das passt zum Hauptbefund von Design A: Die Stressoren verstärken sich nicht überproportional.
4. **Diagnose aus Lagemeldungen:** Aus Schlangen, Anteil Gewarnter, Abreisen und Rettungsdienst-Einsätzen
   erkennt das Netz
   - verstärktes Herdenverhalten fast sicher (0,97),
   - eine späte Warnung gut (0,77),
   - einen großflächigen Mobilfunkausfall mittel (0,60).

   Schwache Nachbarschaftshilfe und Winter-Kopplungen hinterlassen in diesen Meldungen keine Spur (0).
5. **Herdenschutz** (Modul B): Bei schwerer Lage sinkt das Risiko hoher Deprivation in G1 von 99 % auf 7 %,
   wenn statt 0–15 % nun 80–100 % der übrigen Haushalte vorsorgen. G1 selbst sorgt dabei nicht mehr vor.

## Abbildungen (ergebnisse/)

- `lagebild_bayes.png`: zwei Beispiel-Lagen, Update und 6/12-h-Vorhersage
- `lagebild_kalibrierung.png`: Abdeckung, Skill Score, Wahl der Temperierung
- `bayes_netz_struktur.png`: das Netz
- `bayes_netz_inferenz.png`: vorwärts und rückwärts
- `bayes_netz_kalibrierung.png`: Kreuzvalidierung, Diagnose, Prüfung je Zelle
- `bayes_netz_modulb.png`: Herdenschutz

Alle Kennzahlen mit Intervallen stehen in `bayes_netz_kennzahlen.json` und `lagebild_kalibrierung.csv`.
