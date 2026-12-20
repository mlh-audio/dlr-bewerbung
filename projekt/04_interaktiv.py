"""
Zum Ausprobieren: Schieberegler für die wichtigsten Stellschrauben.
Jede Änderung startet 5 neue Simulationsläufe.

Starten:  .venv/bin/python 04_interaktiv.py
"""
import matplotlib.pyplot as plt
from matplotlib.widgets import CheckButtons, Slider

from abm import STANDARD_SZENARIO, lade, monte_carlo, services_mit_kapazitaet

param, personen = lade()
AKT = services_mit_kapazitaet(param)   # nur Ziele mit Schlange

fig = plt.figure(figsize=(11, 7.5))
ax_verlauf = fig.add_axes([0.07, 0.42, 0.40, 0.50])
ax_nachfrage = fig.add_axes([0.56, 0.42, 0.40, 0.50])

regler = {
    "sozial_faktor": Slider(fig.add_axes([0.25, 0.28, 0.55, 0.03]), "Sozialer Einfluss (×β)", 0, 5, valinit=1, valstep=0.25),
    "warnung_ab": Slider(fig.add_axes([0.25, 0.23, 0.55, 0.03]), "Warnung ab Stunde (72 = keine)", 1, 72, valinit=12, valstep=1),
    "tanken": Slider(fig.add_axes([0.25, 0.18, 0.55, 0.03]), "Kapazität Tankstelle / h", 5, 60, valinit=STANDARD_SZENARIO["kapazitaet"]["tanken"], valstep=5),
    "apotheke_arzt": Slider(fig.add_axes([0.25, 0.13, 0.55, 0.03]), "Kapazität Apotheke/Arzt / h", 5, 40, valinit=STANDARD_SZENARIO["kapazitaet"]["apotheke_arzt"], valstep=5),
}
check = CheckButtons(fig.add_axes([0.25, 0.02, 0.35, 0.07]), ["Game-Korrektur (Verhalten statt Absicht)"], [True])


def neu(_=None):
    sz = {
        "sozial_faktor": regler["sozial_faktor"].val,
        "warnung_ab": None if regler["warnung_ab"].val >= 72 else int(regler["warnung_ab"].val),
        "absicht_korrektur": check.get_status()[0],
        "kapazitaet": {"tanken": int(regler["tanken"].val), "apotheke_arzt": int(regler["apotheke_arzt"].val)},
    }
    agg = monte_carlo(param, personen, sz, laeufe=5).groupby("stunde")
    ax_verlauf.clear(); ax_nachfrage.clear()
    m = agg.anteil_los.mean() * 100
    ax_verlauf.plot(m.index, m, lw=2)
    ax_verlauf.set(ylim=(0, 100), xlabel="Stunde", ylabel="losgegangen (%)",
                   title=f"Nach 24 h: {m[24]:.0f} %   ·   nach 48 h: {m[48]:.0f} %")
    for a in AKT:
        ax_nachfrage.plot(agg[f"schlange_{a}"].mean(), label=a.replace("_", "/"))
    ax_nachfrage.set(xlabel="Stunde", ylabel="Personen in der Schlange", title="Engpässe")
    ax_nachfrage.legend(fontsize=8)
    for ax in (ax_verlauf, ax_nachfrage):
        ax.grid(alpha=.3)
    fig.canvas.draw_idle()


for r in regler.values():
    r.on_changed(neu)
check.on_clicked(neu)
neu()
if __name__ == "__main__":
    plt.show()
