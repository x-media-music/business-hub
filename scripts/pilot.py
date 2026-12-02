#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pilot.py — Werkzeug fuer den Aufgabenbereich "Business Pilot".

Datenbank: Supabase-Projekt "Buchhaltungsassistent" (hsvpjtpzsnfdpibdkxut),
Tabellen pilot_aufgaben / pilot_verlauf / pilot_anhaenge / pilot_freigaben.
Die bh_*-Tabellen der Buchhaltungs-App werden NICHT beruehrt.

Zugang: scripts/buchhaltung_keys.env (service_role). Nur Standardbibliothek.

Beispiele:
  python3 scripts/pilot.py inbox
  python3 scripts/pilot.py liste --offen
  python3 scripts/pilot.py liste --ball dirk
  python3 scripts/pilot.py zeig 12
  python3 scripts/pilot.py neu --titel "X anrufen" --faellig 2026-09-20 --kat booking --ball dirk
  python3 scripts/pilot.py verlauf 12 --text "Mail raus, Backstop 25.09."
  python3 scripts/pilot.py neu --titel "Freigabe: Nachfass X" --kat freigabe --ball dirk \
          --entwurf module/entwuerfe/2026-09-21_x.html --an "x@y.de" --betreff "Angebot …"
  python3 scripts/pilot.py verlauf 12 --text "Entwurf ueberarbeitet" --entwurf pfad/zur/datei.html
  python3 scripts/pilot.py erledigt 12
  python3 scripts/pilot.py setz 12 --faellig 2026-10-01 --ball claude
  python3 scripts/pilot.py quittieren --alle
  python3 scripts/pilot.py export
  python3 scripts/pilot.py import-obsidian [--trocken]
"""
import argparse, json, os, sys, urllib.request, urllib.parse, urllib.error, re, datetime, mimetypes, time

HUB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV = os.path.join(HUB, "scripts", "buchhaltung_keys.env")


def cfg():
    url = key = None
    with open(ENV, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line.startswith("SUPABASE_URL="):
                url = line.split("=", 1)[1].strip().rstrip("/")
            elif line.startswith("SUPABASE_SERVICE_ROLE_KEY="):
                key = line.split("=", 1)[1].strip()
    if not url or not key:
        sys.exit("FEHLER: SUPABASE_URL / SERVICE_ROLE_KEY nicht in %s gefunden." % ENV)
    return url, key


URL, KEY = cfg()


def req(method, path, body=None, params=None, prefer=None):
    q = ("?" + urllib.parse.urlencode(params, doseq=True)) if params else ""
    r = urllib.request.Request(URL + "/rest/v1/" + path + q, method=method)
    r.add_header("apikey", KEY)
    r.add_header("Authorization", "Bearer " + KEY)
    r.add_header("Content-Type", "application/json")
    r.add_header("Prefer", prefer or "return=representation")
    data = json.dumps(body).encode("utf-8") if body is not None else None
    try:
        with urllib.request.urlopen(r, data, timeout=60) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw.strip() else []
    except urllib.error.HTTPError as e:
        sys.exit("HTTP %s bei %s %s\n%s" % (e.code, method, path, e.read().decode("utf-8", "replace")))


def heute():
    return datetime.date.today().isoformat()


def jetzt():
    return datetime.datetime.now().astimezone().isoformat()


# ---------------------------------------------------------------- Ausgabe
PRIO = {"hoch": "!!", "mittel": "!", "normal": "  "}


def zeile(a):
    faellig = a.get("faellig") or "         "
    marke = "*" if a.get("faellig") and a["faellig"] < heute() and a["status"] == "offen" else " "
    extra = ""
    if a.get("ebene") == "eigen":
        extra += " [privat]"
    if a.get("treffen"):
        extra += " [mit %s]" % a["treffen"]
    return "#%-4s %s%s %s [%s/%s] %s%s" % (
        a["id"], marke, faellig, PRIO.get(a["prioritaet"], "  "),
        a.get("kategorie") or "-", a.get("ball_bei") or "-", a["titel"], extra)


# ---------------------------------------------------------------- Befehle
def cmd_liste(ar):
    p = {"select": "*", "order": "faellig.asc.nullslast,id.asc", "limit": str(ar.limit)}
    if ar.offen:
        p["status"] = "in.(offen,warten)"
    if ar.ball:
        p["ball_bei"] = "eq." + ar.ball
    if ar.kat:
        p["kategorie"] = "eq." + ar.kat
    if ar.bis:
        p["faellig"] = "lte." + ar.bis
    if ar.eigen:
        p["ebene"] = "eq.eigen"
    elif not ar.alle_ebenen:
        p["ebene"] = "eq.hub"
    if ar.treffen:
        p["treffen"] = "eq." + ar.treffen
    for a in req("GET", "pilot_aufgaben", params=p):
        print(zeile(a))


def cmd_zeig(ar):
    a = req("GET", "pilot_aufgaben", params={"id": "eq.%d" % ar.id, "select": "*"})
    if not a:
        sys.exit("Aufgabe #%d nicht gefunden." % ar.id)
    a = a[0]
    print("#%s  %s" % (a["id"], a["titel"]))
    for f in ("typ", "status", "faellig", "prioritaet", "kategorie", "ball_bei", "bezug",
              "wenn_dann", "quelle", "herkunft", "erstellt_am", "erledigt_am"):
        if a.get(f):
            print("  %-12s %s" % (f + ":", a[f]))
    if a.get("beschreibung"):
        print("  ----\n  " + a["beschreibung"].replace("\n", "\n  "))
    v = req("GET", "pilot_verlauf", params={"aufgabe_id": "eq.%d" % ar.id,
                                            "select": "*", "order": "erstellt_am.asc"})
    if v:
        print("  ---- Verlauf")
        for e in v:
            mark = "" if e.get("gelesen_am") else "  << ungelesen"
            print("  [%s] %s: %s%s" % (e["erstellt_am"][:16].replace("T", " "),
                                       e["autor"], e["text"], mark))
    an = req("GET", "pilot_anhaenge", params={"aufgabe_id": "eq.%d" % ar.id, "select": "*"})
    for x in an:
        print("  [Anhang] %s  (%s)" % (x["dateiname"], x["pfad"]))


def neu_felder(ar, row):
    """Pilot Neu (28.11.2026): Felder fuer die neue Ansicht neu.html."""
    for k, v in (("naechster_schritt", getattr(ar, "schritt", None)), ("warum", getattr(ar, "warum", None)),
                 ("frist_art", getattr(ar, "frist_art", None)), ("sichtbar_ab", getattr(ar, "sichtbar_ab", None)),
                 ("aufwand_min", getattr(ar, "aufwand", None)), ("rang", getattr(ar, "rang", None)),
                 ("aufraeum_vorschlag", getattr(ar, "aufraeum", None))):
        if v not in (None, ""):
            row[k] = None if v == "-" else v
    es = getattr(ar, "entwurf_status", None)
    if es:
        row["entwurf_status"] = None if es == "-" else es
    if getattr(ar, "optionen", None):
        row["optionen"] = None if ar.optionen == "-" else json.loads(ar.optionen)
    if getattr(ar, "neu_text", None):
        if ar.neu_text == "-":
            row["neu_seit"] = None; row["neu_text"] = None
        else:
            row["neu_seit"] = jetzt(); row["neu_text"] = ar.neu_text
    return row


def cmd_neu(ar):
    row = {"titel": ar.titel, "typ": ar.typ, "quelle": "claude"}
    for k, v in (("faellig", ar.faellig), ("kategorie", ar.kat), ("ball_bei", ar.ball),
                 ("prioritaet", ar.prio), ("bezug", ar.bezug), ("wenn_dann", ar.wenn_dann),
                 ("beschreibung", ar.text), ("treffen", ar.treffen)):
        if v:
            row[k] = v
    if ar.eigen:
        row["ebene"] = "eigen"; row.setdefault("ball_bei", "dirk")
    neu_felder(ar, row)
    kopf = [z for z in (("An: " + ar.an) if ar.an else "",
                        ("Betreff: " + ar.betreff) if ar.betreff else "") if z]
    if kopf:   # Empfaenger/Betreff vorneweg — der Pilot zeigt sie ueber dem Entwurf an
        row["beschreibung"] = "\n".join(kopf) + ("\n\n" + row["beschreibung"]
                                                if row.get("beschreibung") else "")
    if ar.entwurf and not os.path.isfile(os.path.expanduser(ar.entwurf)):
        sys.exit("FEHLER: Entwurf nicht gefunden: %s — nichts angelegt." % ar.entwurf)
    a = req("POST", "pilot_aufgaben", body=row)[0]
    print("angelegt: " + zeile(a))
    if ar.entwurf:
        entwurf_hochladen(a["id"], ar.entwurf)


def cmd_verlauf(ar):
    row = {"aufgabe_id": ar.id, "autor": ar.autor, "text": ar.text}
    if ar.autor == "claude":
        row["gelesen_am"] = jetzt()
    if ar.entwurf and not os.path.isfile(os.path.expanduser(ar.entwurf)):
        sys.exit("FEHLER: Entwurf nicht gefunden: %s — nichts gespeichert." % ar.entwurf)
    req("POST", "pilot_verlauf", body=row)
    print("Verlaufseintrag zu #%d gespeichert." % ar.id)
    if ar.entwurf:
        entwurf_hochladen(ar.id, ar.entwurf)


def cmd_setz(ar):
    row = {}
    for k, v in (("faellig", ar.faellig), ("kategorie", ar.kat), ("ball_bei", ar.ball),
                 ("prioritaet", ar.prio), ("status", ar.status), ("titel", ar.titel),
                 ("bezug", ar.bezug), ("wenn_dann", ar.wenn_dann), ("beschreibung", ar.text),
                 ("treffen", ar.treffen), ("ebene", ar.ebene)):
        if v:
            row[k] = v
    neu_felder(ar, row)
    if not row:
        sys.exit("Nichts zu aendern.")
    if row.get("status") == "erledigt":
        row["erledigt_am"] = jetzt()
    a = req("PATCH", "pilot_aufgaben", body=row, params={"id": "eq.%d" % ar.id})[0]
    print("geaendert: " + zeile(a))


def cmd_erledigt(ar):
    a = req("PATCH", "pilot_aufgaben", body={"status": "erledigt", "erledigt_am": jetzt()},
            params={"id": "eq.%d" % ar.id})[0]
    print("erledigt: " + zeile(a))


STANDDATEI = os.path.join(HUB, "logs", "pilot_inbox_stand.txt")


def merke_stand():
    """Haelt fest, bis wann der Eingang gelesen wurde — spaeter wird nur bis
    hierhin quittiert. Verhindert, dass waehrend der Arbeit eingehende
    Zurufe ungelesen als 'gesehen' markiert werden."""
    os.makedirs(os.path.dirname(STANDDATEI), exist_ok=True)
    with open(STANDDATEI, "w", encoding="utf-8") as fh:
        fh.write(jetzt())


def gelesen_bis():
    try:
        with open(STANDDATEI, encoding="utf-8") as fh:
            return fh.read().strip() or None
    except FileNotFoundError:
        return None


def anhang_check():
    """Pflicht-Check (06.10.2026): jede offene Freigabe bei Dirk braucht einen Anhang.
    Verweist --bezug auf module/entwuerfe/*.html, wird er automatisch angehaengt;
    sonst Warnung. Laeuft bei jedem 'inbox'."""
    offen = req("GET", "pilot_aufgaben", params={
        "kategorie": "eq.freigabe", "ball_bei": "eq.dirk",
        "status": "in.(offen,warten)", "select": "id,titel,bezug"}) or []
    if not offen:
        return
    ids = ",".join(str(a["id"]) for a in offen)
    mit = {x["aufgabe_id"] for x in (req("GET", "pilot_anhaenge", params={
        "aufgabe_id": "in.(%s)" % ids, "select": "aufgabe_id"}) or [])}
    for a in offen:
        if a["id"] in mit:
            continue
        pfade = re.findall(r"module/entwuerfe/[^\s·,;]+\.html", a.get("bezug") or "")
        ok = False
        for rel in pfade:
            f = os.path.join(HUB, rel)
            if os.path.isfile(f):
                entwurf_hochladen(a["id"], f)
                ok = True
        if not ok:
            print("⚠️ ANHANG-CHECK: #%d ohne Entwurf/Material — nachziehen (Vorschlagstext bauen, --entwurf): %s"
                  % (a["id"], a["titel"]))


def cmd_inbox(ar):
    """Was Dirk seit dem letzten Lauf hereingegeben hat."""
    anhang_check()
    neu = req("GET", "pilot_aufgaben", params={
        "quelle": "eq.dirk", "claude_gesehen_am": "is.null",
        "status": "in.(offen,warten)", "ebene": "eq.hub",
        "select": "*", "order": "erstellt_am.asc"})
    kom = req("GET", "pilot_verlauf", params={
        "autor": "eq.dirk", "gelesen_am": "is.null",
        "select": "*,pilot_aufgaben(id,titel)", "order": "erstellt_am.asc"})
    anh = req("GET", "pilot_anhaenge", params={
        "hochgeladen_von": "eq.dirk", "gelesen_am": "is.null",
        "select": "*,pilot_aufgaben(id,titel)", "order": "erstellt_am.asc"})
    merke_stand()
    if not (neu or kom or anh):
        print("PILOT-EINGANG LEER — nichts Neues von Dirk.")
        return
    if neu:
        print("=== NEU VON DIRK (%d) ===" % len(neu))
        for a in neu:
            print(zeile(a))
            if a.get("beschreibung"):
                print("      " + a["beschreibung"].replace("\n", "\n      "))
    if kom:
        print("=== KOMMENTARE VON DIRK (%d) ===" % len(kom))
        for e in kom:
            bez = e.get("pilot_aufgaben") or {}
            print("  [#%s %s]\n    %s" % (bez.get("id"), bez.get("titel"), e["text"]))
    if anh:
        print("=== NEUE ANHAENGE (%d) ===" % len(anh))
        for x in anh:
            bez = x.get("pilot_aufgaben") or {}
            print("  [#%s] %s  (%s)" % (bez.get("id"), x["dateiname"], x["pfad"]))
    print("\n-> nach dem Einarbeiten: python3 scripts/pilot.py quittieren --alle")


def cmd_quittieren(ar):
    n = jetzt()
    if ar.alle:
        grenze = gelesen_bis()
        if not grenze:
            sys.exit("Kein Lese-Stand vorhanden — bitte zuerst 'pilot.py inbox' aufrufen.")
        bis = {"erstellt_am": "lte." + grenze}
        req("PATCH", "pilot_aufgaben", body={"claude_gesehen_am": n},
            params={"quelle": "eq.dirk", "claude_gesehen_am": "is.null", **bis},
            prefer="return=minimal")
        req("PATCH", "pilot_verlauf", body={"gelesen_am": n},
            params={"autor": "eq.dirk", "gelesen_am": "is.null", **bis}, prefer="return=minimal")
        req("PATCH", "pilot_anhaenge", body={"gelesen_am": n},
            params={"hochgeladen_von": "eq.dirk", "gelesen_am": "is.null", **bis},
            prefer="return=minimal")
        print("Quittiert — aber nur, was bis %s im Eingang lag." % grenze[:16].replace("T", " "))
        offen = req("GET", "pilot_aufgaben", params={
            "quelle": "eq.dirk", "claude_gesehen_am": "is.null",
            "status": "in.(offen,warten)", "ebene": "eq.hub", "select": "id,titel"})
        if offen:
            print("ACHTUNG: %d neue(r) Zuruf(e) seit dem Lesen — nochmal 'inbox' aufrufen:" % len(offen))
            for x in offen:
                print("  #%s %s" % (x["id"], x["titel"][:70]))
    elif ar.id:
        req("PATCH", "pilot_aufgaben", body={"claude_gesehen_am": n},
            params={"id": "eq.%d" % ar.id}, prefer="return=minimal")
        print("#%d quittiert." % ar.id)
    else:
        sys.exit("--alle oder --id angeben.")


def cmd_export(ar):
    """Sicherheitsnetz: Markdown + JSON in den Hub schreiben."""
    a = req("GET", "pilot_aufgaben", params={"select": "*", "order": "faellig.asc.nullslast,id.asc"})
    v = req("GET", "pilot_verlauf", params={"select": "*", "order": "aufgabe_id.asc,erstellt_am.asc"})
    ordner = os.path.join(HUB, "module", "pilot")
    os.makedirs(ordner, exist_ok=True)
    with open(os.path.join(ordner, "export.json"), "w", encoding="utf-8") as fh:
        json.dump({"stand": jetzt(), "aufgaben": a, "verlauf": v}, fh, ensure_ascii=False, indent=1)
    vm = {}
    for e in v:
        vm.setdefault(e["aufgabe_id"], []).append(e)
    offen = [x for x in a if x["status"] in ("offen", "warten") and x.get("ebene") != "eigen"]
    lines = ["# Business Pilot — Lesekopie", "",
             "> Erzeugt von scripts/pilot.py am %s. NICHT hier bearbeiten —" % jetzt()[:16].replace("T", " "),
             "> die Aufgaben werden im Pilot gefuehrt. Diese Datei ist nur Sicherung und Nachschlagewerk.",
             "", "**%d offen** von %d insgesamt." % (len(offen), len(a)), ""]
    for x in offen:
        pr = {"hoch": " ⏫", "mittel": " 🔼"}.get(x["prioritaet"], "")
        due = (" 📅 " + x["faellig"]) if x.get("faellig") else ""
        kat = (" #" + x["kategorie"]) if x.get("kategorie") else ""
        lines.append("- [ ] %s%s%s%s  *(Pilot #%s, Ball: %s)*" % (x["titel"], due, pr, kat, x["id"], x["ball_bei"]))
        if x.get("bezug"):
            lines.append("    - **Bezug:** " + x["bezug"])
        if x.get("beschreibung"):
            lines.append("    - **Notiz:** " + x["beschreibung"].replace("\n", " "))
        if x.get("wenn_dann"):
            lines.append("    - **Wenn-Dann:** " + x["wenn_dann"])
        for e in vm.get(x["id"], []):
            lines.append("    - *%s %s:* %s" % (e["erstellt_am"][:10], e["autor"], e["text"].replace("\n", " ")))
    with open(os.path.join(ordner, "AUFGABEN_LESEKOPIE.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("Export geschrieben: module/pilot/AUFGABEN_LESEKOPIE.md + export.json (%d Zeilen, %d offen)"
          % (len(a), len(offen)))


def storage_hole(pfad, ziel):
    """Laedt eine Datei aus dem Bucket pilot-anhaenge herunter."""
    r = urllib.request.Request(URL + "/storage/v1/object/pilot-anhaenge/" + urllib.parse.quote(pfad))
    r.add_header("apikey", KEY)
    r.add_header("Authorization", "Bearer " + KEY)
    with urllib.request.urlopen(r, timeout=120) as resp, open(ziel, "wb") as fh:
        fh.write(resp.read())
    return ziel


def entwurf_hochladen(aufgabe_id, datei):
    """Laedt eine Datei (z. B. Mailentwurf) nach pilot-anhaenge/<id>/ und legt die
    pilot_anhaenge-Zeile an (hochgeladen_von='claude'). Der Pilot zeigt sie dann direkt
    in der Karte an: HTML gerendert, PDF/Bild/Audio eingebettet."""
    datei = os.path.abspath(os.path.expanduser(datei))
    if not os.path.isfile(datei):
        sys.exit("FEHLER: Datei nicht gefunden: %s" % datei)
    name = os.path.basename(datei)
    mime = mimetypes.guess_type(name)[0] or "application/octet-stream"
    pfad = "%d/%d_%s" % (aufgabe_id, int(time.time() * 1000), re.sub(r"[^\w.\-]", "_", name))
    with open(datei, "rb") as fh:
        inhalt = fh.read()
    r = urllib.request.Request(URL + "/storage/v1/object/pilot-anhaenge/" + urllib.parse.quote(pfad),
                               method="POST")
    r.add_header("apikey", KEY)
    r.add_header("Authorization", "Bearer " + KEY)
    r.add_header("Content-Type", mime + ("; charset=utf-8" if mime.startswith("text/") else ""))
    r.add_header("x-upsert", "false")
    try:
        with urllib.request.urlopen(r, inhalt, timeout=120) as resp:
            resp.read()
    except urllib.error.HTTPError as e:
        sys.exit("FEHLER beim Hochladen von %s: HTTP %s\n%s"
                 % (name, e.code, e.read().decode("utf-8", "replace")))
    req("POST", "pilot_anhaenge", body={"aufgabe_id": aufgabe_id, "pfad": pfad, "dateiname": name,
                                        "mime": mime, "groesse": len(inhalt),
                                        "hochgeladen_von": "claude"}, prefer="return=minimal")
    print("Entwurf angehaengt an #%d: %s (%s, %d Bytes)" % (aufgabe_id, name, mime, len(inhalt)))


def cmd_anhaenge(ar):
    p = {"select": "*,pilot_aufgaben(id,titel)", "order": "erstellt_am.asc"}
    if ar.neu:
        p["gelesen_am"] = "is.null"
    rows = req("GET", "pilot_anhaenge", params=p)
    if not rows:
        print("Keine Anhaenge." if not ar.neu else "Keine neuen Anhaenge.")
        return
    ordner = os.path.join(HUB, "module", "pilot", "anhaenge")
    os.makedirs(ordner, exist_ok=True)
    for x in rows:
        bez = x.get("pilot_aufgaben") or {}
        mark = "" if x.get("gelesen_am") else "  << neu"
        print("[%s] #%s %s — %s (%s)%s" % (x["id"], bez.get("id"), bez.get("titel"),
                                           x["dateiname"], x.get("mime") or "?", mark))
        if ar.laden:
            ziel = os.path.join(ordner, "%s_%s" % (x["id"], os.path.basename(x["pfad"])))
            if not os.path.exists(ziel):
                storage_hole(x["pfad"], ziel)
            print("    -> " + ziel)


# ---------------------------------------------------------------- Import
KAT = {"booking": "booking", "zahlungen": "zahlung", "wiedervorlagen": "wiedervorlage",
       "akquise": "akquise", "event-orga": "event-orga", "sonstiges": "sonstiges"}
EMOJI = re.compile(r"[📅⏫🔼🔽🔁✅➕⏳🛫❌🆔⛔🎤💶📌🔴📥⚠️]")
DATUM = re.compile(r"📅\s*(\d{4}-\d{2}-\d{2})")
TAG = re.compile(r"#([A-Za-zÄÖÜäöüß0-9_/-]+)")
DIRK = re.compile(r"(OWNER-GATE|AKTION Dirk|Ball liegt bei Dirk|BALL BEI DIRK|Dirk entscheidet|"
                  r"AKTION fuer Dirk|Owner-Sache|wartet auf Dirk)", re.I)


def parse_datei(pfad, name):
    kat = KAT.get(name, "sonstiges")
    roh = open(pfad, encoding="utf-8").read().split("\n")
    out, akt = [], None
    for nr, ln in enumerate(roh, 1):
        s = ln.strip()
        if s.startswith("- [ ]"):
            titel = s[5:].strip()
            prio = "hoch" if "⏫" in titel else ("mittel" if "🔼" in titel else "normal")
            m = DATUM.search(titel)
            faellig = m.group(1) if m else None
            tags = TAG.findall(titel)
            titel = DATUM.sub("", titel)
            titel = TAG.sub("", titel)
            titel = EMOJI.sub("", titel)
            titel = re.sub(r"\s{2,}", " ", titel).strip(" -·")
            akt = {"titel": titel[:400], "faellig": faellig, "prioritaet": prio,
                   "kategorie": (tags[0].lower() if tags else kat), "quelle": "import",
                   "herkunft": "%s:%d" % (name + ".md", nr), "_zusatz": [], "bezug": None}
            out.append(akt)
        elif s.startswith("- [x]") or s.startswith("- [X]"):
            akt = None
        elif akt is not None and s.startswith("- **"):
            m = re.match(r"- \*\*(.+?):\*\*\s*(.*)", s)
            if m and m.group(1).lower().startswith("bezug"):
                akt["bezug"] = m.group(2)[:800]
            elif m:
                akt["_zusatz"].append("**%s:** %s" % (m.group(1), m.group(2)))
            else:
                akt["_zusatz"].append(s[2:])
        elif akt is not None and s.startswith("- "):
            akt["_zusatz"].append(s[2:])
        elif not s:
            akt = None
    for a in out:
        text = "\n".join(a.pop("_zusatz")).strip()
        a["beschreibung"] = text[:20000] or None
        a["ball_bei"] = "dirk" if DIRK.search(text or "") else "claude"
    return out


def cmd_import(ar):
    ordner = os.path.join(HUB, "Aufgaben")
    gesamt = []
    for name in ("booking", "zahlungen", "wiedervorlagen", "akquise", "event-orga", "sonstiges"):
        p = os.path.join(ordner, name + ".md")
        if os.path.exists(p):
            z = parse_datei(p, name)
            print("%-15s %3d offene Zeilen" % (name + ".md", len(z)))
            gesamt += z
    print("---> %d offene Aufgaben gefunden." % len(gesamt))
    if ar.trocken:
        for a in gesamt[:5]:
            print(json.dumps(a, ensure_ascii=False)[:300])
        print("(Trockenlauf — nichts geschrieben.)")
        return
    da = {x.get("herkunft") for x in req("GET", "pilot_aufgaben", params={"select": "herkunft"})}
    neu = [a for a in gesamt if a["herkunft"] not in da]
    for i in range(0, len(neu), 50):
        req("POST", "pilot_aufgaben", body=neu[i:i + 50], prefer="return=minimal")
    print("%d Aufgaben importiert (%d waren schon da)." % (len(neu), len(gesamt) - len(neu)))


# ---------------------------------------------------------------- CLI
def main():
    p = argparse.ArgumentParser(description="Business Pilot — Aufgabenbereich")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("liste"); s.set_defaults(fn=cmd_liste)
    s.add_argument("--offen", action="store_true"); s.add_argument("--ball")
    s.add_argument("--kat"); s.add_argument("--bis"); s.add_argument("--limit", type=int, default=200)
    s.add_argument("--eigen", action="store_true", help="nur Dirks eigene To-dos")
    s.add_argument("--alle-ebenen", dest="alle_ebenen", action="store_true")
    s.add_argument("--treffen", help="Besprechungsliste einer Person/eines Ortes")

    s = sub.add_parser("zeig"); s.set_defaults(fn=cmd_zeig); s.add_argument("id", type=int)

    s = sub.add_parser("neu"); s.set_defaults(fn=cmd_neu)
    s.add_argument("--titel", required=True); s.add_argument("--typ", default="aufgabe")
    s.add_argument("--faellig"); s.add_argument("--kat"); s.add_argument("--ball")
    s.add_argument("--prio"); s.add_argument("--bezug"); s.add_argument("--wenn-dann", dest="wenn_dann")
    s.add_argument("--text"); s.add_argument("--treffen"); s.add_argument("--eigen", action="store_true")
    s.add_argument("--entwurf", help="Datei (z. B. Mailentwurf .html) gleich mit anhaengen")
    s.add_argument("--an", help="Empfaenger — steht dann ueber dem Entwurf")
    s.add_argument("--betreff", help="Betreff — steht dann ueber dem Entwurf")

    s = sub.add_parser("verlauf"); s.set_defaults(fn=cmd_verlauf)
    s.add_argument("id", type=int); s.add_argument("--text", required=True)
    s.add_argument("--autor", default="claude")
    s.add_argument("--entwurf", help="Datei nachreichen/ersetzen (neue Fassung, alte bleibt)")

    s = sub.add_parser("setz"); s.set_defaults(fn=cmd_setz); s.add_argument("id", type=int)
    s.add_argument("--faellig"); s.add_argument("--kat"); s.add_argument("--ball")
    s.add_argument("--prio"); s.add_argument("--status"); s.add_argument("--titel")
    s.add_argument("--bezug"); s.add_argument("--wenn-dann", dest="wenn_dann"); s.add_argument("--text")
    s.add_argument("--treffen"); s.add_argument("--ebene", choices=["hub", "eigen"])

    for _p in (sub.choices["neu"], sub.choices["setz"]):
        _p.add_argument("--schritt", help="Pilot Neu: ein Satz, was Dirk tun soll ('-' = leeren)")
        _p.add_argument("--warum", help="Pilot Neu: warum jetzt")
        _p.add_argument("--frist-art", dest="frist_art", choices=["hart", "wunsch", "-"])
        _p.add_argument("--sichtbar-ab", dest="sichtbar_ab", help="JJJJ-MM-TT: bis dahin ausgeblendet ('-' = sofort)")
        _p.add_argument("--aufwand", type=int, help="Minuten")
        _p.add_argument("--rang", type=int, choices=[1, 2, 3, 4], help="1 Als Naechstes, 2 Heute wichtig, 3 Schnell, 4 Weitere")
        _p.add_argument("--entwurf-status", dest="entwurf_status", choices=["arbeitet", "fertig", "-"])
        _p.add_argument("--optionen", help='JSON-Liste, z. B. ["Ja","Nein"] (\'-\' = leeren)')
        _p.add_argument("--neu-text", dest="neu_text", help="markiert 'Neue Antwort' ('-' = Markierung weg)")
        _p.add_argument("--aufraeum", choices=["erledigt", "warten", "spaeter", "streichen", "buchhaltung", "-"])
    s = sub.add_parser("erledigt"); s.set_defaults(fn=cmd_erledigt); s.add_argument("id", type=int)

    s = sub.add_parser("inbox"); s.set_defaults(fn=cmd_inbox)

    s = sub.add_parser("quittieren"); s.set_defaults(fn=cmd_quittieren)
    s.add_argument("--alle", action="store_true"); s.add_argument("--id", type=int)

    s = sub.add_parser("anhaenge"); s.set_defaults(fn=cmd_anhaenge)
    s.add_argument("--neu", action="store_true"); s.add_argument("--laden", action="store_true")

    s = sub.add_parser("export"); s.set_defaults(fn=cmd_export)

    s = sub.add_parser("import-obsidian"); s.set_defaults(fn=cmd_import)
    s.add_argument("--trocken", action="store_true")

    ar = p.parse_args()
    ar.fn(ar)


if __name__ == "__main__":
    main()
