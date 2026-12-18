"""
BEVÖLKERUNG – SCHRITT 4: Validierung der synthetischen Bevölkerung
==================================================================

Frage: Wie gut gibt die synthetische Bevölkerung den Zensus 2022 wieder – und zwar
  (a) bei den Rändern, die wir in der IPU benutzt haben („gefittet“: das ist eher eine
      Funktionsprüfung, weil IPU genau darauf optimiert), und
  (b) bei Zensus-Tabellen, die die Synthese NIE gesehen hat („zurückgehalten“, held-out).
      Nur (b) ist ein echter Test: Hier zeigt sich, ob die gemeinsame Struktur aus dem Seed
      (wer lebt mit wem, welcher Familienstand in welchem Alter) zu Sankt Augustin passt.

Wir vergleichen ZWEI Seeds:
  * Campus-File  – echte Haushalte aus dem Mikrozensus 2010 (Westdeutschland)
  * Ersatz-Seed  – regelbasierte Haushalte nach eigenen Annahmen (02 … Weg B)
Beide laufen durch dieselbe IPU mit denselben Rändern (03 bzw. 03 --seed ersatz).
Erwartung: Bei den gefitteten Rändern sind beide gleich gut; bei den zurückgehaltenen
(Familienstand, Lebensform) sollte das Campus-File deutlich besser sein.

Gütemaß: SRMSE (standardisierter RMSE, ipu.srmse) = RMSE / Mittelwert der Zensuswerte.
Drei Ebenen:
  Stadt  – Verteilung über alle Zellen summiert (z. B. Anteile der Familienstände)
  Zone   – je Synthesezone (1 km, kleine zusammengelegt; 23 Zonen)
  Zelle  – je 100-m-Gitterzelle (1.254 Zellen; hier wirkt auch die Zellverteilung)
Geheimhaltung: Zensuswerte „–“ (bei uns NaN) bedeuten laut Zensus „genau null oder auf null
geändert“.  Wir behandeln sie in einer Zelle als 0, aber nur, wenn die Zeile „Insgesamt“
der Tabelle bekannt ist; Zellen ohne Insgesamt bleiben draußen.  Auf Stadt- und Zonenebene
vergleichen wir VERTEILUNGEN: Zensus wird auf die synthetische Summe derselben Zellen skaliert
(die Cell-Key-Methode verändert die Summen leicht).
Mittelwert-Tabellen (Durchschnittsalter, Anteil ab 65, Anteil unter 18, durchschnittliche
Haushaltsgröße) vergleichen wir nur auf Zellebene; SRMSE = RMSE / Mittel der Zensuswerte.

Ausgabe
  daten/validierung.csv          ein SRMSE je Seed × Replikat × Tabelle × Ebene
  daten/validierung_tabelle.csv  Mittel und Streuung (SD) über die Replikate
  daten/validierung_anteile.csv  Stadtebene: Anteile Zensus vs. Campus vs. Ersatz
  daten/validierung_paare.csv    Zusatz ohne Zensusvergleich: Altersabstand in Paaren u. a.
  ergebnisse/validierung_srmse.png, ergebnisse/validierung_anteile.png

Aufruf:  .venv/bin/python bevoelkerung/04_validierung.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import ipu

ORDNER = Path(__file__).resolve().parent
DATEN = ORDNER / "daten"
AGENTEN = ORDNER / "agenten"
ERG = ORDNER / "ergebnisse"
ERG.mkdir(exist_ok=True)

# ---------------------------------------------------------------------------
# Tabellen-Definitionen:  name -> (Zensus-Präfix, Zensus-Spalten, Funktion für synth. Kategorie,
#                                   Einheit, Rolle)
# Jede Funktion bekommt die Personentabelle und liefert je Person die Kategorie (0 … K-1)
# oder -1 (zählt nicht).  Einheit „haushalt“: nur die Bezugsperson zählt (= ein Haushalt).
# ---------------------------------------------------------------------------
def _alter10(p):
    return np.minimum(p.alter // 10, 8)


def _alter5(p):
    return np.digitize(p.alter, [18, 30, 50, 65])          # <18, 18–29, 30–49, 50–64, 65+


def _hhgr(p):
    return np.where(p.gu == 1, -1, np.minimum(p.hh_groesse, 6) - 1)


def _hhtyp(p):
    return np.where(p.gu == 1, -1, p.hh_typ - 1)


def _senior(p):
    return np.where(p.gu == 1, -1, p.senior - 1)


def _famstand(p):
    # 1 ledig, 2 verh., 3 verw., 4 gesch., 5/6 eingetragene Lebenspartnerschaft (bestehend
    # bzw. beendet) -> 5 Klassen; beendete LP zählen wir zu „eingetr. LP“ (sehr selten)
    return np.minimum(p.familienstand, 5) - 1


def _lebensform(p):
    # 1 Einpers., 2 Ehepaar, 3 NEL inkl. eingetr. LP, 4 Mutter allein, 5 Vater allein, 6 Mehrpers.
    return np.where(p.gu == 1, -1, p.lebensform - 1)


TABELLEN = {
    # gefittet (in der IPU benutzt)
    "Alter 10er": ("alter10", ["Unter10", "a10bis19", "a20bis29", "a30bis39", "a40bis49", "a50bis59",
                               "a60bis69", "a70bis79", "a80undaelter"], _alter10, "person", "gefittet"),
    "Haushaltsgröße": ("hhgr", ["1_Person", "2_Personen", "3_Personen", "4_Personen", "5_Personen",
                                "6_Personen_und_mehr"], _hhgr, "haushalt", "gefittet"),
    "Haushaltstyp": ("hhtyp", ["EinpersHH_SingleHH", "Paare_ohneKind", "Paare_mitKind", "Alleinerziehende",
                               "MehrpersHHohneKernfam"], _hhtyp, "haushalt", "gefittet"),
    "Seniorenstatus": ("senior", ["HH_nurSenioren", "HH_mitSenioren", "HH_ohneSenioren"], _senior,
                       "haushalt", "gefittet"),
    # zurückgehalten (nie in der IPU)
    "Alter 5 Klassen": ("alter5", ["Unter18", "a18bis29", "a30bis49", "a50bis64", "a65undaelter"], _alter5,
                        "person", "zurückgehalten"),
    "Familienstand": ("famstand", ["Ledig", "Verheiratet", "Verwitwet", "Geschieden",
                                   ["EingetrLebenspartnerschaft", "EingetrLebenspartVerstorben",
                                    "EingetrLebenspartAufgehoben"]], _famstand, "person", "zurückgehalten"),
    "Lebensform": ("lebensform", ["EinpersHH_SingleHH", "Ehepaare", ["EingetrLebensp", "NichtehelLebensg"],
                                  "AlleinerzMuetter", "AlleinerzVaeter", "MehrpersHHohneKernfam"], _lebensform,
                   "haushalt", "zurückgehalten"),
}
KLASSEN_NAMEN = {
    "Familienstand": ["ledig", "verheiratet", "verwitwet", "geschieden", "eingetr. LP"],
    "Lebensform": ["allein", "Ehepaar", "nichtehel./eingetr. LP", "Mutter allein", "Vater allein",
                   "Mehrpers. o. Kernfam."],
}
# Mittelwert-Tabellen (nur Zellebene, alle zurückgehalten)
MITTEL = {
    "Durchschnittsalter": "dalter_Durchschnittsalter",
    "Anteil ab 65": "ab65_AnteilUeber65",
    "Anteil unter 18": "unter18_AnteilUnter18",
    "Durchschn. Haushaltsgröße": "dhhgr_DurchschnHHGroesse",
}


def zensus_matrix(z, praefix, spalten):
    """Zensus-Zählungen je Zelle (Z × K); Zeilen ohne „Insgesamt“ -> NaN, sonst NaN -> 0."""
    teile = []
    for s in spalten:
        namen = s if isinstance(s, list) else [s]
        cols = [f"{praefix}_{n}" for n in namen if f"{praefix}_{n}" in z]
        teile.append(z[cols].fillna(0).sum(1).to_numpy(float))
    M = np.column_stack(teile)
    ins = [c for c in z.columns if c.startswith(f"{praefix}_Insgesamt")]
    bekannt = z[ins[0]].notna().to_numpy() if ins else np.ones(len(z), bool)
    M[~bekannt] = np.nan
    return M


def synth_matrix(p, funktion, einheit, n_zellen, K):
    """Synthetische Zählungen je Zelle (Z × K)."""
    q = p if einheit == "person" else p[p.haushaltsvertretung == 1]
    k = np.asarray(funktion(q))
    ok = k >= 0
    M = np.zeros((n_zellen, K))
    np.add.at(M, (q.zellindex.to_numpy()[ok], k[ok]), 1)
    return M


def vergleich(zm, sm, gruppe):
    """SRMSE auf Ebene 'gruppe' (Array Zelle -> Gruppe), Zensus auf synth. Summe skaliert."""
    ok = ~np.isnan(zm[:, 0])
    g = gruppe[ok]
    ids = np.unique(g)
    Zg = np.array([zm[ok][g == i].sum(0) for i in ids])
    Sg = np.array([sm[ok][g == i].sum(0) for i in ids])
    faktor = Sg.sum(1, keepdims=True) / np.maximum(Zg.sum(1, keepdims=True), 1e-9)
    return ipu.srmse(Sg, Zg * faktor)


def zellmittel(p, z):
    """Zellwerte der Mittelwert-Tabellen aus der synthetischen Bevölkerung."""
    Z = len(z)
    n = np.bincount(p.zellindex, minlength=Z).astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        dalter = np.bincount(p.zellindex, weights=p.alter, minlength=Z) / n
        ab65 = np.bincount(p.zellindex, weights=(p.alter >= 65), minlength=Z) / n * 100
        u18 = np.bincount(p.zellindex, weights=(p.alter < 18), minlength=Z) / n * 100
        priv = p[p.gu == 0]
        hh = priv[priv.haushaltsvertretung == 1]
        dgr = (np.bincount(priv.zellindex, minlength=Z) / np.bincount(hh.zellindex, minlength=Z))
    return {"Durchschnittsalter": dalter, "Anteil ab 65": ab65, "Anteil unter 18": u18,
            "Durchschn. Haushaltsgröße": dgr}


def paar_kennzahlen(p):
    """Zusatz (kein Zensusvergleich möglich): Struktur, die NUR aus dem Seed kommt."""
    ref = p[p.rolle == 1].set_index("haushalt_id")
    par = p[p.rolle == 2].drop_duplicates("haushalt_id").set_index("haushalt_id")
    gem = ref.join(par, rsuffix="_p", how="inner")
    m = gem.geschlecht != gem.geschlecht_p
    mann = np.where(gem.geschlecht[m] == 1, gem.alter[m], gem.alter_p[m])
    frau = np.where(gem.geschlecht[m] == 1, gem.alter_p[m], gem.alter[m])
    alt = p[p.alter >= 80]
    return {"Altersabstand Mann − Frau (Jahre, Mittel)": float(np.mean(mann - frau)),
            "Paare mit > 10 Jahren Abstand (%)": float(np.mean(np.abs(mann - frau) > 10) * 100),
            "Frauenanteil ab 80 (%)": float((alt.geschlecht == 2).mean() * 100),
            "Verwitwet unter Frauen ab 75 (%)": float((p[(p.alter >= 75) & (p.geschlecht == 2)].familienstand == 3)
                                                      .mean() * 100)}


def main():
    z = pd.read_csv(DATEN / "zellen_zonen.csv")
    Z = len(z)
    ebenen = {"Stadt": np.zeros(Z, int), "Zone": z.zone.to_numpy(), "Zelle": np.arange(Z)}
    zensus = {name: zensus_matrix(z, t[0], t[1]) for name, t in TABELLEN.items()}
    zeilen, anteile, paare = [], [], []
    seeds = [("Campus-File", ""), ("Ersatz-Seed", "ersatz_")]
    for seed_name, vor in seeds:
        dateien = sorted(AGENTEN.glob(f"{vor}bevoelkerung_r*.csv.gz"))
        if vor == "":
            dateien = [d for d in dateien if not d.name.startswith("ersatz_")]
        if not dateien:
            print(f"  {seed_name}: keine Replikate gefunden – übersprungen")
            continue
        print(f"{seed_name}: {len(dateien)} Replikate")
        for datei in dateien:
            r = int(datei.name.split("_r")[-1][:2])
            p = pd.read_csv(datei, usecols=["haushalt_id", "zellindex", "alter", "geschlecht", "rolle",
                                            "familienstand", "hh_groesse", "hh_typ", "senior", "gu",
                                            "lebensform", "haushaltsvertretung", "seed_quelle"])
            for name, (praefix, spalten, f, einheit, rolle) in TABELLEN.items():
                sm = synth_matrix(p, f, einheit, Z, len(spalten))
                for ebene, gruppe in ebenen.items():
                    zeilen.append(dict(seed=seed_name, replikat=r, tabelle=name, rolle=rolle, ebene=ebene,
                                       srmse=vergleich(zensus[name], sm, gruppe)))
                if r == 1 and name in KLASSEN_NAMEN:
                    zm = zensus[name]
                    ok = ~np.isnan(zm[:, 0])
                    zs, ss = zm[ok].sum(0), sm[ok].sum(0)
                    for k, kl in enumerate(KLASSEN_NAMEN[name]):
                        anteile.append(dict(tabelle=name, klasse=kl, seed=seed_name,
                                            synth_prozent=ss[k] / ss.sum() * 100,
                                            zensus_prozent=zs[k] / zs.sum() * 100))
            mittel = zellmittel(p, z)
            for name, spalte in MITTEL.items():
                zw = z[spalte].to_numpy(float)
                zeilen.append(dict(seed=seed_name, replikat=r, tabelle=name, rolle="zurückgehalten",
                                   ebene="Zelle", srmse=ipu.srmse(mittel[name], zw)))
            k = paar_kennzahlen(p)
            k.update(seed=seed_name, replikat=r)
            paare.append(k)
    v = pd.DataFrame(zeilen)
    v.to_csv(DATEN / "validierung.csv", index=False)
    tab = (v.groupby(["rolle", "tabelle", "ebene", "seed"]).srmse.agg(["mean", "std"]).round(4)
           .unstack("seed"))
    tab.columns = [f"{s}_{m}" for m, s in tab.columns]
    tab = tab.reset_index()
    tab.to_csv(DATEN / "validierung_tabelle.csv", index=False)
    pd.DataFrame(anteile).round(2).to_csv(DATEN / "validierung_anteile.csv", index=False)
    pa = pd.DataFrame(paare).groupby("seed").mean(numeric_only=True).drop(columns="replikat").T.round(2)
    pa.to_csv(DATEN / "validierung_paare.csv")
    pd.set_option("display.width", 200)
    print("\nSRMSE (Mittel über Replikate; SD in validierung_tabelle.csv):")
    print(v.groupby(["rolle", "tabelle", "ebene", "seed"]).srmse.mean().unstack("seed").round(3))
    print("\nZusatz (nur Seed-Struktur, kein Zensusvergleich):\n", pa)
    abbildungen(v, pd.DataFrame(anteile))


# ---------------------------------------------------------------------------
# Abbildungen (Farben: Referenzpalette des dataviz-Skills; Zensus neutral grau)
# ---------------------------------------------------------------------------
FARBE = {"Campus-File": "#257de0", "Ersatz-Seed": "#f47230", "Zensus 2022": "#8c8c8c"}
TEXT, TEXT2 = "#191919", "#666666"


def _achsen(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#cccccc")
    ax.tick_params(colors=TEXT2, labelsize=9)
    ax.grid(axis="x", color="#eeeeee", lw=0.8)
    ax.set_axisbelow(True)


def abbildungen(v, anteile):
    # 1) SRMSE je Tabelle auf Zellebene (Punktdiagramm, Fehlerbalken = Spannweite der Replikate)
    zelle = v[v.ebene == "Zelle"]
    reihen = (zelle.groupby(["rolle", "tabelle"]).srmse.mean().reset_index()
              .sort_values(["rolle", "srmse"], ascending=[True, False]))
    namen = reihen.tabelle.tolist()
    fig, ax = plt.subplots(figsize=(8, 5.2))
    for i, (seed, dy) in enumerate((("Campus-File", -0.15), ("Ersatz-Seed", 0.15))):
        s = zelle[zelle.seed == seed].groupby("tabelle").srmse
        if s.ngroups == 0:
            continue
        mw, lo, hi = s.mean(), s.min(), s.max()
        y = np.arange(len(namen)) + dy
        ax.hlines(y, lo.reindex(namen), hi.reindex(namen), color=FARBE[seed], lw=2)
        ax.plot(mw.reindex(namen), y, "o", ms=7, color=FARBE[seed], mec="white", mew=1.5, label=seed)
    ax.set_yticks(np.arange(len(namen)))
    ax.set_yticklabels([f"{n}  ({'gefittet' if r == 'gefittet' else 'held-out'})"
                        for n, r in zip(namen, reihen.rolle)], color=TEXT, fontsize=9)
    ax.invert_yaxis()
    ax.set_xlabel("SRMSE je 100-m-Zelle (0 = perfekt; Punkt = Mittel, Linie = Spanne der Replikate)",
                  color=TEXT2, fontsize=9)
    _achsen(ax)
    ax.legend(frameon=False, fontsize=9, loc="lower right")
    ax.set_title("Synthese vs. Zensus 2022 je 100-m-Zelle",
                 loc="left", color=TEXT, fontsize=11)
    fig.text(0.01, 0.01, "Simulierte Bevölkerung (IPU, 20 Replikate je Seed). Seed: Mikrozensus-Campus-File "
             "2010 bzw. regelbasierter Ersatz.", color=TEXT2, fontsize=7.5)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(ERG / "validierung_srmse.png", dpi=200)
    plt.close(fig)

    # 2) Stadtebene: Anteile Familienstand und Lebensform (held-out)
    if anteile.empty:
        return
    fig, achsen = plt.subplots(1, 2, figsize=(11, 4.6))
    for ax, tab in zip(achsen, ["Familienstand", "Lebensform"]):
        a = anteile[anteile.tabelle == tab]
        klassen = KLASSEN_NAMEN[tab]
        zens = a.groupby("klasse").zensus_prozent.first().reindex(klassen)
        serien = [("Zensus 2022", zens)] + [(s, a[a.seed == s].set_index("klasse").synth_prozent.reindex(klassen))
                                           for s in ("Campus-File", "Ersatz-Seed") if (a.seed == s).any()]
        h = 0.8 / len(serien)
        for j, (name, werte) in enumerate(serien):
            y = np.arange(len(klassen)) - 0.4 + h * (j + 0.5)
            ax.barh(y, werte, height=h - 0.04, color=FARBE[name], label=name)
            for yy, ww in zip(y, werte):
                ax.text(ww + 0.6, yy, f"{ww:.0f}", va="center", fontsize=7, color=TEXT2)
        ax.set_yticks(np.arange(len(klassen)))
        ax.set_yticklabels(klassen, fontsize=9, color=TEXT)
        ax.invert_yaxis()
        ax.set_xlabel("Anteil in % (Stadt gesamt)", color=TEXT2, fontsize=9)
        ax.set_title(f"{tab} (nicht gefittet)", loc="left", color=TEXT, fontsize=10)
        _achsen(ax)
    achsen[0].legend(frameon=False, fontsize=8, loc="lower right")
    fig.text(0.01, 0.01, "Simulierte Bevölkerung, Replikat 1. Familienstand: Personen; Lebensform: "
             "Privathaushalte. Zensus: Zellen mit bekannter Gesamtzahl.", color=TEXT2, fontsize=7.5)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(ERG / "validierung_anteile.png", dpi=200)
    plt.close(fig)
    print(f"Abbildungen: {ERG / 'validierung_srmse.png'}, {ERG / 'validierung_anteile.png'}")


if __name__ == "__main__":
    main()
