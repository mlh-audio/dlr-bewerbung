# Fremdbibliotheken (lokal mitgeliefert)

Damit die Website beim Aufruf keine Dateien von fremden Servern (CDNs) lädt, liegen die beiden
Diagramm-Bibliotheken hier als Kopie. Herkunft: npm-Registry, unverändert.

| Datei | Paket | Version | Lizenz |
|---|---|---|---|
| `d3.min.js` | d3 | 7.9.2 | ISC (`LICENSE-d3.txt`) |
| `plot.umd.min.js` | @observablehq/plot | 0.6.19 | ISC (`LICENSE-plot.txt`) |

Aktualisieren: `npm pack d3@7 @observablehq/plot@0.6`, Dateien aus `package/dist/` hierher kopieren,
Version oben eintragen.
