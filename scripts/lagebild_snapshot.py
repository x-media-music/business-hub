#!/usr/bin/env python3
"""Lagebild-Snapshot fuer das Artefakt "Waechter-Lagebild" (Dirk, 27.11.2026).

Gibt die offenen Freigaben bei Dirk als JSON aus (frisch aus dem Pilot/Supabase),
je Freigabe mit Kontext: Beschreibung, Bezug, letzte Verlaufseintraege und - falls
vorhanden - der vorbereitete Mailentwurf als Klartext samt md5 / Gate-Hash-Abgleich.
Der Mail-Waechter schreibt das per ArtifactData nach lagebild/aktuell. READ-ONLY.

  python3 scripts/lagebild_snapshot.py
"""
import json, os, re, sys, hashlib, datetime, html
from html.parser import HTMLParser
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pilot

HUB = pilot.HUB
BLOCK = {"p", "div", "br", "li", "tr", "h1", "h2", "h3", "h4", "table", "ul", "ol"}

class Txt(HTMLParser):
    def __init__(self):
        super().__init__(); self.out = []; self.skip = 0
    def handle_starttag(self, t, a):
        if t in ("style", "script", "head"): self.skip += 1
        if t == "li": self.out.append("\n• ")
        elif t in BLOCK: self.out.append("\n")
        if t == "img": 
            alt = dict(a).get("alt")
            if alt: self.out.append("[%s]" % alt)
    def handle_endtag(self, t):
        if t in ("style", "script", "head"): self.skip = max(0, self.skip - 1)
        if t in ("p", "div", "table", "ul", "ol", "h1", "h2", "h3"): self.out.append("\n")
    def handle_data(self, d):
        if not self.skip: self.out.append(re.sub(r"\s+", " ", d))

def html_text(s):
    p = Txt(); p.feed(s); t = "".join(p.out)
    t = "\n".join(l.strip() for l in t.splitlines())
    return re.sub(r"\n{3,}", "\n\n", t).strip()

def entwurf(bezug):
    pfade = re.findall(r"module/entwuerfe/[^\s·,;]+\.html", bezug or "")
    gate = re.findall(r"Gate-Hash\s*:?\s*([0-9a-f]{32})", bezug or "")
    for rel in reversed(pfade):
        f = os.path.join(HUB, rel)
        if os.path.isfile(f):
            raw = open(f, "rb").read()
            md5 = hashlib.md5(raw).hexdigest()
            txt = html_text(raw.decode("utf-8", "replace"))
            return {"datei": os.path.basename(rel), "md5": md5,
                    "gate_hash": gate[-1] if gate else None,
                    "hash_ok": (gate[-1] == md5) if gate else None,
                    "text": txt[:8000]}
    return None

offen = pilot.req("GET", "pilot_aufgaben", params={
    "kategorie": "eq.freigabe", "ball_bei": "eq.dirk",
    "status": "in.(offen,warten)", "ebene": "eq.hub",
    "select": "id,titel,erstellt_am,faellig,beschreibung,bezug",
    "order": "erstellt_am.asc,id.asc"}) or []
mit, verl = set(), {}
if offen:
    ids = ",".join(str(a["id"]) for a in offen)
    mit = {x["aufgabe_id"] for x in (pilot.req("GET", "pilot_anhaenge", params={
        "aufgabe_id": "in.(%s)" % ids, "select": "aufgabe_id"}) or [])}
    for v in pilot.req("GET", "pilot_verlauf", params={
            "aufgabe_id": "in.(%s)" % ids, "select": "aufgabe_id,autor,text,erstellt_am",
            "order": "erstellt_am.asc"}) or []:
        verl.setdefault(v["aufgabe_id"], []).append(
            {"autor": v.get("autor"), "zeit": (v.get("erstellt_am") or "")[:16], "text": (v.get("text") or "")[:1500]})
out = []
for a in offen:
    t = a.get("titel") or ""
    wer, _, was = t.partition(" — ")
    e = entwurf(a.get("bezug"))
    out.append({
        "id": a["id"], "seit": (a.get("erstellt_am") or a.get("faellig") or "")[:10],
        "wer": wer.strip(), "was": was.strip() or t,
        "material_fehlt": a["id"] not in mit and not e,
        "beschreibung": (a.get("beschreibung") or "")[:4000],
        "bezug": a.get("bezug") or "",
        "verlauf": verl.get(a["id"], [])[-6:],
        "entwurf": e,
    })
print(json.dumps({"freigaben": out,
                  "freigaben_stand": datetime.datetime.now().astimezone().isoformat(timespec="seconds")},
                 ensure_ascii=False, indent=1))
