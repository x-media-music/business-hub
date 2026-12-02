#!/usr/bin/env python3
"""Lagebild-Aktionen in den Pilot uebernehmen (Dirk, 27.11.2026).

Dirk klickt im Artefakt "Waechter-Lagebild" auf Freigeben / Erledigt / Kommentar.
Die Seite legt dafuer Dokumente in der Artefakt-Datenbank an (collection "aktionen").
Der Mail-Waechter liest die offenen Aktionen, schreibt sie als JSON-Liste in eine Datei
und ruft dieses Skript auf. Es setzt sie im Pilot um, damit der normale Ablauf
(pilot.py inbox -> SOFORT-VERSAND) greift:

  freigabe  -> Kommentar von Dirk "ja raus" an der Aufgabe (nur wenn Gate-Hash des
               freigegebenen Entwurfs noch zum aktuellen Entwurf passt)
  erledigt  -> Aufgabe auf erledigt + Verlaufseintrag
  kommentar -> Kommentar von Dirk an der Aufgabe
  neu (ziel crm) -> NICHT hier: Ergebnis "crm" -> der Waechter fuehrt den CRM-Auftrag selbst aus
               (MCP xmedia-crm) und schreibt Status + Antwort ins Aktions-Dokument
  neu       -> neue Pilot-Aufgabe von Dirk (quelle=dirk, ball_bei=claude) -> erscheint im
               Pilot-Eingang als "NEU VON DIRK" und wird wie jeder Zuruf abgearbeitet

  python3 scripts/lagebild_aktionen.py --json /pfad/aktionen.json [--probe]

Eingabe: [{"doc_id": "...", "aufgabe_id": 516, "art": "freigabe", "gate_hash": "...", "text": "...", "erstellt": "ISO"}]
Ausgabe: JSON-Liste [{"doc_id", "ergebnis": "uebernommen"|"abgelehnt", "grund"}]
"""
import argparse, json, os, re, sys, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pilot

ap = argparse.ArgumentParser()
ap.add_argument("--json", required=True)
ap.add_argument("--probe", action="store_true")
ar = ap.parse_args()
aktionen = json.load(open(ar.json, encoding="utf-8"))
res = []

def aufgabe(i):
    a = pilot.req("GET", "pilot_aufgaben", params={"id": "eq.%d" % i, "select": "id,titel,status,bezug"})
    return a[0] if a else None

def draft_md5(bezug):
    for rel in reversed(re.findall(r"module/entwuerfe/[^\s·,;]+\.html", bezug or "")):
        f = os.path.join(pilot.HUB, rel)
        if os.path.isfile(f):
            return hashlib.md5(open(f, "rb").read()).hexdigest()
    return None

def verlauf(i, autor, text):
    if ar.probe:
        print("PROBE verlauf #%d %s: %s" % (i, autor, text), file=sys.stderr); return
    row = {"aufgabe_id": i, "autor": autor, "text": text}
    if autor == "claude":
        row["gelesen_am"] = pilot.jetzt()
    pilot.req("POST", "pilot_verlauf", body=row)

def neu(x):
    titel = (x.get("titel") or "").strip()
    if not titel:
        return {"ergebnis": "abgelehnt", "grund": "Auftrag ohne Titel"}
    row = {"titel": titel[:200], "typ": "aufgabe", "quelle": "dirk", "ball_bei": "claude",
           "ebene": "hub", "prioritaet": x.get("prio") if x.get("prio") in ("normal", "mittel", "hoch") else "normal",
           "beschreibung": ((x.get("text") or "").strip() + "\n\n[Lagebild-Auftrag %s, %s] Nach Abschluss Ergebnis ins Lagebild: aktionen/%s -> status erledigt + antwort" % (x.get("doc_id"), (x.get("erstellt") or "")[:16].replace("T", " "), x.get("doc_id"))).strip()}
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", x.get("faellig") or ""):
        row["faellig"] = x["faellig"]
    if ar.probe:
        print("PROBE neu: %r" % row, file=sys.stderr)
        return {"ergebnis": "uebernommen", "grund": "PROBE – nicht angelegt"}
    a = pilot.req("POST", "pilot_aufgaben", body=row)[0]
    return {"ergebnis": "uebernommen", "grund": "als Pilot #%s angelegt" % a["id"], "pilot_id": a["id"]}

for x in aktionen:
    did, art = x.get("doc_id"), x.get("art")
    if art == "neu" and x.get("ziel") == "crm":
        res.append({"doc_id": did, "ergebnis": "crm", "grund": "CRM-Auftrag – vom Waechter selbst auszufuehren"}); continue
    if art == "neu":
        r = neu(x); r["doc_id"] = did; res.append(r); continue
    try:
        i = int(x.get("aufgabe_id"))
    except Exception:
        res.append({"doc_id": did, "ergebnis": "abgelehnt", "grund": "keine Aufgaben-ID"}); continue
    a = aufgabe(i)
    if not a:
        res.append({"doc_id": did, "ergebnis": "abgelehnt", "grund": "Aufgabe #%d nicht gefunden" % i}); continue
    if a["status"] not in ("offen", "warten"):
        res.append({"doc_id": did, "ergebnis": "abgelehnt", "grund": "#%d ist bereits %s" % (i, a["status"])}); continue
    zus = (" Notiz: " + x["text"].strip()) if (x.get("text") or "").strip() else ""
    if art == "freigabe":
        akt = draft_md5(a.get("bezug"))
        gh = x.get("gate_hash")
        if akt and gh != akt:
            res.append({"doc_id": did, "ergebnis": "abgelehnt",
                        "grund": "Entwurf wurde nach dem Anzeigen geändert (Hash %s statt %s) – bitte neu ansehen und erneut freigeben" % (akt[:8], (gh or "-")[:8])}); continue
        verlauf(i, "dirk", "ja raus — Freigabe per Lagebild (%s)%s%s" % (
            (x.get("erstellt") or "")[:16].replace("T", " "),
            (", Gate-Hash " + akt) if akt else ", ohne Entwurf (Nachzieh-Liste/Entscheidung freigegeben)", zus))
        res.append({"doc_id": did, "ergebnis": "uebernommen", "grund": "Freigabe als Dirk-Kommentar an #%d" % i})
    elif art == "erledigt":
        if not ar.probe:
            pilot.req("PATCH", "pilot_aufgaben", body={"status": "erledigt", "erledigt_am": pilot.jetzt()},
                      params={"id": "eq.%d" % i})
        verlauf(i, "claude", "Von Dirk im Lagebild als erledigt abgehakt (%s), nichts versendet.%s" % (
            (x.get("erstellt") or "")[:16].replace("T", " "), zus))
        res.append({"doc_id": did, "ergebnis": "uebernommen", "grund": "#%d auf erledigt gesetzt" % i})
    elif art == "kommentar":
        if not zus:
            res.append({"doc_id": did, "ergebnis": "abgelehnt", "grund": "leerer Kommentar"}); continue
        verlauf(i, "dirk", "Kommentar per Lagebild: " + x["text"].strip())
        res.append({"doc_id": did, "ergebnis": "uebernommen", "grund": "Kommentar an #%d" % i})
    else:
        res.append({"doc_id": did, "ergebnis": "abgelehnt", "grund": "unbekannte Aktion %r" % art})
print(json.dumps(res, ensure_ascii=False, indent=1))
