#!/usr/bin/env python3
"""Abgleich CRM-Vorgaenge <-> Mailverkehr (alle Strato-Postfaecher, Ein- und Ausgang).
Liest nur Kopfzeilen, read-only. Ergebnis: JSON je anfrage_id."""
import imaplib, json, re, sys
from datetime import datetime, timezone
from email import message_from_bytes
from email.header import decode_header, make_header
from email.utils import getaddresses, parsedate_to_datetime
from pathlib import Path

HUB = Path(sys.argv[1]); VORG = Path(sys.argv[2]); OUT = Path(sys.argv[3]); SEIT = sys.argv[4] if len(sys.argv) > 4 else "01-Mar-2026"
env = {}
for line in (HUB / "scripts/mail.env").read_text(encoding="utf-8").splitlines():
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, _, v = line.partition("="); env[k.strip()] = v.strip()
BOXES = {"info": "INFO", "info_event": "INFO_EVENT", "anfrage": "ANFRAGE", "ninox": "NINOX", "rechnung": "RECHNUNG", "rechnung_event": "RECHNUNG_EVENT"}
OWN = re.compile(r"(@(xmedia24\.com|xmedia-event\.de|xmedia-music\.de|hofbraeu-regiment\.de|vips-partyband\.de)|^dirkwoehrle@(gmail|googlemail)\.com)$", re.I)

vorg = json.loads(VORG.read_text(encoding="utf-8"))
by_mail = {}
for v in vorg:
    for m in re.split(r"[,; ]+", v["email"] or ""):
        if "@" in m and not OWN.search(m):
            by_mail.setdefault(m.lower(), set()).add(v["id"])
nr_re = {v["nr"]: v["id"] for v in vorg if v.get("nr")}

def dec(s):
    try: return str(make_header(decode_header(s or "")))
    except Exception: return s or ""

hits = {}
stats = []
for box, key in BOXES.items():
    addr = env.get(f"MAIL_{key}_ADDRESS"); pw = env.get(f"MAIL_{key}_PASSWORD")
    if not addr or not pw: continue
    try:
        M = imaplib.IMAP4_SSL(env.get("IMAP_HOST"), int(env.get("IMAP_PORT", "993"))); M.login(addr, pw)
    except Exception as e:
        stats.append(f"{box}: Login-Fehler {e}"); continue
    for folder in ("INBOX", "Sent Items", "Sent"):
        try:
            typ, _ = M.select(f'"{folder}"', readonly=True)
            if typ != "OK": continue
        except Exception: continue
        typ, data = M.search(None, "SINCE", SEIT)
        ids = data[0].split() if typ == "OK" else []
        stats.append(f"{box}/{folder}: {len(ids)}")
        for i in range(0, len(ids), 200):
            chunk = b",".join(ids[i:i+200])
            typ, msgs = M.fetch(chunk, "(BODY.PEEK[HEADER.FIELDS (FROM TO CC DATE SUBJECT)])")
            for part in msgs:
                if not isinstance(part, tuple): continue
                h = message_from_bytes(part[1])
                frm = [a.lower() for _, a in getaddresses([h.get("From", "")]) if a]
                to = [a.lower() for _, a in getaddresses(h.get_all("To", []) + h.get_all("Cc", [])) if a]
                subj = dec(h.get("Subject"))
                try: dt = parsedate_to_datetime(h.get("Date")).astimezone(timezone.utc)
                except Exception: continue
                out = bool(frm) and bool(OWN.search(frm[0]))
                kunde_addr = to if out else frm
                ziel = set()
                for a in kunde_addr: ziel |= by_mail.get(a, set())
                for nr, vid in nr_re.items():
                    if nr and nr in subj: ziel.add(vid)
                if not ziel: continue
                if re.match(r"\s*(autoreply|automatische antwort|abwesenheit|out of office|auto:|automatic reply)", subj, re.I): continue
                # ninox@ INBOX = Archivkopien des CRM-Ausgangs
                richtung = "aus" if (out or box == "ninox") else "ein"
                rec = {"datum": dt.isoformat(), "richtung": richtung, "postfach": box, "ordner": folder,
                       "von": frm[0] if frm else "", "an": ", ".join(to[:3]), "betreff": subj[:160]}
                for vid in ziel:
                    hits.setdefault(vid, {})[(rec["datum"], rec["richtung"], rec["betreff"])] = rec
    M.logout()

res = {}
for vid, d in hits.items():
    lst = sorted(d.values(), key=lambda r: r["datum"], reverse=True)
    ein = next((r for r in lst if r["richtung"] == "ein"), None)
    aus = next((r for r in lst if r["richtung"] == "aus"), None)
    res[str(vid)] = {"letzter_eingang": ein, "letzter_ausgang": aus, "anzahl": len(lst), "verlauf": lst[:8]}
OUT.write_text(json.dumps({"stand": datetime.now(timezone.utc).isoformat(), "seit": SEIT, "postfaecher": stats, "vorgaenge": res}, ensure_ascii=False, indent=1), encoding="utf-8")
print("\n".join(stats)); print(len(res), "Vorgaenge mit Mailverkehr")
