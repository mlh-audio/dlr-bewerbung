# Website „Blackout 72 h“ (Quarto)

Quellen der Projekt-Website. Ziel: `https://mlh-audio.github.io/blackout-72h-resilience/`.
Plan und Entscheidungen: `report/website_plan.md`.

## Bauen und ansehen

```bash
.venv/bin/python site/zahlen_holen.py   # Ergebnisse, Apps, Bilder, PDF hierher kopieren; Kennzahlen → _variables.yml
quarto preview site                      # lokal ansehen (Quarto ≥ 1.6, https://quarto.org)
quarto render site                       # fertige Seite nach site/_site/
```

Nach jedem neuen Gesamtlauf (`./alles_ausfuehren.sh`) genügt `zahlen_holen.py` + `quarto render`:
Zahlen im Text, Grafiken, Tabellen und die eingebetteten Apps sind dann automatisch aktuell.
Auf GitHub erledigt das die Action `.github/workflows/website.yml` bei jedem Push.

## Aufbau

| Datei / Ordner | Inhalt |
|---|---|
| `_quarto.yml` | Navigation, Design, Fußzeile |
| `index.qmd` | Startseite (Animation „die Stadt geht aus“, Kennzahlen, Kette, Szenario-Grafik) |
| `tour.qmd` | Geführte Tour (Scroll-Erzählung, `js/tour.js`) |
| `paper.qmd` | Interaktives Paper nach APA 7 (Platzhalter `.platzhalter` werden nach dem Endlauf gefüllt) |
| `labor/` | Simulation, Karte, Szenarien, Lagebild, Entscheidungsrechner, Fragebogen, Spiel |
| `anhang.qmd`, `reproduzieren.qmd`, `ueber.qmd` | Annahmen-Register, Pipeline, Kontakt/Lizenzen/Datenschutz |
| `stil/` | Design: `hell.scss`, `dunkel.scss`, gemeinsame Regeln `_gemeinsam.scss` |
| `js/` | eigene Skripte für Grafiken und Bedienung; `js/vendor/` = d3 und Observable Plot (lokal, keine CDNs) |
| `einstellungen.yml` | von Hand: Kontakt (E-Mail, GitHub, LinkedIn) |
| `zahlen_holen.py` | holt alle Ergebnisse, erzeugt `_variables.yml` und die Fragebogen-Ansicht |

Kennzahlen im Text: `{{< var kipp.S1 >}}`, `{{< var szen.S1.luecke >}}`, `{{< var kap.S1.ohne12h >}}` usw.
Welche es gibt, steht nach dem Lauf in `_variables.yml`.

## Grundsätze

- **Keine fremden Server:** keine Google Fonts, keine CDNs, kein Tracking. Alles liegt im Repo.
- **Nichts von Hand abtippen:** Zahlen kommen aus `ergebnisse/*.csv`.
- **Barrierefrei:** Alternativtexte, Textfassung jeder Grafik, Tastaturbedienung, „Bewegung reduzieren“ wird beachtet.
- **„Alle Daten simuliert“** steht auf jeder Seite (Fußzeile) und bei jeder Grafik.
