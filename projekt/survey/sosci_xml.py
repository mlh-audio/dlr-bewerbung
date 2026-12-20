"""
SoSci-Projektdatei (XML) aus survey/sosci_fragen.py erzeugen
============================================================

Das XML-Format von SoSci Survey ist nicht öffentlich beschrieben. Alles hier ist aus
einer echten Exportdatei abgeleitet (survey/sosci_vorlage.xml, SoSci 4.0.04, nur
lokal, steht in .gitignore):

  <surveyProject>
    <section>  Rubrik (id = 2 Zeichen)
      <question> Frage (id = laufende Nummer in der Rubrik, Kennung = Rubrik + Nummer)
        <class>  scale | select | text | mc-matrix | random | TextContent
        <labels> Skalenstufen bzw. Matrix-Optionen (<li i="1">…)
        <residualOptions> Ausweichoption „weiß nicht“ (<li i="0">) – hier als -9 umkodieren
        <item>   Items bzw. Auswahloptionen
    <questionnaire>  Seitenablauf als XML-Text in <attr id="content">:
        <page intID=…> <question id="SA01" intID=…/> <php intID=…><![CDATA[ … ]]></php>

Texte (Einleitung, Vignettentext …) sind in SoSci Fragen der Klasse TextContent.
Sie bekommen hier die Rubrik TX. Das Impressum aus der Vorlage (enthält eine
private E-Mail-Adresse) wird bewusst NICHT übernommen.

Was aus der Vorlage NICHT ablesbar war und deshalb fehlt (nach dem Import in SoSci
von Hand setzen oder per Vorlage nachliefern): Zufallsreihenfolge der Items,
Pflichtantworten, Min/Max bei Zahlenfeldern.
"""
from xml.sax.saxutils import escape

import sosci_fragen as spez

# Unser Typname -> SoSci-Klasse (aus der Vorlage)
# selscale (eine Auswahl pro Zeile, nominal) wird als SoSci-"scale" mit voll
# beschrifteten Stufen umgesetzt: eine Variable pro Zeitpunkt (VH01_01 … _05) mit
# Wert 1–6. "mc-matrix" wäre eine MEHRFACHauswahl-Matrix (eine 0/1-Variable pro
# Spalte) und passt nicht zum Codebook (handeln/aktion aus EINEM Wert).
# "internal" (interne Variablen) kommt in der Exportvorlage nicht vor: Der Klassenname ist
# aus der SoSci-API (Feld type) übernommen, für den XML-Import aber NICHT an einer echten
# Exportdatei geprüft. Im Live-Projekt wird TC01 deshalb von Hand angelegt; danach zeigt
# "sosci_hochladen.py pruefen <ID>", ob der Typ stimmt.
KLASSE = {"scale": "scale", "select": "select", "text": "text",
          "selscale": "scale", "random": "random", "intern": "internal"}


def attrs(**werte):
    """<attributes.specific>-Block. Werte mit Zeilenumbruch kommen in CDATA."""
    z = ['<attributes.specific program="ofb">']
    for k, v in werte.items():
        k = k.replace("__", ".")
        if isinstance(v, str) and "\n" in v:
            z.append(f'<attr id="{k}">\n<![CDATA[{v}]]>\n</attr>')
        else:
            z.append(f'<attr id="{k}">{escape(str(v))}</attr>')
    z.append("</attributes.specific>")
    return "\n".join(z)


def item_xml(nr, text, **extra):
    return (f"<item>\n<text>{escape(text)}</text>\n"
            + attrs(id=nr, pos=nr, **extra) + "\n</item>")


def frage_xml(f, pos):
    """Eine Frage. pos = Position in der Rubrik; die Nummer kommt aus der Kennung."""
    nr = int(f["kennung"][2:])
    klasse = KLASSE[f["typ"]]
    z = ["<question>", f"<description>{escape(f['kennung'])}</description>",
         f"<class>{klasse}</class>",
         f"<title>{escape(f['text'])}</title>" if klasse != "random" else "<title />",
         "<explanation />", "<inputPosition>right</inputPosition>"]

    if klasse in ("scale", "mc-matrix"):
        z.append("<labels>")
        z += [f'<li i="{i}">{escape(t)}</li>' for i, t in enumerate(f["optionen"], 1)]
        z.append("</labels>")
    z.append("<order>default</order>")
    if f.get("weiss_nicht"):
        z += ["<residualOptions>", f'<li i="0">{spez.WEISS_NICHT}</li>', "</residualOptions>"]

    if klasse == "scale":
        # scale.niveau = Anzahl der Stufen (sonst nimmt SoSci 5 an, siehe unten)
        z.append(attrs(id=nr, pos=pos, scale__niveau=len(f["optionen"]), scale__display="complete"))
    elif klasse == "mc-matrix":
        # scale.niveau = Anzahl der Antwortspalten. Fehlt es, zeigt SoSci nur 5 Spalten
        # an (so ging beim ersten Import die 6. Spalte „Gebiet verlassen“ verloren).
        z.append(attrs(id=nr, pos=pos, scale__niveau=len(f["optionen"]), composition="default"))
    elif klasse == "random":
        daten = "\n".join(f"{i} {t}" for i, t in enumerate(f["optionen"], 1))
        z.append(attrs(id=nr, pos=pos, rows=f["ziehen"], data=daten))
    else:
        z.append(attrs(id=nr, pos=pos))

    # Items: bei select sind die Antwortoptionen die Items, sonst die Zeilen
    if klasse == "select":
        z += [item_xml(i, t) for i, t in enumerate(f["optionen"], 1)]
    elif klasse == "text":
        z += [item_xml(i, t, **({"restrictions__charset": f["zeichensatz"]} if f.get("zeichensatz") else {}))
              for i, t in enumerate(f["items"], 1)]
    elif klasse != "random":
        z += [item_xml(i, t) for i, t in enumerate(f["items"], 1)]
    z.append("</question>")
    return "\n".join(z)


def textbaustein_xml(nr, name, html):
    return "\n".join([
        "<question>", f"<description>Text: {escape(name)}</description>", "<class>TextContent</class>",
        "<title />", "<explanation />", "<inputPosition>right</inputPosition>",
        f"<lead>\n<![CDATA[{html}]]>\n</lead>", "<order>default</order>",
        attrs(id=nr, pos=nr, alignment="default", character="html"), "</question>"])


def text_ids():
    """Textname -> Kennung in Rubrik TX (TX01, TX02 …)."""
    return {name: f"TX{i:02d}" for i, name in enumerate(spez.TEXTE, 1)}


def rubrik_xml(sid, titel, inhalt, pos):
    return "\n".join(["<section>", f"<title>{escape(titel)}</title>",
                      attrs(id=sid, pos=pos), *inhalt, "</section>"])


def fragebogen_inhalt():
    """Der Seitenablauf als (noch unescaptes) XML, wie er in <attr id="content"> steht."""
    tx = text_ids()
    int_id = iter(range(1, 10_000))
    z = ['<?xml version="1.0"?>', "<questionnaire>", ""]
    for nr, seite in enumerate(spez.SEITEN, 1):
        z += [f"<!-- Page {nr} -->", f'<page intID="{next(int_id)}">']
        # Demo-Hinweis: Einleitung und Endseite haben ihn im Text; sonst ganz oben auf der Seite
        if spez.MIT_DEMO_HINWEIS and not any(t == "text" and n in ("einleitung", "ende") for t, n in seite):
            z.append(f'<question id="{tx["demo"]}" intID="{next(int_id)}" />')
        for art, wert in seite:
            if art == "frage":
                z.append(f'<question id="{wert}" intID="{next(int_id)}" />')
            elif art == "text":
                z.append(f'<question id="{tx[wert]}" intID="{next(int_id)}" />')
            else:  # PHP; Platzhalter {TX:name} -> Kennung des Textbausteins
                for name, k in tx.items():
                    wert = wert.replace(f"{{TX:{name}}}", k)
                z.append(f'<php intID="{next(int_id)}"><![CDATA[\n{wert}\n]]></php>')
        z += ["</page>", "", ""]
    z.append("</questionnaire>")
    return "\n".join(z)


def schreibe_projekt_xml(ziel):
    if spez.MIT_DEMO_HINWEIS:
        spez.TEXTE.setdefault("demo", spez.DEMO_HINWEIS)   # eigener Baustein für alle Seiten
    tx = text_ids()
    teile = ['<?xml version="1.0" encoding="UTF-8" ?>',
             '<!DOCTYPE surveyProject SYSTEM "https://www.soscisurvey.de/templates/doctype.survey.dtd">',
             '<surveyProject version="2.5" timestamp="2026-12-17 00:00:00" program="oFb" progversion="4.0.04 1431">',
             "<title>agentic-model</title>",
             "<description>DEMO – keine echte Erhebung. Fragebogen zum Verhalten bei einem großflächigen Stromausfall. Portfolio-Demo, "
             "erzeugt aus survey/sosci_fragen.py. Keine echte Erhebung.</description>",
             attrs(language="ger")]
    rubriken = spez.rubriken_nach_kennung()
    for pos, (sid, (titel, fragen)) in enumerate(rubriken.items(), 1):
        teile.append(rubrik_xml(sid, titel, [frage_xml(f, i) for i, f in enumerate(fragen, 1)], pos))
    texte = [textbaustein_xml(int(k[2:]), name, spez.TEXTE[name]) for name, k in tx.items()]
    teile.append(rubrik_xml("TX", "Texte", texte, len(rubriken) + 1))

    abschied = ("=== Vielen Dank für Ihre Teilnahme! ===\n\nIhre Antworten wurden übermittelt. "
                "Sie können das Browserfenster jetzt schließen.")
    teile += ["<questionnaire>", "<title>Fragebogen</title>",
              '<attributes.specific program="ofb">', '<attr id="id">base</attr>',
              f'<attr id="content">{escape(fragebogen_inhalt(), {chr(34): "&quot;", chr(39): "&#039;"})}</attr>',
              f'<attr id="goodbye">\n<![CDATA[{abschied}]]>\n</attr>',
              '<attr id="selection">1</attr>', "</attributes.specific>", "</questionnaire>",
              "</surveyProject>"]
    ziel.write_text("\n".join(teile) + "\n", encoding="utf-8")

    n_fragen = sum(len(f) for _, f in rubriken.values())
    print(f"Geschrieben: {ziel.name} – {len(rubriken)} Rubriken + Texte, {n_fragen} Fragen, "
          f"{len(tx)} Textbausteine, {len(spez.SEITEN)} Seiten")
