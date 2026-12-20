"""
SCHRITT 4 + 5 – Simulieren, Kipppunkt suchen, Maßnahmen vergleichen
===================================================================

Erzeugt in ergebnisse/:
  02_verlauf.png        – Anteil der Bevölkerung, die losgegangen ist (Mittel ± Streuung)
  03_nachfrage.png      – Nachfrage pro Stunde an jedem Service vs. Kapazität
  04_kipppunkt.png      – Sensitivitätsanalyse: sozialer Einfluss -> Kipppunkt
  05_massnahmen.png     – Was bringt eine frühere Warnung? Was ändert die Absichtskorrektur?
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from abm import STANDARD_SZENARIO, lade, monte_carlo, services_mit_kapazitaet
import sys
# Seit Nachtrag 11: Standard = synthetische Bevölkerung von Sankt Augustin (56.060 Agenten,
# Replikate als zusätzliche Streuquelle); "--gitter" rechnet wie früher auf 2.500 Agenten.
import abm as _abm
if "--gitter" not in sys.argv:
    _abm.bevoelkerung_aktivieren(True)

ERG = Path(__file__).parent / "ergebnisse"
ERG.mkdir(exist_ok=True)
param, personen = lade()

print("R0 Grundszenario (daten/szenario.json): 72 h Stromausfall, Warnung nach 3 h, 30 Läufe ...")
mc = monte_carlo(param, personen, laeufe=30)
agg = mc.groupby("stunde")

# Verlauf
fig, ax = plt.subplots(figsize=(7, 4.5))
m, lo, hi = agg.anteil_los.mean(), agg.anteil_los.quantile(.05), agg.anteil_los.quantile(.95)
ax.fill_between(m.index, lo * 100, hi * 100, alpha=.25, label="90 % der Läufe")
ax.plot(m.index, m * 100, lw=2, label="Mittelwert")
ax.axvline(STANDARD_SZENARIO["warnung_ab"], ls="--", c="grey")
ax.text(STANDARD_SZENARIO["warnung_ab"] + 1, 0.9, "Warnung", color="grey", transform=ax.get_xaxis_transform())
ax.set(xlabel="Stunden seit Stromausfall", ylabel="Bevölkerung losgegangen (%)",
       title="Agentenbasiertes Modell: Reaktion der Bevölkerung")
ax.legend(); ax.grid(alpha=.3); fig.tight_layout(); fig.savefig(ERG / "02_verlauf.png", dpi=150)

# Nachfrage vs. Kapazität
fig, axs = plt.subplots(2, 2, figsize=(10, 6.5), sharex=True)
for ax, a in zip(axs.ravel(), services_mit_kapazitaet(param)):   # 4 Services mit Kapazität
    ax.plot(agg[f"nachfrage_{a}"].mean(), label="Nachfrage")
    ax.plot(agg[f"schlange_{a}"].mean(), label="davon abgewiesen / Schlange")
    # Seit Nachtrag 9: tatsächliche Kapazität je Stunde (Notstrom, Diesel, Öffnungszeiten,
    # Verstärkung nach der Warnung) statt der Normal-Kapazität
    ax.plot(agg[f"kapazitaet_eff_{a}"].mean(), c="red", ls="--", label="Kapazität (im Ausfall)")
    ax.set_title(a.replace("_", " / ")); ax.grid(alpha=.3)
axs[0, 0].legend(fontsize=8)
for ax in axs[1]:
    ax.set_xlabel("Stunde")
fig.suptitle("Wo entstehen Engpässe?"); fig.tight_layout(); fig.savefig(ERG / "03_nachfrage.png", dpi=150)

# Sensitivitätsanalyse sozialer Einfluss -> Kipppunkt
print("Sensitivitätsanalyse: sozialer Einfluss von 0 bis 5-fach ...")
KIPP_STUNDE = 18
faktoren = np.round(np.arange(0, 5.01, 0.25), 3)
ergebnis = []
for f in faktoren:
    r = monte_carlo(param, personen, {"sozial_faktor": f}, laeufe=15)
    wert = r[r.stunde == KIPP_STUNDE].anteil_los
    ergebnis.append((f, wert.mean(), wert.quantile(.05), wert.quantile(.95)))
ergebnis = np.array(ergebnis)
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.fill_between(ergebnis[:, 0], ergebnis[:, 2] * 100, ergebnis[:, 3] * 100, alpha=.25)
ax.plot(ergebnis[:, 0], ergebnis[:, 1] * 100, marker="o")
ax.axvline(1, ls="--", c="grey")
ax.text(1.05, 0.05, "geschätzter Wert", color="grey", transform=ax.get_xaxis_transform())
ax.set(xlabel="Stärke des sozialen Einflusses (× geschätztes β_nachbarn)",
       ylabel=f"nach {KIPP_STUNDE} h losgegangen (%)", title="Soziale Ansteckung: ab wann kippt es?")
ax.grid(alpha=.3); fig.tight_layout(); fig.savefig(ERG / "04_kipppunkt.png", dpi=150)

# Maßnahmen / Annahmen vergleichen
print("Szenarien vergleichen ...")
szenarien = {
    "R0 Grundszenario (Warnung nach 3 h)": {},
    "B2 Späte Warnung (nach 12 h)": {"warnung_ab": 12},
    "Keine Warnung": {"warnung_ab": None},
    "Nur Survey-Absichten (ohne Game-Korrektur)": {"absicht_korrektur": False},
}
fig, ax = plt.subplots(figsize=(7, 4.5))
for name, sz in szenarien.items():
    r = monte_carlo(param, personen, sz, laeufe=20).groupby("stunde").anteil_los.mean()
    ax.plot(r.index, r * 100, lw=2, label=name)
ax.set(xlabel="Stunden seit Stromausfall", ylabel="Bevölkerung losgegangen (%)",
       title="Szenarien im Vergleich")
ax.legend(fontsize=8); ax.grid(alpha=.3); fig.tight_layout(); fig.savefig(ERG / "05_massnahmen.png", dpi=150)

print("\nKernergebnisse (Standard-Szenario):")
for h in (6, 12, 24, 48, 72):
    print(f"   nach {h:2d} h: {agg.anteil_los.mean()[h]:.0%} der Bevölkerung losgegangen")
for a in services_mit_kapazitaet(param):
    s = agg[f"schlange_{a}"].mean()
    print(f"   {a:18s}: größte Schlange {s.max():5.0f} Personen (Stunde {s.idxmax()})")
print(f"   Gebiet verlassen: nach 72 h {agg.anteil_abgereist.mean().iloc[-1]:.1%} abgereist, "
      f"höchstens {agg.abreisen.mean().max():.1f} Abreisen pro Stunde (Verkehr)")
print("\nGrafiken in", ERG)
