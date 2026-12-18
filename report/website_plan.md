# Plan: Projekt-Website „blackout-72h-resilience“ als interaktives Paper

Stand: 17.12.2026, abends. Plan 19:30; **Gerüst und Design gebaut 20:00** (siehe Abschnitt 11).
Ziel-URL: `https://mlh-audio.github.io/blackout-72h-resilience/` (GitHub Pages, Konto `mlh-audio`).

---

## 1. Kurzfassung

- **Werkzeug:** Quarto-Website (eine Quelle für Website, PDF und Word) mit drei Erweiterungen:
  **Closeread** für die geführte Scroll-Tour, **Observable JS (OJS, in Quarto eingebaut)** für kleine
  interaktive Grafiken direkt aus den CSV-Dateien in `ergebnisse/`, und **iframes** für die beiden fertigen
  Einzel-Apps (Web-Demo `web/index.html`, Karte `st_augustin/sankt_augustin_karte.html`).
- **Aufbau:** Startseite → „Geführte Tour: die Kette in 10 Minuten“ (Scrollytelling) → das eigentliche
  **interaktive Paper** (Einleitung, Theorie, Methode, Statistik, Ergebnisse, Diskussion, Grenzen) mit
  eingebetteten „Selbst ausprobieren“-Kästen → **Labor** (alle interaktiven Teile im Vollbild) →
  **Reproduzieren** (Code, Daten, Lizenzen) → **Zitieren / Über**.
- **Alles statisch:** GitHub Pages kann nur fertige Dateien ausliefern. Das passt, weil Web-Demo und Karte
  schon reine HTML/JS-Dateien ohne externe Bibliotheken sind. Python läuft nicht im Browser (Pyodide wäre
  möglich, lohnt sich hier aber nicht, siehe 5.4).
- **Zahlen nie von Hand:** Ein kleines Skript liest `ergebnisse/*.csv` und schreibt alle Kennzahlen in
  eine Variablendatei der Website. Nach jedem Endlauf stimmen Text, Grafiken und Tabellen automatisch.
- **Aufwand:** Gerüst und Design jetzt (unabhängig von C), Inhalte nach dem Endlauf. Insgesamt etwa
  1,5 bis 2 Arbeitstage, plus Marvins Lesezeit. Details in Abschnitt 9.
- **Vorher nötig:** git-Repo anlegen, LICENSE, Datenlizenzen (ODbL für OSM-Daten, Zensus), Entscheidung
  zum Live-Fragebogen, keine E-Mail-Adresse auf der Seite.

---

## 2. Was GitHub Pages kann und was nicht

Quelle: [GitHub Docs, „GitHub Pages limits“](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits).

| Punkt | Grenze | Bedeutung für uns |
|---|---|---|
| Inhalt | nur statische Dateien (HTML, CSS, JS, Bilder, Video, CSV, PDF) | kein Server, keine Datenbank, kein Python auf dem Server; Formulare können nichts speichern |
| Größe der Seite | max. 1 GB veröffentlicht, Repo empfohlen ≤ 1 GB | Projekt ohne `.venv`, `_archiv/`, Rohdaten ≈ 30 MB → reichlich Luft |
| Datenverkehr | weiches Limit 100 GB/Monat | unkritisch (eine Besucherin lädt grob 5–15 MB) |
| Bauen | Deployment bricht nach 10 min ab | Website-Bau rechnet nichts, nur Text + fertige Ergebnisse → wenige Sekunden |
| Einzeldateien | git: Warnung ab 50 MB, Sperre ab 100 MB | größte Datei heute: Karte 1,3 MB, `wege.json` 1,7 MB → kein Problem; Video ≤ 10 MB halten |
| Nutzung | nicht für kommerzielle Angebote oder sensible Daten | Portfolio/Forschungsdemo ist in Ordnung; keine Datenerhebung über die Seite |

Nebenbei: GitHub protokolliert beim Ausliefern IP-Adressen. Das gehört in einen kurzen Datenschutzhinweis.
Wir selbst binden nichts Fremdes ein (keine Google Fonts, keine CDNs, kein Tracking), damit beim
Seitenaufruf keine Daten an Dritte gehen.

---

## 3. Werkzeugvergleich und Empfehlung

| | **Quarto** (empfohlen) | MyST / Jupyter Book 2 | Jekyll (GitHub-Standard) | eigenes HTML/Astro |
|---|---|---|---|---|
| Wissenschaftliches Paper (Zitate, Querverweise, Abbildungs-/Tabellennummern) | sehr gut, CSL/APA schon vorhanden (`paper/vorlagen/apa.csl`) | sehr gut, JATS-Export | schwach | alles selbst bauen |
| Gleiche Quelle → PDF/Word (APA-7-Paper) | ja (Pandoc, `reference.docx` liegt schon in `paper/vorlagen/`) | ja (PDF über Typst/LaTeX) | nein | nein |
| Scrollytelling | **Closeread** (Quarto-Format, MIT-Lizenz, [qmd-lab/closeread](https://github.com/qmd-lab/closeread)) | keine fertige Lösung | Plugins, bastelig | Scrollama o. Ä., viel Handarbeit |
| Interaktive Grafiken ohne Server | OJS eingebaut (Observable Plot, liest CSV) | über Jupyter-Widgets, braucht oft Kernel | nur eigenes JS | eigenes JS |
| R und Python | beides (passt zu Marvins R-Hintergrund) | v. a. Python/Jupyter | – | – |
| Veröffentlichen | `quarto publish gh-pages` oder GitHub Action ([Quarto-Doku](https://quarto.org/docs/publishing/github-pages)) | GitHub Action | eingebaut | Action |
| Suche, Dunkelmodus, Inhaltsverzeichnis, „Zitieren“-Kasten, Google-Scholar-Metadaten | eingebaut | eingebaut (ohne Scrollytelling) | Plugins | selbst |

**Begründung:** Quarto ist in der empirischen Sozial- und Verhaltensforschung inzwischen das verbreitetste
Werkzeug für reproduzierbare Paper. Es deckt Paper, Tour, interaktive Grafiken und APA-PDF mit einer Quelle
ab. Für die Bewerbung zeigt das genau die Kompetenz „Ergebnisse aufbereiten und kommunizieren“.
MyST wäre die zweitbeste Wahl. Es fehlt aber eine gute Scroll-Tour, und es ist stärker auf
Jupyter-Notebooks ausgerichtet, die wir nicht haben.

Optional für das PDF im APA-Stil: die Quarto-Erweiterung *apaquarto* (zu prüfen, ob sie sich mit dem
Website-Layout verträgt; sonst die vorhandenen Vorlagen aus `paper/vorlagen/` nutzen).

---

## 4. Seitenstruktur

```
/                      Startseite
/tour/                 Geführte Tour: Auslöser → Verhalten → Versorgung (Closeread)
/paper/                Interaktives Paper (eine lange Seite mit Inhaltsverzeichnis rechts)
   #einleitung  #theorie  #methode  #statistik  #ergebnisse  #diskussion  #grenzen  #literatur
/labor/                Alle interaktiven Teile im Vollbild
   /labor/simulation/  Web-Demo (web/index.html)
   /labor/karte/       Sankt-Augustin-Modell (st_augustin/…karte.html)
   /labor/szenarien/   Szenario-Explorer S1–S8
   /labor/lagebild/    Bayes-Lagebild und Bayes-Netz
   /labor/fragebogen/  Fragebogen ansehen
   /labor/spiel/       Serious Game (Video, Bilder, optional im Browser spielbar)
/anhang/               Annahmen-Register (durchsuchbare Tabelle), Codebook, Prüfberichte
/reproduzieren/        Pipeline, Installation, Laufzeiten, Dateien
/ueber/                Über das Projekt, Zitieren (DOI), Lizenzen, KI-Hinweis, Datenschutz
```

### 4.1 Startseite (der erste Eindruck, 10 Sekunden)
- Titel, ein Satz Fragestellung („Wie verhält sich eine Stadt in 72 Stunden ohne Strom, und ab wann kippt
  die Versorgung?“), ein deutlicher, aber ruhiger Hinweis **„Alle Daten sind simuliert“**.
- Eine animierte Hauptgrafik: Versorgungsgrad über 72 h für S1 gegen S7 (BBK-Vorsorge), mit Tag/Nacht-Bändern.
- Drei große Wege: **Tour starten (10 min)** · **Paper lesen** · **Selbst ausprobieren**.
- Darunter die Kette als klickbares Schaubild (vorhandene Grafik `report/bilder/pmt_padm_kette.png` als
  SVG neu, jedes Kästchen führt zum passenden Paper-Abschnitt):
  Befragung + Spiel → Messmodell → Hazard/MNL → Parameter → ABM → Raum → Szenarien → Kipppunkte → Lagebild.

### 4.2 Geführte Tour (Closeread, das „Wow“-Stück)
Links scrollt der Text in kurzen Absätzen, rechts bleibt eine Grafik stehen und ändert sich mit.
Jeder Schritt verlinkt zur Vertiefung im Paper.

| Schritt | Text (Kern) | Grafik rechts |
|---|---|---|
| 1 Auslöser | Gestufter Netzausfall, Akkus der Mobilfunkmasten, Kältewelle ab 36 h | Karte Sankt Augustin, Netz fällt Gebiet für Gebiet aus |
| 2 Warnung | Sirene, Radio (nur mit Batterie), App (nur mit Mast + Akku), Lautsprecherwagen | Anteil Gewarnter über Zeit je Kanal (OJS, `warnreichweite.csv`) |
| 3 Wahrnehmen und Bewerten | PADM-Kette, darin PMT: Bedrohung × Bewältigung | Kettenschaubild, aktive Stufe hervorgehoben |
| 4 Entscheiden | stündliche Handlungsrate aus dem Hazardmodell | Kurve p(Handeln) für drei Beispielpersonen |
| 5 Handeln | einkaufen, tanken, Apotheke/Arzt, Anlaufstelle, Gebiet verlassen | gestapelte Fläche der Ziele über 72 h |
| 6 Ressourcen | Notstrom, Diesel, Kapazitäten, Schlangen als soziales Signal | Schlangen an den Einrichtungen auf der Karte |
| 7 Versorgung | Servicegrad vs. Versorgungsgrad, Resilienzkurve | Resilienzkurve S1 (Abb. 13) |
| 8 Kipppunkt | ab wann die Lage kippt, mit Bootstrap-Unsicherheit | Kipppunkte S1–S8 mit 95-%-KI (`kipppunkte.csv`) |
| 9 Was hilft | Notstrom an Läden, Warnung, Vorsorge (S7) | Vergleich der Hebel (`notstrom_hebel.csv`) |
| 10 Lagebild | Wie ein Krisenstab aus Meldungen die Lage schätzt | Posterior über Zeit (`lagebild_bayes.csv`) |
| Ende | „Jetzt selbst ausprobieren“ | Knöpfe zu Simulation und Karte |

Barrierefrei: bei „Bewegung reduzieren“ (Systemeinstellung) wird die Tour zu einer normalen Seite mit
Bildern untereinander. Auf dem Handy rutscht die Grafik über den Text (Closeread kann das, im Bau prüfen).

### 4.3 Interaktives Paper (wissenschaftlicher Kern)
Aufbau nach APA 7, Inhalte kommen aus `README.md`, `report/report.md`, den Methodikdateien und dem
APA-Leitfaden. Die vier Resilienzfähigkeiten (Überwachen, Antizipieren, Reagieren, Lernen) bleiben als
Gliederung im Ergebnisteil erhalten.

1. **Einleitung:** Problem, Bezug zu Stromausfällen (Berlin 2025, Spanien 2025, Texas 2021, Quellen aus
   `kontext/empirie_stromausfaelle.md`), Fragestellungen, Beitrag.
2. **Theorie:** PADM mit eingebetteter PMT, Resilienz-Rahmen („inspiriert von“ Lichte et al. 2022), Kipppunkte.
   *Interaktiv:* klickbares Kettenschaubild.
3. **Methode**
   - 3.1 Fragebogen: Konstrukte, Items, Vignetten. *Interaktiv:* **Fragebogen-Ansicht** (siehe 5.3).
   - 3.2 Serious Game. *Interaktiv:* Video (60–90 s) und Bildergalerie, optional spielbar.
   - 3.3 Simulierte Daten und „wahre“ Parameter (warum Simulation: Recovery-Prüfung).
   - 3.4 Statistik: CFA/Invarianz, Hazardmodell (cloglog, Random Intercept), MNL, Power.
     *Interaktiv:* Schieberegler „Wie ändert sich p(Handeln), wenn Bedrohung/Bewältigung steigen?“ (OJS,
     Formel mit den geschätzten Koeffizienten aus `parameter.json`, rein im Browser).
   - 3.5 Agentenbasiertes Modell (ODD-Protokoll als aufklappbarer Kasten).
   - 3.6 Szenarien S1–S8 als Tabelle aus `daten/szenario.json` (mit Quelle/„zu prüfen“ je Annahme).
   - 3.7 Räumliches Modell Sankt Augustin (Zensus-Gitter, OSM, Straßennetz).
   - 3.8 Lagebild (Bayes) und Bayes-Netz.
4. **Ergebnisse** (gegliedert nach Überwachen / Antizipieren / Reagieren / Lernen)
   - Messmodell und Parameter-Recovery (Abb. 15, 16)
   - Verlauf und Nachfrage, Resilienzkurven, Leistungsmaß bestimmt das Urteil
   - Kipppunkte mit Unsicherheit. *Interaktiv:* Szenario-Explorer
   - Raum: Pooling-Effekt, Wege. *Interaktiv:* **Karte eingebettet** (iframe, mit „Vollbild“-Knopf)
   - Lagebild und Bayes-Netz. *Interaktiv:* Stunden-Regler für Posterior
   - *Interaktiv:* **Web-Demo eingebettet** („Ändern Sie Notstrom oder Warnzeit und sehen Sie, was passiert“)
5. **Diskussion:** was das Modell zeigt, Hebel, Bezug zur Praxis (Krisenstab, Leuchttürme).
6. **Grenzen:** simulierte Daten, nicht validiert (nur Verifikation), Kalibrierung an Berlin 2025,
   Annahmen „zu prüfen“, Link zum Annahmen-Register.
7. **Literatur** (APA 7, aus einer `.bib`/`.yaml`, nur geprüfte Quellen).

Jede Abbildung hat Nummer, Titel, Notiz im APA-Stil, Alternativtext und darunter klein „Daten: CSV
herunterladen · Code: Skript ansehen (GitHub)“. Das zeigt Reproduzierbarkeit bei jedem Bild.

### 4.4 Labor
Eine Kachelseite, jede Kachel mit Vorschaubild, einem Satz, Ladegröße und „Öffnen“.
Für Leute, die direkt spielen wollen (z. B. Gutachterinnen im Vorstellungsgespräch).

### 4.5 Reproduzieren, Anhang, Über
- Pipeline-Schaubild 01 → 10, `alles_ausfuehren.sh` (auch `--schnell`), Laufzeiten, `requirements.txt`.
- Annahmen-Register als filterbare Tabelle (Quarto kann Markdown-Tabellen mit Suchfeld ausgeben).
- Zitieren: DOI-Badge, BibTeX/APA zum Kopieren.
- Lizenzen, Datenquellen mit Namensnennung, KI-Hinweis, Datenschutzhinweis, Kontakt ohne E-Mail.

---

## 5. Die interaktiven Teile im Einzelnen

| Teil | Heute | Auf der Website | Technik | Größe | Nach Endlauf nötig? |
|---|---|---|---|---|---|
| Web-Demo (ABM im Browser) | `web/index.html`, eine Datei, keine externen Bibliotheken | eingebettet in 4.3 + Vollbild im Labor | iframe | 0,3 MB | ja: `daten_einbetten.py` neu, Texte zu „Kippen“ anpassen (lagebild-Bedeutung geändert) |
| Karte Sankt Augustin | `st_augustin/sankt_augustin_karte.html`, eigenständig, ODbL-Zeile schon drin | eingebettet + Vollbild | iframe | 1,3 MB | **ja**: rechnet laut CLAUDE.md noch mit alten Szenarien |
| Szenario-Explorer S1–S8 | CSVs + PNGs | neu: Auswahl S1–S8, Kennzahlen, Resilienzkurve, Kipppunkt mit KI | OJS + Observable Plot | < 0,2 MB | ja |
| Lagebild (Bayes) | `lagebild_bayes.csv`, PNG | neu: Lage wählen, Stunden-Regler, Posterior-Band | OJS | < 0,5 MB | ja (Zielgrößen gerade umgestellt) |
| Bayes-Netz | PNG + CSVs | Struktur als Grafik, Klick auf Knoten zeigt Kanten/Effekte; Live-Inferenz nur, wenn klein genug (sonst vorgerechnete Fälle aus `bayes_netz_faelle.csv`) | OJS | < 0,3 MB | ja |
| Fragebogen | SoSci 573432, `survey/fragebogen_sosci.pdf`, `fragebogen.md`, `codebook.csv` | siehe 5.3 | Quarto + PDF | ~1 MB | nur falls Survey-Änderungen |
| Serious Game | PyGame, Screenshots in `game/bilder/` | Video + Galerie; optional spielbar | MP4/WebM; optional pygbag | Video ≤ 10 MB | nein (außer Spieländerungen) |
| p(Handeln)-Rechner | – | Regler für Bedrohung/Bewältigung | OJS, Formel aus `parameter.json` | winzig | ja (neue Koeffizienten) |

### 5.1 Einbetten der fertigen Apps
Beide Apps bleiben unverändert eigenständige Dateien. Die Website kopiert sie beim Bau in ihren
Ausgabeordner und bindet sie per `<iframe title="…" loading="lazy">` ein. Vorteil: keine doppelte Pflege,
und wer die Datei herunterlädt, kann sie weiterhin per Doppelklick öffnen. Die Karte lädt erst, wenn man
zu ihr scrollt oder auf „Karte laden“ klickt (spart Datenvolumen auf dem Handy).

### 5.2 Szenarien und Lagebild mit OJS
Quarto bringt Observable JS mit. Es liest die CSV-Dateien direkt im Browser und zeichnet mit
Observable Plot. Kein Server, keine Python-Laufzeit, schnelle Ladezeit. Farben und Schrift passend zum
Seiten-Design, Hell- und Dunkelmodus.

### 5.3 Fragebogen ansehen: drei Stufen
1. **Fragebogen-Ansicht auf der Website (empfohlen als Hauptweg):** aus `survey/fragebogen.md` und
   `codebook.csv` erzeugt, Seite für Seite wie im echten Fragebogen, mit einem Schalter
   **„Theorie einblenden“**: zeigt bei jedem Item Konstrukt (z. B. PMT Bewältigung), Variable und welcher
   Modellparameter daraus wird. Das macht die Kette Item → Konstrukt → Parameter → Agent sichtbar und ist
   das stärkste Argument für die Stelle („Erhebung *und* Modellierung“). Es werden keine Antworten gespeichert.
2. **PDF zum Herunterladen:** `survey/fragebogen_sosci.pdf` (ohne Mail-Adresse, schon so gebaut).
3. **Live in SoSci (optional):** nur, wenn „Use Free of Charge“ genehmigt ist. Achtung: ein öffentlicher
   Link sammelt echte Antworten echter Menschen. Dann braucht es eine passende Datenschutzerklärung im
   Fragebogen und einen klaren Hinweis, dass nichts ausgewertet wird. SoSci-Testprojekte haben laut
   Projektnotizen höchstens 10 Fälle und 1 Tag Laufzeit, taugen also nicht als Dauerlink.
   → Entscheidung 3.

### 5.4 Python im Browser (Pyodide)?
Technisch geht es: Pyodide bzw. die Quarto-Erweiterung *quarto-live* führen Python-Zellen im Browser aus,
und numpy wäre verfügbar. **Empfehlung: nicht für das ABM.** Gründe: mehrere MB Ladezeit vor dem ersten
Ergebnis, `abm.py` ist auf Monte-Carlo-Läufe ausgelegt und wäre im Browser langsam, und der JavaScript-Port
existiert schon (Abweichung zu Python laut B ≤ 0,2 Prozentpunkte). Höchstens als kleines Extra im Anhang
„Python im Browser: Hazard-Formel selbst ändern“, nicht im Kernpfad.

### 5.5 Serious Game im Browser (pygbag), optional
[pygbag](https://pygame-web.github.io/wiki/pygbag) packt PyGame-Spiele für den Browser (WebAssembly).
numpy wird unterstützt. Nötige Umbauten: Hauptschleife als `async def main()` mit
`await asyncio.sleep(0)`, Einstiegsdatei `main.py`, Logs nicht auf die Festplatte, sondern als Download
im Browser (keine Übertragung, keine Speicherung bei uns). Der erste Start lädt spürbar länger.
**Empfehlung:** zuerst Video + Galerie (Marvin nimmt 60–90 s Bildschirmaufnahme auf, mit Untertiteln),
die Browser-Version als zweite Ausbaustufe, wenn Zeit ist. → Entscheidung 4.

---

## 6. Design

- **Haltung:** nüchtern-wissenschaftlich wie eine Fachzeitschrift online, mit einem Hauch Lage­zentrum.
  Viel Weißraum, eine Akzentfarbe (Bernstein/Warngelb für „Strom weg“), dazu Blau für „versorgt“.
- **Dunkelmodus** als Option: passt zum Thema Stromausfall (die Tour könnte nachts „dunkler“ werden).
- **Schrift:** eine Serifenschrift für Fließtext, eine serifenlose für Grafiken und Navigation,
  **lokal eingebunden** (keine Google-Fonts-Abrufe, Datenschutz).
- **Grafiken:** ein gemeinsamer Stil für matplotlib-PNGs und OJS-Grafiken (gleiche Farben, Schrift,
  Beschriftung direkt an den Linien statt Legenden). Farbpalette farbenblind-sicher prüfen.
- **Kopf:** Projektname, Menü (Tour · Paper · Labor · Reproduzieren · Über), GitHub-Symbol. **Fuß:** Lizenz, Datenquellen (OSM/ODbL, Zensus), „Alle Daten simuliert“, DOI.
- **Vorschaubild für Links** (Open-Graph-Bild), damit ein geteilter Link auf LinkedIn/Mail gut aussieht.

## 7. Barrierefreiheit (Ziel: WCAG 2.1 AA, soweit statisch machbar)
- Jede Abbildung mit Alternativtext; jede interaktive Grafik mit Textfassung („Kernaussage“) und Tabelle.
- Kontraste AA, Bedeutung nie nur über Farbe (zusätzlich Linienstil/Beschriftung).
- Tastaturbedienung aller Regler; iframes mit `title`; sichtbarer Fokus.
- `lang="de"` auf allen Seiten; Überschriften sauber gestuft.
- Video mit Untertiteln (WebVTT) und kurzem Transkript.
- „Bewegung reduzieren“ respektieren (Tour ohne Animation).
- Prüfen mit Lighthouse/axe vor Veröffentlichung.

## 8. Sprache, Zitieren, Lizenzen, Recht

### 8.1 Sprache
**Entschieden (Marvin, 17.12. 19:21): Website und Paper auf Deutsch.** Keine englische Fassung, kein
Sprachschalter. `README_EN.md` bleibt im Repo für internationale Besucher auf GitHub; auf der Website
genügt im Fuß ein Link darauf. Quarto-Oberfläche (Suche, Inhaltsverzeichnis, „Zitieren“) mit `lang: de`.

### 8.2 Zitieren und DOI
- `CITATION.cff` im Repo → GitHub zeigt „Cite this repository“.
- **Zenodo-GitHub-Verknüpfung:** Zenodo archiviert jede GitHub-Release und vergibt eine DOI
  (Voraussetzung: öffentliches Repo, Zenodo-Konto mit GitHub verbunden). Metadaten aus `CITATION.cff`
  oder `.zenodo.json` ([Zenodo-Hilfe](https://support.zenodo.org/help/en-gb/24-github-integration/96-how-does-a-citation-cff-file-affect-metadata-of-my-github-release)).
  Ablauf: Endlauf → Release `v1.0.0` → DOI → DOI-Badge in README und Website → Release `v1.0.1`.
- ORCID, falls vorhanden, in `CITATION.cff` eintragen.
- Quarto erzeugt aus den Seiten-Metadaten einen „Zitieren“-Kasten (APA/BibTeX) und Google-Scholar-Tags.

### 8.3 Lizenzen (Vorschlag)
| Inhalt | Lizenz | Hinweis |
|---|---|---|
| Code (`*.py`, `*.R`, `web/`, Website-Quellen) | MIT | in `LICENSE` |
| Texte, Abbildungen, Website-Inhalte | CC BY 4.0 | in `LICENSE-CONTENT` oder README |
| Simulierte Daten (`daten/`, `ergebnisse/`) | CC BY 4.0 (oder CC0) | „simuliert“ im Dateikopf |
| Aus OSM abgeleitete Daten (`st_augustin/daten/geodaten.json`, `wege.json`, Karte) | **ODbL 1.0** | Namensnennung „© OpenStreetMap-Mitwirkende“ (in der Karte schon vorhanden) und Weitergabe unter ODbL; eigene `st_augustin/daten/LICENSE` |
| Zensus-2022-Gitter | Datenlizenz Deutschland – Namensnennung 2.0 | **zu prüfen**, genauen Lizenztext von Destatis übernehmen |
| CSL-Stile in `paper/vorlagen/` | CC BY-SA 3.0 (Citation Style Language) | **zu prüfen**; Lizenz steht im Kopf der Dateien |

### 8.4 Was nicht ins Repo / auf die Seite darf
- Marvins E-Mail-Adresse: heute nur in `survey/sosci_vorlage.xml`, die per `.gitignore` schon ausgeschlossen
  ist (geprüft: sonst kein Treffer in .md/.html/.py/.xml/.json außerhalb von `_archiv/` und `.venv/`).
  Vor dem ersten Push nochmal alle Dateien inkl. git-Autor prüfen; als git-Autor-Mail die
  GitHub-noreply-Adresse verwenden.
- `survey/.sosci_key`, echte Spiel-Logs (`game/logs/`), SoSci-Exporte: schon in `.gitignore`.
- `_archiv/` (36 MB alte Fassungen): Vorschlag nicht veröffentlichen. → Entscheidung 5.
- `PROMPT_*.md`, `START_PROMPT.md`, `CLAUDE.md`: Arbeitsanweisungen an die KI. Entweder als ehrliche
  Dokumentation des Arbeitsprozesses unter `docs/prozess/` behalten oder ausschließen. → Entscheidung 8.
- `kontext/stellenanzeige_dlr_6923.md`, `report/anschreiben_absatz.md`: Bewerbungsinterna, Vorschlag ausschließen.

### 8.5 Impressum, Datenschutz, Kontakt
- Kontakt über GitHub-Profil (und ggf. LinkedIn), keine Mail-Adresse.
- Kurzer Datenschutzhinweis: keine Cookies, kein Tracking, keine eingebetteten Fremddienste; GitHub als Hoster.
- Ob eine private, nicht-kommerzielle Portfolio-Seite ein Impressum braucht, ist rechtlich nicht ganz
  eindeutig (**zu prüfen**, keine Rechtsberatung). Falls ja, verlangt es in der Regel auch Angaben zur
  schnellen Kontaktaufnahme; das würde dem Ziel „keine E-Mail-Adresse“ widersprechen. Das sollte Marvin
  vor der Veröffentlichung selbst klären.
- KI-Hinweis: ein sachlicher Satz, dass Code und Texte mit Unterstützung von Claude (Anthropic) entstanden
  sind und von Marvin geprüft wurden. Das steht ohnehin als offener Review-Punkt an.

---

## 9. Umsetzung: Reihenfolge und Aufwand

### Repo-Aufbau
```
blackout-72h-resilience/
├── (bestehende Projektdateien wie heute)
├── site/                      Quarto-Website-Quellen
│   ├── _quarto.yml            Navigation, Theme, Sprachen
│   ├── index.qmd  tour.qmd  paper.qmd  labor/*.qmd  ueber.qmd  …
│   ├── _variablen.yml         ← automatisch aus ergebnisse/*.csv erzeugt
│   ├── stil/                  SCSS, Schriften, Logo
│   └── zahlen_holen.py        liest ergebnisse/ + daten/szenario.json, schreibt _variablen.yml, kopiert CSV/Apps
├── .github/workflows/website.yml   baut site/ und veröffentlicht auf GitHub Pages
├── LICENSE  LICENSE-CONTENT  CITATION.cff  .zenodo.json
└── README.md                  mit Link zur Website und DOI-Badge
```
Der Website-Bau führt **kein Modell aus**. Er nimmt die committeten Ergebnisse. So bleibt der Bau in
Sekunden fertig, und die Website zeigt immer genau den Stand, der im Repo liegt.
`alles_ausfuehren.sh` bekommt am Ende einen Schritt `zahlen_holen.py` (E-Paket).

### Phasen
| Phase | Inhalt | Hängt am Endlauf? | Aufwand (grob) |
|---|---|---|---|
| 0 | Entscheidungen; git init, `.gitignore` ergänzen, LICENSE, Datenlizenzen, E-Mail-Prüfung; offene Review-Punkte | nein | 1 h (+ Marvin) |
| 1 | Quarto-Gerüst, Design/Theme, Navigation, Startseite, Labor mit eingebetteten Apps, Fragebogen-Ansicht, GitHub Action, Ansehen lokal mit `quarto preview` (GitHub Pages aus einem privaten Repo braucht ein bezahltes Konto) | nein | 4–6 h |
| 2 | Paper-Texte aus README/Report/Methodik übernehmen und straffen, Literaturliste, Abbildungen mit Notizen | Texte nein, Zahlen ja | 4–6 h + Marvins Lesen |
| 3 | OJS-Explorer (Szenarien, Lagebild, p(Handeln)), Tour mit allen Schritten, Zahlen aus `_variablen.yml` | **ja** | 4–6 h |
| 4 | Video Spiel (Marvin nimmt auf, wir schneiden/untertiteln), optional pygbag | nein | 1 h; pygbag 3–6 h |
| 5 | Prüfen: Links, Barrierefreiheit (Lighthouse/axe), Handy, Ladezeiten, Rechtschreibung; unabhängiger Review-Thread | ja | 2 h |
| 6 | Repo öffentlich, Pages an, Zenodo verbinden, Release v1.0.0, DOI eintragen | ja | 1 h |

**Gesamt:** etwa 1,5–2 Arbeitstage Claude-Arbeit (ohne pygbag), verteilt auf parallele Threads
(z. B. Gerüst/Design, Paper-Text, Interaktiv/OJS), plus etwa 1–2 h Lesen und Freigeben für Marvin.

### Was erst nach dem finalen Modelllauf gefüllt werden kann
- Alle Zahlen im Ergebnisteil, in der Tour und auf der Startseite (Kipppunkte, KI, Versorgungsgrad,
  Resilienzkennzahlen, Recovery, Fit-Werte). Über `_variablen.yml` automatisch.
- Alle Abbildungen aus `ergebnisse/` und `st_augustin/ergebnisse/`.
- Karte (muss auf die neuen Szenarien S1–S8 und Nachtrag 10 nachgezogen werden).
- Web-Demo (Neuport nach Nachtrag 10, geänderte Bedeutung von `p_kipp_6h`).
- Lagebild/Bayes-Netz (G stellt gerade auf Versorgungsgrad-Zielgrößen um).
- Diskussion (laut Projektnotiz erst nach Marvins Freigabe).
- Zenodo-Release und DOI.

### Was jetzt schon geht
Gerüst, Design, Navigation, Startseite mit Platzhalterzahlen, Fragebogen-Ansicht, Einbettung der Apps
(mit heutigem Stand, wird beim Endlauf automatisch ersetzt), Theorie- und Methodentexte, Lizenzdateien.

---

## 10. Offene Entscheidungen für Marvin (mit Empfehlung)

1. ~~Werkzeug~~ – entschieden: Quarto (wie empfohlen).
2. ~~Sprache~~ – entschieden: alles auf Deutsch.
3. ~~Fragebogen live~~ – entschieden: nur Ansicht + PDF. Ursprünglich: nur Ansicht + PDF (empfohlen), oder zusätzlich SoSci-Live-Link (braucht Free-Use-Freigabe und Datenschutzerklärung, sammelt echte Antworten).
4. ~~Spiel~~ – entschieden: erst Video + Galerie. Ursprünglich: zuerst Video + Galerie (empfohlen), Browser-Version mit pygbag später; oder gleich spielbar.
5. ~~`_archiv/`~~ – entschieden: nicht veröffentlichen. Ursprünglich: nein (empfohlen) oder ja als Versionsgeschichte. Mit git ersetzt die Historie das Archiv ohnehin.
6. ~~Lizenzen~~ – entschieden wie empfohlen. Ursprünglich: MIT für Code, CC BY 4.0 für Texte/Abbildungen/simulierte Daten, ODbL für OSM-Daten (empfohlen).
7. ~~Kontakt~~ – entschieden (Marvin 19:25): **Kontakt auch per E-Mail**. Adresse trägt Marvin in `site/einstellungen.yml` ein (wird im Browser zusammengesetzt, Schutz vor Sammel-Robotern). Impressumsfrage klärt Marvin selbst.
8. ~~KI-Arbeitsanweisungen~~ – entschieden: **draußen lassen** (per `.gitignore`). Ursprünglich: als Prozessdoku veröffentlichen oder ausschließen. Empfehlung: veröffentlichen unter `docs/prozess/` mit einem Satz Einordnung, weil Transparenz zum KI-Hinweis passt; Stellenanzeige und Anschreiben-Absatz ausschließen.
9. ~~DOI~~ – entschieden: **keine DOI/Zenodo** (Marvin: nicht nötig). `CITATION.cff` für den GitHub-Zitierkasten bleibt sinnvoll.
10. ~~Repo öffentlich~~ – entschieden wie empfohlen. Ursprünglich: erst wenn Phase 5 durch ist (empfohlen), vorher privat; GitHub Pages aus einem privaten Repo geht nur mit bezahltem Konto, bis dahin lokal mit `quarto preview` ansehen.


---

## 11. Stand der Umsetzung (17.12.2026, 20:00)

**Gebaut** (Ordner `site/`, Anleitung `site/README.md`), mit Quarto 1.11 getestet: hell, dunkel, Handy.

- Startseite mit Animation „die Stadt geht aus“ (Lichtpunkte fallen gestuft aus, Leuchttürme bleiben gelb;
  bei „Bewegung reduzieren“ Standbild), Kennzahlen, klickbare Kette, Szenario-Grafik, drei Wege.
- Geführte Tour mit zehn Schritten. **Abweichung vom Plan:** Closeread ließ sich in dieser Umgebung nicht
  laden; die Tour ist jetzt ein eigenes kleines Skript (`site/js/tour.js`, ca. 40 Zeilen) ohne Abhängigkeit.
  Vorteil: keine Erweiterung, die bei Quarto-Updates brechen kann.
- Paper-Gerüst nach APA 7 mit allen Abschnitten, Platzhaltern, eingebetteter Simulation und Karte
  (laden erst auf Klick).
- Labor: Simulation, Karte, Szenario-Explorer, Lagebild mit Stunden-Regler, **Entscheidungsrechner**
  (neu: p(Handeln) aus den Hazard-Koeffizienten), Fragebogen-Ansicht mit Schalter „Theorie einblenden“, Spiel-Galerie.
- Anhang (Annahmen-Register automatisch eingebunden), Reproduzieren, Über (Kontakt, Lizenzen, KI-Hinweis, Datenschutz).
- **Keine fremden Server:** Quartos OJS lädt Bibliotheken von cdn.jsdelivr.net und das Cosmo-Design
  Google Fonts. Beides ist abgeschaltet bzw. ersetzt: d3 und Observable Plot liegen lokal in `site/js/vendor/`.
- `site/zahlen_holen.py` (nur Standardbibliothek): kopiert Ergebnisse, schreibt `_variables.yml`,
  erzeugt die Fragebogen-Ansicht aus `survey/codebook.csv`.
- `.github/workflows/website.yml`, `LICENSE` (MIT), `LICENSE-INHALTE.md`, `st_augustin/daten/LIZENZ.md`,
  Ergänzung der `.gitignore` (Archiv, KI-Prozessdoku, Bewerbungsdateien).

**Wunsch an den Endlauf (C/E):** eine Datei `ergebnisse/verlauf_szenarien.csv` mit Spalten
`szenario, stunde, versorgungsgrad, servicegrad` (Mittel über die Läufe, gern mit 5/95-%-Band). Dann zeigt die
Startseite statt Balken die Resilienzkurven S1 gegen S7 als Linie – das stärkste Bild des Projekts.

**Offen:** Texte im Paper (nach Endlauf), Video vom Spiel (Marvin), E-Mail-Adresse in `site/einstellungen.yml`,
Impressum-Frage, git init und erster Push, Pages in den Repo-Einstellungen auf „GitHub Actions“ stellen.
