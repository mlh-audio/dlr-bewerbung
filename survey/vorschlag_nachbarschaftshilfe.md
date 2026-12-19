# Vorschlag: Fragenmodul Nachbarschaftshilfe und soziales Netz

**Stand:** 19.12.2026. **Umgesetzt am 19.12.2026 nach Marvins Freigabe:** der empfohlene Kern. Er steht im Fragebogen als Block H auf den Seiten 19–20 unter den Kennungen SU01–SU03 (OSSS-3), LN01 (LSNS-6), NZ01–NZ03 (N1, N4, N5), HB01–HB03 (H1, H3, H4) und VT03 (Vorrat in H1). Nicht aufgenommen wurden N2/N3, H2, die DEAS-Fragen und die kollektive Wirksamkeit. Die Kennungen im Text unten (SN…, HN…) sind die alten Arbeitsnamen.
**Anlass:** In V2 hängt das Ergebnis stark an der Nachbarschaftshilfe: Mit Hilfe sind in Y1 4,8 % unversorgt, ohne Hilfe 12,9 %. Wie stark diese Hilfe ist, setzt das Modell bisher nur per Annahme (`daten/szenario.json`, Block `netz_v2`; Netzaufbau in `bevoelkerung/netz_schnittstelle.md`). Das Modul soll diese Annahmen durch Daten ersetzen oder wenigstens eingrenzen.

---

## 1. Empfehlung in Kürze

Ein neues Modul mit **zwei Teilen**. Beide Teile stehen auf einer eigenen Seite **nach den Compound-Vignetten** und vor dem Akutfall.

| Teil | Inhalt | Items | Zeit | Empfehlung |
|---|---|---|---|---|
| A | **OSSS-3** (Oslo Social Support Scale) | 3 | ca. 25 s | **aufnehmen** |
| A | **LSNS-6** (Lubben Social Network Scale, Kurzform) | 6 | ca. 45 s | **aufnehmen** |
| A | Netzstruktur, eigene Fragen N1, N4, N5 | 3 | ca. 25 s | **aufnehmen** |
| B | Blackout-Hilfe, eigene Adaption H1, H3, H4 (H1 mit Zufallsvariante) | 3 | ca. 40 s | **aufnehmen** |
| | **Kern zusammen** | **15** | **ca. 2,3 min** | |
| A | Netzstruktur N2/N3 (wer wohnt in der Stadt bzw. zu Fuß erreichbar) | 2 | ca. 20 s | optional, empfohlen, wenn die Zeit reicht |
| B | Blackout-Hilfe H2 (wie vielen Haushalten man abgibt) | 1 | ca. 10 s | optional |
| A | **DEAS** 708/710: geleistete und erhaltene Hilfe im Haushalt in den letzten 12 Monaten | 2 (+1) | ca. 20 s | optional; der einzige Bezug auf *tatsächliches* Verhalten |
| A | **Kollektive Wirksamkeit** (Sampson; deutsch nach Gerstner et al. 2019) | 5–10 | 30–60 s | **nicht aufnehmen** (Begründung in Abschnitt 3.3) |
| | **Mit allen Optionen** | **20** | **ca. 3,2 min** | |

Die Zeitangaben sind Richtwerte: etwa 5–8 s je Matrix-Item und 8–12 s je Einzelfrage. Sie sind im Pretest zu messen.

**Warum diese Auswahl?** Die Netz-Schnittstelle braucht drei Arten von Größen:
1. **Wie groß ist das Netz und wo liegt es?** Familie, Freunde, Nachbarn, Verwandte außerhalb, Isolation. Das liefern LSNS-6 und N1–N5.
2. **Wie verlässlich ist Hilfe im Alltag?** Das liefert OSSS-3, mit deutschen Normwerten als Vergleich.
3. **Wie verhält man sich im Blackout?** Geben, nachsehen, um Hilfe bitten. Dafür gibt es keine etablierte Skala, daher die eigenen Items H1–H4.

Die kollektive Wirksamkeit misst etwas Drittes, nämlich ein Merkmal des Viertels. Sie lässt sich nur über viele Befragte je Viertel sinnvoll auswerten. Bei einer bundesweiten Stichprobe von rund 1.000 Personen ist das nicht möglich (Abschnitt 3.3).

---

## 2. Die Items

**Kennzeichnung:**
- **[etabliert]** Wortlaut aus der Quelle übernommen. Die deutsche Fassung ist wo nötig noch zu prüfen.
- **[Übersetzung]** Englisches Original, deutsch von uns übersetzt (Vorgehen in Abschnitt 5).
- **[eigene Adaption]** Neu formuliert in Anlehnung an die genannten Skalen. Nicht validiert; das muss so im Fragebogen-Dokument und im Report stehen.

### 2.1 OSSS-3 [etabliert, deutsche Normen]

Drei Items (Kocalevent et al., 2018, Abschnitt Methoden; Wortlaut hier sinngemäß deutsch):

| Kennung | Inhalt | Antworten |
|---|---|---|
| SN01_01 | Wie viele Menschen stehen Ihnen so nahe, dass Sie sich auf sie verlassen können, wenn Sie ernste persönliche Probleme haben? | keine / 1–2 / 3–5 / mehr als 5 |
| SN01_02 | Wie viel Anteilnahme und Interesse zeigen andere Menschen an dem, was Sie tun? | keine / wenig / weder viel noch wenig / etwas / viel |
| SN01_03 | Wie leicht ist es für Sie, praktische Hilfe von Nachbarn zu bekommen, wenn Sie sie brauchen? | sehr schwierig / schwierig / möglich / leicht / sehr leicht |

- **Auswertung:** Summe 3–14. Laut Kocalevent et al. heißt 3–8 geringe, 9–11 mittlere und 12–14 starke Unterstützung. In der deutschen Normstichprobe (2008, n = 2.524) liegt der Mittelwert bei 10,2 (SD 2,3).
- **Messgüte:** α = .64. Das ist für eine Kurzskala mit drei inhaltlich verschiedenen Items typisch. OSSS-3 ist eher ein **Index** als eine homogene Skala; für das Modell zählt ohnehin vor allem SN01_03.
- **Für das Modell:**
  - **SN01_03 (Hilfe von Nachbarn)** ist der direkteste Alltagsanker für `hilfe_rate` aus Nehmer-Sicht. Er zeigt auch, wie ungleich Hilfe verteilt ist, etwa nach Alter, allein lebend und Stockwerk.
  - Die Summe dient als Kontrollgröße und als Vergleich mit den Normwerten. So lässt sich prüfen, ob die Stichprobe sozial besser eingebunden ist als die Bevölkerung, was bei Online-Panels zu erwarten ist.
- **Zu prüfen:** der genaue deutsche Wortlaut. Kocalevent et al. 2018 geben im Artikel nur die englische Fassung an. Die deutsche Fassung aus der Normierungsstudie sollte bei den Autor:innen oder aus Dimitrov et al. (2025) beschafft werden.

### 2.2 LSNS-6 [Übersetzung]

Sechs Items, je drei für Familie und für Freunde (Lubben et al., 2006; Wortlaut aus dem LSNS-6-Bogen des Boston College):

| Kennung | Inhalt (Familie: Verwandte durch Geburt, Heirat, Adoption) | Antworten |
|---|---|---|
| SN02_01 | Mit wie vielen Verwandten sehen oder hören Sie sich mindestens einmal im Monat? | 0 / 1 / 2 / 3–4 / 5–8 / 9 und mehr (Codes 0–5) |
| SN02_02 | Mit wie vielen Verwandten fühlen Sie sich so wohl, dass Sie über Privates sprechen können? | ebenso |
| SN02_03 | Wie vielen Verwandten fühlen Sie sich so nahe, dass Sie sie um Hilfe bitten könnten? | ebenso |
| SN02_04–06 | dieselben drei Fragen für **Freunde** (einschließlich Freunden aus der Nachbarschaft) | ebenso |

- **Auswertung:** Summe 0–30; die Unterskalen Familie und Freunde gehen je von 0 bis 15. Den Grenzwert für soziale Isolation nennt die Literatur meist mit **unter 12**. Die Website verweist für den Grenzwert auf Lubben et al. (2006); dort ist er **noch nachzulesen**.
- **Für das Modell:**
  - **`isoliert`:** Den Anteil mit LSNS-6 unter 12, getrennt nach Alter und allein lebend, mit der Annahme „allein ab 75 etwa 15 %, sonst etwa 5 %“ vergleichen.
  - **Grad der Schichten F und B:** SN02_03 und SN02_06 („könnte um Hilfe bitten“) entsprechen am ehesten den *helfenden* Kanten. Das Modell rechnet mit Mittelwert 3 (Spanne 1–6) für Bekannte und 0–3 für Familie in der Stadt. LSNS zählt allerdings ohne Ortsbezug; den liefern N2/N3.
- **Lizenz:** Das Boston College erlaubt die Nutzung für die Forschung („You are welcome to use the LSNS for your research“). Erbeten wird ein kurzes Formular per E-Mail an J. Lubben. Eine **offizielle deutsche Fassung ist auf der Website nicht gelistet**; Deutsch ist dort als „wird ergänzt“ angekündigt. Lubben et al. (2006) hatten eine Hamburger Stichprobe; ob deren deutsche Fassung erhältlich ist, ist **zu prüfen** (Anfrage an die Autor:innen). Sonst eigene Übersetzung nach Abschnitt 5.

### 2.3 Netzstruktur [eigene Adaption]

Diese Fragen liefern, was die Netz-Schnittstelle direkt braucht und was keine etablierte Skala abfragt.

| Kennung | Fragetext | Antworten | Modellgröße (Annahme heute) |
|---|---|---|---|
| **N1** SN03 | Wie viele Ihrer Nachbarinnen und Nachbarn (im Haus oder in der Straße) kennen Sie so gut, dass Sie bei ihnen klingeln und um etwas bitten würden? | 0 / 1 / 2 / 3–4 / 5–8 / 9 und mehr (wie LSNS) | Schicht N: 4 Kontakte je Haushalt (Spanne 2–8); mit MA12/MA08 getrennt nach Haus und Straße |
| N2 SN04 | Wie viele der Verwandten und Freunde, die Sie um Hilfe bitten könnten, wohnen in Ihrer Stadt oder Gemeinde? | ebenso | Grad F + B in der Stadt (heute: Familie 0–3, Bekannte 3) |
| N3 SN05 | Und wie viele davon wohnen so nah, dass Sie in etwa 15 Minuten zu Fuß bei ihnen sind? | ebenso | Kanalbedingung „zu Fuß bis 1.000 m“ (`abstand_F`, `abstand_B`) |
| **N4** SN06 | Haben Sie Verwandte oder Freunde außerhalb Ihrer Region, bei denen Sie bei Bedarf mehrere Tage unterkommen könnten? | ja / nein / weiß nicht | `verwandte_ausserhalb` p = 0,7 (Spanne 0,5–0,9) → `abreise_mit_ziel` |
| **N5** SN07 | Sind Sie in einer Chat-Gruppe mit Nachbarn aus Ihrem Haus oder Ihrer Straße (z. B. WhatsApp, Signal, nebenan.de)? | ja / nein | digitale Gruppe p = 0,2 (Spanne 0,05–0,4) |

- **Bezüge zu vorhandenen Items:** WK01_06 („Nachbarn würden mir Bescheid sagen“) passt zu `netz_haus_rate`, IQ01_03 (Nachbarn als Infoquelle) zur Warnweitergabe. Beides bleibt, die neuen Fragen doppeln es nicht.
- **N2/N3:** Die Fragen beziehen sich auf die LSNS-Items und funktionieren deshalb nur, wenn LSNS-6 aufgenommen wird.

### 2.4 Hilfe im Blackout [eigene Adaption]

Etablierte Items zu Hilfe *während eines Stromausfalls* gibt es nicht. Die folgenden Fragen lehnen sich an OSSS-3 (praktische Hilfe von Nachbarn) und DEAS 708/710 (geleistete und erhaltene Hilfe) an. Sie sprechen dieselben Hilfeformen an wie das Modell (Wasser und Essen abgeben, nachsehen).

Gemeinsamer Einleitungstext: *„Stellen Sie sich noch einmal einen Stromausfall vor, der drei Tage dauert.“*

| Kennung | Fragetext | Antworten | Modellgröße |
|---|---|---|---|
| **H1** HN01 | Eine ältere Nachbarin, die allein lebt, hat am zweiten Tag kein Trinkwasser und kaum noch etwas zu essen. Sie selbst haben noch Vorräte für etwa **%vorrat%**. Würden Sie ihr etwas davon abgeben? | sicher nicht / eher nicht / vielleicht / eher ja / sicher ja | `hilfe_rate` (Bereitschaft) und **`hilfe_schwelle_tage`** (über die Zufallsvariante) |
| H2 HN02 | Wie vielen anderen Haushalten könnten und würden Sie in einer solchen Lage höchstens etwas abgeben? | keinem / einem / zwei / drei bis vier / fünf oder mehr | `hilfe_budget_h` (heute 48 Personenstunden ≈ 2 Tagesrationen) |
| **H3** HN03 | Gibt es in Ihrer Nähe ältere oder hilfsbedürftige Menschen, bei denen Sie während eines solchen Stromausfalls von sich aus nachsehen würden? | nein, ich kenne niemanden / nein, eher nicht / ja, schon am ersten Tag / ja, aber erst am zweiten Tag oder später | `nachsehen_rate`, `nachsehen_abstand_h`; Anteil „kenne niemanden“ als Gegenprobe zu Schicht N |
| **H4** HN04 | Angenommen, Ihnen selbst gehen am zweiten Tag Wasser und Essen aus. An wen würden Sie sich zuerst wenden? | Nachbarn im Haus / Nachbarn in der Straße / Familie in der Stadt / Freunde oder Bekannte in der Stadt / Notfall-Anlaufstelle / an niemanden, ich komme allein zurecht | Hilfesuche: Gewicht der Schichten N/F/B gegenüber dem Leuchtturm; Anteil „niemand“ ≈ Hilfe wird nicht gesucht |

**H1 mit Zufallsvariante (Split-Ballot).** `%vorrat%` wird zufällig gezogen: „1 Tag“, „3 Tage“ oder „eine Woche“, je ein Drittel der Befragten. So wird `hilfe_schwelle_tage` (heute „gibt ab, wer mehr als 2 Tage hat“) **experimentell** geschätzt und nicht erfragt. Bei rund 1.000 Befragten sind es etwa 330 je Variante. Das reicht, um einen Unterschied von etwa 10 Prozentpunkten im Anteil „eher/sicher ja“ zu erkennen (grob, zweiseitig 5 %, Power um 80 %; vor dem Einsatz mit `06_power_analyse.py` nachrechnen). Die Variante wird über einen SoSci-Zufallsgenerator gezogen, wie bei VT01, und mitgespeichert.

**Warum eine ältere Nachbarin?** Das Modell lässt vor allem Ältere ab 75, allein lebend, profitieren (`nachsehen_alter`). H1 fragt also genau den Fall, der im Modell zählt. Der Nachteil: Das Item misst Hilfe für eine besonders schutzwürdige Person und überschätzt damit die *allgemeine* Bereitschaft. Das muss im Report stehen. Eine Variation der Empfängerin (ältere Nachbarin oder junge Familie) wäre möglich, verdoppelt aber die Zahl der Zellen. Das empfehle ich erst für eine spätere Fassung.

**Soziale Erwünschtheit:** Hilfsbereitschaft wird in Befragungen deutlich überschätzt. Daher:
- Die Fragen sind konkret, mit Kosten für einen selbst (eigener Vorrat) und dem Ausweg „vielleicht“.
- Dazu kommen die DEAS-Items als Bezug auf *tatsächliches* Verhalten (Abschnitt 2.5).
- Im Modell sollte die Antwort nicht 1:1 als Wahrscheinlichkeit gelten (Abschnitt 4).

### 2.5 DEAS: tatsächliche Hilfe [etabliert, optional]

Der Wortlaut ist aus dem DEAS-2023-Instrumentenband übernommen (Fragen 708 und 710), nur leicht gekürzt.

| Kennung | Fragetext | Antworten |
|---|---|---|
| HN05 (DEAS 708) | Haben Sie während der letzten 12 Monate jemandem, der nicht in Ihrem Haushalt lebt, privat bei Arbeiten im Haushalt geholfen, z. B. beim Saubermachen, bei kleineren Reparaturen oder beim Einkaufen? | ja / nein |
| HN06 (DEAS 710) | Und umgekehrt: Hat Ihnen in den letzten 12 Monaten jemand, der nicht in Ihrem Haushalt lebt, bei Arbeiten im Haushalt geholfen, z. B. beim Saubermachen, bei kleineren Reparaturen oder beim Einkaufen? | ja / nein |
| HN07 (gekürzt nach DEAS 709) | Falls ja bei HN05: War darunter jemand aus Ihrer Nachbarschaft? | ja / nein |

- **Kürzung:** DEAS fragt nach bis zu fünf Personen und ihrer Beziehung. Für das Modell reicht die Frage, ob Nachbarn darunter waren. Das ist eine **gekürzte Adaption** und muss so gekennzeichnet werden.
- **Für das Modell:** Die Fragen sind ein Anker für *gezeigtes* Verhalten. Wer schon im Alltag Nachbarn hilft, sagt in H1 glaubwürdiger „ja“. Der Zusammenhang HN05 × H1 ist eine einfache Plausibilitätsprüfung. Über DEAS gibt es außerdem Vergleichswerte für Menschen ab 40 Jahren.
- **Nutzung:** Die Instrumente sind öffentlich dokumentiert (DOI 10.5156/DEAS.2023.D.001). Eine Lizenzangabe habe ich im Dokument nicht gefunden. Zitieren genügt nach üblicher Praxis; die Nutzungsbedingungen beim DZA/FDZ sind **zu prüfen**.

---

## 3. Abwägungen

### 3.1 Platzierung

Ich schlage **eine neue Seite nach den Compound-Vignetten** vor, vor der bisherigen Seite mit NF01, AS01 und SG02. Teil A steht vor Teil B. Ab Seite 19 verschieben sich die Seitennummern um eins, der Fragebogen hat dann 22 Seiten.

- **Nicht vor den Vignetten:** Die Kern-Vignetten variieren „Nachbarn unterwegs“ als sozialen Reiz. Fragen nach Nachbarn und Hilfe *vor* den Vignetten würden die Aufmerksamkeit auf genau diesen Faktor lenken (Reihenfolgeeffekt, wie bei AS01).
- **Nicht ganz am Ende:** Am Ende sinkt die Antwortqualität. Deshalb kommt das Modul vor Akutfall und Spielfrage, und es bleibt kurz.
- **Alternative:** Teil A (Netz, OSSS, LSNS) ist faktisch und wenig anfällig für Reihenfolge. Er könnte auch in Block M (Seiten 3–6) stehen. Das kürzt den späten Teil, kostet aber die Vorsicht beim Faktor Nachbarn. Ich empfehle die Platzierung nach den Vignetten.

### 3.2 Zeitbudget

Der Fragebogen liegt bei etwa 20 Minuten. Der Kern kostet etwa 2,3 Minuten, alles zusammen etwa 3,2 Minuten. Wenn das zu viel ist, lassen sich folgende Teile streichen:
1. **Sparvariante 1, etwa 1,6 min:** LSNS-6 auf die drei Hilfe-Items kürzen (SN02_03, SN02_06 und N1). Damit fällt der Isolations-Grenzwert weg, weil LSNS-6 nur vollständig validiert ist.
2. **Sparvariante 2:** FU01 oder Block A kürzen, wie schon im Pretestplan vorgesehen.

### 3.3 Warum keine kollektive Wirksamkeit

- **Ebene:** Kollektive Wirksamkeit ist ein Merkmal des *Viertels*. Gerstner et al. (2019) finden auf Ebene der Viertel nur **einen** Faktor, auf Ebene der Personen dagegen zwei (Zusammenhalt/Vertrauen und informelle Sozialkontrolle). Sinnvoll ist die Skala mit vielen Befragten je Viertel, etwa in den Bewohnerbefragungen in Köln und Essen. Bei einer bundesweiten Online-Stichprobe hat man kaum zwei Befragte je Viertel.
- **Inhalt:** Die Teilskala informelle Sozialkontrolle fragt nach Eingreifen bei Graffiti, Schulschwänzen oder Streit. Das passt zur Kriminologie, nicht zur Versorgung im Blackout.
- **Überschneidung:** Die Zusammenhalt-Items („Leute hier helfen einander“) überschneiden sich mit SN01_03 und H1.
- **Wann doch:** Bei einer **lokalen Erhebung in Sankt Augustin** mit Quoten je Stadtteil würde ich die Teilskala Zusammenhalt/Vertrauen (5 Items) aufnehmen. Dann ließe sie sich je Zone aggregieren und mit `hilfe_rate` je Zone verbinden. Die deutsche Item-Fassung aus Gerstner et al. (2019) bzw. Oberwittler et al. (2025) ist dafür noch zu beschaffen; den Volltext konnte ich nicht lesen.

---

## 4. Wie die Antworten ins Modell kommen

| Modellgröße (`netz_v2`) | heute (Annahme) | aus dem Modul | Weg |
|---|---|---|---|
| Schicht N, Kontakte je Haushalt | 4 (2–8) | N1 | Verteilung direkt übernehmen (Klassenmitten), getrennt nach Haus/Straße über MA08/MA12 |
| Schicht F/B in der Stadt | F 0–3, B 3 (1–6) | LSNS SN02_03/_06, N2 | Anteil der Hilfe-Kontakte in der Stadt |
| Abstand zu Fuß ≤ 1 km | aus Geometrie | N3 | Prüfwert für den Distanzabfall α |
| `isoliert` | 15 % (allein ab 75), sonst 5 % | LSNS-6 < 12 | Anteil nach Alter × allein |
| `verwandte_ausserhalb` | 0,7 | N4 | Anteil „ja“ |
| digitale Gruppe | 0,2 | N5 | Anteil „ja“ (bei Online-Stichprobe nach oben verzerrt, gewichten) |
| `hilfe_rate` | 0,15 je Kontakt und Stunde | H1, SN01_03, HN05 | **kalibriert, nicht 1:1:** Die Rate so wählen, dass der Anteil Hilfe-Empfänger im Modell zur Befragung passt (Anteil „eher/sicher ja“ × Anteil mit Kontakt) |
| `hilfe_schwelle_tage` | 2 Tage | H1-Split (1 Tag / 3 Tage / 1 Woche) | logistische Kurve über den eigenen Vorrat; Schwelle = Vorrat bei 50 % Bereitschaft |
| `hilfe_budget_h` | 48 Personenstunden | H2 | Klassenmitte × 24 h |
| `nachsehen_rate`, `nachsehen_abstand_h` | 0,1; 24 h | H3 | Anteil „ja, erster Tag“ bzw. „später“; Kalibrierung wie bei `hilfe_rate` |
| Hilfesuche, Gewicht N/F/B gegenüber Leuchtturm | implizit | H4 | Anteile je erste Anlaufstelle; „niemand“ = sucht keine Hilfe |

**Wichtig für den Report:** H1–H4 messen **Absichten in einer gedachten Lage**. Aus ihnen wird keine stündliche Rate abgelesen. Sie **begrenzen** die Rate, über die oben beschriebene Kalibrierung. Damit bleibt `hilfe_rate` eine Annahme, aber eine, die an Daten hängt. Im Report sollte stehen, dass Absichten tatsächliches Helfen meist überschätzen; HN05/HN06 helfen, diese Lücke grob abzuschätzen.

---

## 5. Übersetzung und Kennzeichnung

- **LSNS-6:**
  - Zuerst bei J. Lubben (Formular und Kontakt laut Website) und bei den Autor:innen der Hamburger Stichprobe nach einer deutschen Fassung fragen.
  - Sonst übersetzen nach dem **TRAPD-Schema**: zwei unabhängige Übersetzungen, Abgleich, Vortest, Dokumentation. Danach im kognitiven Pretest „Privates besprechen“ und „um Hilfe bitten“ prüfen.
- **OSSS-3:** Den deutschen Wortlaut der Normierungsstudie beschaffen (Kocalevent et al., 2018; Dimitrov et al., 2025). Nicht neu übersetzen, sonst gelten die Normwerte nicht.
- **Eigene Items (N1–N5, H1–H4, HN07):**
  - Im Codebook mit Status „eigene Adaption“ eintragen, dazu der Bezug (OSSS-3, LSNS-6, DEAS).
  - Im kognitiven Pretest prüfen: „von sich aus nachsehen“, „abgeben“ und der Zeitbezug „am zweiten Tag“.
- **Präregistrierung:** H1-Split und die Kalibrierungsregel für `hilfe_rate` vorab festlegen, damit die Daten die Regel nicht nachträglich bestimmen.

---

## 6. Quellen

Geprüft heißt: Titel und Kernangaben selbst gelesen. Alles andere ist als „zu prüfen“ markiert.

- **Kocalevent, R.-D., et al. (2018).** Social support in the general population: standardization of the Oslo social support scale (OSSS-3). *BMC Psychology, 6*, 31. https://doi.org/10.1186/s40359-018-0249-9
  - Geprüft: Items, Antwortformate, Summe 3–14, α = .64, Normwerte, Artikel unter CC BY 4.0.
  - Nicht geprüft: deutscher Wortlaut, Freigabe der Skala selbst; vollständige Autorenliste zu prüfen.
- **Dimitrov et al. (2025).** Altersnormen der OSSS-3 für 60- bis 85-Jährige in Deutschland. *European Journal of Ageing*. https://doi.org/10.1007/s10433-025-00867-9
  - Nur der Eintrag ist geprüft; Autoren und Titel sind zu prüfen.
- **Lubben, J., et al. (2006).** Performance of an abbreviated version of the Lubben Social Network Scale among three European community-dwelling older adult populations. *The Gerontologist, 46*(4), 503–513. https://doi.org/10.1093/geront/46.4.503
  - Geprüft: Fundstelle, Hamburger Stichprobe (laut Kurzfassung).
  - Nicht geprüft: Grenzwert unter 12, deutsche Fassung; den Titelwortlaut prüfen.
- **Boston College, Lubben Social Network Scale.** Website mit LSNS-6-Bogen, Nutzungserlaubnis und Übersetzungen: https://www.bc.edu/bc-web/schools/ssw/sites/lubben/description/permission-to-use-scales.html
  - Geprüft: sechs Items, Antworten 0–5, Summe 0–30, Nutzung für Forschung erlaubt, keine deutsche Fassung gelistet.
- **Simonson, J., et al. (2025).** Deutscher Alterssurvey (DEAS): Instrumente der DEAS-Erhebung 2023. Deutsches Zentrum für Altersfragen. https://doi.org/10.5156/DEAS.2023.D.001
  - Geprüft: Fragen 708, 709, 709a, 710 (Wortlaut).
  - Nicht geprüft: Nutzungsbedingungen.
- **Gerstner, D., Wickes, R., & Oberwittler, D. (2019).** Collective efficacy in Australian and German neighborhoods: Testing cross-cultural measurement equivalence and structural correlates in a multi-level SEM framework. *Social Indicators Research, 144*(3), 1151–1177. https://doi.org/10.1007/s11205-019-02081-4
  - Geprüft: Titel, Fundstelle, Zwei-Faktoren-Befund (laut Kurzfassung).
  - Nicht geprüft: deutsche Items und Lizenz, weil der Volltext nicht zugänglich war.
- **Oberwittler, D., Gerstner, D., & Natter (2025; Vorname zu prüfen).** Artikel zur Messinvarianz der kollektiven Wirksamkeit über die Zeit, Köln und Essen 2014 und 2020. *International Criminology*. https://doi.org/10.1007/s43576-025-00186-0
  - Nur die Kurzfassung ist gelesen; Titel und Autorenliste zu prüfen.
- **Sampson, R. J., Raudenbush, S. W., & Earls, F. (1997).** Neighborhoods and violent crime: A multilevel study of collective efficacy. *Science, 277*, 918–924.
  - Zu prüfen: die Item-Wortlaute (nur aus Sekundärquelle bekannt).
