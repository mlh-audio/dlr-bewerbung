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

Paket 2a (V2, ab 19.12.2026) – weitere Teile, unten im Code:
  daten/validierung_pflege.csv, ergebnisse/validierung_pflege.png   Pflegequote vs. Destatis 2025
  daten/gruppen_groessen*.csv                                          Gruppen G1–G4, Mitte
  daten/masten_abm_vergleich.csv, daten/masten_abm_gruppen.csv         38 vs. 22 Masten im ABM
  daten/laufzeit_profil.csv                                            Lade-/Laufzeit je Schritt

Aufruf:  .venv/bin/python bevoelkerung/04_validierung.py                 # alles
         .venv/bin/python bevoelkerung/04_validierung.py --teil zensus   # nur der Zensusvergleich
         .venv/bin/python bevoelkerung/04_validierung.py --teil v2       # nur die V2-Teile
         (einzeln: --teil pflege | gruppen | masten | laufzeit; --laeufe N je Mast-Variante)
"""
import sys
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


# ===========================================================================
# Paket 2a (V2): Pflegequote, Gruppengrößen, Mast-Vergleich, Laufzeit-Profil
# ===========================================================================
# Diese Teile kamen am 19.12.2026 dazu.  Sie lesen die V2-Dateien (agenten/v2/, erzeugt von
# 06_merkmale_v2.py).  Aufruf einzeln mit --teil, damit nicht jedes Mal der ganze Zensusvergleich
# (oben, unverändert) neu läuft:
#   --teil zensus | pflege | gruppen | masten | laufzeit | v2 (= pflege, gruppen, masten, laufzeit) | alle
FARBE_PFLEGE = {"Destatis": "#8c8c8c", "Synthese": "#257de0"}
ALTERS_NAMEN = [f"{a}–{a + 4}" for a in range(0, 95, 5)] + ["95+"]


def _v2_dateien(seed="standard"):
    vor = "" if seed == "standard" else "ersatz_"
    d = sorted((AGENTEN / "v2").glob(f"{vor}bevoelkerung_r*.csv.gz"))
    return [x for x in d if seed != "standard" or not x.name.startswith("ersatz_")]


def pflege_soll(stat, ag, g, gu):
    """Zielwert der Zuweisung (Methode in 06_merkmale_v2.py) für eine Zelle Alter × Geschlecht × Wohnform:
    Privathaushalt p_privat; GU ab 65 die Annahme anteil_gu_ab65 (0,95); GU unter 65 wie privat."""
    import json
    a = json.loads((ORDNER / "merkmale_annahmen.json").read_text())["v2_pflegebedarf"]
    zeile = stat[(stat.geschlecht == {1: "m", 2: "w"}[g]) & (stat.alter_von == ag)].iloc[0]
    if gu == 1 and ag >= 65:
        return a["anteil_gu_ab65"]
    return min(1.0, zeile.p_privat * a["nrw_faktor"])


def teil_pflege(seeds=("standard", "ersatz")):
    """Pflegequote Synthese vs. Destatis 2025 je Alter (5er) × Geschlecht × Wohnform.

    Zwei Vergleiche:
      * Wohnform privat bzw. gu gegen den ZIELWERT der Zuweisung (Prüfung der Umsetzung).
        SE = Binomial-Standardfehler des Mittels über R Replikate: sqrt(p(1 − p) / n̄) / sqrt(R).
        Plan: |Abweichung| ≤ max(2 Pp, 3 SE).  Bei rund 150 Zellen je Lauf schlägt 3 SE aber schon
        durch Zufall gelegentlich an (P(|z| > 3) = 0,27 % je Zelle).  Darum zusätzlich die
        Bonferroni-Grenze z* = Φ⁻¹(1 − 0,025 / K) für K geprüfte Zellen (K ≈ 153 → z* ≈ 3,6):
        pruefen.py verlangt max(2 Pp, z* · SE) und listet Zellen zwischen 3 SE und z* · SE nur auf.
      * Wohnform „alle“ gegen die Pflegequote der Statistik (gesamt / Bevölkerung).  Das ist der
        eigentliche Außenvergleich: Er hängt zusätzlich davon ab, ob der GU-Anteil der Synthese
        zum Heimanteil passt.  Kein Prüfpunkt, nur berichtet.
    Ausgabe: daten/validierung_pflege.csv, ergebnisse/validierung_pflege.png"""
    import pflegestatistik
    stat = pflegestatistik.lade()
    zeilen = []
    for seed in seeds:
        dateien = _v2_dateien(seed)
        if not dateien:
            print(f"  Pflege: keine V2-Dateien für {seed} – übersprungen")
            continue
        for datei in dateien:
            r = int(datei.name.split("_r")[-1][:2])
            p = pd.read_csv(datei, usecols=["alter", "geschlecht", "gu", "pflegebedarf"])
            p["ag"] = np.minimum(p.alter // 5 * 5, 95)
            p["wohnform"] = np.where(p.gu == 1, "gu", "privat")
            for wf, teil in [("privat", p[p.gu == 0]), ("gu", p[p.gu == 1]), ("alle", p)]:
                agg = teil.groupby(["ag", "geschlecht"]).pflegebedarf.agg(["size", "mean"]).reset_index()
                for z in agg.itertuples():
                    zeilen.append(dict(seed=seed, replikat=r, wohnform=wf, alter_von=int(z.ag),
                                       geschlecht=int(z.geschlecht), n=int(z.size), quote=float(z.mean)))
    roh = pd.DataFrame(zeilen)
    if roh.empty:
        return None
    # Mittel und Spanne über die Replikate (fehlt eine Zelle in einem Replikat, zählt sie dort als n = 0)
    tab = (roh.groupby(["seed", "wohnform", "alter_von", "geschlecht"])
           .agg(replikate=("replikat", "nunique"), n_mittel=("n", "mean"), quote_mittel=("quote", "mean"),
                quote_min=("quote", "min"), quote_max=("quote", "max")).reset_index())
    soll, destatis = [], []
    for z in tab.itertuples():
        s = stat[(stat.geschlecht == {1: "m", 2: "w"}[z.geschlecht]) & (stat.alter_von == z.alter_von)].iloc[0]
        destatis.append(s.quote_prozent / 100)
        soll.append(np.nan if z.wohnform == "alle" else pflege_soll(stat, z.alter_von, z.geschlecht,
                                                                      int(z.wohnform == "gu")))
    tab["destatis_pflegequote"] = destatis
    tab["soll"] = soll
    ref = tab.soll.where(tab.wohnform != "alle", tab.destatis_pflegequote)
    tab["abweichung_pp"] = (tab.quote_mittel - ref) * 100
    tab["se_pp"] = np.sqrt(ref * (1 - ref) / tab.n_mittel.clip(lower=1)) / np.sqrt(tab.replikate) * 100
    from scipy.stats import norm
    k_zellen = int((tab.wohnform != "alle").sum())
    z_stern = float(norm.ppf(1 - 0.025 / k_zellen))           # Bonferroni, zweiseitig, α = 5 %
    tab["toleranz_pp"] = np.maximum(2.0, 3 * tab.se_pp)
    tab["toleranz_bonferroni_pp"] = np.maximum(2.0, z_stern * tab.se_pp)
    tab["im_rahmen"] = (tab.abweichung_pp.abs() <= tab.toleranz_pp) | (tab.wohnform == "alle")
    tab["im_rahmen_bonferroni"] = (tab.abweichung_pp.abs() <= tab.toleranz_bonferroni_pp) | (tab.wohnform == "alle")
    tab["alter"] = [ALTERS_NAMEN[a // 5] for a in tab.alter_von]
    tab = tab.round({"n_mittel": 1, "quote_mittel": 4, "quote_min": 4, "quote_max": 4, "destatis_pflegequote": 4,
                     "soll": 4, "abweichung_pp": 2, "se_pp": 2, "toleranz_pp": 2, "toleranz_bonferroni_pp": 2})
    tab.to_csv(DATEN / "validierung_pflege.csv", index=False)
    # Stadt gesamt: Synthese vs. Destatis, auf die Altersstruktur der Synthese standardisiert
    # (Destatis-Quote je Alter × Geschlecht mit den Personenzahlen der Synthese gewichtet)
    alle = tab[tab.wohnform == "alle"]
    for seed, t in alle.groupby("seed"):
        q_s = (t.quote_mittel * t.n_mittel).sum() / t.n_mittel.sum()
        q_d = (t.destatis_pflegequote * t.n_mittel).sum() / t.n_mittel.sum()
        print(f"  Pflege {seed}: Synthese {q_s:.2%} vs. Destatis-Quoten auf St.-Augustin-Altersstruktur {q_d:.2%}")
    kurz = tab[(tab.seed == "standard") & (tab.alter_von >= 60)]
    pd.set_option("display.width", 200)
    print(kurz.pivot_table(index=["alter", "alter_von"], columns=["wohnform", "geschlecht"], values="quote_mittel")
          .sort_index(level=1).droplevel(1).round(3))
    print(f"  Prüfpunkt (privat/gu, beide Seeds, K = {k_zellen}): {int((~tab.im_rahmen).sum())} Zellen außerhalb "
          f"max(2 Pp, 3 SE), {int((~tab.im_rahmen_bonferroni).sum())} außerhalb max(2 Pp, {z_stern:.2f} SE)")
    if (~tab.im_rahmen).any():
        print(tab[~tab.im_rahmen][["seed", "wohnform", "alter", "geschlecht", "n_mittel", "quote_mittel", "soll",
                                   "abweichung_pp", "se_pp"]].to_string(index=False))
    abbildung_pflege(tab[tab.seed == "standard"])
    return tab


def abbildung_pflege(tab):
    fig, achsen = plt.subplots(1, 2, figsize=(11, 4.4), sharey=True)
    for ax, (g, name) in zip(achsen, [(1, "Männer"), (2, "Frauen")]):
        x = np.arange(20)
        for wf, stil, beschr in [("alle", "-", "alle Wohnformen"), ("privat", "--", "Privathaushalte")]:
            t = tab[(tab.wohnform == wf) & (tab.geschlecht == g)].set_index("alter_von").reindex(range(0, 100, 5))
            ziel = t.destatis_pflegequote if wf == "alle" else t.soll
            ax.plot(x, ziel * 100, stil, color=FARBE_PFLEGE["Destatis"], lw=1.6,
                    label=f"Destatis 2025: {'Pflegequote' if wf == 'alle' else 'Zielwert zu Hause'} ({beschr})")
            ax.fill_between(x, t.quote_min * 100, t.quote_max * 100, color=FARBE_PFLEGE["Synthese"],
                            alpha=0.18 if wf == "alle" else 0.10, lw=0)
            ax.plot(x, t.quote_mittel * 100, stil, color=FARBE_PFLEGE["Synthese"], lw=2,
                    label=f"Synthese, Mittel und Spanne ({beschr})")
        ax.set_xticks(x[::2])
        ax.set_xticklabels(ALTERS_NAMEN[::2], fontsize=8, color=TEXT2, rotation=0)
        ax.set_title(name, loc="left", color=TEXT, fontsize=10)
        ax.set_xlabel("Altersgruppe", color=TEXT2, fontsize=9)
        _achsen(ax)
        ax.grid(axis="y", color="#eeeeee", lw=0.8)
    achsen[0].set_ylabel("Anteil mit Pflegebedarf (%)", color=TEXT2, fontsize=9)
    achsen[0].legend(frameon=False, fontsize=7.5, loc="upper left")
    fig.suptitle("Pflegebedarf: synthetische Bevölkerung vs. Pflegestatistik 2025", x=0.01, ha="left",
                 color=TEXT, fontsize=11)
    fig.text(0.01, 0.01, "Simulierte Bevölkerung (Campus-File-Seed, 20 Replikate). Quelle: Destatis, "
             "Pflegestatistik 2025, Tabelle 22421-b02 (dl-de/by-2-0); Bundeswerte.", color=TEXT2, fontsize=7.5)
    fig.tight_layout(rect=(0, 0.04, 1, 0.95))
    fig.savefig(ERG / "validierung_pflege.png", dpi=200)
    plt.close(fig)
    print(f"  Abbildung: {ERG / 'validierung_pflege.png'}")


def teil_gruppen(seeds=("standard", "ersatz")):
    """Gruppengrößen G1–G4 und Mitte je Replikat (bevoelkerung.gruppen) → daten/gruppen_groessen.csv
    (je Replikat) und daten/gruppen_groessen_tabelle.csv (Mittel, Min, Max über die Replikate)."""
    from bevoelkerung import gruppen
    zeilen = []
    for seed in seeds:
        for datei in _v2_dateien(seed):
            r = int(datei.name.split("_r")[-1][:2])
            p = pd.read_csv(datei, usecols=["haushalt_id", "alter", "hh_groesse", "gu", "pflegebedarf", "auto"])
            g = gruppen(p)
            z = {"seed": seed, "replikat": r, "personen": len(p)}
            z.update({k: int(v) for k, v in g.sum().items()})
            z["g1_und_g2"] = int((g.g1 & g.g2).sum())
            z["g1_inkl_gu_und_g2"] = int((g.g1_inkl_gu & g.g2).sum())
            zeilen.append(z)
    roh = pd.DataFrame(zeilen)
    if roh.empty:
        return None
    roh.to_csv(DATEN / "gruppen_groessen.csv", index=False)
    spalten = [c for c in roh.columns if c not in ("seed", "replikat")]
    tab = roh.groupby("seed")[spalten].agg(["mean", "min", "max"]).T.unstack(1)
    tab.columns = [f"{s}_{m}" for s, m in tab.columns]
    for s in seeds:
        if f"{s}_mean" in tab:
            tab[f"{s}_anteil_prozent"] = (tab[f"{s}_mean"] / roh[roh.seed == s].personen.mean() * 100).round(2)
    tab = tab.round(1)
    tab.index.name = "gruppe"
    tab.to_csv(DATEN / "gruppen_groessen_tabelle.csv")
    print("  Gruppengrößen (Personen; Mittel [Min; Max] über Replikate):")
    print(tab.round(1).to_string())
    return tab


def teil_masten(laeufe=5):
    """Mast-Sensitivität: 38 schematische Masten (V1) vs. 22 EMF-1-km-Masten, sonst alles V1-Standard.

    Je Variante `laeufe` ABM-Läufe mit dem UNVERÄNDERTEN abm.py, Szenario R0 aus daten/szenario.json:
    Lauf i nimmt Replikat i und seed = i (gepaart: dieselbe Bevölkerung und derselbe Zufallsstart in
    beiden Varianten; nur raum["mast"] und die Mastzahl unterscheiden sich).  Dritte Variante:
    emf_1km mit mast_redundanz = True (ein Modellmast fällt erst aus, wenn alle seine k Standorte
    ausfallen; Gewicht k aus masten.py).  Gruppen G1–G4 aus der V2-Datei (gepaart, lade_gruppen).
    Ausgabe: daten/masten_abm_vergleich.csv (je Lauf), daten/masten_abm_gruppen.csv (Y1/Y3 je Gruppe).
    Hinweis: nur ein Sensitivitätsvergleich mit wenigen Läufen, keine Aussage über die echte Stadt."""
    import time
    sys.path.insert(0, str(ORDNER.parent))
    import abm
    from bevoelkerung import lade_fuer_abm, lade_gruppen
    param, _ = abm.lade()
    r0 = abm.szenarien_laden()["R0"]["abm"]
    varianten = [("schematisch (V1, 38)", "schematisch", False), ("emf_1km (22)", "emf_1km", False),
                 ("emf_1km (22) + Redundanz", "emf_1km", True)]
    laeufe_tab, gruppen_tab = [], []
    for i in range(1, laeufe + 1):
        gr = lade_gruppen(i)
        for name, quelle, redundanz in varianten:
            agenten, raum = lade_fuer_abm(i, mast_quelle=quelle)
            for c in ["g1", "g2", "g3", "g4"]:
                agenten[c] = gr[c].to_numpy()
            sz = {**r0, "einwohner_faktor": len(agenten) / 2500, "mast_redundanz": redundanz}
            t = time.time()
            df, gdf = abm.simuliere(param, None, szenario=sz, seed=i, raum=raum, agenten=agenten,
                                    gruppen_ausgabe=True)
            k = abm.kennzahlen_eines_laufs(df)
            k.update(variante=name, replikat=i, seed=i, masten=raum["mast_anzahl"],
                     laufzeit_s=round(time.time() - t, 2))
            laeufe_tab.append(k)
            gdf = gdf[gdf.teil == "alle"][["gruppe", "n", "Y1", "Y3", "Y4"]].assign(variante=name, replikat=i)
            gruppen_tab.append(gdf)
            print(f"  {name:26s} r{i:02d}: Versorgungsverlust {k['versorgungsverlust_h']:.1f} h, "
                  f"Schutzverlust {k['schutzverlust_h']:.1f} h, ≥12 h unversorgt {k['anteil_luecke_lang']:.1%} "
                  f"({k['laufzeit_s']} s)", flush=True)
    lt = pd.DataFrame(laeufe_tab)
    lt.to_csv(DATEN / "masten_abm_vergleich.csv", index=False)
    gt = pd.concat(gruppen_tab)
    gt.to_csv(DATEN / "masten_abm_gruppen.csv", index=False)
    # gepaarte Differenz zur V1-Variante (gleiches Replikat, gleicher Seed)
    ref = lt[lt.variante == varianten[0][0]].set_index("replikat")
    maße = ["versorgungsverlust_h", "schutzverlust_h", "anteil_luecke_lang", "gewarnt_24h", "abgereist_72h"]
    print("\n  Mittel über Läufe und gepaarte Differenz zu V1 (Min; Max):")
    for name, t in lt.groupby("variante", sort=False):
        d = t.set_index("replikat")[maße] - ref[maße]
        print(f"  {name:26s} " + "  ".join(f"{m} {t[m].mean():.3f} (Δ {d[m].mean():+.3f} [{d[m].min():+.3f}; "
                                            f"{d[m].max():+.3f}])" for m in maße[:3]))
    print(gt.groupby(["variante", "gruppe"], sort=False)[["Y1", "Y3"]].mean().unstack(0).round(3).to_string())
    return lt


def teil_laufzeit(replikate=(1, 2, 3)):
    """Lade-/Laufzeit-Profil der Bevölkerungsschritte → daten/laufzeit_profil.csv.

    Je Replikat: CSV lesen (V1/V2), gruppen(), Masten zuordnen, Nachbarn neu berechnen (ohne Cache)
    und lade_fuer_abm komplett (V1-Standard; V2-Hauptlauf-Schalter) ohne und mit Cache.
    „mit Cache“ = Nachbarn-Datei liegt schon in daten/cache/ (zweiter Aufruf).
    Die Zeiten für 03 (IPU) und 06 (Merkmale V2) stehen in deren Protokollen bzw. STAND.md."""
    import time
    import masten
    from bevoelkerung import (lade_bevoelkerung, lade_fuer_abm, gruppen, nachbarn_berechnen,
                              koordinaten_zelle)
    zeilen = []

    def miss(r, schritt, f):
        t = time.perf_counter()
        f()
        zeilen.append({"replikat": r, "schritt": schritt, "sekunden": round(time.perf_counter() - t, 3)})

    for r in replikate:
        p1 = lade_bevoelkerung(r)
        miss(r, "CSV lesen V1", lambda: lade_bevoelkerung(r))
        miss(r, "CSV lesen V2", lambda: lade_bevoelkerung(r, merkmale="v2"))
        p2 = lade_bevoelkerung(r, merkmale="v2")
        miss(r, "gruppen()", lambda: gruppen(p2))
        miss(r, "Masten schematisch", lambda: masten.zuordnen(p1, "schematisch"))
        miss(r, "Masten emf_1km (Voronoi)", lambda: masten.zuordnen(p1, "emf_1km"))
        miss(r, "Nachbarn neu (k = 8, V1-Koordinaten)",
             lambda: nachbarn_berechnen(p1.x.to_numpy(), p1.y.to_numpy(), p1.haushalt_id.to_numpy(), 8))
        x, y = koordinaten_zelle(p1, r)
        miss(r, "Nachbarn neu (k = 8, Zell-Koordinaten)",
             lambda: nachbarn_berechnen(x, y, p1.haushalt_id.to_numpy(), 8))
        for name, kw in [("V1-Standard", {}),
                         ("V2-Hauptlauf", dict(merkmale="v2", koordinaten="zelle", mast_quelle="emf_1km"))]:
            miss(r, f"lade_fuer_abm {name} ohne Cache", lambda: lade_fuer_abm(r, cache=False, **kw))
            lade_fuer_abm(r, cache=True, **kw)                  # Cache sicher füllen
            miss(r, f"lade_fuer_abm {name} mit Cache", lambda: lade_fuer_abm(r, cache=True, **kw))
    z = pd.DataFrame(zeilen)
    z.to_csv(DATEN / "laufzeit_profil.csv", index=False)
    tab = z.groupby("schritt", sort=False).sekunden.agg(["mean", "min", "max"]).round(2)
    print("  Laufzeit je Replikat (s; Mittel, Min, Max):")
    print(tab.to_string())
    return tab


if __name__ == "__main__":
    import argparse
    sys.path.insert(0, str(ORDNER))
    ap = argparse.ArgumentParser()
    ap.add_argument("--teil", default="alle",
                    choices=["alle", "zensus", "v2", "pflege", "gruppen", "masten", "laufzeit"])
    ap.add_argument("--laeufe", type=int, default=5, help="ABM-Läufe je Mast-Variante")
    a = ap.parse_args()
    if a.teil in ("alle", "zensus"):
        main()
    if a.teil in ("alle", "v2", "pflege"):
        teil_pflege()
    if a.teil in ("alle", "v2", "gruppen"):
        teil_gruppen()
    if a.teil in ("alle", "v2", "laufzeit"):
        teil_laufzeit()
    if a.teil in ("alle", "v2", "masten"):
        teil_masten(a.laeufe)
