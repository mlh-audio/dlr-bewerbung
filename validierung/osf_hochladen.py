"""Präregistrierung V2 als ENTWURF auf OSF anlegen (registriert NICHT selbst).

Was das Skript tut (OSF-API v2, https://developer.osf.io):
  1. Prüft das Token aus validierung/.osf_token (Datei nur lokal, gitignored).
     Das Token wird nie ausgegeben, nie geloggt und nur im Authorization-Header gesendet.
  2. Legt ein PRIVATES OSF-Projekt an (Speicherort Frankfurt) oder nimmt ein vorhandenes
     mit genau demselben Titel (kein Doppel bei erneutem Start).
  3. Lädt hoch: praeregistrierung_v2_teil1.pdf, praeregistrierung_v2_sha256.txt,
     praeregistrierung_2026-12-17.md, muster.json (vorhandene Dateien werden als neue Version
     ersetzt).
  4. Legt einen Registrierungs-ENTWURF an: Vorlage „Simulation Studies“, sonst „Open-Ended
     Registration“. Füllt die Textfelder aus den Abschnitten von praeregistrierung_v2.md
     (Zuordnung über Stichworte im Feldtitel); Auswahlfelder bleiben für dich offen.
  5. Gibt den Link zum Entwurf aus. „Register“ und das Embargo wählst DU im Browser
     (OSF fragt das Embargo erst beim Absenden ab). Das Skript registriert nie.

Aufruf (auf dem Mac, im Projektordner):
  .venv/bin/python validierung/osf_hochladen.py --trocken   # nur zeigen, was es tun würde (ohne Netz)
  .venv/bin/python validierung/osf_hochladen.py             # Projekt + Entwurf anlegen
Nur Standardbibliothek (urllib), keine neue Abhängigkeit.
"""
import argparse
import difflib
import hashlib
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

VAL = Path(__file__).resolve().parent
TOKEN_DATEI = VAL / ".osf_token"
API = "https://api.osf.io/v2"
TITEL = ("Mehrtägiger Stromausfall im Winter: Trifft eine Krisenverkettung verletzliche Gruppen stärker – "
         "und schützt Vorsorge auch andere? Präregistrierung einer agentenbasierten Simulation für Sankt Augustin")
BESCHREIBUNG = ("Präregistrierung (Teil 1) eines agentenbasierten Modells eines 72-stündigen Stromausfalls "
                "in Sankt Augustin. Alle Daten simuliert. Vollständiger Plan im PDF "
                "praeregistrierung_v2_teil1.pdf, Prüfsummen in praeregistrierung_v2_sha256.txt.")
REGION = "de-1"                       # Frankfurt
DATEIEN = ["praeregistrierung_v2_teil1.pdf", "praeregistrierung_v2_sha256.txt",
           "praeregistrierung_2026-12-17.md", "muster.json"]
TEXT = VAL / "praeregistrierung_v2.md"
HINWEIS_PDF = "\n\n(Vollständiger Plan mit Tabellen: angehängtes PDF praeregistrierung_v2_teil1.pdf.)"


# ---------------------------------------------------------------------------------------------
# Text: Abschnitte aus praeregistrierung_v2.md und Zuordnung zu Feldern der Vorlage
# ---------------------------------------------------------------------------------------------
def abschnitte():
    """{"1": Text, "2": Text, …} je Hauptabschnitt (## n …), dazu "kopf" (alles davor)."""
    text = TEXT.read_text(encoding="utf-8")
    teile = re.split(r"(?m)^## (\d+) ", text)
    aus = {"kopf": teile[0].strip()}
    for i in range(1, len(teile), 2):
        aus[teile[i]] = ("## " + teile[i] + " " + teile[i + 1]).strip()
    return aus


def unterabschnitt(text, nummer):
    """Text eines ### n.m-Unterabschnitts."""
    m = re.search(rf"(?ms)^### {re.escape(nummer)} .*?(?=^### |^## |\Z)", text)
    return m.group(0).strip() if m else ""


def texte():
    a = abschnitte()
    sechs, sieben = a.get("6", ""), a.get("7", "")
    return {
        "ziele": a["1"],
        "daten": a["2"] + "\n\n" + a["3"],
        "zielgroessen": a["5"] + "\n\n" + unterabschnitt(sechs, "6.1"),
        "hypothesen": "\n\n".join(unterabschnitt(sechs, n) for n in ("6.2", "6.3", "6.4"))
                      + "\n\n" + unterabschnitt(sieben, "7.4"),
        "methoden": a["4"] + "\n\n" + "\n\n".join(unterabschnitt(sieben, n) for n in ("7.1", "7.3", "7.5"))
                    + "\n\n" + a["8"],
        "leistung": unterabschnitt(sechs, "6.2") + "\n\n" + unterabschnitt(sieben, "7.1"),
        "laeufe": unterabschnitt(sieben, "7.2"),
        "software": ("Python (Projekt-Umgebung .venv, Lockfile im Repository). Modell abm.py, Zweig v2; "
                     "Commit mit diesem Text und SHA-256 aller Dateien in praeregistrierung_v2_sha256.txt."),
        "sonstiges": "\n\n".join(a[k] for k in ("9", "10", "11", "12", "13")),
        "zusammenfassung": a["kopf"] + "\n\n" + a["1"],
    }


# Stichworte im Feldtitel (klein geschrieben) -> Text. Erste passende Regel gewinnt.
REGELN = [
    (("aim", "purpose", "research question", "ziel"), "ziele"),
    (("data-generating", "data generating", "mechanism", "dgm", "simulation conditions", "factors"), "daten"),
    (("estimand", "target"), "zielgroessen"),
    (("hypothes",), "hypothesen"),
    (("performance", "criteria", "inference"), "leistung"),
    (("repetition", "number of", "sample size", "replication", "monte carlo error"), "laeufe"),
    (("method", "analysis", "model"), "methoden"),
    (("software", "code", "computational", "seed", "reproduc"), "software"),
    (("summary", "description", "abstract", "overview"), "zusammenfassung"),
    (("other", "anything else", "additional", "deviation"), "sonstiges"),
]


def text_fuer(feldtitel, tx):
    t = (feldtitel or "").lower()
    for stichworte, schluessel in REGELN:
        if any(s in t for s in stichworte):
            return tx[schluessel] + HINWEIS_PDF
    return None


# ---------------------------------------------------------------------------------------------
# HTTP (Token nur im Header; Fehlermeldungen ohne Header)
# ---------------------------------------------------------------------------------------------
class OSFFehler(Exception):
    pass


def token_lesen():
    if not TOKEN_DATEI.exists():
        sys.exit(f"Kein Token: {TOKEN_DATEI} fehlt.")
    t = TOKEN_DATEI.read_text(encoding="utf-8").strip()
    if not t:
        sys.exit("Token-Datei ist leer.")
    return t


def anfrage(methode, url, token, daten=None, roh=None, typ="application/vnd.api+json"):
    kopf = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.api+json"}
    body = None
    if daten is not None:
        body = json.dumps(daten).encode("utf-8")
        kopf["Content-Type"] = typ
    elif roh is not None:
        body = roh
        kopf["Content-Type"] = "application/octet-stream"
    req = urllib.request.Request(url, data=body, headers=kopf, method=methode)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            inhalt = r.read()
            return json.loads(inhalt) if inhalt else {}
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:600]
        # URL ohne Query ausgeben (enthält nie das Token, aber sicher ist sicher)
        raise OSFFehler(f"{methode} {url.split('?')[0]} -> HTTP {e.code}: {detail}") from None
    except urllib.error.URLError as e:
        raise OSFFehler(f"{methode} {url.split('?')[0]} -> keine Verbindung ({e.reason})") from None


def alle_seiten(url, token):
    daten = []
    while url:
        r = anfrage("GET", url, token)
        daten += r.get("data", [])
        url = (r.get("links") or {}).get("next")
    return daten


# ---------------------------------------------------------------------------------------------
# Schritte
# ---------------------------------------------------------------------------------------------
def normal(titel):
    """Titel vergleichbar machen (am Handy getippt): klein, Gedankenstriche/Bindestriche und
    Anführungszeichen vereinheitlicht, Satzzeichen weg, Umlaute ausgeschrieben, Leerraum zusammengefasst."""
    t = titel.lower()
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")):
        t = t.replace(a, b)
    t = re.sub(r"[\u2010-\u2015\-–—]", " ", t)
    t = re.sub(r"[^a-z0-9 ]", " ", t)
    return " ".join(t.split())


def projekt(token):
    """Vorhandenes Projekt mit (fast) gleichem Titel suchen; sonst anlegen.
    Gleich heißt: normalisierte Titel gleich oder Ähnlichkeit ≥ 0,9 (Tippvarianten)."""
    ziel = normal(TITEL)
    beste, wert_beste = None, 0.0
    for n in alle_seiten(f"{API}/users/me/nodes/?page[size]=100", token):
        if n["attributes"].get("category") != "project" or n["attributes"].get("registration"):
            continue
        w = difflib.SequenceMatcher(None, normal(n["attributes"]["title"]), ziel).ratio()
        if w > wert_beste:
            beste, wert_beste = n, w
    if beste is not None and wert_beste >= 0.9:
        print(f"Projekt gefunden: „{beste['attributes']['title']}“ (Ähnlichkeit {wert_beste:.2f}), "
              f"https://osf.io/{beste['id']}/ – wird weiterverwendet")
        return beste["id"]
    if beste is not None:
        print(f"  Ähnlichstes vorhandenes Projekt: „{beste['attributes']['title']}“ "
              f"(Ähnlichkeit {wert_beste:.2f}, zu gering) – lege neu an.")
    daten = {"data": {"type": "nodes",
                      "attributes": {"title": TITEL, "category": "project", "description": BESCHREIBUNG,
                                     "public": False},
                      "relationships": {"region": {"data": {"type": "regions", "id": REGION}}}}}
    try:
        r = anfrage("POST", f"{API}/nodes/", token, daten)
    except OSFFehler as e:
        if "disabled" in str(e).lower() or "405" in str(e):
            print("  OSF legt keine neuen Projekte mehr an (Umstellung seit 16.11.2026) – "
                  "Entwurf ohne Projekt.")
            return None
        print(f"  Hinweis: mit Region {REGION} abgelehnt ({e}); neuer Versuch mit Standard-Region.")
        del daten["data"]["relationships"]
        try:
            r = anfrage("POST", f"{API}/nodes/", token, daten)
        except OSFFehler as e2:
            print(f"  Projekt-Anlage abgelehnt ({str(e2)[:120]}) – Entwurf ohne Projekt.")
            return None
    nid = r["data"]["id"]
    print(f"Projekt angelegt (privat): https://osf.io/{nid}/")
    return nid


def hochladen(token, nid, basis=None):
    """Dateien in OSF Storage; gibt {Name: Datei-Eintrag} zurück.
    basis: API-Adresse des Knotens (Projekt /nodes/{id} oder Entwurfsknoten /draft_nodes/{id})."""
    basis = basis or f"{API}/nodes/{nid}"
    ordner = alle_seiten(f"{basis}/files/osfstorage/", token)
    vorhanden = {f["attributes"]["name"]: f for f in ordner if f["attributes"].get("kind") == "file"}
    prov = anfrage("GET", f"{basis}/files/", token)
    upload = next(p["links"]["upload"] for p in prov["data"] if p["attributes"]["provider"] == "osfstorage")
    for name in DATEIEN:
        pfad = VAL / name
        if not pfad.exists():
            print(f"  fehlt, übersprungen: {name}")
            continue
        roh = pfad.read_bytes()
        if name in vorhanden:
            ziel = vorhanden[name]["links"]["upload"] + "?kind=file"
        else:
            ziel = upload + "?" + urllib.parse.urlencode({"kind": "file", "name": name})
        anfrage("PUT", ziel, token, roh=roh)
        print(f"  hochgeladen: {name} (SHA-256 {hashlib.sha256(roh).hexdigest()[:16]}…)")
    ordner = alle_seiten(f"{basis}/files/osfstorage/", token)
    return {f["attributes"]["name"]: f for f in ordner if f["attributes"].get("kind") == "file"}


def vorlage(token):
    schemas = alle_seiten(f"{API}/schemas/registrations/?page[size]=100", token)
    aktiv = [s for s in schemas if s["attributes"].get("active", True)]
    for s in aktiv:
        if "simulation" in s["attributes"]["name"].lower():
            return s
    for s in aktiv:
        if s["attributes"]["name"].lower().startswith("open-ended"):
            return s
    raise OSFFehler("Weder Simulations- noch Open-Ended-Vorlage gefunden: "
                    + ", ".join(s["attributes"]["name"] for s in aktiv))


def entwurf(token, nid, schema):
    sid = schema["id"]
    daten = {"data": {"type": "draft_registrations",
                      "attributes": {"title": TITEL},
                      "relationships": {"branched_from": {"data": {"type": "nodes", "id": nid}},
                                        "registration_schema": {"data": {"type": "registration-schemas",
                                                                         "id": sid}}}}}
    if nid is None:
        # Registrierung ohne Projekt (OSF Registries „Add New“ → „Nein, kein vorhandenes Projekt“):
        # OSF legt dafür selbst einen Entwurfsknoten an, in den die Dateien kommen.
        daten["data"]["relationships"] = {
            "registration_schema": {"data": {"type": "registration-schemas", "id": sid}},
            "provider": {"data": {"type": "registration-providers", "id": "osf"}}}
        r = anfrage("POST", f"{API}/draft_registrations/", token, daten)
        return r["data"]["id"]
    try:
        r = anfrage("POST", f"{API}/draft_registrations/", token, daten)
    except OSFFehler as e:
        print(f"  Hinweis: neuer Endpunkt abgelehnt ({e}); Versuch über das Projekt.")
        daten["data"]["relationships"].pop("branched_from")
        r = anfrage("POST", f"{API}/nodes/{nid}/draft_registrations/", token, daten)
    return r["data"]["id"]


def entwurfsknoten(token, did):
    """API-Adresse des Knotens hinter einem Entwurf ohne Projekt (für den Datei-Upload)."""
    d = anfrage("GET", f"{API}/draft_registrations/{did}/", token)["data"]
    rel = d["relationships"].get("branched_from", {})
    href = (rel.get("links", {}).get("related", {}) or {}).get("href")
    if not href:
        raise OSFFehler("Entwurf ohne Projekt hat keinen Entwurfsknoten – PDF bitte im Entwurf selbst anhängen.")
    return href.rstrip("/")


def felder(token, sid):
    """Antwortfelder der Vorlage: [(Schlüssel, Typ, Titel)] – Titel aus dem davorstehenden Label."""
    bloecke = alle_seiten(f"{API}/schemas/registrations/{sid}/schema_blocks/?page[size]=100", token)
    aus, titel = [], ""
    for b in bloecke:
        a = b["attributes"]
        if a.get("block_type") in ("page-heading", "section-heading", "subsection-heading", "question-label"):
            titel = a.get("display_text") or titel
        key = a.get("registration_response_key")
        if key:
            aus.append((key, a.get("block_type"), titel or a.get("display_text", "")))
    return aus


def datei_antwort(eintrag):
    a = eintrag["attributes"]
    return [{"file_id": eintrag["id"], "file_name": a["name"],
             "file_urls": {"html": eintrag["links"].get("html"), "download": eintrag["links"].get("download")},
             "file_hashes": {"sha256": (a.get("extra") or {}).get("hashes", {}).get("sha256", "")}}]


def ausfuellen(token, did, liste, dateien, tx):
    antworten, offen = {}, []
    for key, typ, titel in liste:
        if typ in ("long-text-input", "short-text-input"):
            if key == "title" or "title" in titel.lower():
                antworten[key] = TITEL
                continue
            t = text_fuer(titel, tx)
            if t is None and typ == "long-text-input":
                t = "Siehe angehängtes PDF praeregistrierung_v2_teil1.pdf."
            if t is not None:
                antworten[key] = t
            else:
                offen.append(titel)
        elif typ == "file-input" and "praeregistrierung_v2_teil1.pdf" in dateien:
            antworten[key] = datei_antwort(dateien["praeregistrierung_v2_teil1.pdf"])
        else:
            offen.append(titel)

    def patch(teil):
        anfrage("PATCH", f"{API}/draft_registrations/{did}/", token,
                {"data": {"type": "draft_registrations", "id": did,
                          "attributes": {"registration_responses": teil}}})

    try:
        patch(antworten)
        print(f"  {len(antworten)} Felder ausgefüllt.")
    except OSFFehler as e:
        print(f"  Gesamtes Ausfüllen abgelehnt ({str(e)[:200]}); einzeln weiter.")
        for k, v in antworten.items():
            try:
                patch({k: v})
            except OSFFehler:
                offen.append(k)
    return offen


def trocken():
    tx = texte()
    print("TROCKENLAUF (kein Netz). Texte je Feldgruppe:")
    for k, v in tx.items():
        print(f"  {k:16s} {len(v):6d} Zeichen | {v[:70].replace(chr(10), ' ')} …")
    print("Dateien:", ", ".join(f"{d} ({'da' if (VAL / d).exists() else 'FEHLT'})" for d in DATEIEN))
    print("Token-Datei:", "vorhanden" if TOKEN_DATEI.exists() else "FEHLT")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--trocken", action="store_true", help="nur anzeigen, nichts senden")
    args = ap.parse_args()
    if args.trocken:
        trocken()
        return
    token = token_lesen()
    tx = texte()
    try:
        me = anfrage("GET", f"{API}/users/me/", token)
        print("Token gültig (OSF-Konto verbunden).")
        del me
        nid = projekt(token)
        schema = vorlage(token)
        print(f"Vorlage: {schema['attributes']['name']}")
        if nid is not None:
            dateien = hochladen(token, nid)
            did = entwurf(token, nid, schema)
        else:
            did = entwurf(token, None, schema)
            print(f"Entwurf ohne Projekt angelegt (privat): {did}")
            try:
                dateien = hochladen(token, None, basis=entwurfsknoten(token, did))
            except OSFFehler as e:
                print(f"  Datei-Upload in den Entwurf nicht möglich ({str(e)[:200]}).")
                print("  → PDF bitte im Entwurf beim Dateifeld selbst hochladen.")
                dateien = {}
        offen = ausfuellen(token, did, felder(token, schema["id"]), dateien, tx)
    except OSFFehler as e:
        sys.exit(f"Abbruch: {e}")
    print("\nFERTIG – nichts ist registriert. Jetzt im Browser (geht auch am Handy):")
    print(f"  Entwurf:  https://osf.io/registries/drafts/{did}/review")
    print(f"  (falls die Seite nicht lädt: https://osf.io/registries/drafts/{did}/ )")
    if nid is not None:
        print(f"  Projekt:  https://osf.io/{nid}/")
    if offen:
        print("Bitte im Entwurf selbst ausfüllen/auswählen:")
        for t in offen:
            print("  -", t[:100])
    print("Dann „Register“ → „Enter registration into embargo“ → Datum 30.06.2027 → absenden.")


if __name__ == "__main__":
    main()
