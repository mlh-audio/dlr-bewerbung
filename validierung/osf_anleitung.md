# OSF: Präregistrierung V2 hochladen (Klick-Anleitung)

**Erst ausführen, wenn `praeregistrierung_v2.md` nicht mehr „ENTWURF“ im Kopf trägt.** Die Präregistrierung lässt sich nach dem Absenden nicht mehr ändern, nur durch einen neuen Nachtrag ergänzen.

## 1 Vorbereiten (auf dem Mac, ca. 5 min)

1. Das PDF `validierung/praeregistrierung_v2_teil1.pdf` liegt fertig vor (aus `praeregistrierung_v2.md` erzeugt).
2. Hashwerte notieren: Sie stehen nach der Finalisierung in `validierung/praeregistrierung_v2_sha256.txt` (Hash des Textes, des Modellstands und der Bevölkerungsdateien).
3. **Nicht** hochladen: Agentendateien (`bevoelkerung/agenten/`), Campus-File, EMF-Punktliste, `validierung/.osf_token`.

## 2 Registrierung ohne Projekt starten (geht auch am Handy)

Seit 16.11.2026 legt OSF keine neuen Projekte mehr an („OSF is transitioning away from Projects“). Registrierungen laufen unverändert über **OSF Registries**, und zwar ohne Projekt ([COS: OSF is changing](https://www.cos.io/osf-changes); [OSF-Hilfe: Registration Files](https://help.osf.io/article/410-registration-files)).

1. https://osf.io/registries → **Add New** (bzw. „Add a Registration“).
2. Frage „Do you have content for registration in an existing OSF project?“ → **No**.
3. Vorlage wählen: **Simulation Studies Preregistration Template** (ADEMP-Vorlage nach Siepe et al.). Fehlt sie in der Liste, **Open-Ended Registration** nehmen. → **Create Draft**. Speicherort, falls gefragt: **Germany – Frankfurt**.
4. Titel: *Mehrtägiger Stromausfall im Winter: Trifft eine Krisenverkettung verletzliche Gruppen stärker – und schützt Vorsorge auch andere? Präregistrierung einer agentenbasierten Simulation für Sankt Augustin (Teil 1)*.
5. Dateien hängst du direkt im Entwurf an (Dateifeld der Vorlage): `praeregistrierung_v2_teil1.pdf`, `praeregistrierung_v2_sha256.txt`, dazu `validierung/muster.json` und `validierung/praeregistrierung_2026-12-17.md` (die eingefrorene V1-Fassung, auf die Abschnitt 12 verweist). Nach dem Absenden lassen sie sich nicht mehr ändern.

Alternative: `validierung/osf_hochladen.py` legt denselben Entwurf ohne Projekt per API an, lädt die Dateien hoch und füllt die Felder vor. „Register“ klickst du in jedem Fall selbst.

## 3 Felder ausfüllen

1. Die Felder der Simulationsvorlage folgen ADEMP. Einfach je Feld den passenden Abschnitt einfügen:

| Feld der Vorlage (sinngemäß) | Abschnitt aus `praeregistrierung_v2.md` |
|---|---|
| Titel, Beschreibung | Kopf und Abschnitt 1 (Ziele) |
| Aims | 1 |
| Data-generating mechanism | 2 und 3 (Modell, Bevölkerung, Seeds, Offenlegung; Faktoren von Design A) |
| Estimands / Targets | 5 (Gruppen und Maße) und 6.1 |
| Hypothesen | 6.2–6.4 und 7.4 (Modul B) |
| Methods | 4 (Vorprüfung), 7.1, 7.3, 7.5, 8 |
| Performance measures / Inferenzkriterien | 6.2 (Entscheidungsregeln), 7.1 (Intervalle, MCSE) |
| Number of repetitions / Laufzahl | 7.2 |
| Sonstiges | 9 (POM-Nachtrag), 10 (Grenzen), 11 (was in Teil 2 kommt), 12 (Abweichungen), 13 (Quellen) |

   Bei **Open-Ended Registration** gibt es nur ein Textfeld: dort Abschnitt 1 einfügen und schreiben „Vollständiger Plan im angehängten PDF praeregistrierung_v2_teil1.pdf (SHA-256 siehe praeregistrierung_v2_sha256.txt)“.
2. Wo die Vorlage Dateien anhängen lässt: das PDF und die Hashdatei hochladen.
3. Mitwirkende: nur du. Lizenz: **CC BY 4.0**.

## 4 Embargo wählen und absenden

1. Am Ende **Review** → **Register**.
2. Frage „Make registration public immediately or enter embargo“: **Enter registration into embargo**.
3. Enddatum vorschlagen: **30.06.2027**. OSF erlaubt bis zu 4 Jahre. Du kannst das Embargo jederzeit früher aufheben (z. B. für das Bewerbungsgespräch), aber nicht verlängern, ohne dass es sichtbar wird.
4. Nach dem Absenden schickt OSF eine Mail an die Admins. Eine Registrierung mit Embargo braucht die Bestätigung aller Admins; ohne Antwort gilt sie nach 48 h als bestätigt (laut OSF-Hilfe, zu prüfen). Du bist einziger Admin: Link in der Mail anklicken.
5. Danach hat die Registrierung einen festen Zeitstempel und einen Link. Den Link (nicht die Dateien) bitte im Chat schicken. Ich trage ihn in `report/validierung.md` ein und lege Teil 2 als Nachtrag („Update“) auf dieselbe Registrierung.

## 5 Warum Embargo?

Die Präregistrierung beweist mit dem Zeitstempel, dass Hypothesen, Maße und Regeln vor den Läufen feststanden. Das Embargo hält den Plan privat, bis du ihn zeigen willst. Für die Glaubwürdigkeit zählt der Zeitstempel, nicht der Tag der Veröffentlichung.

## 6 Token

`validierung/.osf_token` liegt nur auf dem Mac (Rechte 600, gitignored). Für den Upload per Hand wird es nicht gebraucht. Wenn alles hochgeladen ist, kannst du es unter OSF → **Settings → Personal access tokens** widerrufen.

Quelle zur Vorlage: COS-Blog „Introducing the Simulation Studies Preregistration Template“ (https://www.cos.io/blog/introducing-the-simulation-studies-preregistration-template). Feldnamen in OSF können leicht abweichen.
