# Änderungen am Live-SoSci-Projekt (agentic-model, ID 573374)

> **Stand 17.12.2026, umgesetzt:** Variante A ist erledigt. Das neue Live-Projekt hat die **ID 573432**; das alte Projekt 573374 ist archiviert. Im Live-Projekt wurde der MB03-Filter korrigiert (`MB02_01` statt `MB02`, weil die Variable einer Textfrage `MB02_01` heißt); der Generator ist nachgezogen. `sosci_hochladen.py pruefen 573432` meldet: Rubriken, Fragetypen, Fragetexte und alle Items stimmen überein. Der Rest dieser Datei dokumentiert den Weg dorthin.

**Stand:** 17.12.2026 · Quelle der Wahrheit: `sosci_fragen.py` → `sosci_projekt.xml` (gerade neu erzeugt) · Fragebogen-Doku: `fragebogen.md`
**Für:** den Thread, der das Live-Projekt im Browser pflegt.

Der Abgleich `sosci_hochladen.py pruefen 573374` (nur lesend) findet **119 Abweichungen** in Fragen und Items, dazu kommen Seitenablauf, PHP-Code und Texte, die die API nicht zeigt. Eine Änderung von Hand wäre fehleranfällig.

## Empfohlen: Variante A – neues Projekt aus der XML

1. In SoSci: neues Projekt anlegen über „Upload survey project (XML file)“ mit `survey/sosci_projekt.xml` (Titel z. B. „agentic-model v2 PMT/PADM“). Das alte Projekt 573374 **nicht löschen**, nur umbenennen in „agentic-model v1 (archiviert)“.
2. Von Hand setzen (stehen nicht im XML, siehe `sosci_xml.py`):
   - Zufällige Item-Reihenfolge bei SW01, VU01, BE01, FU01, RE01, SE01, RC01, BA01, VS01, AK01.
   - Pflichtantwort bei EI01 (sonst keine Pflichtfragen).
   - Min/Max bei Zahlen: MA01 18–110, MA02 1–20, MA12 0–60, MB02/MB03/KT01/KT02 0–60, AV03 0–30; MA07 genau 2 Ziffern.
   - VT01: 32 Zettel, 3 Ziehungen je Person, ohne Zurücklegen, „gleich häufig“. VT02: 4 Zettel, 2 Ziehungen.
3. Prüfen: `.venv/bin/python survey/sosci_hochladen.py pruefen <neue ID>` muss „OK“ melden.
4. Testlauf im Browser (Desktop und Smartphone-Ansicht):
   - Seite 5: MB03 erscheint nur bei MB02_01 > 0; MB04/MB07/MB08 nur bei EI02 = ja.
   - Seiten 11–13: Vignettentext mit eingesetzten Bausteinen (kein `%…%` sichtbar), fünf Zeitraum-Fragen untereinander, dann RK.
   - Seiten 15–16: bei Netzausfall keine Warn-App im Text, KN/KA sichtbar; KT immer sichtbar; KW nur bei Frost.
   - AV07 nur mit Auto.
5. Neue Projekt-ID an den Survey-Thread melden (für `README`, Memory und künftige Prüfläufe).

## Variante B – bestehendes Projekt ändern

Nur falls die ID 573374 erhalten bleiben muss. Dann alle Punkte unten umsetzen, zusätzlich den kompletten Seitenablauf und alle PHP-Blöcke aus `sosci_projekt.xml` (Element `<questionnaire>`, `attr id="content"`) übernehmen, die Textbausteine TX01–TX10 ersetzen und danach Schritte 2–4 aus Variante A.

### Inhaltliche Zusammenfassung

- **Neue Rubriken/Fragen:** ZS01, EI02, MA09–MA12, MB08, MB09, BE01, FU01, WK01, BA01, VS01, AK01, IS01, IQ01, VH04–VH15, RK01–RK03, AV08.
- **Typwechsel:** VH01–VH03 von Skala (Matrix) zu Einfachauswahl; neue Bedeutung: VH01–VH15 = Slot × Zeitraum.
- **Gestrichen:** AV06, MB05 (jetzt WK01_04). Nicht löschen, sondern in der Rubrik belassen und nicht mehr auf Seiten einbinden, falls Variante B.
- **Geänderte Texte:** MA06, MA08, MB03, MB06, MB07, SW01_02/03, VU01_02/03, RE01_02/03, SE01_01–03, RC01_02/03, KH, KI, KA, KT, AV02, AV03, AC01 (ohne „weiß nicht“), alle Textbausteine (Einleitung, Datenschutz, Vignette Winter + Zeiträume, Compound mit Uhrzeit und netzabhängigem Warnweg, Ende).
- **Ausweichoption „weiß nicht“** nur noch bei VU01 und WK01 (bisher bei allen PMT-Skalen).

### Vollständige Abweichungsliste (Ausgabe von `pruefen`, 17.12.2026)

Legende: FEHLT = Frage fehlt im Live-Projekt · TYP = falscher Fragetyp · FRAGETEXT/ITEMTEXT = Text weicht ab (gezeigt ist der *alte* Live-Text) · ITEM FEHLT = Item/Option fehlt · ZUSATZ-ITEM/ZUSATZFRAGEN = im Live-Projekt vorhanden, aber nicht mehr vorgesehen.

```
Projekt 573374: agentic-model (Ordner test573374)
   FEHLT        ZS01 (Ernsthaftigkeit zu Beginn)
   FEHLT        EI02 (Einwilligung)
   FRAGETEXT    MA06: Was ist Ihr höchster allgemeinbildender Schulabschluss?
   ITEMTEXT     MA06_01: (noch) kein Abschluss
   ITEMTEXT     MA06_02: Haupt-/Volksschule
   ITEMTEXT     MA06_03: Realschule/Mittlere Reife
   ITEMTEXT     MA06_04: Fachhochschulreife/Abitur
   ITEMTEXT     MA06_05: keine Angabe
   ITEM FEHLT   MA06_06
   ITEM FEHLT   MA06_07
   ITEM FEHLT   MA06_08
   ITEM FEHLT   MA06_09
   FRAGETEXT    MA08: Wie wohnen Sie?
   ITEMTEXT     MA08_01: Einfamilien-/Reihenhaus
   ITEMTEXT     MA08_02: Mehrfamilienhaus bis 4. Stock
   ITEMTEXT     MA08_03: Hochhaus (ab 5. Stock)
   ZUSATZ-ITEM  MA08_04
   FEHLT        MA09 (Merkmale Person/Haushalt)
   FEHLT        MA10 (Merkmale Person/Haushalt)
   FEHLT        MA11 (Merkmale Person/Haushalt)
   FEHLT        MA12 (Merkmale Person/Haushalt)
   FRAGETEXT    MB03: Wie viele Tage davon könnten Sie ohne Strom nutzen (also ohn
   FRAGETEXT    MB06: Können Sie Ihre Wohnung auch ohne Strom heizen (z. B. Kamin-
   FRAGETEXT    MB07: Ist jemand in Ihrem Haushalt auf strombetriebene medizinisch
   FEHLT        MB08 (Erfahrung, Vorsorge und Abhängigkeit von Strom)
   FEHLT        MB09 (Erfahrung, Vorsorge und Abhängigkeit von Strom)
   ZUSATZFRAGEN MB: MB05
   ITEMTEXT     SW01_02: Ohne Strom wäre unsere Versorgung mit Essen, Wasse
   ITEMTEXT     SW01_03: Ein Stromausfall von drei Tagen wäre für mich eine
   ITEMTEXT     VU01_02: Mein Haushalt wäre von einem längeren Stromausfall
   ITEMTEXT     VU01_03: Einen großflächigen, mehrtägigen Stromausfall in D
   FEHLT        BE01 (PMT Belohnungen des Nichtstuns)
   FEHLT        FU01 (PMT Furcht)
   ITEMTEXT     RE01_02: Bei einem längeren Stromausfall lohnt es sich, frü
   ITEMTEXT     RE01_03: Selbst aktiv zu werden, verringert die Folgen eine
   ITEMTEXT     SE01_01: Ich traue mir zu, mich während eines Stromausfalls
   ITEMTEXT     SE01_02: Ich wüsste, wo ich mich bei einem längeren Stromau
   ITEMTEXT     SE01_03: Auch ohne Kartenzahlung, Handy und Navigation könn
   ITEMTEXT     RC01_02: Ich hätte Sorge, während eines Stromausfalls unter
   ITEMTEXT     RC01_03: Lange Wartezeiten vor Geschäften oder Apotheken wü
   FEHLT        WK01 (PADM Warnkanäle)
   FEHLT        BA01 (PADM Beachten)
   FEHLT        VS01 (PADM Verstehen)
   FEHLT        AK01 (PADM Wahrnehmung der Akteure)
   FEHLT        IS01 (PADM Informationssuche)
   FEHLT        IQ01 (PADM Informationsquellen)
   TYP          VH01: SoSci scale, erwartet select
   FRAGETEXT    VH01: Situation 1 von 3 – Was würden Sie in der Stunde nach dem je
   ITEMTEXT     VH01_01: Der Strom ist seit 3 Stunden weg.
   ITEMTEXT     VH01_02: Der Strom ist seit 12 Stunden weg.
   ITEMTEXT     VH01_03: Der Strom ist seit 24 Stunden (einem Tag) weg.
   ITEMTEXT     VH01_04: Der Strom ist seit 48 Stunden (zwei Tagen) weg.
   ITEMTEXT     VH01_05: Der Strom ist seit 72 Stunden (drei Tagen) weg.
   ITEM FEHLT   VH01_06
   ITEM FEHLT   VH01_07
   TYP          VH02: SoSci scale, erwartet select
   FRAGETEXT    VH02: Situation 2 von 3 – Was würden Sie in der Stunde nach dem je
   ITEMTEXT     VH02_01: Der Strom ist seit 3 Stunden weg.
   ITEMTEXT     VH02_02: Der Strom ist seit 12 Stunden weg.
   ITEMTEXT     VH02_03: Der Strom ist seit 24 Stunden (einem Tag) weg.
   ITEMTEXT     VH02_04: Der Strom ist seit 48 Stunden (zwei Tagen) weg.
   ITEMTEXT     VH02_05: Der Strom ist seit 72 Stunden (drei Tagen) weg.
   ITEM FEHLT   VH02_06
   ITEM FEHLT   VH02_07
   TYP          VH03: SoSci scale, erwartet select
   FRAGETEXT    VH03: Situation 3 von 3 – Was würden Sie in der Stunde nach dem je
   ITEMTEXT     VH03_01: Der Strom ist seit 3 Stunden weg.
   ITEMTEXT     VH03_02: Der Strom ist seit 12 Stunden weg.
   ITEMTEXT     VH03_03: Der Strom ist seit 24 Stunden (einem Tag) weg.
   ITEMTEXT     VH03_04: Der Strom ist seit 48 Stunden (zwei Tagen) weg.
   ITEMTEXT     VH03_05: Der Strom ist seit 72 Stunden (drei Tagen) weg.
   ITEM FEHLT   VH03_06
   ITEM FEHLT   VH03_07
   FEHLT        VH04 (Kern-Vignetten: Zeiträume)
   FEHLT        VH05 (Kern-Vignetten: Zeiträume)
   FEHLT        VH06 (Kern-Vignetten: Zeiträume)
   FEHLT        VH07 (Kern-Vignetten: Zeiträume)
   FEHLT        VH08 (Kern-Vignetten: Zeiträume)
   FEHLT        VH09 (Kern-Vignetten: Zeiträume)
   FEHLT        VH10 (Kern-Vignetten: Zeiträume)
   FEHLT        VH11 (Kern-Vignetten: Zeiträume)
   FEHLT        VH12 (Kern-Vignetten: Zeiträume)
   FEHLT        VH13 (Kern-Vignetten: Zeiträume)
   FEHLT        VH14 (Kern-Vignetten: Zeiträume)
   FEHLT        VH15 (Kern-Vignetten: Zeiträume)
   FEHLT        RK01 (Kern-Vignetten: Gesamtreaktion)
   FEHLT        RK02 (Kern-Vignetten: Gesamtreaktion)
   FEHLT        RK03 (Kern-Vignetten: Gesamtreaktion)
   FRAGETEXT    KH01: Was würden Sie in der nächsten Stunde tun?
   ITEM FEHLT   KH01_07
   FRAGETEXT    KH02: Was würden Sie in der nächsten Stunde tun?
   ITEM FEHLT   KH02_07
   FRAGETEXT    KI01: Wie würden Sie in dieser Situation von der offiziellen Warnu
   FRAGETEXT    KI02: Wie würden Sie in dieser Situation von der offiziellen Warnu
   ZUSATZ-ITEM  KN01_06
   ZUSATZ-ITEM  KN02_06
   FRAGETEXT    KA01: Angenommen, Sie oder jemand in Ihrem Haushalt bräuchte ein R
   ITEMTEXT     KA01_01: ja, sofort
   ITEMTEXT     KA01_02: ja, aber erst wenn es dringend wird
   ITEMTEXT     KA01_03: nein, ich würde abwarten
   ITEMTEXT     KA01_04: weiß nicht
   ITEM FEHLT   KA01_05
   FRAGETEXT    KA02: Angenommen, Sie oder jemand in Ihrem Haushalt bräuchte ein R
   ITEMTEXT     KA02_01: ja, sofort
   ITEMTEXT     KA02_02: ja, aber erst wenn es dringend wird
   ITEMTEXT     KA02_03: nein, ich würde abwarten
   ITEMTEXT     KA02_04: weiß nicht
   ITEM FEHLT   KA02_05
   FRAGETEXT    KT01: Wie viele Tage würden Ihre Vorräte bei dieser Kälte noch rei
   FRAGETEXT    KT02: Wie viele Tage würden Ihre Vorräte bei dieser Kälte noch rei
   ITEMTEXT     AV02_01: sofort woanders
   ITEMTEXT     AV02_02: in 1–2 Stunden
   ITEMTEXT     AV02_03: in 3–6 Stunden
   ITEMTEXT     AV02_04: am nächsten Tag
   ZUSATZ-ITEM  AV02_05
   FRAGETEXT    AV03: Wenn Sie erfolgreich einkaufen können: Für wie viele Tage wü
   FEHLT        AV08 (Verhalten unterwegs und danach)
   ZUSATZFRAGEN AV: AV06
   TEXTE        TX: 9 Textbausteine, erwartet 10
119 Abweichung(en).
```

## Nachtrag 17.12.2026: Teilnahmecode (Projekt 573432)

Ziel: Am Ende des Fragebogens bekommt jede Person einen Code. Sie tippt ihn im Spiel „72 Stunden ohne Strom“ ein, und so lassen sich ihre Antworten und ihre Spieldaten zusammenführen. Alle Texte und der PHP-Code stehen wortgleich in `sosci_projekt.xml`.

1. **Interne Variable anlegen:** Unter „Fragenkatalog“ eine neue Rubrik **TC** („Teilnahmecode“) anlegen. Darin die Frage **TC01** vom Typ „Interne Variablen“ mit dem Titel „Teilnahmecode für das Spiel (intern, per PHP erzeugt)“ und genau einem Item „teilnahmecode“ anlegen, sodass die Variable **TC01_01** heißt. TC01 kommt auf **keine** Seite.
2. **Seite 18 (mit SG02):** Unter SG02 diesen PHP-Code einfügen:
```php
$code = (string)value('TC01_01');
if (!preg_match('/^[A-Z2-9]{6}$/', $code)) {   // noch kein Code (leer oder SoSci-Fehlcode wie -9)
  $A = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
  $code = ''; $s = 0;
  for ($i = 0; $i < 5; $i++) { $k = mt_rand(0, 31); $code .= $A[$k]; $s += (2*$i + 1) * $k; }
  $code .= $A[$s % 32];
  put('TC01_01', $code);
}
```
3. **Textbaustein „spielcode“ (TX09):** Den Inhalt ersetzen durch (HTML):
```html
<p style='border:2px solid #333;padding:10px'>Ihr persönlicher Teilnahmecode lautet: <span style='font-size:1.6em;font-family:monospace;letter-spacing:0.15em'><b>%code%</b></span><br><br>
Starten Sie jetzt das Spiel <b>„72 Stunden ohne Strom“</b> und geben Sie diesen Code ein. So lassen sich Ihre Antworten
und Ihre Entscheidungen im Spiel zusammen auswerten, ohne dass wir Ihren Namen kennen. Bitte notieren Sie den Code
oder machen Sie ein Foto davon.</p>
```
4. **Seite 20 (Endseite):** Vor dem Textbaustein „ende“ (TX10) diesen PHP-Code einfügen:
```php
replace('%code%', value('TC01_01'));
question('TX09');
```
   TX09 ist die Kennung des Bausteins „spielcode“. Falls er im Live-Projekt eine andere Kennung hat, die Zeile entsprechend anpassen.
5. **Prüfen:**
   - `.venv/bin/python survey/sosci_hochladen.py pruefen 573432` muss „OK“ melden (vorher fehlt TC01). Meldet der Abgleich einen anderen TYP als `internal`, bitte den angezeigten Typ an mich zurückgeben. Den Klassennamen für die XML-Datei konnte ich nicht an einer echten Exportdatei prüfen.
   - Einen Testdurchlauf machen. Auf der Endseite muss ein 6-stelliger Code stehen. Nach Zurückblättern und erneutem Vorblättern muss es **derselbe** Code sein.
   - Im Datensatz (Erhobene Daten) muss TC01_01 gefüllt sein.
   - Den Code mit `.venv/bin/python -c "import sys; sys.path.insert(0,'game'); import teilnahmecode as t; print(t.ist_gueltig('CODE'))"` prüfen. Das Ergebnis muss `True` sein.

## Nachtrag 17.12.2026 (Review 2): Items, Umweltreiz, Tanken ohne Auto (Projekt 573432)

Alles steht wortgleich in `sosci_projekt.xml`. Der Abgleich `pruefen 573432` meldet vor der Umsetzung genau fünf Abweichungen: BA01_02, AK01_07, IS01 (Fragetext) sowie IS01_02 und IS01_03.

1. **Items (Schritte a und b gehen auch per API):** `.venv/bin/python survey/sosci_hochladen.py pruefen 573432 --items-ergaenzen`
   - a) BA01_02 neuer Text: „Unter vielen Meldungen und Nachrichten fallen mir offizielle Warnungen sofort auf.“
   - b) AK01_07 neu: „Für den Schutz der Bevölkerung in einer solchen Krise sehe ich vor allem die Behörden in der Verantwortung.“; IS01_02 neu: „Bevor ich mich nach einer Warnung für etwas entscheide, frage ich andere (z. B. Familie, Nachbarn), wie sie die Lage einschätzen.“; IS01_03 neu: „Nach einer offiziellen Warnung prüfe ich, ob andere Quellen (z. B. Radio, Internet) dasselbe melden.“
   - c) Von Hand: Fragetext IS01 auf „Wie sehr stimmen Sie den folgenden Aussagen zu?“ setzen. Bei IS01 die Item-Rotation einschalten; AK01 rotiert schon.
2. **Textbaustein „vignette“ (TX06)**, Inhalt ersetzen durch (HTML):
```html
<p style='background:#f4f4f4;padding:10px'><b>Situation %slot% von 3.</b> An einem Werktag im Januar fällt um 7 Uhr morgens in Ihrer ganzen Region der Strom aus.
%kaelte0% Licht, Heizung, Kühlschrank und Herd funktionieren nicht; die Wohnung kühlt langsam aus. Draußen ist es noch dunkel, auch die Straßenbeleuchtung ist aus.
Das Handynetz funktioniert noch, ist aber oft überlastet. Kartenzahlung ist meist nicht möglich.<br><br>
<b>%umwelt%</b><br><b>%warnung%</b><br><b>%nachbarn%</b></p>
```
3. **PHP auf den drei Kern-Vignetten-Seiten (Seiten 11–13)** jeweils vollständig ersetzen. Neu sind der Umweltreiz-Text und die Optionsliste `$optionen` (ohne Auto keine Option „tanken“). Slot 1:
```php
$optionen = (value('MA04') == 1) ? '1,2,3,4,5,6,7' : '1,2,4,5,6,7';  // ohne Auto kein „tanken“ (Review 2, K6)
$typ = max(1, (int)value('VT01x01'));  // leer/fehlend (z. B. Direktsprung) -> Typ 1
$k = (int)(($typ - 1) / 8);       // Warnkanal 0-3
$u = ((int)(($typ - 1) / 4)) % 2; // Umweltreiz 0/1
$n = ($typ - 1) % 4;              // Nachbarn-Stufe 0-3
$warnung = array(0 => 'Es gibt bisher keine offizielle Warnung oder Information.', 1 => 'Auf Ihrem Handy erscheint eine offizielle Warnmeldung (Warn-App bzw. Warnung direkt aufs Handy): „Der Stromausfall wird voraussichtlich mehrere Tage dauern.“', 2 => 'Die Sirenen heulen (auf- und abschwellender Heulton). Im Radio kommt daraufhin eine offizielle Durchsage: „Der Stromausfall wird voraussichtlich mehrere Tage dauern.“', 3 => 'Ein Nachbar erzählt Ihnen, er habe gehört, der Stromausfall werde mehrere Tage dauern. Eine offizielle Warnung haben Sie selbst nicht erhalten.');
$umwelt = array(0 => 'Geschäfte, Tankstellen und Apotheken in Ihrer Nähe haben trotz des Stromausfalls teilweise geöffnet (Notstrom).', 1 => 'Die Tankstelle an der Ecke und viele Geschäfte in Ihrer Nähe haben wegen des Stromausfalls geschlossen.');
$nachbarn = array(0 => 'Auf Ihrer Straße ist bisher kaum jemand unterwegs.', 1 => 'Soweit Sie es mitbekommen, ist etwa ein Viertel Ihrer Nachbarn schon losgegangen oder losgefahren, um sich zu versorgen.', 2 => 'Soweit Sie es mitbekommen, ist etwa die Hälfte Ihrer Nachbarn schon losgegangen oder losgefahren, um sich zu versorgen.', 3 => 'Soweit Sie es mitbekommen, sind etwa drei Viertel Ihrer Nachbarn schon losgegangen oder losgefahren, um sich zu versorgen.');
replace('%slot%', '1');
replace('%kaelte0%', 'Es ist ein milder Wintertag um 5 °C.');
replace('%warnung%', $warnung[$k]);
replace('%umwelt%', $umwelt[$u]);
replace('%nachbarn%', $nachbarn[$n]);
question('TX06');
question('VH01', $optionen);
question('VH02', $optionen);
question('VH03', $optionen);
question('VH04', $optionen);
question('VH05', $optionen);
question('RK01');
```
   Slot 2 und 3 sind identisch, nur `VT01x01` wird zu `VT01x02`/`VT01x03`, `'1'` in `replace('%slot%', …)` zu `'2'`/`'3'`, und es gelten VH06–VH10/RK02 bzw. VH11–VH15/RK03 (siehe XML, Seiten 11–13).
4. **PHP auf den zwei Compound-Seiten (Seiten 16–17)** vollständig ersetzen. Neu ist nur `question('KH0s', $optionen)` plus die erste Zeile. Slot 1:
```php
$optionen = (value('MA04') == 1) ? '1,2,3,4,5,6,7' : '1,2,4,5,6,7';  // ohne Auto kein „tanken“ (Review 2, K6)
$typ = max(1, (int)value('VT02x01'));
$netz = ($typ >= 3) ? 1 : 0;
$kaelte = ($typ % 2 == 0) ? 1 : 0;
replace('%warnweg%', array(0 => 'Die Behörden haben eine offizielle Warnung über Warn-App, Radio und Lautsprecherwagen herausgegeben.', 1 => 'Die Behörden haben eine offizielle Warnung über Radio und Lautsprecherwagen herausgegeben.')[$netz]);
replace('%netz%', array(0 => 'Das Handynetz funktioniert noch.', 1 => 'Seit gestern Abend funktioniert auch das Handynetz nicht mehr: keine Anrufe, keine Nachrichten, kein Internet.')[$netz]);
replace('%kaelte%', array(0 => 'Es ist ein milder Wintertag um 5 °C.', 1 => 'Seit zwei Tagen herrscht strenger Frost mit Temperaturen bis −12 °C. Ohne Heizung kühlt Ihre Wohnung immer weiter aus.')[$kaelte]);
question('TX07');
question('KH01', $optionen);
question('KS01');
question('KI01');
if ($netz == 1) { question('KN01'); question('KA01'); }
question('KT01');
if ($kaelte == 1) { question('KW01'); }
```
5. **Prüfen:**
   - `pruefen 573432` muss „OK“ melden.
   - Testdurchlauf mit **MA04 = nein**: In allen Zeiträumen und bei KH fehlt die Option „Ich fahre tanken.“
   - Testdurchlauf mit **MA04 = ja**: Die Option ist da.
   - Im Vignettentext steht bei allen Typen „Draußen ist es noch dunkel, auch die Straßenbeleuchtung ist aus.“; der Umweltreiz-Satz wechselt zwischen „…trotz des Stromausfalls teilweise geöffnet (Notstrom)“ und „…wegen des Stromausfalls geschlossen“.

## Nachtrag 17.12.2026 (Temperaturen aus daten/szenario.json, Projekt 573432)

Wetter, Uhrzeit und Beginn der Kältewelle stammen jetzt aus der gemeinsamen Szenariodatei `daten/szenario.json`.
- Normal: tags um 3 °C, nachts um 0 °C.
- Kältewelle: ab Stunde 36, also gegen 19 Uhr am zweiten Tag, Frost bis −12 °C.

`pruefen` vergleicht keine Texte und kein PHP. Es meldet deshalb auch nach der Umsetzung „OK“; zur Kontrolle dient der Testdurchlauf.

1. **Textbaustein „vignetten_intro“ (TX05)**: Inhalt ersetzen. Der Satz „die beschriebenen Umstände … so bleiben“ ist entfallen, weil die Wohnung auskühlt.
```html
<p>Wir beschreiben Ihnen nun <b>drei Situationen</b> während eines Stromausfalls. Die Situationen unterscheiden sich in einigen Details.
Bitte lesen Sie jede Beschreibung genau und überlegen Sie, was <b>Sie</b> tun würden.</p>
<p>Zu jeder Situation fragen wir Sie für <b>fünf Zeiträume</b>, ob Sie in diesem Zeitraum Ihre Wohnung verlassen würden und wohin zuerst.
Bitte beantworten Sie jeden Zeitraum <b>für sich</b>: Stellen Sie sich vor, Sie waren bis zum Beginn dieses Zeitraums noch nicht unterwegs.
Gehen Sie außerdem davon aus, dass Warnung, Lage in Ihrer Straße und Verhalten der Nachbarn so bleiben wie beschrieben. Ohne Heizung kühlt Ihre Wohnung dabei mit jedem Tag weiter aus.</p>
```
2. **Textbaustein „vignette“ (TX06)**: unverändert. Die Temperatur kommt über `%kaelte0%` aus dem PHP.
3. **PHP der Kern-Vignetten-Seiten 11–13**: In jedem der drei Blöcke nur diese eine Zeile ersetzen:
```php
replace('%kaelte0%', 'Draußen ist es kalt, wie im Januar üblich: tags um 3 °C, nachts um 0 °C.');
```
4. **PHP der Compound-Seiten 16–17**: Die Zeile mit `replace('%kaelte%', …)` vollständig ersetzen. In Slot 1 und Slot 2 ist sie gleich:
```php
replace('%kaelte%', array(0 => 'Draußen ist es kalt, wie im Januar üblich: tags um 3 °C, nachts um 0 °C.', 1 => 'Der Wetterdienst kündigt für heute ab etwa 19 Uhr strengen Frost an, nachts bis −12 °C. Ohne Heizung wird Ihre Wohnung dann noch schneller auskühlen.')[$kaelte]);
```
5. **Testdurchlauf:**
   - Die Kern-Vignette zeigt „Draußen ist es kalt, wie im Januar üblich: tags um 3 °C, nachts um 0 °C.“.
   - Eine Compound-Vignette mit Frost zeigt „Der Wetterdienst kündigt für heute ab etwa 19 Uhr strengen Frost an, nachts bis −12 °C. Ohne Heizung wird Ihre Wohnung dann noch schneller auskühlen.“.
   - Nirgends steht noch „5 °C“ oder „seit zwei Tagen“.

## Nachtrag 17.12.2026 (Review 3 + BBK-Vorsorge, Projekt 573432)

Inhalt dieses Nachtrags:
- neue Seite 6 „Vorsorge nach BBK-Checkliste“ (Rubrik VO);
- MB02 fragt nur noch nach Lebensmitteln;
- Vignetten an die neue Logik angepasst: Netz fällt gestuft aus, Notstrom ist begrenzt, kein Bargeld aus Automaten, Wasser;
- Warntext wie im Spiel.

**Alle Seitennummern ab Seite 6 verschieben sich um eins.** Die Kern-Vignetten liegen jetzt auf den Seiten 12–14, die Compound-Vignetten auf 17–18. Die Seitenangaben in den Nachträgen oben beziehen sich auf den alten Stand.

**Reihenfolge**
- Schritt 1 (Rubrik und leere Fragen anlegen) erledigt der Browser-Thread.
- Danach füllt `sosci_hochladen.py pruefen 573432 --items-ergaenzen` die Items und Optionen per API. Das kann der Methodik-Thread erledigen.
- Die Schritte 3 bis 7 erledigt wieder der Browser-Thread.

### 1. Rubrik VO „Vorsorge nach BBK-Checkliste“ mit vier Fragen anlegen (ohne Items)
| Kennung | Typ in SoSci | Fragetext | Einstellungen |
|---|---|---|---|
| VO01 | Texteingabe (offene Texteingabe, ein Feld) | Wie viele Liter Trinkwasser haben Sie gerade zu Hause vorrätig (Flaschen, Kanister; ohne Leitungswasser)? | Feld-Beschriftung „Liter“, nur Dezimalzahlen, 0–500 |
| VO02 | Auswahl (Dropdown oder Radio, einfach) | Wie viel Bargeld haben Sie in Ihrem Haushalt gerade ungefähr zur Verfügung? | 5 Optionen, siehe unten |
| VO03 | Skala (Matrix) mit 2 Stufen | Was davon haben Sie zurzeit zu Hause? Bitte geben Sie für jeden Punkt an, ob er auf Sie zutrifft. | Stufen 1 = ja, 2 = nein, alle beschriftet, **keine** Ausweichoption, 9 Items |
| VO04 | Auswahl (einfach) | Haben Sie von den Medikamenten, die in Ihrem Haushalt regelmäßig gebraucht werden, einen Vorrat für mindestens 7 Tage? | 3 Optionen |

VO02, Optionen:
   1. unter 50 €
   2. 50 bis unter 150 €
   3. 150 bis unter 300 €
   4. 300 € oder mehr
   5. keine Angabe

VO03, Items:
   1. Taschenlampe mit Ersatzbatterien
   2. Kerzen und Feuerzeug oder Streichhölzer
   3. eine aufgeladene Powerbank
   4. eine Kochgelegenheit ohne Strom mit Brennstoff (z. B. Campingkocher, Gasgrill)
   5. warme Decken oder Schlafsäcke für alle im Haushalt
   6. eine Hausapotheke (z. B. Schmerzmittel, Verbandsmaterial, Fieberthermometer)
   7. Toilettenpapier und stabile Müllbeutel (als Notfall-Toilette)
   8. eine Liste wichtiger Telefonnummern auf Papier
   9. Behälter, um Wasser zum Waschen oder Spülen aufzubewahren

VO04, Optionen:
   1. ja
   2. nein
   3. keine Angabe

### 2. Items und Optionen per API ergänzen
Dafür reicht eine Meldung an den Methodik-Thread. Er führt dann `.venv/bin/python survey/sosci_hochladen.py pruefen 573432 --items-ergaenzen` aus und meldet das Ergebnis.

### 3. Neue Seite nach der Seite mit MB03/MB06/MB09 (bisher Seite 5) einfügen
Inhalt der neuen Seite 6, in dieser Reihenfolge:
- Frage VO01
- Frage VO02
- Frage VO03
- PHP-Code:
```php
if ((value('EI02') == 1) && (value('MB04') == 1)) { question('VO04'); }
```

### 4. MB02: Fragetext ersetzen
> Stellen Sie sich vor, Sie könnten ab heute nicht mehr einkaufen. Wie viele Tage käme Ihr Haushalt mit den Lebensmitteln aus, die Sie gerade zu Hause haben? (Trinkwasser fragen wir gleich gesondert.)

### 5. PHP der Kern-Vignetten-Seiten 12–14 vollständig ersetzen
Neu sind der Warntext, die Umwelt-Texte sowie Netz, Geld und Wasser im Textbaustein. Die Blöcke enthalten auch die Temperaturzeile aus dem vorigen Nachtrag. Slot 1 kommt auf Seite 12, Slot 2 auf 13, Slot 3 auf 14.

Seite 12 (Slot 1):
```php
$optionen = (value('MA04') == 1) ? '1,2,3,4,5,6,7' : '1,2,4,5,6,7';  // ohne Auto kein „tanken“ (Review 2, K6)
$typ = max(1, (int)value('VT01x01'));  // leer/fehlend (z. B. Direktsprung) -> Typ 1
$k = (int)(($typ - 1) / 8);       // Warnkanal 0-3
$u = ((int)(($typ - 1) / 4)) % 2; // Umweltreiz 0/1
$n = ($typ - 1) % 4;              // Nachbarn-Stufe 0-3
$warnung = array(0 => 'Es gibt bisher keine offizielle Warnung oder Information.', 1 => 'Auf Ihrem Handy erscheint eine offizielle Warnmeldung (Warn-App bzw. Warnung direkt aufs Handy): „Der Stromausfall wird voraussichtlich mehrere Tage dauern. Bleiben Sie möglichst zu Hause und nutzen Sie Ihre Vorräte.“', 2 => 'Die Sirenen heulen (auf- und abschwellender Heulton). Im Radio kommt daraufhin eine offizielle Durchsage: „Der Stromausfall wird voraussichtlich mehrere Tage dauern. Bleiben Sie möglichst zu Hause und nutzen Sie Ihre Vorräte.“', 3 => 'Ein Nachbar erzählt Ihnen, er habe gehört, der Stromausfall werde mehrere Tage dauern. Eine offizielle Warnung haben Sie selbst nicht erhalten.');
$umwelt = array(0 => 'Ein Supermarkt, eine Apotheke und eine Tankstelle in Ihrer Nähe haben mit Notstrom geöffnet.', 1 => 'Die Tankstelle an der Ecke und die Geschäfte in Ihrer Nähe haben geschlossen oder sind schon leer gekauft.');
$nachbarn = array(0 => 'Auf Ihrer Straße ist bisher kaum jemand unterwegs.', 1 => 'Soweit Sie es mitbekommen, ist etwa ein Viertel Ihrer Nachbarn schon losgegangen oder losgefahren, um sich zu versorgen.', 2 => 'Soweit Sie es mitbekommen, ist etwa die Hälfte Ihrer Nachbarn schon losgegangen oder losgefahren, um sich zu versorgen.', 3 => 'Soweit Sie es mitbekommen, sind etwa drei Viertel Ihrer Nachbarn schon losgegangen oder losgefahren, um sich zu versorgen.');
replace('%slot%', '1');
replace('%kaelte0%', 'Draußen ist es kalt, wie im Januar üblich: tags um 3 °C, nachts um 0 °C.');
replace('%warnung%', $warnung[$k]);
replace('%umwelt%', $umwelt[$u]);
replace('%nachbarn%', $nachbarn[$n]);
question('TX06');
question('VH01', $optionen);
question('VH02', $optionen);
question('VH03', $optionen);
question('VH04', $optionen);
question('VH05', $optionen);
question('RK01');
```

Seite 13 (Slot 2):
```php
$optionen = (value('MA04') == 1) ? '1,2,3,4,5,6,7' : '1,2,4,5,6,7';  // ohne Auto kein „tanken“ (Review 2, K6)
$typ = max(1, (int)value('VT01x02'));  // leer/fehlend (z. B. Direktsprung) -> Typ 1
$k = (int)(($typ - 1) / 8);       // Warnkanal 0-3
$u = ((int)(($typ - 1) / 4)) % 2; // Umweltreiz 0/1
$n = ($typ - 1) % 4;              // Nachbarn-Stufe 0-3
$warnung = array(0 => 'Es gibt bisher keine offizielle Warnung oder Information.', 1 => 'Auf Ihrem Handy erscheint eine offizielle Warnmeldung (Warn-App bzw. Warnung direkt aufs Handy): „Der Stromausfall wird voraussichtlich mehrere Tage dauern. Bleiben Sie möglichst zu Hause und nutzen Sie Ihre Vorräte.“', 2 => 'Die Sirenen heulen (auf- und abschwellender Heulton). Im Radio kommt daraufhin eine offizielle Durchsage: „Der Stromausfall wird voraussichtlich mehrere Tage dauern. Bleiben Sie möglichst zu Hause und nutzen Sie Ihre Vorräte.“', 3 => 'Ein Nachbar erzählt Ihnen, er habe gehört, der Stromausfall werde mehrere Tage dauern. Eine offizielle Warnung haben Sie selbst nicht erhalten.');
$umwelt = array(0 => 'Ein Supermarkt, eine Apotheke und eine Tankstelle in Ihrer Nähe haben mit Notstrom geöffnet.', 1 => 'Die Tankstelle an der Ecke und die Geschäfte in Ihrer Nähe haben geschlossen oder sind schon leer gekauft.');
$nachbarn = array(0 => 'Auf Ihrer Straße ist bisher kaum jemand unterwegs.', 1 => 'Soweit Sie es mitbekommen, ist etwa ein Viertel Ihrer Nachbarn schon losgegangen oder losgefahren, um sich zu versorgen.', 2 => 'Soweit Sie es mitbekommen, ist etwa die Hälfte Ihrer Nachbarn schon losgegangen oder losgefahren, um sich zu versorgen.', 3 => 'Soweit Sie es mitbekommen, sind etwa drei Viertel Ihrer Nachbarn schon losgegangen oder losgefahren, um sich zu versorgen.');
replace('%slot%', '2');
replace('%kaelte0%', 'Draußen ist es kalt, wie im Januar üblich: tags um 3 °C, nachts um 0 °C.');
replace('%warnung%', $warnung[$k]);
replace('%umwelt%', $umwelt[$u]);
replace('%nachbarn%', $nachbarn[$n]);
question('TX06');
question('VH06', $optionen);
question('VH07', $optionen);
question('VH08', $optionen);
question('VH09', $optionen);
question('VH10', $optionen);
question('RK02');
```

Seite 14 (Slot 3):
```php
$optionen = (value('MA04') == 1) ? '1,2,3,4,5,6,7' : '1,2,4,5,6,7';  // ohne Auto kein „tanken“ (Review 2, K6)
$typ = max(1, (int)value('VT01x03'));  // leer/fehlend (z. B. Direktsprung) -> Typ 1
$k = (int)(($typ - 1) / 8);       // Warnkanal 0-3
$u = ((int)(($typ - 1) / 4)) % 2; // Umweltreiz 0/1
$n = ($typ - 1) % 4;              // Nachbarn-Stufe 0-3
$warnung = array(0 => 'Es gibt bisher keine offizielle Warnung oder Information.', 1 => 'Auf Ihrem Handy erscheint eine offizielle Warnmeldung (Warn-App bzw. Warnung direkt aufs Handy): „Der Stromausfall wird voraussichtlich mehrere Tage dauern. Bleiben Sie möglichst zu Hause und nutzen Sie Ihre Vorräte.“', 2 => 'Die Sirenen heulen (auf- und abschwellender Heulton). Im Radio kommt daraufhin eine offizielle Durchsage: „Der Stromausfall wird voraussichtlich mehrere Tage dauern. Bleiben Sie möglichst zu Hause und nutzen Sie Ihre Vorräte.“', 3 => 'Ein Nachbar erzählt Ihnen, er habe gehört, der Stromausfall werde mehrere Tage dauern. Eine offizielle Warnung haben Sie selbst nicht erhalten.');
$umwelt = array(0 => 'Ein Supermarkt, eine Apotheke und eine Tankstelle in Ihrer Nähe haben mit Notstrom geöffnet.', 1 => 'Die Tankstelle an der Ecke und die Geschäfte in Ihrer Nähe haben geschlossen oder sind schon leer gekauft.');
$nachbarn = array(0 => 'Auf Ihrer Straße ist bisher kaum jemand unterwegs.', 1 => 'Soweit Sie es mitbekommen, ist etwa ein Viertel Ihrer Nachbarn schon losgegangen oder losgefahren, um sich zu versorgen.', 2 => 'Soweit Sie es mitbekommen, ist etwa die Hälfte Ihrer Nachbarn schon losgegangen oder losgefahren, um sich zu versorgen.', 3 => 'Soweit Sie es mitbekommen, sind etwa drei Viertel Ihrer Nachbarn schon losgegangen oder losgefahren, um sich zu versorgen.');
replace('%slot%', '3');
replace('%kaelte0%', 'Draußen ist es kalt, wie im Januar üblich: tags um 3 °C, nachts um 0 °C.');
replace('%warnung%', $warnung[$k]);
replace('%umwelt%', $umwelt[$u]);
replace('%nachbarn%', $nachbarn[$n]);
question('TX06');
question('VH11', $optionen);
question('VH12', $optionen);
question('VH13', $optionen);
question('VH14', $optionen);
question('VH15', $optionen);
question('RK03');
```

### 6. Textbausteine ersetzen
- „vignette“ (TX06):
```html
<p style='background:#f4f4f4;padding:10px'><b>Situation %slot% von 3.</b> An einem Werktag im Januar fällt um 7 Uhr morgens in Ihrer ganzen Region der Strom aus.
%kaelte0% Licht, Heizung, Kühlschrank und Herd funktionieren nicht; die Wohnung kühlt langsam aus. Draußen ist es noch dunkel, auch die Straßenbeleuchtung ist aus.
Das Handynetz ist überlastet und fällt in den nächsten Stunden nach und nach aus. Geldautomaten funktionieren nicht, Kartenzahlung ist meist nicht möglich.
Noch kommt Wasser aus der Leitung; es kann im Lauf des Stromausfalls ausfallen.<br><br>
<b>%umwelt%</b><br><b>%warnung%</b><br><b>%nachbarn%</b></p>
```
- „compound“ (TX07):
```html
<p style='background:#f4f4f4;padding:10px'><b>Eine weitere Situation.</b> Es ist 7 Uhr morgens. Der Strom ist in Ihrer Region seit <b>24 Stunden</b> weg.
Etwa ein Viertel Ihrer Nachbarn ist schon losgegangen, um sich zu versorgen. In vielen Wohnungen kommt kein Wasser mehr aus der Leitung, bei Ihnen läuft es noch schwach.<br><br><b>%warnweg%</b><br><b>%netz%</b><br><b>%kaelte%</b></p>
```
- „ende“ (TX10): Im vorletzten Absatz steht jetzt der Name des BBK-Ratgebers. Ganzer Text:
```html
<h2>Vielen Dank für Ihre Teilnahme!</h2>
<p>Die Situationen in dieser Befragung waren ausgedacht. Wir haben einzelne Details (Warnung und Warnweg, Verhalten der Nachbarn,
Lage auf der Straße, Handynetz, Frost) zufällig verändert, um herauszufinden, wie stark diese Details Entscheidungen beeinflussen.</p>
<p>Wenn Sie sich auf einen Stromausfall vorbereiten möchten: Das Bundesamt für Bevölkerungsschutz und Katastrophenhilfe (BBK)
veröffentlicht dazu den Ratgeber „Vorsorgen für Krisen und Katastrophen“ mit Checklisten: www.bbk.bund.de/vorsorge</p>
<p>Falls Sie das Thema belastet hat oder Sie Fragen zur Studie haben, erreichen Sie das Projektteam unter: [Kontakt vor dem Einsatz eintragen].</p>
```

### 7. PHP der Compound-Seiten 17–18 vollständig ersetzen
Neu sind die Netz-Texte und der Warnweg.

Seite 17 (Slot 1):
```php
$optionen = (value('MA04') == 1) ? '1,2,3,4,5,6,7' : '1,2,4,5,6,7';  // ohne Auto kein „tanken“ (Review 2, K6)
$typ = max(1, (int)value('VT02x01'));
$netz = ($typ >= 3) ? 1 : 0;
$kaelte = ($typ % 2 == 0) ? 1 : 0;
replace('%warnweg%', array(0 => 'Die Behörden haben eine offizielle Warnung über Warn-App (soweit das Netz reicht), Radio und Lautsprecherwagen herausgegeben.', 1 => 'Die Behörden haben eine offizielle Warnung über Radio und Lautsprecherwagen herausgegeben.')[$netz]);
replace('%netz%', array(0 => 'Das Handynetz ist nur noch stellenweise erreichbar; mit Glück kommt eine Nachricht durch.', 1 => 'Seit einigen Stunden gibt es gar kein Handynetz mehr: keine Anrufe, keine Nachrichten, kein Internet.')[$netz]);
replace('%kaelte%', array(0 => 'Draußen ist es kalt, wie im Januar üblich: tags um 3 °C, nachts um 0 °C.', 1 => 'Der Wetterdienst kündigt für heute ab etwa 19 Uhr strengen Frost an, nachts bis −12 °C. Ohne Heizung wird Ihre Wohnung dann noch schneller auskühlen.')[$kaelte]);
question('TX07');
question('KH01', $optionen);
question('KS01');
question('KI01');
if ($netz == 1) { question('KN01'); question('KA01'); }
question('KT01');
if ($kaelte == 1) { question('KW01'); }
```

Seite 18 (Slot 2):
```php
$optionen = (value('MA04') == 1) ? '1,2,3,4,5,6,7' : '1,2,4,5,6,7';  // ohne Auto kein „tanken“ (Review 2, K6)
$typ = max(1, (int)value('VT02x02'));
$netz = ($typ >= 3) ? 1 : 0;
$kaelte = ($typ % 2 == 0) ? 1 : 0;
replace('%warnweg%', array(0 => 'Die Behörden haben eine offizielle Warnung über Warn-App (soweit das Netz reicht), Radio und Lautsprecherwagen herausgegeben.', 1 => 'Die Behörden haben eine offizielle Warnung über Radio und Lautsprecherwagen herausgegeben.')[$netz]);
replace('%netz%', array(0 => 'Das Handynetz ist nur noch stellenweise erreichbar; mit Glück kommt eine Nachricht durch.', 1 => 'Seit einigen Stunden gibt es gar kein Handynetz mehr: keine Anrufe, keine Nachrichten, kein Internet.')[$netz]);
replace('%kaelte%', array(0 => 'Draußen ist es kalt, wie im Januar üblich: tags um 3 °C, nachts um 0 °C.', 1 => 'Der Wetterdienst kündigt für heute ab etwa 19 Uhr strengen Frost an, nachts bis −12 °C. Ohne Heizung wird Ihre Wohnung dann noch schneller auskühlen.')[$kaelte]);
question('TX07');
question('KH02', $optionen);
question('KS02');
question('KI02');
if ($netz == 1) { question('KN02'); question('KA02'); }
question('KT02');
if ($kaelte == 1) { question('KW02'); }
```

### 8. Kontrolle
- `pruefen 573432` muss „OK“ melden.
- Danach einen Testdurchlauf mit EI02 = ja, MB04 = ja und MA04 = nein machen. Dabei prüfen:
  - Seite 6 zeigt VO01–VO04, und VO04 fehlt, wenn MB04 = nein.
  - Die Kern-Vignette enthält „fällt in den nächsten Stunden nach und nach aus“, „Geldautomaten“ und „Wasser aus der Leitung“.
  - Die Warnung endet mit „nutzen Sie Ihre Vorräte“.
  - Die Option „tanken“ fehlt.
  - Die Compound-Vignette zeigt „stellenweise erreichbar“ bzw. „gar kein Handynetz“ und „kein Wasser mehr aus der Leitung“.
  - Die Endseite nennt „Vorsorgen für Krisen und Katastrophen“.

## Nachtrag 17.12.2026 (Kettenprüfung / Nachtrag 10 von C, Projekt 573432)

Die Seitenzahl bleibt bei 21. Geändert wird:
- Das Autoradio wird vom Batterieradio getrennt.
- VO04 fragt den Medikamentenvorrat in Tagesklassen ab.
- Neu sind die Akut-Vignette NF01 und die Frage AS01, ob jemand die Anlaufstelle kennt. Beide stehen auf Seite 19 vor SG02.
- Neu ist der Textbaustein „akutfall“ (TX11). Er steht hinten, damit TX01–TX10 ihre Nummern behalten.

**Reihenfolge**
- Browser-Thread: Schritte 1 und 2.
- Danach führt der Methodik-Thread `pruefen 573432 --items-ergaenzen` aus. Dieser Lauf ändert den Text von WK01_04, legt WK01_08 an, ersetzt die Optionen von VO04 und füllt NF01 und AS01.
- Browser-Thread: Schritte 4 bis 6.

### 1. Neue Rubriken und Fragen anlegen (ohne Optionen)
| Rubrik | Kennung | Typ | Fragetext |
|---|---|---|---|
| NF „Akutfall“ | NF01 | Auswahl (einfach) | Was würden Sie in dieser Situation als Erstes tun? |
| AS „Kenntnis Anlaufstelle“ | AS01 | Auswahl (einfach) | In vielen Städten gibt es bei einem längeren Stromausfall Notfall-Anlaufstellen, oft am Feuerwehrhaus (z. B. „Katastrophenschutz-Leuchttürme“). Dort kann man Hilfe holen, einen Notruf absetzen und Informationen bekommen. Wissen Sie, wo die nächste Anlaufstelle für Ihre Wohnung ist? |

### 2. Fragetext von VO04 ersetzen
> Für wie viele Tage reicht Ihr Vorrat an den Medikamenten, die in Ihrem Haushalt regelmäßig gebraucht werden?

### 3. Items und Optionen per API (Methodik-Thread)
Zur Kontrolle hier, was angelegt wird.
- WK01_04 neu: „Ich habe ein Radio, das ohne Steckdose funktioniert (Batterie, Kurbel, Solar; Autoradio zählt hier nicht).“
- WK01_08 neu: „Ich habe Zugang zu einem Auto mit Radio, in dem ich bei einem Stromausfall Nachrichten hören könnte.“ (gleiche Skala ja/nein mit „weiß nicht“)
- VO04 Optionen:
   1. weniger als 3 Tage
   2. 3 bis 6 Tage
   3. 7 Tage oder länger
   4. keine Angabe
- NF01 Optionen:
   1. sofort zur Notfall-Anlaufstelle gehen, um Hilfe zu holen oder einen Notruf abzusetzen
   2. sofort zur Feuer- oder Polizeiwache gehen
   3. sofort zu Nachbarn mit Festnetz oder Funkgerät gehen
   4. sofort selbst ins Krankenhaus oder zum ärztlichen Notdienst fahren oder gehen
   5. zu Hause mit Hausmitteln oder Medikamenten behandeln und bis zum Morgen abwarten
   6. weiß nicht
- AS01 Optionen:
   1. ja, ich weiß, wo sie ist
   2. ich habe davon gehört, weiß aber nicht, wo
   3. nein, davon wusste ich nichts

### 4. Textbaustein TX11 „akutfall“ anlegen
```html
<p style='background:#f4f4f4;padding:10px'><b>Noch eine Situation.</b> Es ist der zweite Abend ohne Strom, 23 Uhr.
%wer% bekommt hohes Fieber, und es geht %ihm% zusehends schlechter. Das Handynetz funktioniert nicht, Sie können also niemanden anrufen.</p>
```

### 5. Seite 19 (bisher: SG02 und PHP Teilnahmecode)
Vor SG02 werden drei Elemente eingefügt, in dieser Reihenfolge:
- PHP-Code:
```php
if (value('MA03') == 1) { replace('%wer%', 'Ihr Kind'); replace('%ihm%', 'ihm'); }
else { replace('%wer%', 'Sie selbst oder jemand in Ihrem Haushalt'); replace('%ihm%', 'Ihnen bzw. der Person'); }
question('TX11');
```
- Frage NF01
- Frage AS01

Danach folgen SG02 und der PHP-Code für den Teilnahmecode, beide unverändert.

### 6. Kontrolle
- `pruefen 573432` muss OK melden.
- Zwei Testdurchläufe machen:
  - Mit MA03 = ja muss „Ihr Kind bekommt hohes Fieber“ erscheinen.
  - Mit MA03 = nein muss „Sie selbst oder jemand in Ihrem Haushalt“ erscheinen.
- In beiden Läufen prüfen:
  - WK01 zeigt 8 Zeilen.
  - VO04 hat die Tagesklassen (nur bei EI02 = ja und MB04 = ja).
  - NF01 und AS01 stehen über der Spielfrage.

## Nachtrag 17.12.2026 (Akut-Vignette sprachlich geglättet, Projekt 573432)

Auf Seite 19 den PHP-Code vor NF01 vollständig ersetzen:
```php
if (value('MA03') == 1) { replace('%wer%', 'Ihr Kind'); replace('%ihm%', 'ihm'); }
else { replace('%wer%', 'Jemand in Ihrem Haushalt'); replace('%ihm%', 'ihm oder ihr'); }
question('TX11');
```
Danach einen Testlauf mit MA03 = nein machen. Der Text muss lauten: „Jemand in Ihrem Haushalt bekommt hohes Fieber, und es geht ihm oder ihr zusehends schlechter.“ Mit MA03 = ja bleibt der Text unverändert.

## Nachtrag 19.12.2026 (Modul soziales Netz und Nachbarschaftshilfe, Projekt 573432)

Freigegeben von Marvin am 19.12.2026. Begründung und Quellen: `survey/vorschlag_nachbarschaftshilfe.md`. Neu sind **zwei Seiten zwischen den Compound-Vignetten (Seite 18) und der Seite mit Akutfall/Spielfrage**. Diese Seite wird dadurch zu Seite 21; die Endseiten werden zu 22 und 23.

### 1. Fragen anlegen
Die API kann keine Fragen anlegen, nur Items. Daher die Rubriken und Fragen von Hand anlegen. Danach `.venv/bin/python survey/sosci_hochladen.py pruefen 573432 --items-ergaenzen` ausführen; das füllt die Items von LN01 (ändert nichts Bestehendes). Anzulegen sind VT03 in der Rubrik VT und vier neue Rubriken:
- **Rubrik SU** „Soziale Unterstützung (OSSS-3, Arbeitsübersetzung)“: SU01 (4 Optionen), SU02 (5), SU03 (5), je Auswahl.
- **Rubrik LN** „Soziales Netz (LSNS-6, eigene Übersetzung)“: LN01 als Skala mit 6 Items und 6 Stufen („keinem“ … „neun oder mehr“).
- **Rubrik NZ** „Netz im Stromausfall (eigene Adaption)“: NZ01 (6 Optionen), NZ02 (ja/nein/weiß nicht), NZ03 (ja/nein).
- **Rubrik HB** „Hilfe im Stromausfall (eigene Adaption)“: HB01 (5), HB02 (4), HB03 (6).
- **VT03**: Zufallsgenerator mit 3 Zetteln („1 Tag“, „3 Tage“, „eine Woche“), 1 Zettel ziehen, gleich verteilt, gezogener Code wird als VT03x01 gespeichert. Gleiche Einstellungen wie VT01/VT02.

Den genauen Wortlaut aller Fragen und Optionen enthält `survey/sosci_projekt.xml` (oder `survey/fragebogen.md`, Block H).

### 2. Textbausteine
- `netz_intro`: „Nun geht es um die Menschen in Ihrem Umfeld: Familie, Freunde und Nachbarn.“
- `hilfe_intro`: der grau hinterlegte Kasten mit der Platzhalter-Stelle `%vorrat%` (Wortlaut im XML, Textbaustein TX13).

### 3. Seite 19 (neu): Soziales Netz
Textbaustein `netz_intro`, dann SU01, SU02, SU03, LN01, NZ01, NZ02, NZ03.

### 4. Seite 20 (neu): Hilfe im Stromausfall
VT03, danach PHP-Code, dann HB01, HB02, HB03.
```php
$v = max(1, (int)value('VT03x01'));  // leer/fehlend -> 1
replace('%vorrat%', array(1 => 'einen Tag', 2 => 'drei Tage', 3 => 'eine Woche')[$v]);
question('TX13');
```
Die Kennung TX13 muss zum Textbaustein `hilfe_intro` passen; bei abweichender Nummer im Live-Projekt anpassen.

### 5. Kontrolle
- `pruefen 573432` muss OK melden.
- Drei Testdurchläufe: Im Kasten auf Seite 20 erscheinen „einen Tag“, „drei Tage“ und „eine Woche“ jeweils mindestens einmal.
- Im Datensatz steht VT03x01 mit 1, 2 oder 3.
- Die Seite mit Akutfall und Spielfrage folgt direkt nach Seite 20.

**Hinweis:** Die deutschen Fassungen von OSSS-3 und LSNS-6 sind Arbeits- bzw. eigene Übersetzungen. Vor einer echten Erhebung muss der Wortlaut ersetzt bzw. nach TRAPD geprüft werden (siehe `fragebogen.md`, Block H).
