"""
ST. AUGUSTIN – SCHRITT 4: Abbildungen für Folien und README
============================================================

  ergebnisse/F1_luftlinie_vs_strassennetz.png
      Für jede bewohnte 100-m-Zelle: Entfernung zur nächsten Apotheke/Arztpraxis
      (a) in Luftlinie, (b) als Fußweg über das OSM-Wegenetz, (c) Umwegfaktor = (b)/(a).
      Man sieht, wo Sieg, Bahn und A 560 Ortsteile trennen.

  ergebnisse/F2_szenarien.png
      Seit Nachtrag 10: alle Szenarien S1–S10 mit der synthetischen Bevölkerung (56.060 Menschen).
      Links Versorgungsmaße (Versorgungsgrad, ≥ 12 h ohne Essen/Wasser), rechts die Wartezeit
      je Einwohner an überlasteten Orten (trennscharf; die Zahl überlasteter Orte ist in allen
      Szenarien 63 von 78 und steht nur als Text daneben). Die frühere Grafik F2_sensitivitaet.png (Pooling) liegt im Archiv.

Aufruf:  .venv/bin/python st_augustin/04_abbildungen.py   (nach 01, 01b und 02)
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ORDNER = Path(__file__).parent
DATEN, ERG = ORDNER / "daten", ORDNER / "ergebnisse"
ERG.mkdir(exist_ok=True)
HINWEIS = "Orte: © OpenStreetMap-Mitwirkende (ODbL) · Einwohner: Destatis, Zensus 2022"


def grundkarte(ax, geo):
    """Gemeindegrenze, Sieg, Bahn und große Straßen als Orientierung."""
    for ring in geo["grenze"]:
        r = np.array(ring)
        ax.plot(r[:, 0], r[:, 1], c="#6c4a8a", lw=1, ls="--")
    for w in geo["karte"]["fluss"]:
        w = np.array(w); ax.plot(w[:, 0], w[:, 1], c="#5b9bd5", lw=2.2)
    for b in geo["karte"]["bahn"]:
        b = np.array(b); ax.plot(b[:, 0], b[:, 1], c="#555", lw=0.8, ls=(0, (3, 2)))
    for s in geo["karte"]["strasse"][0]:
        s = np.array(s); ax.plot(s[:, 0], s[:, 1], c="#d08a1e", lw=1.6)
    x0, y0, x1, y1 = (min(p[0] for r in geo["grenze"] for p in r), min(p[1] for r in geo["grenze"] for p in r),
                      max(p[0] for r in geo["grenze"] for p in r), max(p[1] for r in geo["grenze"] for p in r))
    ax.set_xlim(x0 - 300, x1 + 300); ax.set_ylim(y0 - 300, y1 + 300)
    ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])


def bild_wege(geo, wege):
    einr = geo["einrichtungen"]
    js = [j for j, e in enumerate(einr) if e["service"] == "apotheke_arzt"]
    luft = np.array(wege["luftlinie"])[:, js].min(1)
    fuss = np.array(wege["fuss"])[:, js].min(1)
    # Unter 200 m Luftlinie ist der Faktor wenig aussagekräftig (kurze Strecke, Andocken ans Netz)
    umweg = fuss / np.maximum(luft, 200)
    xy = np.array([[x, y] for x, y, _ in geo["zellen"]])
    fig, axs = plt.subplots(1, 3, figsize=(16, 5.6))
    vmax = np.quantile(fuss, 0.98)
    for ax, wert, titel, cmap, vm in (
            (axs[0], luft, "a) Luftlinie zur nächsten Apotheke/Praxis", "viridis_r", (0, vmax)),
            (axs[1], fuss, "b) Fußweg über das OSM-Wegenetz", "viridis_r", (0, vmax)),
            (axs[2], umweg, "c) Umwegfaktor = Fußweg / Luftlinie", "magma_r", (1, 2.5))):
        grundkarte(ax, geo)
        sc = ax.scatter(xy[:, 0], xy[:, 1], c=wert, s=7, marker="s", cmap=cmap, vmin=vm[0], vmax=vm[1], zorder=3)
        ax.scatter([einr[j]["x"] for j in js], [einr[j]["y"] for j in js], marker="P", c="#b91c1c",
                   s=30, edgecolor="white", lw=0.6, zorder=4)
        plt.colorbar(sc, ax=ax, shrink=0.75, label="Meter" if ax is not axs[2] else "Faktor")
        ax.set_title(titel, fontsize=11)
    fig.suptitle("Sankt Augustin: Wie weit ist es wirklich? (blau = Sieg, gestrichelt = Bahn, orange = Autobahn)",
                 fontsize=12)
    fig.text(0.01, 0.01, HINWEIS + f" · Median Umwegfaktor {np.median(umweg):.2f}, "
             f"Zellen mit Faktor > 1,5: {np.mean(umweg > 1.5):.0%}", fontsize=8, color="#555")
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    fig.savefig(ERG / "F1_luftlinie_vs_strassennetz.png", dpi=150)
    plt.close(fig)
    print(f"  F1: Umwegfaktor Median {np.median(umweg):.2f}, > 1,5 in {np.mean(umweg > 1.5):.0%} der Zellen")


def bild_szenarien():
    datei = ERG / "szenarien_monte_carlo.csv"
    if not datei.exists():
        print("  F2 übersprungen: erst 02_simulation_raeumlich.py laufen lassen")
        return
    m = pd.read_csv(datei)
    if "versorgungsgrad_mittel" not in m:
        print("  F2 übersprungen: szenarien_monte_carlo.csv ist noch im alten Format")
        return
    y = np.arange(len(m))[::-1]
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.8), sharey=True)
    axs[0].barh(y + 0.2, m.versorgungsgrad_mittel * 100, 0.4, color="tab:green", label="Versorgungsgrad Ø")
    axs[0].barh(y - 0.2, m.je_luecke_lang * 100, 0.4, color="tab:red", label="≥ 12 h ohne Essen/Wasser")
    axs[0].set_yticks(y, m.szenario)
    axs[0].set_xlabel("% der Bevölkerung"); axs[0].set_xlim(0, 100)
    axs[0].legend(fontsize=9, loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=2); axs[0].grid(alpha=.3, axis="x")
    axs[0].set_title("Versorgung (Mittel aus den Läufen)")
    axs[1].barh(y, m.wartestunden_ueberlastet, 0.6, color="tab:orange")
    for yy, w, o, p in zip(y, m.wartestunden_ueberlastet, m.orte_ueberlastet, m.p_kippt):
        axs[1].text(w + 0.2, yy, f"{o:.0f} Orte überlastet · Leuchttürme kippen {p:.0%}",
                    va="center", fontsize=7.5, color="#333")
    axs[1].set_xlabel("Stunden je Einwohner in Schlangen an überlasteten Orten (72 h)")
    axs[1].set_xlim(0, m.wartestunden_ueberlastet.max() * 1.9); axs[1].grid(alpha=.3, axis="x")
    axs[1].set_title("Wo es sich staut")
    fig.suptitle("Sankt Augustin, 72 h Stromausfall, synthetische Bevölkerung · Simulierte Daten", fontsize=12)
    fig.tight_layout()
    fig.savefig(ERG / "F2_szenarien.png", dpi=150)
    plt.close(fig)
    print("  F2 gespeichert")


def main():
    geo = json.loads((DATEN / "geodaten.json").read_text())
    wege = json.loads((DATEN / "wege.json").read_text())
    bild_wege(geo, wege)
    bild_szenarien()


if __name__ == "__main__":
    main()
