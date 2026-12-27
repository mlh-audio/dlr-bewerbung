# Codebook: Befragung zum Verhalten bei einem großflächigen Stromausfall

*Automatisch erzeugt aus `survey/codebook.csv` durch `survey/codebook_pruefen.py` – nicht von Hand ändern.*

Fragebogen: [`fragebogen.md`](fragebogen.md). **Alle bisher ausgewerteten Daten des Projekts sind simuliert.**

**Status-Werte:** *im Modell* = geht heute in `02_auswertung.py`/`abm.py` ein · *abgeleitet* = berechnet aus anderen Variablen · *Annahme→Erhebung* = ersetzt eine bisher gesetzte Annahme in `abm.py` · *Erweiterung* = erhoben, im Modell noch nicht genutzt · *Gewichtung* = für die Hochrechnung auf die Bevölkerung · *Datenqualität* / *Filter* = Steuerung und Bereinigung · *Verknüpfung* = verbindet Datensätze (Teilnahmecode), kein Modellparameter.

## Rückverfolgung: Modellparameter → Frage

| Modellparameter | Art | Frage(n) im Codebook |
|---|---|---|
| `handeln.Intercept` | geschätzt (parameter.json) | VH01-VH15 |
| `handeln.log_stunde` | geschätzt (parameter.json) | GL:stunde, VH01-VH15 (Zeitraum) |
| `handeln.nachbarn` | geschätzt (parameter.json) | GL:nachbarn, VT01x01-x03 |
| `handeln.warnkanal_app` | geschätzt (parameter.json) | VT01x01-x03 |
| `handeln.warnkanal_sirene` | geschätzt (parameter.json) | VT01x01-x03 |
| `handeln.warnkanal_nachbar` | geschätzt (parameter.json) | VT01x01-x03 |
| `handeln.warnung_x_beachten` | geschätzt (parameter.json) | BA01_01, BA01_02, BA01_03 |
| `handeln.umwelt` | geschätzt (parameter.json) | VT01x01-x03 |
| `handeln.bedrohung` | geschätzt (parameter.json) | BE01_01, BE01_02, BE01_03, IX:bedrohung, SW01_01, SW01_02, SW01_03, VU01_01, VU01_02, VU01_03 |
| `handeln.bewaeltigung` | geschätzt (parameter.json) | IX:bewaeltigung, RC01_01, RC01_02, RC01_03, RE01_01, RE01_02, RE01_03, SE01_01, SE01_02, SE01_03 |
| `handeln.bedrohung_x_bewaeltigung` | geschätzt (parameter.json) | BE01_01, BE01_02, BE01_03, IX:bedrohung, IX:bewaeltigung, RC01_01, RC01_02, RC01_03, RE01_01, RE01_02, RE01_03, SE01_01, SE01_02, SE01_03, SW01_01, SW01_02, SW01_03, VU01_01, VU01_02, VU01_03 |
| `handeln.furcht_c` | geschätzt (parameter.json) | FU01_01, FU01_02, FU01_03 |
| `handeln.vertrauen_behoerden_c` | geschätzt (parameter.json) | AK01_01, AK01_02 |
| `handeln.vorrat_tage` | geschätzt (parameter.json) | MB02, MB03 |
| `handeln.kinder` | geschätzt (parameter.json) | MA03 |
| `handeln.mobil_eingeschraenkt` | geschätzt (parameter.json) | MA09 |
| `handeln.pflege` | geschätzt (parameter.json) | MA11 |
| `handeln.strom_geraet` | geschätzt (parameter.json) | MB07 |
| `handeln.reaktion_informieren` | geschätzt (parameter.json) | RK01-RK03 |
| `handeln.reaktion_abwarten` | geschätzt (parameter.json) | RK01-RK03 |
| `handeln.reaktion_horten` | geschätzt (parameter.json) | RK01-RK03 |
| `handeln.reaktion_verdraengen` | geschätzt (parameter.json) | RK01-RK03 |
| `handeln.slot_2` | geschätzt (parameter.json) | VT01x01-x03 |
| `handeln.slot_3` | geschätzt (parameter.json) | VT01x01-x03 |
| `sd_person` | geschätzt (parameter.json) | CASE |
| `game_verschiebung` | geschätzt (parameter.json) | GL:handeln |
| `aktion.tanken.Intercept` | geschätzt (parameter.json) | VH01-VH15 (Ziel) |
| `aktion.tanken.kinder` | geschätzt (parameter.json) | MA03 |
| `aktion.tanken.alter_10` | geschätzt (parameter.json) | MA01 |
| `aktion.tanken.log_stunde` | geschätzt (parameter.json) | VH01-VH15 (Zeitraum) |
| `aktion.tanken.medikamente` | geschätzt (parameter.json) | MB04 |
| `aktion.tanken.heizung_ohne_strom` | geschätzt (parameter.json) | MB06 |
| `aktion.tanken.vertrauen_hilfsorg_c` | geschätzt (parameter.json) | AK01_03, AK01_04 |
| `aktion.tanken.kosten_c` | geschätzt (parameter.json) | RC01_01, RC01_02, RC01_03 |
| `aktion.apotheke_arzt.Intercept` | geschätzt (parameter.json) | VH01-VH15 (Ziel) |
| `aktion.apotheke_arzt.auto` | geschätzt (parameter.json) | MA04 |
| `aktion.apotheke_arzt.kinder` | geschätzt (parameter.json) | MA03 |
| `aktion.apotheke_arzt.alter_10` | geschätzt (parameter.json) | MA01 |
| `aktion.apotheke_arzt.log_stunde` | geschätzt (parameter.json) | VH01-VH15 (Zeitraum) |
| `aktion.apotheke_arzt.medikamente` | geschätzt (parameter.json) | MB04 |
| `aktion.apotheke_arzt.heizung_ohne_strom` | geschätzt (parameter.json) | MB06 |
| `aktion.apotheke_arzt.vertrauen_hilfsorg_c` | geschätzt (parameter.json) | AK01_03, AK01_04 |
| `aktion.apotheke_arzt.kosten_c` | geschätzt (parameter.json) | RC01_01, RC01_02, RC01_03 |
| `aktion.anlaufstelle.Intercept` | geschätzt (parameter.json) | VH01-VH15 (Ziel) |
| `aktion.anlaufstelle.auto` | geschätzt (parameter.json) | MA04 |
| `aktion.anlaufstelle.kinder` | geschätzt (parameter.json) | MA03 |
| `aktion.anlaufstelle.alter_10` | geschätzt (parameter.json) | MA01 |
| `aktion.anlaufstelle.log_stunde` | geschätzt (parameter.json) | VH01-VH15 (Zeitraum) |
| `aktion.anlaufstelle.medikamente` | geschätzt (parameter.json) | MB04 |
| `aktion.anlaufstelle.heizung_ohne_strom` | geschätzt (parameter.json) | MB06 |
| `aktion.anlaufstelle.vertrauen_hilfsorg_c` | geschätzt (parameter.json) | AK01_03, AK01_04 |
| `aktion.anlaufstelle.kosten_c` | geschätzt (parameter.json) | RC01_01, RC01_02, RC01_03 |
| `aktion.gebiet_verlassen.Intercept` | geschätzt (parameter.json) | VH01-VH15 (Ziel) |
| `aktion.gebiet_verlassen.auto` | geschätzt (parameter.json) | MA04 |
| `aktion.gebiet_verlassen.kinder` | geschätzt (parameter.json) | MA03 |
| `aktion.gebiet_verlassen.alter_10` | geschätzt (parameter.json) | MA01 |
| `aktion.gebiet_verlassen.log_stunde` | geschätzt (parameter.json) | VH01-VH15 (Zeitraum) |
| `aktion.gebiet_verlassen.medikamente` | geschätzt (parameter.json) | MB04 |
| `aktion.gebiet_verlassen.heizung_ohne_strom` | geschätzt (parameter.json) | MB06 |
| `aktion.gebiet_verlassen.vertrauen_hilfsorg_c` | geschätzt (parameter.json) | AK01_03, AK01_04 |
| `aktion.gebiet_verlassen.kosten_c` | geschätzt (parameter.json) | RC01_01, RC01_02, RC01_03 |
| `aktionen` | geschätzt (parameter.json) | VH01-VH15 (Ziel) |
| `verfuegbarkeit.tanken` | geschätzt (parameter.json) | MA04 |
| `reaktion.informieren.Intercept` | geschätzt (parameter.json) | RK01-RK03 |
| `reaktion.informieren.bedrohung` | geschätzt (parameter.json) | BE01_01, BE01_02, BE01_03, SW01_01, SW01_02, SW01_03, VU01_01, VU01_02, VU01_03 |
| `reaktion.informieren.bewaeltigung` | geschätzt (parameter.json) | RC01_01, RC01_02, RC01_03, RE01_01, RE01_02, RE01_03, SE01_01, SE01_02, SE01_03 |
| `reaktion.informieren.bedrohung_x_bewaeltigung` | geschätzt (parameter.json) | BE01_01, BE01_02, BE01_03, SW01_01, SW01_02, SW01_03, VU01_01, VU01_02, VU01_03 |
| `reaktion.informieren.furcht_c` | geschätzt (parameter.json) | FU01_01, FU01_02, FU01_03 |
| `reaktion.informieren.vertrauen_behoerden_c` | geschätzt (parameter.json) | AK01_01, AK01_02 |
| `reaktion.informieren.info_suche_c` | geschätzt (parameter.json) | IS01_01, IS01_02, IS01_03 |
| `reaktion.informieren.vertrauen_medien_c` | geschätzt (parameter.json) | AK01_05, AK01_06 |
| `reaktion.informieren.verantwortung_behoerden_c` | geschätzt (parameter.json) | AK01_07 |
| `reaktion.informieren.warnung` | geschätzt (parameter.json) | VT01x01-x03 |
| `reaktion.informieren.umwelt` | geschätzt (parameter.json) | VT01x01-x03 |
| `reaktion.informieren.nachbarn` | geschätzt (parameter.json) | VT01x01-x03 |
| `reaktion.abwarten.Intercept` | geschätzt (parameter.json) | RK01-RK03 |
| `reaktion.abwarten.bedrohung` | geschätzt (parameter.json) | BE01_01, BE01_02, BE01_03, SW01_01, SW01_02, SW01_03, VU01_01, VU01_02, VU01_03 |
| `reaktion.abwarten.bewaeltigung` | geschätzt (parameter.json) | RC01_01, RC01_02, RC01_03, RE01_01, RE01_02, RE01_03, SE01_01, SE01_02, SE01_03 |
| `reaktion.abwarten.bedrohung_x_bewaeltigung` | geschätzt (parameter.json) | BE01_01, BE01_02, BE01_03, SW01_01, SW01_02, SW01_03, VU01_01, VU01_02, VU01_03 |
| `reaktion.abwarten.furcht_c` | geschätzt (parameter.json) | FU01_01, FU01_02, FU01_03 |
| `reaktion.abwarten.vertrauen_behoerden_c` | geschätzt (parameter.json) | AK01_01, AK01_02 |
| `reaktion.abwarten.info_suche_c` | geschätzt (parameter.json) | IS01_01, IS01_02, IS01_03 |
| `reaktion.abwarten.vertrauen_medien_c` | geschätzt (parameter.json) | AK01_05, AK01_06 |
| `reaktion.abwarten.verantwortung_behoerden_c` | geschätzt (parameter.json) | AK01_07 |
| `reaktion.abwarten.warnung` | geschätzt (parameter.json) | VT01x01-x03 |
| `reaktion.abwarten.umwelt` | geschätzt (parameter.json) | VT01x01-x03 |
| `reaktion.abwarten.nachbarn` | geschätzt (parameter.json) | VT01x01-x03 |
| `reaktion.maladaptiv.Intercept` | geschätzt (parameter.json) | RK01-RK03 |
| `reaktion.maladaptiv.bedrohung` | geschätzt (parameter.json) | BE01_01, BE01_02, BE01_03, SW01_01, SW01_02, SW01_03, VU01_01, VU01_02, VU01_03 |
| `reaktion.maladaptiv.bewaeltigung` | geschätzt (parameter.json) | RC01_01, RC01_02, RC01_03, RE01_01, RE01_02, RE01_03, SE01_01, SE01_02, SE01_03 |
| `reaktion.maladaptiv.bedrohung_x_bewaeltigung` | geschätzt (parameter.json) | BE01_01, BE01_02, BE01_03, SW01_01, SW01_02, SW01_03, VU01_01, VU01_02, VU01_03 |
| `reaktion.maladaptiv.furcht_c` | geschätzt (parameter.json) | FU01_01, FU01_02, FU01_03 |
| `reaktion.maladaptiv.vertrauen_behoerden_c` | geschätzt (parameter.json) | AK01_01, AK01_02 |
| `reaktion.maladaptiv.info_suche_c` | geschätzt (parameter.json) | IS01_01, IS01_02, IS01_03 |
| `reaktion.maladaptiv.vertrauen_medien_c` | geschätzt (parameter.json) | AK01_05, AK01_06 |
| `reaktion.maladaptiv.verantwortung_behoerden_c` | geschätzt (parameter.json) | AK01_07 |
| `reaktion.maladaptiv.warnung` | geschätzt (parameter.json) | VT01x01-x03 |
| `reaktion.maladaptiv.umwelt` | geschätzt (parameter.json) | VT01x01-x03 |
| `reaktion.maladaptiv.nachbarn` | geschätzt (parameter.json) | VT01x01-x03 |
| `reaktion_detail.horten` | geschätzt (parameter.json) | RK01-RK03 |
| `padm.empfang.app` | geschätzt (parameter.json) | WK01_01 |
| `padm.empfang.cb` | geschätzt (parameter.json) | WK01_02 |
| `padm.empfang.radio` | geschätzt (parameter.json) | WK01_03 |
| `padm.empfang.batterieradio` | geschätzt (parameter.json) | WK01_04 |
| `padm.empfang.sirene` | geschätzt (parameter.json) | WK01_05 |
| `padm.empfang.nachbarn` | geschätzt (parameter.json) | WK01_06 |
| `padm.empfang.social` | geschätzt (parameter.json) | WK01_07 |
| `padm.beachten.Intercept` | geschätzt (parameter.json) | BA01_01, BA01_02, BA01_03 |
| `padm.beachten.vertrauen_behoerden_c` | geschätzt (parameter.json) | AK01_01, AK01_02, BA01_01, BA01_02, BA01_03 |
| `padm.verstehen.Intercept` | geschätzt (parameter.json) | VS01_01, VS01_02, VS01_03 |
| `padm.verstehen.vertrauen_behoerden_c` | geschätzt (parameter.json) | AK01_01, AK01_02, VS01_01, VS01_02, VS01_03 |
| `padm.info_quelle.radio` | geschätzt (parameter.json) | IQ01_01 |
| `padm.info_quelle.internet` | geschätzt (parameter.json) | IQ01_02 |
| `padm.info_quelle.nachbarn` | geschätzt (parameter.json) | IQ01_03 |
| `padm.info_quelle.anlaufstelle` | geschätzt (parameter.json) | IQ01_04 |
| `padm.info_quelle.aushang` | geschätzt (parameter.json) | IQ01_05 |
| `padm.beachten_steigung` | geschätzt (parameter.json) | BA01_01, BA01_02, BA01_03 |
| `dunkel_faktor` | Annahme (abm.STANDARD_SZENARIO) | VH01-VH15 |
| `wasser_stockwerk_ab` | Annahme (abm.STANDARD_SZENARIO) | MA12 |
| `lautsprecher_empfang` | Annahme (abm.STANDARD_SZENARIO) | KI01-KI02 |
| `akut_kinder_faktor` | Annahme (abm.STANDARD_SZENARIO) | MA03 |
| `akut_hausapotheke_loest` | Annahme (abm.STANDARD_SZENARIO) | VO03_06 |
| `akut_arzt_bonus` | Annahme (abm.STANDARD_SZENARIO) | NF01 |
| `medikamente_nachkauf_tage` | Annahme (abm.STANDARD_SZENARIO) | VO04 |
| `anlaufstelle_unbekannt_malus` | Annahme (abm.STANDARD_SZENARIO) | AS01 |
| `waerme_dauer_min` | Annahme (abm.STANDARD_SZENARIO) | KW01-KW02 |
| `waerme_dauer_max` | Annahme (abm.STANDARD_SZENARIO) | KW01-KW02 |
| `autoradio_rate` | Annahme (abm.STANDARD_SZENARIO) | WK01_08 |
| `folge_schwelle_tage` | Annahme (abm.STANDARD_SZENARIO) | AV04 |
| `folge_rate` | Annahme (abm.STANDARD_SZENARIO) | AV05 |
| `abreise_tanken_anteil` | Annahme (abm.STANDARD_SZENARIO) | AV07 |
| `nachkauf_tage` | Annahme (abm.STANDARD_SZENARIO) | AV03 |
| `not_wahrscheinlichkeit` | Annahme (abm.STANDARD_SZENARIO) | AV05 |
| `sichtbar_stunden` | Annahme (abm.STANDARD_SZENARIO) | GL:sichtbar |
| `nachbarn_modus` | Annahme (abm.STANDARD_SZENARIO) | VT01x01-x03 |
| `nachbarn_max` | Annahme (abm.STANDARD_SZENARIO) | VT01x01-x03 |
| `geduld_stunden` | Annahme (abm.STANDARD_SZENARIO) | AV01 |
| `ruhe_nach_versorgung` | Annahme (abm.STANDARD_SZENARIO) | AV04 |
| `ruhe_nach_aufgeben` | Annahme (abm.STANDARD_SZENARIO) | AV02 |
| `wasser_anlaufstelle_bonus` | Annahme (abm.STANDARD_SZENARIO) | VO01 |
| `einkauf_euro` | Annahme (abm.STANDARD_SZENARIO) | VO02 |
| `bargeld_anteil` | Annahme (abm.STANDARD_SZENARIO) | VO02 |
| `ohne_bargeld_erfolg` | Annahme (abm.STANDARD_SZENARIO) | VO02 |
| `ohne_geld_malus` | Annahme (abm.STANDARD_SZENARIO) | VO02 |
| `tau_min` | Annahme (abm.STANDARD_SZENARIO) | MA08 |
| `tau_max` | Annahme (abm.STANDARD_SZENARIO) | MA08 |
| `heizung_ohne_strom_temperatur` | Annahme (abm.STANDARD_SZENARIO) | MB06 |
| `warm_schwelle` | Annahme (abm.STANDARD_SZENARIO) | KW01-KW02 |
| `kalt_schwelle` | Annahme (abm.STANDARD_SZENARIO) | KW01-KW02 |
| `kaelte_verbrauch` | Annahme (abm.STANDARD_SZENARIO) | KT01-KT02 |
| `kaelte_schwere` | Annahme (abm.STANDARD_SZENARIO) | KS01-KS02, SW01_mw |
| `kaelte_arzt_bonus` | Annahme (abm.STANDARD_SZENARIO) | KH01-KH02 |
| `kaelte_waerme_bonus` | Annahme (abm.STANDARD_SZENARIO) | KH01-KH02, KW01-KW02 |
| `kaelte_abreise_bonus` | Annahme (abm.STANDARD_SZENARIO) | KH01-KH02, KW01-KW02 |
| `netz_anlaufstelle_bonus` | Annahme (abm.STANDARD_SZENARIO) | KH01-KH02, KN01-KN02 |
| `netz_arzt_bonus` | Annahme (abm.STANDARD_SZENARIO) | KA01-KA02, KH01-KH02 |
| `warnkanaele` | Annahme (abm.STANDARD_SZENARIO) | WK01_01, WK01_02, WK01_03, WK01_04, WK01_05, WK01_07 |
| `empfang_pro_stunde` | Annahme (abm.STANDARD_SZENARIO) | KI01-KI02, WK01_01, WK01_02, WK01_03, WK01_04, WK01_05, WK01_06, WK01_07 |
| `sirene_verstehen_faktor` | Annahme (abm.STANDARD_SZENARIO) | VS01_01 |
| `unklar_info_bonus` | Annahme (abm.STANDARD_SZENARIO) | IS01_01, IS01_02, IS01_03, VS01_02 |
| `info_dauer` | Annahme (abm.STANDARD_SZENARIO) | IS01_01, IS01_02, IS01_03 |
| `info_aufwand` | Annahme (abm.STANDARD_SZENARIO) | IQ01_04 |
| `horten_extra_tage` | Annahme (abm.STANDARD_SZENARIO) | AV03, RK01-RK03 |
| `horten_tanken_anteil` | Annahme (abm.STANDARD_SZENARIO) | RK01-RK03 |
| `verdraengen_arzt_bonus` | Annahme (abm.STANDARD_SZENARIO) | RK01-RK03 |
| `umwelt_kapazitaet_schwelle` | Annahme (abm.STANDARD_SZENARIO) | VT01x01-x03 |
| `umwelt_services` | Annahme (abm.STANDARD_SZENARIO) | VT01x01-x03 |
| `geraet_akku_stunden` | Annahme (abm.STANDARD_SZENARIO) | MB07 |
| `strom_geraet_bonus` | Annahme (abm.STANDARD_SZENARIO) | MB07 |
| `nacht_faktor` | Annahme (abm.STANDARD_SZENARIO) | VH01-VH15 |
| `ruhe_anteil_vorrat` | Annahme (abm.STANDARD_SZENARIO) | AV04 |
| `ruhe_min` | Annahme (abm.STANDARD_SZENARIO) | AV04 |
| `ruhe_max` | Annahme (abm.STANDARD_SZENARIO) | AV04 |
| `ruhe_streuung` | Annahme (abm.STANDARD_SZENARIO) | AV04 |
| `ausverkauft_malus` | Annahme (abm.STANDARD_SZENARIO) | AV08 |
| `warnung_lenkung` | Annahme (abm.STANDARD_SZENARIO) | VH01-VH15 (Ziel) |
| `warnung_stau_malus` | Annahme (abm.STANDARD_SZENARIO) | AV08 |
| `kampagne_bewaeltigung` | Annahme (abm.STANDARD_SZENARIO) | IX:bewaeltigung |
| `kampagne_vorrat_tage` | Annahme (abm.STANDARD_SZENARIO) | MB03 |
| `vertrauen_verschiebung` | Annahme (abm.STANDARD_SZENARIO) | AK01_01, AK01_02 |
| `netz_haus_rate` | Annahme (abm.STANDARD_SZENARIO) | NZ01, WK01_06 |
| `netz_telefon_rate` | Annahme (abm.STANDARD_SZENARIO) | LN01_03, LN01_06 |
| `netz_gruppe_rate` | Annahme (abm.STANDARD_SZENARIO) | NZ03 |
| `hilfe_rate_tag` | Annahme (abm.STANDARD_SZENARIO) | HB01, SU03 |
| `hilfe_schwelle_tage` | Annahme (abm.STANDARD_SZENARIO) | HB01 |
| `nachsehen_rate_tag` | Annahme (abm.STANDARD_SZENARIO) | HB02 |
| `nachsehen_abstand_h` | Annahme (abm.STANDARD_SZENARIO) | HB02 |

**Bewusst keine Befragungsgrößen** (Einstellungen in `STANDARD_SZENARIO`):

- `n_seite`: Modellgröße (Anzahl Agenten), Rechenentscheidung
- `stunden`: Dauer des simulierten Stromausfalls, Szenario-Einstellung
- `warnung_ab`: Zeitpunkt der Warnung, Szenario/Maßnahme (die WIRKUNG der Warnung kommt aus Frage VT, handeln.warnung)
- `sozial_faktor`: Multiplikator für Sensitivitätsanalysen (Basis ist handeln.nachbarn)
- `absicht_korrektur`: Schalter, ob die Game-Verschiebung angewendet wird (Wert selbst: game_verschiebung)
- `netzausfall_ab`: Zeitpunkt des Mobilfunkausfalls, Szenario-Einstellung (die Verhaltensreaktion darauf erheben KV/KI/MB05)
- `kaelte_ab`: Beginn der Kältewelle, Szenario-Einstellung (die Verhaltensreaktion darauf erheben KV/KS/KH/KT/KW)
- `notstrom_anteil`: Anteil der Einrichtungen je Service mit Notstrom: Infrastrukturdaten (Betreiber, KRITIS-Kataster), keine Bevölkerungsbefragung
- `rest_ohne_strom`: Restkapazität je Service ohne Strom: Infrastrukturdaten (Betreiber), keine Bevölkerungsbefragung
- `notstrom_stunden`: Laufzeit der Notstromversorgung je Service (Tankvolumen, Nachbetankung): Infrastrukturdaten, keine Bevölkerungsbefragung
- `kapazitaet`: Kapazität der Einrichtungen: Infrastrukturdaten (digitaler Zwilling, Betreiber), keine Bevölkerungsbefragung
- `startzeit_uhr`: Uhrzeit des Ausfallbeginns, Szenario-Einstellung (in den Vignetten 7 Uhr, passend zum Standard)
- `nacht_von`: Beginn der Nachtstunden, Szenario-Einstellung (die Verhaltensreaktion darauf: nacht_faktor, VH Zeitraum 3)
- `nacht_bis`: Ende der Nachtstunden, Szenario-Einstellung
- `oeffnungszeiten`: Öffnungszeiten je Service: Betreiberdaten, keine Bevölkerungsbefragung
- `geschlossen_rest`: Notdienst-Kapazität außerhalb der Öffnungszeit: Betreiber-/Kammerdaten, keine Bevölkerungsbefragung
- `lager`: Lagerbestand je Service: Daten des Handels und der Betreiber (Ernährungsnotfallvorsorge), keine Bevölkerungsbefragung
- `nachlieferung_pro_tag`: Nachlieferung je Tag: Logistik- und Betreiberdaten, keine Bevölkerungsbefragung
- `warnung_kapazitaet`: Aufstockung der Kapazität nach einer Warnung: Maßnahme der Behörden, Szenario-Einstellung
- `warnung_kapazitaet_vorlauf`: Vorlauf der Aufstockung in Stunden: Maßnahme der Behörden, Szenario-Einstellung
- `temperatur_aussen`: Außentemperatur tagsüber, Szenario-Einstellung aus daten/szenario.json (im Vignettentext genannt)
- `temperatur_aussen_nacht`: Außentemperatur nachts, Szenario-Einstellung aus daten/szenario.json (im Vignettentext genannt)
- `tag_von_uhr`: Beginn der Tageshelligkeit, Szenario-Einstellung (Januar)
- `tag_bis_uhr`: Ende der Tageshelligkeit, Szenario-Einstellung (Januar)
- `kaelte_temperatur_aussen`: Außentemperatur tagsüber in der Kältewelle, Szenario-Einstellung (Compound-Text)
- `kaelte_temperatur_aussen_nacht`: Außentemperatur nachts in der Kältewelle, Szenario-Einstellung (Compound-Text „bis −12 °C“)
- `temperatur_start`: Innentemperatur bei Ausfallbeginn: Gebäudedaten bzw. Standardannahme (20 °C), keine Befragungsgröße
- `netz_kurve`: Anteil funktionierender Mobilfunkstandorte über die Zeit: technische Annahme (Review 3, Teil 2), keine Befragungsgröße
- `mast_block`: Versorgungsgebiet eines Mastes im Gitter: technische Annahme
- `akku_start_min`: Handy-Akku zu Beginn: technische Annahme (Powerbank VO03_03 wäre eine Erweiterung)
- `akku_start_max`: Handy-Akku zu Beginn: technische Annahme
- `akku_verbrauch`: Akkuverbrauch pro Stunde: technische Annahme
- `akku_verbrauch_ohne_netz`: Akkuverbrauch ohne Netz: technische Annahme
- `wasser_kurve`: Anteil der Haushalte mit Leitungswasser über die Zeit: Annahme zur Wasserversorgung (örtlicher Versorger, zu prüfen)
- `karte_braucht_netz`: Kartenzahlung nur mit Netz: technische Annahme
- `sirene_reichweite`: Anteil im Hörbereich einer Sirene: Infrastruktur-Annahme (WK01_05 misst nur die Selbstauskunft)
- `diesel_nachschub`: welche Dienste nachgetankt werden: Maßnahme, Szenario-Einstellung
- `bbk_vorsorge`: Szenario-Schalter „alle Haushalte nach BBK“
- `bbk_vorrat_tage`: BBK-Empfehlung (10 Tage), feste Setzung aus dem Ratgeber
- `anlaufstelle_ab`: Besetzung der Anlaufstelle ab Stunde 2: Organisation der Feuerwehr, keine Befragungsgröße
- `lautsprecher_vorlauf`: Vorlauf der Lautsprecherwagen nach der Warnung: Maßnahme der Behörden
- `lautsprecher_nur_tags`: Lautsprecherwagen nur tagsüber: Maßnahme der Behörden
- `versorgung_luecke_stunden`: Leistungsmaß (ab 12 h ohne Essen/Wasser unversorgt), keine Verhaltensannahme
- `akut_rate_pro_tag`: Häufigkeit akuter Erkrankungen: epidemiologische Annahme, nicht per Befragung messbar
- `akut_schwer_anteil`: Anteil schwerer Akutfälle: medizinische Annahme
- `rettungsdienst_pro_stunde`: Einsatzkapazität des Rettungsdienstes: Infrastruktur
- `waerme_plaetze`: Plätze in der Wärmestube: Infrastruktur
- `auto_laden_pro_fahrt`: Handy-Laden im Auto: technische Annahme
- `leuchtturm_laden`: Handy-Laden an der Anlaufstelle: technische Annahme
- `einkauf_kosten_euro`: Kosten je Einkauf: Preisannahme (Bundesbank-Wert, zu prüfen)
- `bus_shuttle_ab`: Shuttle-Verkehr ab Stunde x: Szenario-Einstellung
- `folgegang_modus`: Modellierungsentscheidung (Folgegänge nur bei Bedarf), keine Befragungsgröße
- `anlaufstelle_verschiebung`: Kalibrierung der Zielwahl an einen Messwert (Berlin 2025): ersetzt keine Befragungsgröße, korrigiert sie
- `bbk_anteil`: Szenario-Regler: Anteil der Haushalte, die nach BBK vorsorgen (0–1). Gesetzt, keine Befragungsgröße; der Ist-Stand kommt aus bbk_index (VO01–VO04, Seite 6)
- `batterieradio_anteil`: Szenario-Regler: Anteil der Haushalte mit Batterie-/Kurbelradio (Status quo und Sensitivität gesetzt). Keine Befragungsgröße; der Ist-Stand kommt aus kanal_batterieradio (WK01_04)
- `mast_redundanz`: Schalter Mastmodell (Standorte je Zelle): Technik
- `winter_kopplungen`: Schalter Winter-Kopplungen: Szenario-Einstellung
- `kaelte_akku_faktor`: Akkuverbrauch bei Kälte: technische Annahme
- `kaelte_mast_faktor`: Mast-Ausfall bei Frost: technische Annahme
- `kaelte_akut_faktor`: Akutrate bei Kälte: medizinische Annahme
- `pflege_kaelte_akut_faktor`: Akutrate Pflegebedürftiger bei Kälte: medizinische Annahme
- `leitung_frost_temperatur`: Einfrieren der Wasserleitung: technische Annahme
- `feuerwehr_geteilt`: Schalter Feuerwehr zwischen Einsatz und Leuchtturm geteilt: Organisation
- `kraefte_kapazitaet`: Anliegen je Kraft und Stunde: Organisation
- `feuerwehr_bindung`: im Einsatz gebundene Kräfte: Organisation
- `feuerwehr_kaelte_bindung`: zusätzliche Bindung in der Kältewelle: Organisation
- `feuerwehr_mindest_kraefte`: Mindestbesetzung Leuchtturm: Organisation
- `feuerwehr_je_einsatz`: Kräfte je Einsatz: Organisation
- `kritis_gesundheit`: Schalter Gesundheits-KRITIS: Szenario-Einstellung
- `rd_referenz_dauer`: Einsatzdauer Rettungsdienst: Infrastruktur
- `rd_uebergabe_min`: Versorgung und Übergabe in der Klinik: Infrastruktur
- `kinderklinik_nur_kinder`: Aufnahmeregel der Kinderklinik: Infrastruktur
- `kritis_heime`: Schalter Pflegeheime: Szenario-Einstellung
- `heim_vorrat_tage`: Vorrat der Pflegeheime: Einrichtungen, nicht Haushalte
- `heim_tau_faktor`: Auskühlen großer Gebäude: technische Annahme
- `dialyse_anteil`: Anteil Dialysepatienten: Statistik (Gesundheitsdaten werden dazu nicht erfragt)
- `dialyse_intervall`: Dialyse-Rhythmus: medizinische Annahme
- `dialyse_toleranz`: Toleranz nach verpasster Dialyse: medizinische Annahme
- `netz_v2`: Hauptschalter Netz V2: Szenario-Einstellung
- `komplexe_ansteckung`: Schalter komplexe Ansteckung: Modellierungsentscheidung (die Vignette variiert Anteile, keine Kontaktzahlen)
- `ansteckung_min_kontakte`: Mindestkontakte bei komplexer Ansteckung: Modellierungsentscheidung
- `geruechte_anteil`: Anteil falscher Netz-Warnungen: nur Sensitivität
- `hilfe_stunden_tag`: Verteilung der Hilfe auf Tagstunden: Modellierungsentscheidung
- `hilfe_menge_h`: Menge einer Hilfe (eine Tagesration): Annahme (Frage H2 wurde nicht aufgenommen)
- `hilfe_budget_h`: Hilfe-Budget je Haushalt: Annahme (Frage H2 wurde nicht aufgenommen)
- `hilfe_budget_faktor`: Faktor auf das Hilfe-Budget: Sensitivität
- `nachsehen_alter`: Zielgruppe des Nachsehens (ab 75): Setzung
- `pflegedienst_besuch_h`: Besuchstakt ambulanter Dienste: Organisation
- `pflegedienst_sprit_h`: Spritreichweite der Dienste: Infrastruktur
- `pflegedienst_rest`: Touren ohne Nachtanken: Infrastruktur
- `einwohner_faktor`: Skalierung auf die Einwohnerzahl (Karte, ganze Stadt): technische Einstellung
- `aufstockung_ab`: Zeitpunkt der Kapazitätsaufstockung (mit der Warnung, nie oder ab Stunde x): Maßnahme der Behörden, Szenario-Einstellung
- `y1_kaelte_grad`: Definition des Maßes Y1 (ab welchem Kältegrad ausgekühlt), keine Verhaltensannahme
- `y1_info`: Definition des Maßes Y1 (wann Information fehlt), keine Verhaltensannahme
- `notruf_vorrang`: Ablauf des Notrufs am Leuchtturm: Organisation
- `leitung_frost_modus`: Regel für das Einfrieren der Leitungen: Modellierungsentscheidung
- `leitung_frost_gradstunden`: Frostsumme bis zum Einfrieren: technische Annahme
- `tank_modul`: Schalter Tankfüllstand je Haushalt: Modellierungsentscheidung
- `tank_genug_anteil`: Anteil der Autos mit genug Sprit: Annahme. Wäre per Befragung messbar, eine Frage dazu fehlt bisher
- `festnetz_usv_anteil`: Anteil der Festnetzanschlüsse mit Batterie: technische Annahme. Eine Frage dazu fehlt bisher
- `einsatz_arten`: Schalter Notfälle aus der Grundrate des Rettungsdienstes: Modellierungsentscheidung
- `notfall_je_1000_jahr`: Notfälle je 1.000 Einwohner und Jahr: Rettungsdienststatistik
- `notfall_ausfall_faktor`: Mehr Notfälle im Ausfall: Annahme aus Einsatzzahlen, nicht per Befragung messbar
- `geraet_einsatz`: Schalter leerer Geräteakku wird Notfall: Modellierungsentscheidung
- `geraet_akku_min_h`: Akkulaufzeit medizinischer Geräte: technische Annahme
- `geraet_akku_max_h`: Akkulaufzeit medizinischer Geräte: technische Annahme
- `geraet_ersatz_anteil`: Anteil mit Ersatzakku oder Sauerstoffflasche: Annahme. MB07 fragt nur, ob ein Gerät da ist
- `geraet_lebenserhaltend_anteil`: Anteil lebenserhaltender Geräte: medizinische Annahme. MB07 fragt nur, ob ein Gerät da ist
- `rd_pool`: Schalter Rettungsdienst als Pool aus Wagen: Modellierungsentscheidung
- `rtw_tag`: Rettungswagen tags: Infrastruktur
- `rtw_nacht`: Rettungswagen nachts: Infrastruktur
- `rtw_verstaerkung`: Zusätzliche Rettungswagen: Organisation
- `rtw_verstaerkung_ab_h`: Beginn der Verstärkung: Organisation
- `rd_anfahrt_min`: Anfahrt des Rettungsdienstes: Bedarfsplan
- `rd_versorgung_min`: Versorgung vor Ort: Annahme zum Rettungsdienst
- `fahrzeit_faktor_ausfall`: Längere Fahrzeiten im Ausfall: Verkehrsannahme
- `rd_transporte_je_h_100k`: Krankentransporte, die Wagen binden: Einsatzdaten
- `rd_transport_dauer_h`: Dauer je Krankentransport: Annahme zum Rettungsdienst
- `rtw_sprit_h`: Spritreichweite der Rettungswagen: Infrastruktur
- `rtw_ohne_sprit`: Einsatzbereite Wagen ohne Tankstelle: Infrastruktur
- `fw_pool`: Schalter Feuerwehr als gemeinsamer Personalpool: Modellierungsentscheidung
- `fw_kraefte_je_2500`: Einsatzkräfte je 2.500 Einwohner: Organisation
- `fw_betroffen`: Anteil nicht verfügbarer Einsatzkräfte: Annahme, keine Bevölkerungsbefragung
- `fw_alarm_h`: Dauer der Alarmierung: Organisation
- `fw_schicht_ab_h`: Beginn des Schichtbetriebs: Organisation
- `fw_brand_je_h_100k`: Brand- und CO-Einsätze: Annahme aus der Literatur
- `fw_kraefte_je_brand`: Kräfte je Brandeinsatz: Organisation
- `fw_brand_dauer_h`: Dauer je Brandeinsatz: Organisation
- `fw_notstrom_heime_ab_h`: Beginn der Notstromhilfe für Heime: Organisation
- `fw_kraefte_je_heim`: Kräfte je versorgtem Heim: Organisation
- `fw_aggregat_diesel_h`: Laufzeit eines Aggregats ohne Nachschub: technische Annahme
- `fw_aggregat_ausfall_h`: Ausfallwahrscheinlichkeit eines Aggregats: technische Annahme
- `fw_diesel_nachschub`: Schalter Dieselnachschub für Heime: Organisation
- `fw_diesel_kraefte_je_heim`: Kräfte für den Dieselnachschub: Organisation
- `fw_aufzug_kraefte`: Kräfte für Aufzugrettungen: Organisation
- `pflege_v3`: Schalter Pflegedienst mit Personal und Triage: Modellierungsentscheidung
- `pflege_besuche_je_kraft_tag`: Besuche je Pflegekraft und Tag: Organisation
- `pflege_reserve`: Personalreserve der Pflegedienste: Organisation
- `pflege_betroffen`: Anteil ausfallender Pflegekräfte: Annahme, keine Bevölkerungsbefragung
- `pflege_kinder_ab_h`: Beginn fehlender Kinderbetreuung bei Pflegekräften: Annahme
- `pflege_kinder`: Ausfall durch fehlende Kinderbetreuung: Annahme
- `pflege_erschoepfung_ab_h`: Beginn der Erschöpfung bei Pflegekräften: Annahme
- `pflege_erschoepfung`: Leistung bei Erschöpfung: Annahme
- `pflege_mehraufwand`: Längere Besuche im Ausfall: Annahme aus der Literatur
- `pflege_mehraufwand_kaelte`: Längere Besuche bei Kälte: Annahme
- `pflege_ohne_netz`: Leistung der Pflegedienste ohne Mobilfunk: Annahme
- `pflege_p3_intervall_h`: Abstand der Besuche mit niedriger Dringlichkeit: Organisation
- `pflege_spaet_p1_h`: Ab wann ein dringender Besuch als verpasst zählt: Definition
- `pflege_spaet_p23_h`: Ab wann ein weniger dringender Besuch als verpasst zählt: Definition
- `platzhalter_gruppen`: Pseudogruppen für den Platzhalter-Test: technische Einstellung
- `modul_b_alpha`: Anteil vorsorgender Haushalte in Modul B: Versuchsplan
- `modul_b_arm`: Welche Gruppen ihren Stand behalten: Versuchsplan
- `modul_b_verteilung`: Räumliche Verteilung der Vorsorge: Versuchsplan
- `modul_b_wege_aus`: Abgeschaltete Wirkungswege: Versuchsplan
- `modul_b_buendel`: Welche Vorsorge zugeteilt wird: Versuchsplan
- `modul_b_gewichte`: Neigung zur Vorsorge bei geklumpter Verteilung: Annahme des Versuchsplans
- `link` (parameter.json): Link-Funktion des Hazardmodells (z. B. cloglog), Entscheidung in 02_auswertung.py
- `handeln_kovarianz` (parameter.json): Kovarianzmatrix der geschätzten handeln-Koeffizienten (Unsicherheit für das ABM); Nebenprodukt der Schätzung, die Rückverfolgung läuft über handeln.*
- `messung` (parameter.json): Gütemaße des Messmodells (CFA-Fit, Omega je Skala) aus 02_auswertung.py; beschreiben die Messung, sind aber keine Modellgröße (Plan: survey/messmodell_plan.md)

## Variablen nach Block

### Einwilligung

| Kennung | Pipeline | Fragetext | Format | Werte | Messniveau | Konstrukt | Theorie | Modellparameter | Status | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| `ZS01` | `ernsthaft_start` | Wie möchten Sie an dieser Befragung teilnehmen? | Einfachauswahl | 1 = ernsthaft, 2 = nur umschauen | nominal | Datenqualität | - | - | Datenqualität | Seriousness Check zu Beginn (Reips, Aust et al. 2013). Ausschluss bei 2 (präregistrieren). |
| `EI01` | `-` | Ich habe die Informationen gelesen, bin mindestens 18 Jahre alt und bin mit der Teilnahme einverstanden. | Einfachauswahl, Pflicht | 1 = ja, 2 = nein | nominal | Einwilligung | - | - | Filter | bei 2 Ende ohne Speicherung |
| `EI02` | `einwilligung_gesundheit` | Willigen Sie ausdrücklich ein, dass Ihre Angaben zur Gesundheit (Medikamente, medizinische Geräte) verarbeitet werden? | Einfachauswahl | 1 = ja, 2 = nein | nominal | Einwilligung Art. 9 DSGVO | - | - | Filter | bei 2 werden MB04, MB07, MB08 nicht gezeigt (-1). Gesundheitsdaten = besondere Kategorie nach Art. 9 DSGVO. |

### Automatisch / abgeleitet

| Kennung | Pipeline | Fragetext | Format | Werte | Messniveau | Konstrukt | Theorie | Modellparameter | Status | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| `CASE` | `person` | (vom Umfragetool vergebene laufende Fallnummer) | automatisch | ganze Zahl | nominal (ID) | Person | - | sd_person | abgeleitet | Gruppierungsvariable für den Random Intercept (1 \| person). Die SD ist nur schätzbar, weil jede Person 15 Zeitraum-Antworten in 3 Vignetten gibt. Zusätzlich Random Intercept person:vignette empfohlen. Echte Befragte bekommen in export_sosci.py person = 1.000.000 + laufende Nummer (simulierte: 0 … 999). |

### Merkmale

| Kennung | Pipeline | Fragetext | Format | Werte | Messniveau | Konstrukt | Theorie | Modellparameter | Status | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| `MA01` | `alter, alter_10` | Wie alt sind Sie? | Zahl | 18-110 Jahre | metrisch (Verhältnis) | Soziodemografie | - | aktion.*.alter_10 | im Modell | alter_10 = MA01 / 10. Auch für Gewichtung auf den Zensus. |
| `MA02` | `haushalt, haushalt_groesse` | Wie viele Personen leben - Sie eingeschlossen - in Ihrem Haushalt? | Zahl | 1-20 | metrisch | Soziodemografie | - | - | Gewichtung | Seit 17.12.2026 als Spalte haushalt in personen.csv: Nenner für wasser_tage (VO01). Erweiterung: Nachfrage pro Haushalt statt pro Person. |
| `MA03` | `kinder` | Leben Kinder unter 14 Jahren in Ihrem Haushalt? | Einfachauswahl | 1 = ja, 0 = nein, -9 = k. A. | nominal (dichotom) | Soziodemografie | - | handeln.kinder aktion.*.kinder akut_kinder_faktor | im Modell | -9 als fehlend behandeln akut_kinder_faktor (doppelte Akutrate mit Kindern) ist Annahme; MA03 bestimmt, wen es betrifft. |
| `MA04` | `auto` | Steht Ihrem Haushalt ein Auto zur Verfügung, das Sie bei Bedarf nutzen können? | Einfachauswahl | 1 = ja, 0 = nein | nominal (dichotom) | Förderer (Mobilität) | PADM | aktion.*.auto verfuegbarkeit.tanken | im Modell | wichtigster Prädiktor für tanken verfuegbarkeit.tanken = auto: ohne Auto ist tanken nicht wählbar (Review 2, K6; im Fragebogen ausgeblendet). |
| `MA05` | `geschlecht` | Welchem Geschlecht ordnen Sie sich zu? | Einfachauswahl | 1 = weiblich, 2 = männlich, 3 = divers, -9 = k. A. | nominal | Soziodemografie | - | - | Gewichtung | nur Beschreibung und Gewichtung |
| `MA06` | `bildung` | Welchen höchsten allgemeinbildenden Schulabschluss haben Sie? | Einfachauswahl | 1 = noch Schüler/in, 2 = ohne Abschluss, 3 = Haupt-/Volksschule, 4 = POS, 5 = Realschule o. gleichw., 6 = Fachhochschulreife, 7 = Abitur, 8 = anderer, -9 = k. A. | nominal | Soziodemografie | - | - | Gewichtung | Kategorien angelehnt an die Demographischen Standards (Destatis 2016), Wortlaut vor Einsatz abgleichen. Für Gewichtung nach Mikrozensus. |
| `MA07` | `plz2` | Wie lauten die ersten beiden Ziffern Ihrer Postleitzahl? | Text, 2 Ziffern | 00-99 | nominal | Region | - | - | Gewichtung | Erweiterung: Agenten auf echte Regionen verteilen (digitaler Zwilling) |
| `MA08` | `gebaeude` | In was für einem Gebäude wohnen Sie? | Einfachauswahl | 1 = Ein-/Zweifamilien-/Reihenhaus, 2 = Mehrfamilienhaus, 3 = Sonstiges | nominal | Wohnsituation | - | tau_min tau_max | Annahme→Erhebung | Gebäudetyp und Stockwerk getrennt erfragt (Methodik-Review). Stockwerk: MA12. tau_min/tau_max (wie schnell die Wohnung auskühlt, gleichverteilt je Haushalt) sind Annahmen aus der Bauphysik; mit Daten je Gebäudetyp (MA08, dazu Baujahr) als Verteilung statt Gleichverteilung. |
| `MA12` | `stockwerk` | In welchem Stockwerk liegt Ihre Wohnung? (Erdgeschoss = 0) | Zahl | 0-60 | metrisch | Wohnsituation | PADM | wasser_stockwerk_ab | im Modell | Hindernis: ab höheren Stockwerken Aufzug und Wasserdruck betroffen. Paket C nutzt es für den gestuften Wasserausfall (Stockwerk ≥ 4 zuerst), sobald die Spalte in personen.csv steht. wasser_stockwerk_ab: ab diesem Stockwerk fällt das Wasser zuerst aus (Annahme). |
| `MA09` | `mobil_eingeschraenkt` | Können Sie ohne fremde Hilfe etwa einen Kilometer zu Fuß gehen und dabei Einkäufe tragen? | Einfachauswahl | 1 = ja ohne Schwierigkeiten, 2 = ja mit Schwierigkeiten, 3 = nein | ordinal | Hindernis (Mobilität) | PADM | handeln.mobil_eingeschraenkt | im Modell | mobil_eingeschraenkt = 1 bei Antwort 2 oder 3. Situatives Hindernis im PADM. |
| `MA10` | `bus` | Nutzen Sie im Alltag regelmäßig (mindestens einmal pro Woche) Bus oder Bahn? | Einfachauswahl | 1 = ja, 0 = nein | nominal (dichotom) | Förderer (Mobilität) | PADM | - | Erweiterung | Förderer für Wege ohne Auto, soweit Busse im Stromausfall fahren. |
| `MA11` | `pflege` | Kümmern Sie sich regelmäßig um eine pflege- oder hilfebedürftige Person (im Haushalt oder außerhalb)? | Einfachauswahl | 1 = ja, 0 = nein, -9 = k. A. | nominal (dichotom) | Hindernis (Betreuungsverantwortung) | PADM | handeln.pflege | im Modell | situatives Hindernis: bindet Zeit, schränkt Handlungen ein. |
| `MB01` | `erfahrung` | Haben Sie schon einmal einen Stromausfall erlebt, der länger als 24 Stunden gedauert hat? | Einfachauswahl | 1 = ja, 0 = nein, -9 = weiß nicht | nominal (dichotom) | Erfahrung | - | - | Erweiterung | in der Simulation Ursache für höhere Selbstwirksamkeit, im Entscheidungsmodell bisher kein eigener Prädiktor |
| `MB02` | `vorrat_tage_gesamt` | Stellen Sie sich vor, Sie könnten ab heute nicht mehr einkaufen. Wie viele Tage käme Ihr Haushalt mit den Lebensmitteln aus, die Sie gerade zu Hause haben? (Trinkwasser fragen wir gleich gesondert.) | Zahl, 1 Nachkommastelle | 0-60 Tage | metrisch | Vorsorge | - | handeln.vorrat_tage | im Modell | Ersatzwert, falls MB03 fehlt Seit 17.12.2026 nur Lebensmittel; Trinkwasser getrennt in VO01 (Leitungswasser fällt im ABM gestuft aus). |
| `MB03` | `vorrat_tage` | Und wie viele dieser Tage kämen Sie aus, wenn Sie keinen Strom hätten (ohne Kühlschrank, Herd, Mikrowelle)? | Zahl (Filter: MB02_01 > 0) | 0-60 Tage | metrisch | Vorsorge | - | handeln.vorrat_tage kampagne_vorrat_tage | im Modell | vorrat_tage = MB03 (sonst MB02), gekappt bei 21. Plausibilität MB03 <= MB02 prüfen. In abm.py Startwert des Vorrats (x 24 Stunden). kampagne_vorrat_tage: Szenario-Hebel (Standard 0), verschiebt vorrat_tage. |
| `MB04` | `medikamente` | Ist jemand in Ihrem Haushalt regelmäßig auf Medikamente angewiesen (täglich oder mehrmals pro Woche)? | Einfachauswahl (Filter: EI02 = 1) | 1 = ja, 0 = nein, -9 = k. A. | nominal (dichotom) | Vulnerabilität (objektiv) | - | aktion.*.medikamente | im Modell | Gesundheitsdatum (Art. 9 DSGVO), nur mit Einwilligung EI02. -9 und -1 als fehlend. |
| `MB06` | `heizung_ohne_strom` | Haben Sie in Ihrer Wohnung einen Ofen, der ganz ohne Strom heizt (z. B. Holz-, Kamin- oder Kachelofen)? Hinweis: Gas- und Ölheizungen brauchen in aller Regel Strom. | Einfachauswahl | 1 = ja, 0 = nein, -9 = weiß nicht | nominal (dichotom) | Ressourcen | - | aktion.*.heizung_ohne_strom heizung_ohne_strom_temperatur | im Modell | Wortlaut präzisiert (Methodik-Review): viele wissen nicht, dass Zentralheizungen Strom brauchen. Abgleich mit MB09. heizung_ohne_strom_temperatur (Innentemperatur, die ein Ofen hält) ist Annahme; MB06 bestimmt, wer sie erreicht. |
| `MB09` | `heizungsart` | Wie wird Ihre Wohnung hauptsächlich beheizt? | Einfachauswahl | 1 = Gas/Öl, 2 = Fernwärme, 3 = Wärmepumpe, 4 = Elektro/Nachtspeicher, 5 = Holz/Kamin/Kachelofen, 6 = Sonstiges, 7 = weiß nicht | nominal | Ressourcen | - | - | Erweiterung | Plausibilitätsprüfung für MB06. |
| `MB07` | `strom_geraet` | Ist jemand in Ihrem Haushalt auf ein strombetriebenes medizinisches Gerät angewiesen (z. B. Beatmung, Sauerstoff, Heimdialyse)? | Einfachauswahl (Filter: EI02 = 1) | 1 = ja, 0 = nein, -9 = k. A. | nominal (dichotom) | Abhängigkeit von Strom | PADM | handeln.strom_geraet geraet_akku_stunden strom_geraet_bonus | im Modell | aufgeteilt (Review): Geräte brauchen Strom, gekühlte Medikamente die Apotheke (MB08). Gesundheitsdatum, Art. 9. geraet_akku_stunden und strom_geraet_bonus sind Annahmen. |
| `MB08` | `medikamente_kuehl` | Ist jemand in Ihrem Haushalt auf Medikamente angewiesen, die gekühlt werden müssen (z. B. Insulin)? | Einfachauswahl (Filter: EI02 = 1) | 1 = ja, 0 = nein, -9 = k. A. | nominal (dichotom) | Abhängigkeit von Strom | PADM | - | Erweiterung | Kandidat für Prädiktor von apotheke_arzt. Gesundheitsdatum, Art. 9. |

### Kern-Vignetten

| Kennung | Pipeline | Fragetext | Format | Werte | Messniveau | Konstrukt | Theorie | Modellparameter | Status | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| `VO01` | `wasser_liter, wasser_tage` | Wie viele Liter Trinkwasser haben Sie gerade zu Hause vorrätig (Flaschen, Kanister; ohne Leitungswasser)? | Zahl, 1 Nachkommastelle | 0-500 Liter | metrisch | Vorsorge (BBK) | PMT: Schutzverhalten | wasser_anlaufstelle_bonus | im Modell | wasser_tage = wasser_liter / (2 Liter x haushalt), gekappt bei 21 (BBK: 2 Liter pro Person und Tag). Spiel fragt Trinkwasser in Tagen ab: Abgleich über wasser_tage. Paket C: eigener Wasservorrat im ABM. wasser_anlaufstelle_bonus (Zusatznutzen der Anlaufstelle ohne Leitungswasser) ist Annahme; erheben ließe es sich nur mit einer Vignette ohne Wasser (Kandidat für den Pretest). |
| `VO02` | `bargeld, bargeld_euro` | Wie viel Bargeld haben Sie in Ihrem Haushalt gerade ungefähr zur Verfügung? | Einfachauswahl | 1 = unter 50 €, 2 = 50 bis unter 150 €, 3 = 150 bis unter 300 €, 4 = 300 € oder mehr, 5 = keine Angabe -> fehlend | ordinal | Vorsorge (BBK) | PMT: Schutzverhalten | einkauf_euro bargeld_anteil ohne_bargeld_erfolg ohne_geld_malus | im Modell | bargeld_euro = Klassenmitte 25/100/225/400 (Klasse 4 gesetzt). In Klassen gefragt, weil heikel. ABM (Paket C): Agent hat Bargeld, wenn bargeld_euro >= 40, also ab Klasse 2. Spiel fragt Euro ab: mit denselben Grenzen klassieren. einkauf_euro (40 €) und ohne_bargeld_erfolg sind Annahmen; bargeld_anteil gilt nur, wenn bargeld_euro fehlt (sonst aus VO02). ohne_geld_malus (wer einmal ohne Geld abgewiesen wurde, meidet Läden danach) ist Annahme. |
| `VO03_01` | `vorsorge_licht` | Taschenlampe mit Ersatzbatterien | ja/nein | SoSci 1 = ja -> 1, 2 = nein -> 0 | nominal (dichotom) | Vorsorge (BBK) | PMT: Schutzverhalten | - | Erweiterung | Items nach BBK-Checkliste (Licht und Wärme, Essen und Trinken, Hausapotheke, Hygiene, Sonstiges). Batterieradio = WK01_04, Warn-App = WK01_01 (nicht doppelt gefragt). Alle 11 gehen in bbk_index ein. |
| `VO03_02` | `vorsorge_kerzen` | Kerzen und Feuerzeug oder Streichhölzer | ja/nein | SoSci 1 = ja -> 1, 2 = nein -> 0 | nominal (dichotom) | Vorsorge (BBK) | PMT: Schutzverhalten | - | Erweiterung | Item der BBK-Checkliste. Geht in bbk_index ein. |
| `VO03_03` | `vorsorge_powerbank` | eine aufgeladene Powerbank | ja/nein | SoSci 1 = ja -> 1, 2 = nein -> 0 | nominal (dichotom) | Vorsorge (BBK) | PMT: Schutzverhalten | - | Erweiterung | Item der BBK-Checkliste. Geht in bbk_index ein. |
| `VO03_04` | `vorsorge_kocher` | eine Kochgelegenheit ohne Strom mit Brennstoff (z. B. Campingkocher, Gasgrill) | ja/nein | SoSci 1 = ja -> 1, 2 = nein -> 0 | nominal (dichotom) | Vorsorge (BBK) | PMT: Schutzverhalten | - | Erweiterung | Item der BBK-Checkliste. Geht in bbk_index ein. |
| `VO03_05` | `vorsorge_decken` | warme Decken oder Schlafsäcke für alle im Haushalt | ja/nein | SoSci 1 = ja -> 1, 2 = nein -> 0 | nominal (dichotom) | Vorsorge (BBK) | PMT: Schutzverhalten | - | Erweiterung | Item der BBK-Checkliste. Geht in bbk_index ein. |
| `VO03_06` | `vorsorge_hausapotheke` | eine Hausapotheke (z. B. Schmerzmittel, Verbandsmaterial, Fieberthermometer) | ja/nein | SoSci 1 = ja -> 1, 2 = nein -> 0 | nominal (dichotom) | Vorsorge (BBK) | PMT: Schutzverhalten | akut_hausapotheke_loest | im Modell | Item der BBK-Checkliste. Geht in bbk_index ein. akut_hausapotheke_loest (Anteil der Akutfälle, die die Hausapotheke löst) ist Annahme; NF01 Option 5 zeigt, wer zu Hause behandeln würde. |
| `VO03_07` | `vorsorge_hygiene` | Toilettenpapier und stabile Müllbeutel (als Notfall-Toilette) | ja/nein | SoSci 1 = ja -> 1, 2 = nein -> 0 | nominal (dichotom) | Vorsorge (BBK) | PMT: Schutzverhalten | - | Erweiterung | Item der BBK-Checkliste. Geht in bbk_index ein. |
| `VO03_08` | `vorsorge_telefonliste` | eine Liste wichtiger Telefonnummern auf Papier | ja/nein | SoSci 1 = ja -> 1, 2 = nein -> 0 | nominal (dichotom) | Vorsorge (BBK) | PMT: Schutzverhalten | - | Erweiterung | Item der BBK-Checkliste. Geht in bbk_index ein. |
| `VO03_09` | `vorsorge_wasserbehaelter` | Behälter, um Wasser zum Waschen oder Spülen aufzubewahren | ja/nein | SoSci 1 = ja -> 1, 2 = nein -> 0 | nominal (dichotom) | Vorsorge (BBK) | PMT: Schutzverhalten | - | Erweiterung | Item der BBK-Checkliste. Geht in bbk_index ein. |
| `VO04` | `medikamente_vorrat` | Für wie viele Tage reicht Ihr Vorrat an den Medikamenten, die in Ihrem Haushalt regelmäßig gebraucht werden? | Einfachauswahl (Filter: EI02 = 1 und MB04 = ja) | 1 = weniger als 3 Tage -> 1,5; 2 = 3 bis 6 Tage -> 4,5; 3 = 7 Tage oder länger -> 10; 4 = keine Angabe -> fehlend; MB04 = nein -> 0 | ordinal (als Tage: Klassenmitte) | Vorsorge (BBK) / Vulnerabilität | PMT: Schutzverhalten | medikamente_nachkauf_tage | im Modell | Gesundheitsdatum (Art. 9 DSGVO), nur mit Einwilligung. Seit 17.12.2026 Tagesklassen statt ja/nein (Kettenprüfung B15), weil das ABM mit Tagen rechnet. Klassenmitte 10 für „7 Tage oder länger“ ist gesetzt. medikamente_nachkauf_tage (Wochenpackung beim Nachkauf) ist Annahme. |
| `VO (abgeleitet)` | `bbk_index` | (abgeleitet, keine Frage) Vorsorge-Index nach BBK | berechnet | 0-1 | metrisch | Vorsorge (BBK) | PMT: Schutzverhalten | - | Erweiterung | Mittel aus min(wasser_tage/10, 1), min(vorrat_tage/10, 1) und dem Anteil vorhandener Ausstattung (VO03_01-09, WK01_04, WK01_01; mindestens 6 beantwortet). Formativer Index mit gesetzter Gleichgewichtung: kein Omega, keine CFA. BBK-Ziel 10 Tage. Szenario „alle nach BBK“ = Index 1. |
| `VT01x01-x03` | `typ, warnkanal, warnung, umwelt, nachbarn, slot` | (versteckt) gezogener Vignettentyp in Slot 1-3 | Zufallsgenerator, ohne Zurücklegen | 1-32 | nominal | Vignettenfaktoren (PADM-Hinweisreize) | PADM | handeln.nachbarn handeln.warnkanal_* handeln.umwelt reaktion.*.warnung reaktion.*.umwelt handeln.slot_* reaktion.*.nachbarn nachbarn_modus nachbarn_max umwelt_kapazitaet_schwelle umwelt_services | im Modell | warnkanal = [keine, app, sirene, nachbar][(typ-1)//8], umwelt = ((typ-1)//4) % 2, nachbarn = [0, .25, .5, .75][(typ-1) % 4], warnung = (warnkanal != keine). Inhalt der Warnung in allen Kanälen gleich. warnung (0/1) bleibt als Spalte; im Modell ersetzt durch die Kanal-Dummies warnkanal_app/_sirene/_nachbar (Referenz keine). Review 2: umwelt = 1 heißt nur noch „Tankstelle und viele Geschäfte wegen des Ausfalls geschlossen“; die Dunkelheit steht für alle im gemeinsamen Vignettentext. Im ABM gleich definieren (Ausfall-Schließung von einkaufen/tanken, keine regulären Schließzeiten, keine Schlangen). handeln.slot_2/3: Reihenfolge-/Übertragungseffekt der Vignettenposition (Review 2, W4). umwelt im ABM (Nachtrag 7): 1, wenn ein Service aus umwelt_services wegen des Ausfalls unter umwelt_kapazitaet_schwelle (Anteil der normalen Kapazität) fällt, wie in der Vignette. nachbarn_modus/nachbarn_max: kumulativer Anteil, gekappt bei 0,75 wie in den Vignettenstufen. |
| `VH01-VH15 (Zeitraum)` | `stunde, intervall_h, log_stunde` | Zeiträume 0-3, 3-12, 12-24, 24-48, 48-72 h (VH01-05 Slot 1, VH06-10 Slot 2, VH11-15 Slot 3) | Position der Frage | stunde = 3, 12, 24, 48, 72 (Ende), intervall_h = 3, 9, 12, 24, 24 | metrisch | Vignettenfaktor Dauer (Umweltreiz) | PADM | handeln.log_stunde aktion.*.log_stunde | im Modell | NEU: Intervalle statt "Stunde danach" (Methodik-Review 3.2). Auswertung als diskretes Hazardmodell, z. B. cloglog mit Offset log(intervall_h) -> Rate pro Stunde fürs ABM. |
| `VH01-VH15` | `handeln` | [Zeitraum]: Würden Sie in diesem Zeitraum Ihre Wohnung verlassen? Wenn ja, wohin zuerst? | Einfachauswahl je Zeitraum (untereinander, smartphonetauglich) | SoSci 1-7 -> Code 0-6. 0 = zu Hause bleiben, 1-6 = losgehen | nominal | Abhängige Variable 1 (Verhalten) | PADM | handeln.Intercept nacht_faktor dunkel_faktor | im Modell | handeln = 1 wenn Code 1-6. Annahme in der Instruktion: bis zum Beginn des Zeitraums noch nicht unterwegs (Risiko-Set). nacht_faktor (nachts seltener losgehen) ist Annahme; prüfbar über die Rate im Zeitraum 3 (12–24 h, enthält die Nacht) gegenüber den Tageszeiträumen. dunkel_faktor (Dämmerung, × 0,6) ist Annahme; die Zeiträume der Vignetten sind zu grob, um ihn zu schätzen. |
| `VH01-VH15 (Ziel)` | `aktion` | (gleiche Frage) Ziel des Gangs | wie VH | 1 = einkaufen, 2 = tanken, 3 = apotheke_arzt, 4 = anlaufstelle, 5 = gebiet_verlassen, 6 = anderes | nominal | Abhängige Variable 2 (Nachfrage nach KRITIS-Services) | - | aktion.*.Intercept aktionen warnung_lenkung | im Modell | MNL der Ziele (Referenz einkaufen), anderes ausschließen. tanken bei auto = 0 im Pretest prüfen (ausblenden). warnung_lenkung (Verstandene Warnung lenkt zu Apotheke/Anlaufstelle) ist Annahme; prüfbar über aktion × warnkanal in den Vignetten. Review 2 (K6): Option „tanken“ wird bei MA04 != 1 nicht angezeigt; aktion = tanken kommt bei auto = 0 also nicht vor. |
| `RK01-RK03` | `reaktion, reaktion_detail` | Welche Aussage beschreibt am besten, wie Sie in dieser Situation insgesamt reagieren würden? | Einfachauswahl, je Vignette | 1 = adaptiv, 2 = informieren, 3 = abwarten, 4 = maladaptiv (horten), 5 = maladaptiv (verdraengen) | nominal | Bewältigungsmodus (adaptiv/maladaptiv) und Informationssuche | PMT/PADM | reaktion.*.Intercept reaktion_detail.* horten_extra_tage horten_tanken_anteil verdraengen_arzt_bonus handeln.reaktion_* | im Modell | Multinomiales Modell der Reaktion (Basis adaptiv). Datei daten/survey_vignetten.csv. Optionen 4/5 neutral formuliert, im Pretest auf soziale Erwünschtheit prüfen. Hortphasen und Verdrängungsdauer als feste Annahmen sind seit Nachtrag 7 entfallen; verbleibende Annahmen: horten_extra_tage, horten_tanken_anteil, verdraengen_arzt_bonus. Seit Review 2 (Nachtrag 7 von C): Die Gesamtreaktion geht als Kovariate ins Hazardmodell (handeln.reaktion_informieren/abwarten/horten/verdraengen); damit ist z. B. „abwarten“ nicht mehr verhaltensgleich mit „adaptiv“. |
| `VZ01-VZ03` | `-` | (automatisch) Verweildauer auf den Vignettenseiten | automatisch | Sekunden | metrisch | Datenqualität | - | - | Datenqualität | Speeder erkennen |
| `AC02` | `aufmerksamkeit_2` | Denken Sie an die letzte Situation: Gab es dort eine offizielle Warnung? | Einfachauswahl | 1 = ja, 0 = nein, -9 = weiß nicht | nominal | Datenqualität / Manipulationscheck | - | - | Datenqualität | Manipulationscheck NACH der Manipulation: nur berichten und in Sensitivitätsanalyse, NICHT zum Ausschluss (Aronow, Baron & Pinson 2019). |

### PMT-Skalen

| Kennung | Pipeline | Fragetext | Format | Werte | Messniveau | Konstrukt | Theorie | Modellparameter | Status | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| `SW01_01` | `schwere_1` | Ein mehrtägiger Stromausfall hätte für meinen Haushalt schwerwiegende Folgen. | Likert 5-stufig | 1-5 | ordinal (als metrisch behandelt) | PMT: Schweregrad (Bedrohung) | PMT | handeln.bedrohung handeln.bedrohung_x_bewaeltigung reaktion.*.bedrohung* | im Modell | Skala schwere = Mittelwert. Geht positiv in bedrohung ein. Items 02/03 präzisiert (Review). |
| `SW01_02` | `schwere_2` | Ohne Strom wäre die Versorgung meines Haushalts mit dem Nötigsten zum Essen und Trinken nach wenigen Tagen ernsthaft gefährdet. | Likert 5-stufig | 1-5 | ordinal (als metrisch behandelt) | PMT: Schweregrad (Bedrohung) | PMT | handeln.bedrohung handeln.bedrohung_x_bewaeltigung reaktion.*.bedrohung* | im Modell |  |
| `SW01_03` | `schwere_3` | Ein dreitägiger Stromausfall hätte ernste gesundheitliche Folgen für jemanden in meinem Haushalt. | Likert 5-stufig | 1-5 | ordinal (als metrisch behandelt) | PMT: Schweregrad (Bedrohung) | PMT | handeln.bedrohung handeln.bedrohung_x_bewaeltigung reaktion.*.bedrohung* | im Modell |  |
| `SW01_mw` | `schwere_c` | (abgeleitet) Mittelwert SW01_01-03 minus 3 | berechnet | -2 bis +2 | metrisch (Intervall) | PMT: Schweregrad | PMT | kaelte_schwere | abgeleitet | mindestens 2 von 3 Items gültig. In abm.py erhöht die Kältewelle schwere_c um kaelte_schwere (Erhebung über KS0s). Seit Fassung 2 im Entscheidungsmodell durch die Indizes bedrohung/bewaeltigung ersetzt; Spalte bleibt für Rückwärtskompatibilität. |
| `VU01_01` | `verwund_1` | Es ist wahrscheinlich, dass meine Region in den nächsten zehn Jahren von einem mehrtägigen Stromausfall betroffen ist. | Likert 5-stufig + weiß nicht | 1-5, -9 | ordinal (als metrisch behandelt) | PMT: Verwundbarkeit (Bedrohung) | PMT | handeln.bedrohung handeln.bedrohung_x_bewaeltigung reaktion.*.bedrohung* | im Modell | Geht positiv in bedrohung ein. weiß nicht nur hier (echtes Unwissen plausibel). Items 02/03 neu: persönliche statt vergleichende bzw. nationale Wahrscheinlichkeit. |
| `VU01_02` | `verwund_2` | Ich halte es für realistisch, dass ich selbst einmal einen mehrtägigen Stromausfall erlebe. | Likert 5-stufig + weiß nicht | 1-5, -9 | ordinal (als metrisch behandelt) | PMT: Verwundbarkeit (Bedrohung) | PMT | handeln.bedrohung handeln.bedrohung_x_bewaeltigung reaktion.*.bedrohung* | im Modell |  |
| `VU01_03` | `verwund_3` | Mein Wohnort wäre bei einem großflächigen Stromausfall wahrscheinlich mehrere Tage ohne Strom. | Likert 5-stufig + weiß nicht | 1-5, -9 | ordinal (als metrisch behandelt) | PMT: Verwundbarkeit (Bedrohung) | PMT | handeln.bedrohung handeln.bedrohung_x_bewaeltigung reaktion.*.bedrohung* | im Modell |  |
| `BE01_01` | `belohn_1` | Nicht an einen möglichen Stromausfall zu denken, gibt mir ein ruhigeres Gefühl. | Likert 5-stufig | 1-5 | ordinal (als metrisch behandelt) | PMT: Belohnungen des Nichtstuns (Bedrohung) | PMT | handeln.bedrohung handeln.bedrohung_x_bewaeltigung reaktion.*.bedrohung* | im Modell | maladaptive rewards: geht NEGATIV in bedrohung ein (Bedrohung = Schwere + Verwundbarkeit - Belohnungen). |
| `BE01_02` | `belohn_2` | Bei einem Stromausfall einfach abzuwarten, erspart mir Mühe und Aufregung. | Likert 5-stufig | 1-5 | ordinal (als metrisch behandelt) | PMT: Belohnungen des Nichtstuns (Bedrohung) | PMT | handeln.bedrohung handeln.bedrohung_x_bewaeltigung reaktion.*.bedrohung* | im Modell |  |
| `BE01_03` | `belohn_3` | Abzuwarten hat den Vorteil, dass ich mir den Weg spare, falls der Strom bald wiederkommt. | Likert 5-stufig | 1-5 | ordinal (als metrisch behandelt) | PMT: Belohnungen des Nichtstuns (Bedrohung) | PMT | handeln.bedrohung handeln.bedrohung_x_bewaeltigung reaktion.*.bedrohung* | im Modell |  |
| `FU01_01` | `furcht_1` | Der Gedanke an einen mehrtägigen Stromausfall macht mir Angst. | Likert 5-stufig | 1-5 | ordinal (als metrisch behandelt) | PMT: Furcht (optionaler Mediator) | PMT | reaktion.*.furcht* handeln.furcht_c | im Modell | getrennt von Schweregrad (Rogers 1975). Erwartung: verstärkt maladaptive Reaktion bei niedriger Bewältigung. Seit Review 2 wirkt Furcht auch direkt auf das Losgehen (handeln.furcht_c). |
| `FU01_02` | `furcht_2` | Ein mehrtägiger Stromausfall würde mich sehr beunruhigen. | Likert 5-stufig | 1-5 | ordinal (als metrisch behandelt) | PMT: Furcht (optionaler Mediator) | PMT | reaktion.*.furcht* handeln.furcht_c | im Modell |  |
| `FU01_03` | `furcht_3` | Wenn ich mir einen mehrtägigen Stromausfall vorstelle, werde ich nervös. | Likert 5-stufig | 1-5 | ordinal (als metrisch behandelt) | PMT: Furcht (optionaler Mediator) | PMT | reaktion.*.furcht* handeln.furcht_c | im Modell |  |
| `AC01_01` | `aufmerksamkeit_1` | Damit wir sehen, dass Sie aufmerksam lesen: Bitte wählen Sie bei dieser Aussage stimme eher nicht zu. | Likert 5-stufig (Seite P1, vor der Manipulation) | korrekt = 2 | nominal (richtig/falsch) | Datenqualität | - | - | Datenqualität | Instructed Response Item. Liegt VOR den Vignetten, darf daher für Ausschlüsse genutzt werden. |
| `RE01_01` | `wirks_1` | Wenn ich mich während eines Stromausfalls rechtzeitig mit dem Nötigsten versorge, schützt das meinen Haushalt wirksam. | Likert 5-stufig | 1-5 | ordinal (als metrisch behandelt) | PMT: Handlungswirksamkeit (Bewältigung) | PMT | handeln.bewaeltigung handeln.bedrohung_x_bewaeltigung reaktion.*.bewaeltigung | im Modell | Geht positiv in bewaeltigung ein. Item 02 ersetzt (alte Fassung überschnitt sich mit der abhängigen Variable). |
| `RE01_02` | `wirks_2` | Wer sich während eines Stromausfalls selbst versorgt, kommt besser durch die Krise als jemand, der auf Hilfe wartet. | Likert 5-stufig | 1-5 | ordinal (als metrisch behandelt) | PMT: Handlungswirksamkeit (Bewältigung) | PMT | handeln.bewaeltigung handeln.bedrohung_x_bewaeltigung reaktion.*.bewaeltigung | im Modell |  |
| `RE01_03` | `wirks_3` | Selbst vorzusorgen verringert die Folgen eines Stromausfalls für meinen Haushalt deutlich. | Likert 5-stufig | 1-5 | ordinal (als metrisch behandelt) | PMT: Handlungswirksamkeit (Bewältigung) | PMT | handeln.bewaeltigung handeln.bedrohung_x_bewaeltigung reaktion.*.bewaeltigung | im Modell |  |
| `SE01_01` | `selbstw_1` | Ich traue mir zu, während eines mehrtägigen Stromausfalls das Nötigste zum Essen und Trinken außer Haus zu besorgen. | Likert 5-stufig | 1-5 | ordinal (als metrisch behandelt) | PMT: Selbstwirksamkeit (Bewältigung) | PMT | handeln.bewaeltigung handeln.bedrohung_x_bewaeltigung reaktion.*.bewaeltigung | im Modell | Geht positiv in bewaeltigung ein. Items präzisiert (je ein Inhalt). |
| `SE01_02` | `selbstw_2` | Ich wüsste, wo in meiner Umgebung ich mich während eines Stromausfalls versorgen könnte. | Likert 5-stufig | 1-5 | ordinal (als metrisch behandelt) | PMT: Selbstwirksamkeit (Bewältigung) | PMT | handeln.bewaeltigung handeln.bedrohung_x_bewaeltigung reaktion.*.bewaeltigung | im Modell |  |
| `SE01_03` | `selbstw_3` | Ich könnte nötige Besorgungen auch ohne Handy und ohne Kartenzahlung erledigen. | Likert 5-stufig | 1-5 | ordinal (als metrisch behandelt) | PMT: Selbstwirksamkeit (Bewältigung) | PMT | handeln.bewaeltigung handeln.bedrohung_x_bewaeltigung reaktion.*.bewaeltigung | im Modell |  |
| `SE01_mw` | `selbstwirksamkeit_c` | (abgeleitet) Mittelwert SE01_01-03 minus 3 | berechnet | -2 bis +2 | metrisch (Intervall) | PMT: Selbstwirksamkeit | PMT | - | abgeleitet | mindestens 2 von 3 Items gültig Seit Fassung 2 im Entscheidungsmodell durch die Indizes bedrohung/bewaeltigung ersetzt; Spalte bleibt für Rückwärtskompatibilität. |
| `RC01_01` | `kosten_1` | Während eines Stromausfalls loszugehen, wäre für mich mit großem Aufwand verbunden. | Likert 5-stufig | 1-5 | ordinal (als metrisch behandelt) | PMT: Handlungskosten (Bewältigung) | PMT | handeln.bewaeltigung handeln.bedrohung_x_bewaeltigung reaktion.*.bewaeltigung aktion.*.kosten_c | im Modell | Geht NEGATIV in bewaeltigung ein (Bewältigung = Wirksamkeit + Selbstwirksamkeit - Kosten). Items 02/03 auf Kosten statt Angst bzw. Absicht umformuliert. Seit Review 2 auch im Ziel-MNL (aktion.*.kosten_c): PADM, Wahrnehmung der Schutzhandlungen bei der Wahl. |
| `RC01_02` | `kosten_2` | Unterwegs zu sein wäre während eines Stromausfalls für mich gefährlich (z. B. Dunkelheit, Verkehr ohne Ampeln). | Likert 5-stufig | 1-5 | ordinal (als metrisch behandelt) | PMT: Handlungskosten (Bewältigung) | PMT | handeln.bewaeltigung handeln.bedrohung_x_bewaeltigung reaktion.*.bewaeltigung aktion.*.kosten_c | im Modell |  |
| `RC01_03` | `kosten_3` | Lange Wartezeiten vor Geschäften oder Apotheken wären für mich eine große Belastung. | Likert 5-stufig | 1-5 | ordinal (als metrisch behandelt) | PMT: Handlungskosten (Bewältigung) | PMT | handeln.bewaeltigung handeln.bedrohung_x_bewaeltigung reaktion.*.bewaeltigung aktion.*.kosten_c | im Modell |  |
| `IX:bedrohung` | `bedrohung` | (abgeleitet) z(schwere) + z(verwund) - z(belohn), erneut standardisiert | berechnet | z-Wert | metrisch | PMT: Bedrohungseinschätzung | PMT | handeln.bedrohung handeln.bedrohung_x_bewaeltigung | abgeleitet | gängige Vereinfachung (Summenindex), in 02_auswertung.py dokumentiert. Alternative: latente Faktoren aus CFA. |
| `IX:bewaeltigung` | `bewaeltigung` | (abgeleitet) z(wirks) + z(selbstw) - z(kosten), erneut standardisiert | berechnet | z-Wert | metrisch | PMT: Bewältigungseinschätzung | PMT | handeln.bewaeltigung handeln.bedrohung_x_bewaeltigung kampagne_bewaeltigung | abgeleitet | wie bedrohung kampagne_bewaeltigung: Szenario-Hebel (Standard 0), verschiebt diesen Index. |

### PADM: Warnungen, Akteure, Informationssuche

| Kennung | Pipeline | Fragetext | Format | Werte | Messniveau | Konstrukt | Theorie | Modellparameter | Status | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| `WK01_01` | `kanal_app` | Ich habe eine Warn-App auf dem Handy (z. B. NINA, KATWARN). | ja/nein + weiß nicht | SoSci 1 = ja -> 1, 2 = nein -> 0, -9 -> fehlend | nominal (dichotom) | PADM: Warnkanal (Empfang) | PADM | padm.empfang.app warnkanaele empfang_pro_stunde | im Modell | Anteil ja = Empfangswahrscheinlichkeit je Kanal; im ABM funktioniert app/cb/social nur mit Mobilfunk. warnkanaele (welche Kanäle die Behörden nutzen) und empfang_pro_stunde (Ankommen pro Stunde) sind Szenario-Annahmen; die Befragung liefert, wer einen Kanal überhaupt hat. |
| `WK01_02` | `kanal_cb` | Ich habe schon einmal eine Warnung direkt aufs Handy bekommen, ohne App (Cell Broadcast, z. B. am Warntag). | ja/nein + weiß nicht | SoSci 1 = ja -> 1, 2 = nein -> 0, -9 -> fehlend | nominal (dichotom) | PADM: Warnkanal (Empfang) | PADM | padm.empfang.cb warnkanaele empfang_pro_stunde | im Modell |  |
| `WK01_03` | `kanal_radio` | Ich höre regelmäßig Radio. | ja/nein + weiß nicht | SoSci 1 = ja -> 1, 2 = nein -> 0, -9 -> fehlend | nominal (dichotom) | PADM: Warnkanal (Empfang) | PADM | padm.empfang.radio warnkanaele empfang_pro_stunde | im Modell |  |
| `WK01_04` | `kanal_batterieradio` | Ich habe ein Radio, das ohne Steckdose funktioniert (Batterie, Kurbel, Solar; Autoradio zählt hier nicht). | ja/nein + weiß nicht | SoSci 1 = ja -> 1, 2 = nein -> 0, -9 -> fehlend | nominal (dichotom) | PADM: Warnkanal (Empfang) | PADM | padm.empfang.batterieradio warnkanaele empfang_pro_stunde | im Modell | ersetzt MB05. Seit 17.12.2026 ohne Autoradio (Kettenprüfung B6); das steht jetzt in WK01_08. |
| `WK01_05` | `kanal_sirene` | In meiner Wohnung kann ich eine Sirene hören. | ja/nein + weiß nicht | SoSci 1 = ja -> 1, 2 = nein -> 0, -9 -> fehlend | nominal (dichotom) | PADM: Warnkanal (Empfang) | PADM | padm.empfang.sirene warnkanaele empfang_pro_stunde | im Modell |  |
| `WK01_06` | `kanal_nachbarn` | Nachbarn würden mir Bescheid sagen. | ja/nein + weiß nicht | SoSci 1 = ja -> 1, 2 = nein -> 0, -9 -> fehlend | nominal (dichotom) | PADM: Warnkanal (Empfang) | PADM | padm.empfang.nachbarn empfang_pro_stunde netz_haus_rate | im Modell | netz_haus_rate (Warnung im selben Haus, V2) ist Annahme; WK01_06 und NZ01 begrenzen sie. |
| `WK01_07` | `kanal_social` | Ich verfolge Nachrichten in sozialen Medien (z. B. Facebook, Instagram, WhatsApp-Gruppen). | ja/nein + weiß nicht | SoSci 1 = ja -> 1, 2 = nein -> 0, -9 -> fehlend | nominal (dichotom) | PADM: Warnkanal (Empfang) | PADM | padm.empfang.social warnkanaele empfang_pro_stunde | im Modell |  |
| `WK01_08` | `kanal_autoradio` | Ich habe Zugang zu einem Auto mit Radio, in dem ich bei einem Stromausfall Nachrichten hören könnte. | ja/nein + weiß nicht | SoSci 1 = ja -> 1, 2 = nein -> 0, -9 -> fehlend | nominal (dichotom) | PADM: Warnkanal (Empfang) | PADM | autoradio_rate | im Modell | Seit 17.12.2026 (Kettenprüfung B6), getrennt vom Batterieradio WK01_04. Im ABM bisher über auto (MA04) genähert; kanal_autoradio ist genauer. autoradio_rate (5 % je Stunde bewusst ins Auto) ist Annahme. |
| `BA01_01` | `beachten_1` | Wenn ich eine offizielle Warnung erhalte, lese oder höre ich sie vollständig. | Likert 5-stufig | 1-5 | ordinal (als metrisch behandelt) | PADM: Beachten von Warnungen | PADM | padm.beachten.* handeln.warnung_x_beachten padm.beachten_steigung | im Modell | Skala beachten = Mittelwert. Im ABM: Wahrscheinlichkeit, eine empfangene Warnung zu beachten. handeln.warnung_x_beachten: Warnung wirkt stärker bei hoher Beachtung (Review 2, PADM). padm.beachten_steigung: Steigung der Beachtenswahrscheinlichkeit über die Skala. |
| `BA01_02` | `beachten_2` | Unter vielen Meldungen und Nachrichten fallen mir offizielle Warnungen sofort auf. | Likert 5-stufig | 1-5 | ordinal (als metrisch behandelt) | PADM: Beachten von Warnungen | PADM | padm.beachten.* handeln.warnung_x_beachten padm.beachten_steigung | im Modell | Review 2: alte Fassung „Offizielle Warnungen nehme ich ernst.“ maß eher Glaubwürdigkeit (Überschneidung mit Vertrauen AK01); jetzt Aufmerksamkeit. |
| `BA01_03` | `beachten_3` | Wenn eine offizielle Warnung kommt, achte ich sofort darauf, auch wenn ich gerade beschäftigt bin. | Likert 5-stufig | 1-5 | ordinal (als metrisch behandelt) | PADM: Beachten von Warnungen | PADM | padm.beachten.* handeln.warnung_x_beachten padm.beachten_steigung | im Modell |  |
| `VS01_01` | `verstehen_1` | Ich weiß, was die Sirenensignale in Deutschland bedeuten. | Likert 5-stufig | 1-5 | ordinal (als metrisch behandelt) | PADM: Verstehen von Warnungen | PADM | padm.verstehen.* sirene_verstehen_faktor | im Modell | Skala verstehen = Mittelwert. Item 01 ist Wissen (Sirenensignale), 02/03 Verständnis; Struktur in CFA prüfen. sirene_verstehen_faktor (Sirene allein wird schlechter verstanden) ist Annahme; prüfbar über VS01_01 und den Vignetteneffekt warnkanal = sirene. |
| `VS01_02` | `verstehen_2` | Wenn ich eine offizielle Warnung zu einem Stromausfall erhalte, weiß ich, was ich tun soll. | Likert 5-stufig | 1-5 | ordinal (als metrisch behandelt) | PADM: Verstehen von Warnungen | PADM | padm.verstehen.* unklar_info_bonus | im Modell | unklar_info_bonus: beachtet, aber nicht verstanden -> eher informieren. Annahme; prüfbar über verstehen × RK = informieren. |
| `VS01_03` | `verstehen_3` | Offizielle Warnungen sind für mich verständlich formuliert. | Likert 5-stufig | 1-5 | ordinal (als metrisch behandelt) | PADM: Verstehen von Warnungen | PADM | padm.verstehen.* | im Modell |  |
| `AK01_01` | `vertrauen_behoerden_1` | Den Behörden (z. B. Stadt, Kreis, Katastrophenschutz) vertraue ich in einer Krise. | Likert 5-stufig | 1-5 | ordinal (als metrisch behandelt) | PADM: Wahrnehmung der Akteure (Vertrauenswürdigkeit) | PADM | handeln.vertrauen_behoerden* reaktion.*.vertrauen_behoerden* padm.beachten.vertrauen_behoerden* padm.verstehen.vertrauen_behoerden* vertrauen_verschiebung | im Modell | Zweier-Skala je Akteur (Mittelwert). Feuerwehr und THW bewusst als eine Akteursgruppe. vertrauen_verschiebung: Szenario-Hebel (Standard 0), verschiebt vertrauen_behoerden. |
| `AK01_02` | `vertrauen_behoerden_2` | Die Behörden wissen in einer solchen Krise, was zu tun ist. | Likert 5-stufig | 1-5 | ordinal (als metrisch behandelt) | PADM: Wahrnehmung der Akteure (Expertise) | PADM | handeln.vertrauen_behoerden* reaktion.*.vertrauen_behoerden* padm.beachten.vertrauen_behoerden* padm.verstehen.vertrauen_behoerden* vertrauen_verschiebung | im Modell |  |
| `AK01_03` | `vertrauen_hilfsorg_1` | Feuerwehr und THW vertraue ich in einer Krise. | Likert 5-stufig | 1-5 | ordinal (als metrisch behandelt) | PADM: Wahrnehmung der Akteure (Vertrauenswürdigkeit) | PADM | aktion.*.vertrauen_hilfsorg_c | im Modell | Seit Review 2 im Ziel-MNL (aktion.*.vertrauen_hilfsorg_c): Vertrauen in Feuerwehr/THW beeinflusst die Wahl der Anlaufstelle u. a. |
| `AK01_04` | `vertrauen_hilfsorg_2` | Feuerwehr und THW wissen in einer solchen Krise, was zu tun ist. | Likert 5-stufig | 1-5 | ordinal (als metrisch behandelt) | PADM: Wahrnehmung der Akteure (Expertise) | PADM | aktion.*.vertrauen_hilfsorg_c | im Modell |  |
| `AK01_05` | `vertrauen_medien_1` | Den Medien (Radio, Fernsehen, Zeitungen) vertraue ich in einer Krise. | Likert 5-stufig | 1-5 | ordinal (als metrisch behandelt) | PADM: Wahrnehmung der Akteure (Vertrauenswürdigkeit) | PADM | reaktion.*.vertrauen_medien_c | im Modell | Seit Review 2 im Reaktions-MNL (reaktion.*.vertrauen_medien_c). |
| `AK01_06` | `vertrauen_medien_2` | Die Medien informieren in einer solchen Krise sachkundig. | Likert 5-stufig | 1-5 | ordinal (als metrisch behandelt) | PADM: Wahrnehmung der Akteure (Expertise) | PADM | reaktion.*.vertrauen_medien_c | im Modell |  |
| `AK01_07` | `verantwortung_behoerden` | Für den Schutz der Bevölkerung in einer solchen Krise sehe ich vor allem die Behörden in der Verantwortung. | Likert 5-stufig | 1-5 | ordinal (als metrisch behandelt) | PADM: Wahrnehmung der Akteure (Schutzverantwortung) | PADM | reaktion.*.verantwortung_behoerden_c | im Modell | Review 2: dritte PADM-Dimension der Akteurswahrnehmung (neben Vertrauenswürdigkeit und Expertise; Lindell & Perry 2012). Hohe Werte können eigene Vorsorge senken (Verantwortung abgegeben); Hypothese für die Auswertung. Neue Spalte, von 01 noch zu simulieren. Seit Nachtrag 7 im Reaktions-MNL (reaktion.*.verantwortung_behoerden_c). |
| `IS01_01` | `info_suche` | Wenn ich eine offizielle Warnung erhalte, suche ich zuerst nach weiteren Informationen, bevor ich etwas unternehme. | Likert 5-stufig | 1-5 | ordinal (als metrisch behandelt) | PADM: Informationssuche | PADM | reaktion.*.info_suche* unklar_info_bonus info_dauer | im Modell | Seit Review 2 Item 1 einer 3-Item-Skala (IS01_01-03); Skala info_suche = Mittelwert (info_suche_c im Modell). Verhaltensseite: RK = informieren. info_dauer (Stunden der Informationssuche) ist Annahme. |
| `IS01_02` | `info_suche_2` | Bevor ich mich nach einer Warnung für etwas entscheide, frage ich andere (z. B. Familie, Nachbarn), wie sie die Lage einschätzen. | Likert 5-stufig | 1-5 | ordinal (als metrisch behandelt) | PADM: Informationssuche | PADM | reaktion.*.info_suche* unklar_info_bonus info_dauer | im Modell | Review 2: zweites/drittes Item der Skala Informationssuche (vorher Einzelitem). Neue Spalte, von 01 noch zu simulieren. |
| `IS01_03` | `info_suche_3` | Nach einer offiziellen Warnung prüfe ich, ob andere Quellen (z. B. Radio, Internet) dasselbe melden. | Likert 5-stufig | 1-5 | ordinal (als metrisch behandelt) | PADM: Informationssuche | PADM | reaktion.*.info_suche* unklar_info_bonus info_dauer | im Modell |  |
| `IQ01_01` | `info_radio` | Radio | ja/nein | SoSci 1 = ja -> 1, 2 = nein -> 0 | nominal (dichotom) | PADM: Informationsquellen | PADM | padm.info_quelle.radio | im Modell | Im ABM: wohin informationssuchende Agenten gehen (Anlaufstelle erzeugt Nachfrage). |
| `IQ01_02` | `info_internet` | Handy oder Internet (soweit verfügbar) | ja/nein | SoSci 1 = ja -> 1, 2 = nein -> 0 | nominal (dichotom) | PADM: Informationsquellen | PADM | padm.info_quelle.internet | im Modell |  |
| `IQ01_03` | `info_nachbarn` | Nachbarn, Bekannte | ja/nein | SoSci 1 = ja -> 1, 2 = nein -> 0 | nominal (dichotom) | PADM: Informationsquellen | PADM | padm.info_quelle.nachbarn | im Modell |  |
| `IQ01_04` | `info_anlaufstelle` | Anlaufstelle oder Feuerwehr vor Ort | ja/nein | SoSci 1 = ja -> 1, 2 = nein -> 0 | nominal (dichotom) | PADM: Informationsquellen | PADM | padm.info_quelle.anlaufstelle info_aufwand | im Modell | info_aufwand (Auskunft braucht 1/4 Platz an der Anlaufstelle) ist Annahme. |
| `IQ01_05` | `info_aushang` | Aushänge (z. B. am Rathaus oder an Geschäften) | ja/nein | SoSci 1 = ja -> 1, 2 = nein -> 0 | nominal (dichotom) | PADM: Informationsquellen | PADM | padm.info_quelle.aushang | im Modell |  |

### Compound-Vignetten

| Kennung | Pipeline | Fragetext | Format | Werte | Messniveau | Konstrukt | Theorie | Modellparameter | Status | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| `VT02x01-x02` | `netz, kaelte` | (versteckt) gezogener Compound-Typ in Slot 1-2 | Zufallsgenerator, Urne ohne Zurücklegen | 1-4 | nominal | Compound-Faktoren | PADM | - | Annahme→Erhebung | 1 = Netz ok/kein Frost, 2 = Netz ok/Frost, 3 = Netz weg/kein Frost, 4 = Netz weg/Frost. netzausfall_ab und kaelte_ab sind Szenario-Einstellungen, die Vignette liefert die Verhaltensreaktion darauf. |
| `KH01-KH02` | `handeln_compound, aktion_compound` | Würden Sie in den nächsten 24 Stunden Ihre Wohnung verlassen? Wenn ja, wohin zuerst? (Compound-Situation) | Einfachauswahl | 0-6 wie VH | nominal | Verhalten unter Compound Event | PADM | kaelte_arzt_bonus kaelte_waerme_bonus kaelte_abreise_bonus netz_anlaufstelle_bonus netz_arzt_bonus | Annahme→Erhebung | kaelte_arzt_bonus = Unterschied im MNL-Nutzen von apotheke_arzt zwischen kaelte = 1 und kaelte = 0. kaelte_waerme_bonus bzw. kaelte_abreise_bonus = derselbe Unterschied für anlaufstelle bzw. gebiet_verlassen, geschätzt nur bei heizung_ohne_strom = 0 (MB06), als Interaktion kaelte × (1 − heizung_ohne_strom). netz_anlaufstelle_bonus = Unterschied im MNL-Nutzen von anlaufstelle zwischen netz = 1 und netz = 0. netz_arzt_bonus = dasselbe für apotheke_arzt. |
| `KA01-KA02` | `arzt_persoenlich` | (nur bei Netzausfall) Angenommen, Sie oder jemand in Ihrem Haushalt bräuchte in dieser Situation ein Rezept oder ärztlichen Rat. Was würden Sie tun? | Einfachauswahl (Filter: netz = 1) | 1 = sofort persönlich hingehen, 2 = hingehen wenn dringend, 3 = abwarten, 4 = anderer Weg (Nachbarn, Anlaufstelle), 5 = weiß nicht | ordinal | Verhalten bei Netzausfall | PADM | netz_arzt_bonus | Annahme→Erhebung | Wortlaut entschärft (Grund nicht mehr vorgegeben). Anteil 1+2 zeigt Umschwenken vom Telefon auf den persönlichen Weg. |
| `KN01-KN02` | `notruf_ort` | (nur bei Netzausfall) Angenommen, Sie müssten in dieser Situation einen Notruf absetzen (z. B. Rettungsdienst). Wohin würden Sie gehen? | Einfachauswahl (Filter: netz = 1) | 1 = Anlaufstelle, 2 = Feuer-/Polizeiwache, 3 = Nachbarn mit Festnetz/Funk, 4 = Krankenhaus/Praxis, 5 = wüsste es nicht | nominal | Erreichbarkeit bei Netzausfall | PADM | netz_anlaufstelle_bonus | Annahme→Erhebung | Ergänzt KH: Anteil 1 (+2, falls Wachen im Modell als Anlaufstelle zählen) zeigt, ob Menschen die Anlaufstelle als Notrufort kennen. Anteil 5 = Informationsbedarf (Ergebnis für Kommunikation der Behörden). |
| `KS01-KS02` | `bedrohung_compound` | Wie bedrohlich wäre diese Situation für Sie? | 5-stufig | 1-5 | ordinal (als metrisch behandelt) | PMT: Schweregrad (situativ) | PMT | kaelte_schwere | Annahme→Erhebung | kaelte_schwere = Mittelwert(KS \| kaelte = 1) - Mittelwert(KS \| kaelte = 0), in Skalenpunkten wie schwere_c. Am besten als Within-Effekt im Mixed Model. |
| `KI01-KI02` | `infoquelle_compound` | Angenommen, die Behörden geben in dieser Situation eine neue Warnung heraus. Wie würden Sie am ehesten davon erfahren? | Einfachauswahl | 1 = Handy, 2 = Radio, 3 = Nachbarn, 4 = Lautsprecher/Aushang, 5 = gar nicht | nominal | PADM: Empfang (situativ) | PADM | empfang_pro_stunde lautsprecher_empfang | Annahme→Erhebung | jetzt hypothetisch formuliert (vorher durch den Vignettentext vorgegeben). Anteil KI != 5 unter netz = 1 prüft, wie gut Warnungen ohne Mobilfunk ankommen (empfang_pro_stunde für radio/batterieradio/sirene/nachbarn). lautsprecher_empfang (5 % je Stunde tagsüber) ist Annahme; KI zeigt, wie viele über Lautsprecher/Aushang mit einer Warnung rechnen. |
| `KT01-KT02` | `vorrat_tage_kaelte` | Wie viele Tage würden Ihre Vorräte in dieser Situation noch reichen? | Zahl (alle Bedingungen) | 0-60 Tage | metrisch | Vorsorge | - | kaelte_verbrauch | Annahme→Erhebung | NEU in allen vier Bedingungen: kaelte_verbrauch = Verhältnis KT(kaelte = 0) / KT(kaelte = 1), innerhalb der Person wenn beide gezogen. |
| `KW01-KW02` | `waerme_strategie` | (nur bei Frost) Ihre Wohnung kühlt immer weiter aus. Was würden Sie als Erstes tun, um sich warm zu halten? | Einfachauswahl (Filter: kaelte = 1) | 1 = zu Hause bleiben (Decken, warme Kleidung), 2 = zu einer Wärmestube / Anlaufstelle gehen, 3 = zu Verwandten oder Freunden außerhalb fahren, 4 = zu Nachbarn mit Ofen oder Kamin gehen, 5 = weiß nicht | nominal | Verhalten bei Kälte | - | kaelte_waerme_bonus kaelte_abreise_bonus warm_schwelle kalt_schwelle waerme_dauer_min waerme_dauer_max | Annahme→Erhebung | Getrennt nach MB06 auswerten: Anteil 2 bzw. 3 bei heizung_ohne_strom = 0 gegenüber = 1 stützt kaelte_waerme_bonus bzw. kaelte_abreise_bonus. Antwort 4 (Nachbarschaftshilfe) ist im Modell bisher nicht vorgesehen. warm_schwelle/kalt_schwelle (ab welcher Innentemperatur Kälte das Verhalten verändert) sind Annahmen; KW zeigt die Reaktion bei Kälte, eine Frage nach der Schwelle selbst gibt es nicht (Kandidat für den Pretest). waerme_dauer_min/max (4–8 h Aufenthalt in der Wärmestube) sind Annahmen. |

### Verhalten unterwegs und danach

| Kennung | Pipeline | Fragetext | Format | Werte | Messniveau | Konstrukt | Theorie | Modellparameter | Status | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| `AV01` | `geduld` | Wie lange würden Sie höchstens in einer Schlange warten, bevor Sie aufgeben? | Einfachauswahl | 1 = <0.5 h, 2 = 0.5-1 h, 3 = 1-2 h, 4 = 2-4 h, 5 = 4-6 h, 6 = >6 h | ordinal | Verhalten unterwegs | - | geduld_stunden | Annahme→Erhebung | Klassenmitten 0.25 / 0.75 / 1.5 / 3 / 5 / 8 h. In abm.py heute ein Wert für alle (6 h). Mit Daten als Verteilung pro Agent. |
| `AV02` | `neuer_versuch` | Wenn Sie aufgeben und ohne Einkauf nach Hause gehen: Wann würden Sie es frühestens erneut versuchen? | Einfachauswahl | 1 = 1-2 h, 2 = 3-6 h, 3 = nächster Tag, 4 = gar nicht | ordinal | Verhalten unterwegs | - | ruhe_nach_aufgeben | Annahme→Erhebung | Klassenmitten 1.5 / 4.5 / 24 h. Option sofort woanders jetzt in AV08 getrennt. Selbstprognose: im ABM als Spannweite nutzen. |
| `AV08` | `anderes_geschaeft` | Wenn vor dem Geschäft eine lange Schlange steht: Würden Sie es zuerst in einem anderen Geschäft versuchen? | Einfachauswahl | 1 = ja, 2 = nein, 3 = weiß nicht | nominal | Verhalten unterwegs | - | ausverkauft_malus warnung_stau_malus | Erweiterung | im räumlichen ABM (st_augustin/) relevant: Ausweichen auf andere Schlangen. ausverkauft_malus und warnung_stau_malus (Ausweichen bei ausverkauft bzw. Stau) sind Annahmen; AV08 misst die Ausweichbereitschaft. |
| `AV03` | `einkauf_tage` | Wenn Sie erfolgreich einkaufen können und es keine Mengenbegrenzung gibt: Für wie viele Tage würden Sie einkaufen? | Zahl | 0-30 Tage | metrisch | Vorsorge | PMT | nachkauf_tage horten_extra_tage | Annahme→Erhebung | Median als Startwert. Sehr hohe Werte = Hinweis auf maladaptives Horten (vgl. RK = 4). horten_extra_tage: Abstand der hohen AV03-Werte (RK = 4) zum Median als Anhaltspunkt. |
| `AV04` | `pause_nach_erfolg` | Nachdem Sie sich erfolgreich versorgt haben: Wann würden Sie frühestens wieder losgehen? | Einfachauswahl | 1 = selber Tag, 2 = nächster Tag, 3 = nach 2 Tagen, 4 = wenn Vorräte zur Neige gehen | ordinal | Verhalten danach | - | ruhe_nach_versorgung ruhe_anteil_vorrat ruhe_min ruhe_max ruhe_streuung folge_schwelle_tage | Annahme→Erhebung | Klassenmitten 6 / 24 / 48 h. Antwort 4: keine feste Ruhezeit, Vorrat entscheidet. Ruhezeit nach Nachtrag 6 (Anteil des Vorrats, Grenzen 8–36 h, Streuung) ist Annahme; AV04 liefert Spannweite und Streuung (Klassenmitten), AV03 den Vorrat danach. folge_schwelle_tage (Nachkauf bei unter einem Tag Vorrat) ist Annahme; AV04 Option 4 („erst wenn die Vorräte zur Neige gehen“) passt dazu. |
| `AV05` | `not_tempo` | Ihre Vorräte sind aufgebraucht und der Strom ist weiter weg. Wie schnell würden Sie losgehen? | Einfachauswahl | 1 = <1 h, 2 = <3 h, 3 = <6 h, 4 = <12 h, 5 = später/gar nicht | ordinal | Verhalten in Not | - | not_wahrscheinlichkeit folge_rate | Annahme→Erhebung | Umrechnung: Wer innerhalb von T Stunden geht, hat eine Stunden-Wahrscheinlichkeit p mit 1 - (1 - p)^T = 0.5, also p = 1 - 0.5^(1/T) mit T = Klassenobergrenze. folge_rate (bei knappem Vorrat 20 % je Stunde) ist Annahme; AV05 fragt das Tempo bei aufgebrauchtem Vorrat und begrenzt sie nach oben. |
| `AV07` | `abreise_tanken` | Angenommen, Sie würden mit dem Auto zu Verwandten oder Freunden außerhalb fahren: Würden Sie vor der Abfahrt tanken? | Einfachauswahl (Filter: MA04 = 1) | 1 = ja, 0 = nein, Tank reicht, -9 = weiß nicht | nominal (dichotom) | Verhalten unterwegs | - | abreise_tanken_anteil | Annahme→Erhebung | abreise_tanken_anteil = Anteil ja unter Personen mit Auto. Besser noch: nur unter denen, die in einer Vignette gebiet_verlassen gewählt haben. |

### N

| Kennung | Pipeline | Fragetext | Format | Werte | Messniveau | Konstrukt | Theorie | Modellparameter | Status | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| `NF01` | `akut_reaktion` | (Akutfall: zweiter Abend, 23 Uhr, hohes Fieber bei Kind bzw. Person im Haushalt, kein Handynetz) Was würden Sie in dieser Situation als Erstes tun? | Einfachauswahl | 1 = anlaufstelle, 2 = wache, 3 = nachbarn, 4 = klinik_selbst, 5 = zuhause_warten, 6 = weiß nicht -> fehlend | nominal | Reaktion auf Akutfall | PADM: Schutzhandlung | akut_arzt_bonus | Annahme→Erhebung | Seit 17.12.2026 (Kettenprüfung B16). Mit Kind (MA03 = ja) betrifft es das Kind. Anteil 5 = wer nachts wartet (prüft den Nachtfaktor bei Akutfällen, B7); Anteile 1–4 = wohin. akut_arzt_bonus ist bisher gesetzt. |
| `AS01` | `kennt_anlaufstelle` | Wissen Sie, wo die nächste Notfall-Anlaufstelle (z. B. Katastrophenschutz-Leuchtturm) für Ihre Wohnung ist? | Einfachauswahl | 1 = ja -> 1; 2 = davon gehört, aber nicht wo -> 0; 3 = nein -> 0 | nominal (dichotom) | Wissen über Anlaufstellen | PADM: Informationsstand | anlaufstelle_unbekannt_malus | im Modell | Seit 17.12.2026 (Kettenprüfung K13). Ersetzt die Näherung über IQ01_04. Steht nach allen Vignetten, damit die Frage nicht auf die Anlaufstelle aufmerksam macht. Selbstauskunft: im Pretest mit „wo genau?“ (Freitext) prüfen. anlaufstelle_unbekannt_malus ist Annahme. |

### Serious Game (Verknüpfung)

| Kennung | Pipeline | Fragetext | Format | Werte | Messniveau | Konstrukt | Theorie | Modellparameter | Status | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| `SU01` | `osss_1` | Wie viele Menschen stehen Ihnen so nahe, dass Sie sich auf sie verlassen können, wenn Sie ernste persönliche Probleme haben? | Einfachauswahl | 1 = keine, 2 = 1–2, 3 = 3–5, 4 = mehr als 5 | ordinal | Soziale Unterstützung | Soziales Kapital | - | Erweiterung | OSSS-3 (Kocalevent et al., 2018). ARBEITSÜBERSETZUNG: vor dem Einsatz durch den deutschen Wortlaut der Normierungsstudie ersetzen, sonst gelten die Normwerte nicht. |
| `SU02` | `osss_2` | Wie viel Anteilnahme und Interesse zeigen andere Menschen an dem, was Sie tun? | Einfachauswahl | 1 = keine … 5 = viel | ordinal | Soziale Unterstützung | Soziales Kapital | - | Erweiterung | OSSS-3 (Kocalevent et al., 2018). ARBEITSÜBERSETZUNG: vor dem Einsatz durch den deutschen Wortlaut der Normierungsstudie ersetzen, sonst gelten die Normwerte nicht. |
| `SU03` | `osss_3` | Wie leicht ist es für Sie, praktische Hilfe von Nachbarn zu bekommen, wenn Sie sie brauchen? | Einfachauswahl | 1 = sehr schwierig … 5 = sehr leicht | ordinal | Soziale Unterstützung (Nachbarn) | Soziales Kapital | hilfe_rate_tag | Annahme→Erhebung | OSSS-3 (Kocalevent et al., 2018). ARBEITSÜBERSETZUNG: vor dem Einsatz durch den deutschen Wortlaut der Normierungsstudie ersetzen, sonst gelten die Normwerte nicht. Alltagsanker für hilfe_rate_tag aus Sicht der Empfangenden; Kalibrierung, nicht 1:1. |
| `SU (abgeleitet)` | `osss_summe` | (abgeleitet) Summe OSSS-3 | berechnet | 3-14 (3–8 gering, 9–11 mittel, 12–14 stark) | metrisch | Soziale Unterstützung | Soziales Kapital | - | Erweiterung | Nur bei drei Antworten. Deutsche Norm 2008: M = 10,2, SD = 2,3 (Kocalevent et al., 2018); α = .64, eher Index als Skala. |
| `LN01_01` | `lsns_1` | Mit wie vielen Verwandten sehen oder hören Sie sich mindestens einmal im Monat? | Skala 6 Stufen | SoSci 1–6 -> 0 = keinem … 5 = neun oder mehr | ordinal | Soziales Netz Familie | Soziales Kapital | - | Erweiterung | LSNS-6 (Lubben et al., 2006). EIGENE ÜBERSETZUNG, keine offizielle deutsche Fassung; vor dem Einsatz TRAPD. Nutzung für Forschung erlaubt (Boston College, Formular an J. Lubben). |
| `LN01_02` | `lsns_2` | Mit wie vielen Verwandten fühlen Sie sich so wohl, dass Sie mit ihnen über Privates sprechen können? | Skala 6 Stufen | SoSci 1–6 -> 0 = keinem … 5 = neun oder mehr | ordinal | Soziales Netz Familie | Soziales Kapital | - | Erweiterung | LSNS-6 (Lubben et al., 2006). EIGENE ÜBERSETZUNG, keine offizielle deutsche Fassung; vor dem Einsatz TRAPD. Nutzung für Forschung erlaubt (Boston College, Formular an J. Lubben). |
| `LN01_03` | `lsns_3` | Wie vielen Verwandten fühlen Sie sich so nahe, dass Sie sie um Hilfe bitten könnten? | Skala 6 Stufen | SoSci 1–6 -> 0 = keinem … 5 = neun oder mehr | ordinal | Soziales Netz Familie | Soziales Kapital | netz_telefon_rate | Annahme→Erhebung | LSNS-6 (Lubben et al., 2006). EIGENE ÜBERSETZUNG, keine offizielle deutsche Fassung; vor dem Einsatz TRAPD. Nutzung für Forschung erlaubt (Boston College, Formular an J. Lubben). _03/_06 (um Hilfe bitten) = helfende Kanten F/B; netz_telefon_rate (Familie/Bekannte über 1 km) bleibt Annahme. |
| `LN01_04` | `lsns_4` | Mit wie vielen Freunden sehen oder hören Sie sich mindestens einmal im Monat? | Skala 6 Stufen | SoSci 1–6 -> 0 = keinem … 5 = neun oder mehr | ordinal | Soziales Netz Freunde | Soziales Kapital | - | Erweiterung | LSNS-6 (Lubben et al., 2006). EIGENE ÜBERSETZUNG, keine offizielle deutsche Fassung; vor dem Einsatz TRAPD. Nutzung für Forschung erlaubt (Boston College, Formular an J. Lubben). |
| `LN01_05` | `lsns_5` | Mit wie vielen Freunden fühlen Sie sich so wohl, dass Sie mit ihnen über Privates sprechen können? | Skala 6 Stufen | SoSci 1–6 -> 0 = keinem … 5 = neun oder mehr | ordinal | Soziales Netz Freunde | Soziales Kapital | - | Erweiterung | LSNS-6 (Lubben et al., 2006). EIGENE ÜBERSETZUNG, keine offizielle deutsche Fassung; vor dem Einsatz TRAPD. Nutzung für Forschung erlaubt (Boston College, Formular an J. Lubben). |
| `LN01_06` | `lsns_6` | Wie vielen Freunden fühlen Sie sich so nahe, dass Sie sie um Hilfe bitten könnten? | Skala 6 Stufen | SoSci 1–6 -> 0 = keinem … 5 = neun oder mehr | ordinal | Soziales Netz Freunde | Soziales Kapital | netz_telefon_rate | Annahme→Erhebung | LSNS-6 (Lubben et al., 2006). EIGENE ÜBERSETZUNG, keine offizielle deutsche Fassung; vor dem Einsatz TRAPD. Nutzung für Forschung erlaubt (Boston College, Formular an J. Lubben). _03/_06 (um Hilfe bitten) = helfende Kanten F/B; netz_telefon_rate (Familie/Bekannte über 1 km) bleibt Annahme. |
| `LN (abgeleitet)` | `lsns_summe, lsns_isoliert` | (abgeleitet) Summe LSNS-6 und Isolation | berechnet | 0-30; isoliert = Summe < 12 | metrisch / dichotom | Soziale Isolation | Soziales Kapital | - | Erweiterung | Nur vollständig. Grenzwert 12 laut Literatur, in Lubben et al. (2006) nachzulesen. Prüfwert für isoliert im Netz (Annahme allein ab 75: 15 %, sonst 5 %). |
| `NZ01` | `nachbarn_kontakte` | Wie viele Ihrer Nachbarinnen und Nachbarn (im Haus oder in der Straße) kennen Sie so gut, dass Sie bei ihnen klingeln und um etwas bitten würden? | Einfachauswahl | keine/1/2/3–4/5–8/9+ -> 0/1/2/3,5/6,5/10 | ordinal (als Zahl: Klassenmitte) | Netz Nachbarschaft | Soziales Kapital | netz_haus_rate | Annahme→Erhebung | EIGENE ADAPTION (nicht validiert), siehe survey/vorschlag_nachbarschaftshilfe.md. Grad der Schicht N (Annahme 4, Spanne 2–8); mit MA08/MA12 nach Haus und Straße trennen. |
| `NZ02` | `verwandte_ausserhalb` | Haben Sie Verwandte oder Freunde außerhalb Ihrer Region, bei denen Sie bei Bedarf mehrere Tage unterkommen könnten? | ja/nein/weiß nicht | 1 = ja -> 1, 2 = nein -> 0, 3 -> fehlend | nominal (dichotom) | Netz außerhalb | PADM: Förderer (Abreise) | - | Annahme→Erhebung | EIGENE ADAPTION (nicht validiert), siehe survey/vorschlag_nachbarschaftshilfe.md. Ersetzt verwandte_ausserhalb p = 0,7 (bevoelkerung/netz_annahmen.json) -> abreise_mit_ziel. |
| `NZ03` | `nachbar_chat` | Sind Sie in einer Chat-Gruppe mit Nachbarn aus Ihrem Haus oder Ihrer Straße (z. B. WhatsApp, Signal, nebenan.de)? | ja/nein | 1 = ja -> 1, 2 = nein -> 0 | nominal (dichotom) | Netz digital | PADM: Warnkanal | netz_gruppe_rate | Annahme→Erhebung | EIGENE ADAPTION (nicht validiert), siehe survey/vorschlag_nachbarschaftshilfe.md. Mitgliedschaft digitale Gruppe (Annahme p = 0,2). In Online-Stichproben nach oben verzerrt, gewichten. netz_gruppe_rate (Weitergabe je Stunde) bleibt Annahme. |
| `VT03` | `hilfe_vorrat_tage` | (Zufallsgenerator) eigener Vorrat in HB01 | Zufall 1 von 3 | 1 = 1 Tag, 2 = 3 Tage, 3 = eine Woche -> 1/3/7 | ordinal (experimentell) | Split-Ballot | - | - | Erweiterung | Experimentelle Variation des eigenen Vorrats in HB01; schätzt hilfe_schwelle_tage. |
| `HB01` | `hilfe_abgeben` | (Ältere Nachbarin, allein, am zweiten Tag ohne Wasser; eigener Vorrat %vorrat%) Würden Sie ihr etwas davon abgeben? | Einfachauswahl | 1 = sicher nicht … 5 = sicher ja | ordinal | Hilfebereitschaft im Blackout | Soziales Kapital / prosoziales Verhalten | hilfe_rate_tag hilfe_schwelle_tage | Annahme→Erhebung | EIGENE ADAPTION (nicht validiert), siehe survey/vorschlag_nachbarschaftshilfe.md. Absicht, nicht Verhalten: überschätzt Hilfe (soziale Erwünschtheit, schutzwürdige Empfängerin). hilfe_rate_tag kalibrieren (nicht 1:1); hilfe_schwelle_tage = Vorrat bei 50 % Bereitschaft (logistische Kurve über VT03). |
| `HB02` | `nachsehen` | Gibt es in Ihrer Nähe ältere oder hilfsbedürftige Menschen, bei denen Sie während eines solchen Stromausfalls von sich aus nachsehen würden? | Einfachauswahl | 1 = kenne_niemanden, 2 = eher_nicht, 3 = erster_tag, 4 = spaeter | nominal | Nachsehen bei Älteren | Soziales Kapital | nachsehen_rate_tag nachsehen_abstand_h | Annahme→Erhebung | EIGENE ADAPTION (nicht validiert), siehe survey/vorschlag_nachbarschaftshilfe.md. Anteil erster_tag/spaeter begrenzt nachsehen_rate_tag und nachsehen_abstand_h (Kalibrierung). |
| `HB03` | `hilfe_suche` | Angenommen, Ihnen selbst gehen am zweiten Tag Wasser und Essen aus. An wen würden Sie sich zuerst wenden? | Einfachauswahl | 1 = haus, 2 = strasse, 3 = familie, 4 = freunde, 5 = anlaufstelle, 6 = niemand | nominal | Hilfesuche | PADM: Schutzhandlung | - | Erweiterung | EIGENE ADAPTION (nicht validiert), siehe survey/vorschlag_nachbarschaftshilfe.md. Gewicht der Schichten N/F/B gegenüber dem Leuchtturm; niemand = sucht keine Hilfe. Im Modell bisher implizit. |
| `TC01_01` | `teilnahmecode` | (intern, nicht sichtbar) Teilnahmecode für das Spiel; auf der Endseite angezeigt | interne Variable, per PHP erzeugt (Seite mit SG02) | 6 Zeichen aus ABCDEFGHJKLMNPQRSTUVWXYZ23456789; Zeichen 6 = Prüfziffer A[(1k1+3k2+5k3+7k4+9k5) mod 32] | nominal (ID) | Verknüpfung Survey ↔ Spiel | - | - | Verknüpfung | Verknüpfungsvariable, kein Modellparameter. Steht in survey/export/personen_echt.csv als letzte Spalte teilnahmecode; über sie werden die Spiel-Logs (game/, Referenz game/teilnahmecode.py) denselben Personen zugeordnet. export_sosci.py prüft die Prüfziffer; ungültige oder doppelte Codes werden gemeldet und leer gelassen. Pseudonym im Sinne von Art. 4 Nr. 5 DSGVO. Ersetzt den früheren Platzhalter SG01. |
| `SG02` | `-` | Möchten Sie jetzt das Online-Spiel spielen? | Einfachauswahl | 1 = ja, 0 = nein | nominal | Verknüpfung | - | - | Datenqualität | Selbstselektion ins Spiel dokumentieren; in der Auswertung als Kontrollgröße für game_verschiebung nutzen. |

### Serious-Game-Log (Paket A, game/)

| Kennung | Pipeline | Fragetext | Format | Werte | Messniveau | Konstrukt | Theorie | Modellparameter | Status | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| `GL:stunde` | `stunde, log_stunde` | (Serious Game) Spielstunde des Entscheidungsmoments | Log, automatisch | 1-72 | metrisch | Dauer | - | handeln.log_stunde | im Modell | Quelle: game/ (Paket A), Datei daten/game_long.csv |
| `GL:warnung` | `warnung` | (Serious Game) Warnung im Spiel angezeigt | Log, automatisch | 0/1 | nominal | Warnung | - | - | im Modell | im Spiel ab Stunde 12, nicht randomisiert |
| `GL:nachbarn` | `nachbarn` | (Serious Game) Anteil sichtbarer Nachbar-Avatare, die unterwegs sind | Log, automatisch | 0-0.75 | metrisch | Sozialer Einfluss | - | handeln.nachbarn | im Modell | im Spiel an die Stunde gekoppelt (nicht unabhängig variiert). Empfehlung an Paket A: randomisieren, dann trägt das Spiel eigene Information zu beta_nachbarn bei. |
| `GL:handeln` | `handeln` | (Serious Game) Spielfigur verlässt in dieser Stunde die Wohnung | Log, automatisch | 0/1 | nominal | Verhalten | - | game_verschiebung | im Modell | Datenquelle game = 1. Koeffizient von game = Absichts-Verhaltens-Lücke. |
| `GL:aktion` | `aktion` | (Serious Game) Ziel der Spielfigur | Log, automatisch | 4 Aktionen | nominal | Verhalten | - | - | Erweiterung | derzeit nur die Survey-Antworten gehen ins MNL. Mit Daten: Aktionswahl im Spiel vs. Survey vergleichen. |
| `GL:reaktionszeit_s` | `reaktionszeit_s` | (Serious Game) Zeit bis zur Entscheidung | Log, automatisch | Sekunden | metrisch | Datenqualität | - | - | Datenqualität |  |
| `GL:sichtbar` | `-` | (Serious Game, geplant) Anzeigedauer der Nachbar-Avatare variieren und Effekt auf handeln messen | Log, automatisch | Stunden | metrisch | Soziale Wahrnehmung (PADM: soziale Hinweisreize) | PADM | sichtbar_stunden | Annahme→Erhebung | ersetzt Frage AV06 (gestrichen: Selbstauskunft über Gedächtnisprozesse ist unzuverlässig, Nisbett & Wilson 1977). |

### Abschluss

| Kennung | Pipeline | Fragetext | Format | Werte | Messniveau | Konstrukt | Theorie | Modellparameter | Status | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| `ZE01` | `ernsthaft_ende` | Haben Sie die Fragen ernsthaft beantwortet? | Einfachauswahl | 1 = ja, 2 = nein | nominal | Datenqualität | - | - | Datenqualität | Ergänzt ZS01 am Anfang. Ausschluss bei 2 (präregistrieren). |
| `ZE02` | `-` | Möchten Sie uns noch etwas mitteilen (z. B. Unklarheiten bei Fragen)? | offener Text | Text | - | Pretest | - | - | Datenqualität |  |

## Vom Export zur Pipeline

Der Export aus SoSci Survey / LimeSurvey ist **breit** (eine Zeile pro Person). Die Pipeline erwartet die Dateien,
die in [`variablen_pmt_padm.md`](variablen_pmt_padm.md) verbindlich beschrieben sind. Kurzfassung:

**Allgemein:** SoSci-Wert −9 („weiß nicht“, „keine Angabe“) und −1 (nicht gezeigt) → fehlend. Ja/Nein-Skalen
(WK01, IQ01) speichert SoSci als 1 = ja, 2 = nein → 1/0. Einfachauswahl „ja/nein“ (MA03, MA04 …): 1 = ja → 1, 2 = nein → 0.

**`daten/personen.csv`** (eine Zeile pro Person): Spalte `pipeline_variable` im Codebook oben, z. B.
`schwere_1..3` = SW01_01..03, `verwund_1..3` = VU01_01..03, `belohn_1..3` = BE01, `wirks_1..3` = RE01,
`selbstw_1..3` = SE01, `kosten_1..3` = RC01, `furcht_1..3` = FU01, `kanal_*` = WK01_01..07, `beachten_*` = BA01,
`verstehen_*` = VS01, `vertrauen_*` = AK01_01..06, `info_suche` = IS01_01, `info_*` = IQ01_01..05,
`mobil_eingeschraenkt` = (MA09 ≥ 2), `bus` = MA10, `pflege` = MA11, `strom_geraet` = MB07, `medikamente_kuehl` = MB08,
`vorrat_tage` = MB03, falls gültig, sonst MB02, bei 21 gekappt.

**`daten/survey_long.csv`** (eine Zeile pro Person × Slot × Zeitraum, 15 Zeilen pro Person)

```
für jede Person, für Slot s = 1..3, für Zeitraum t = 1..5:
    typ        = VT01x0s                                   # 1..32
    warnkanal  = ["keine", "app", "sirene", "nachbar"][(typ - 1) // 8]
    warnung    = 1 wenn warnkanal != "keine", sonst 0
    umwelt     = ((typ - 1) // 4) % 2
    nachbarn   = [0, 0.25, 0.5, 0.75][(typ - 1) % 4]
    stunde     = [3, 12, 24, 48, 72][t - 1]                 # Ende des Zeitraums
    intervall_h= [3, 9, 12, 24, 24][t - 1]                  # Länge des Zeitraums
    antwort    = VH{5*(s-1)+t:02d} - 1                       # SoSci 1–7 -> Code 0–6
    handeln    = 1 wenn antwort in 1..6, sonst 0
    aktion     = ["", "einkaufen", "tanken", "apotheke_arzt", "anlaufstelle", "gebiet_verlassen", "anderes"][antwort]
    vignette   = s - 1;  slot = s
```

**`daten/survey_vignetten.csv`** (eine Zeile pro Person × Slot): Vignettenfaktoren wie oben plus
`reaktion` = ["adaptiv", "informieren", "abwarten", "maladaptiv", "maladaptiv"][RK0s − 1] und
`reaktion_detail` = "horten" bei RK0s = 4, "verdraengen" bei RK0s = 5.

**`daten/compound.csv`**: Compound-Vignetten `KH0s` (SoSci 1–7 → Code 0–6) mit `netz`, `kaelte` aus VT02x0s.

**Echte Daten:** `survey/export_sosci.py <SoSci-Export.csv>` schreibt nach `survey/export/` (nicht veröffentlichen):
`personen_echt.csv` (Spalten wie `daten/personen.csv`, dazu die neuen Spalten `verantwortung_behoerden`, `info_suche_2`,
`info_suche_3`, solange 01 sie noch nicht erzeugt, und `teilnahmecode` am Ende), `survey_long_echt.csv`,
`survey_vignetten_echt.csv`, `compound_echt.csv` (Formate wie oben), `qualitaet_echt.csv` und `ausschluesse.md`
(Flussdiagramm). Person-IDs beginnen bei 1.000.000. Ausschlussstufen: EI01 ≠ 1 (immer), FINISHED ≠ 1, ZS01 = 2,
ZE01 = 2, AC01_01 ≠ 2, TIME_RSI > 2,0 (mit `--alle` nur EI01). Echte und simulierte Daten nie gemeinsam schätzen.
Selbsttest: `--test`.

**`daten/game_long.csv`** kommt direkt aus dem Spiel-Log (Paket A). Die Spalte `person` wird über den Teilnahmecode
`TC01_01` zugeordnet (6 Zeichen, Prüfziffer, Referenz `game/teilnahmecode.py`). Ungültige oder doppelte Codes meldet
`export_sosci.py` und lässt sie leer.
