#!/usr/bin/env python3
"""Pro CRM-Vorgang die letzten Mails im Wortlaut holen (gekuerzt, ohne Zitate). Read-only."""
import imaplib, json, re, sys, html
from datetime import timezone
from email import message_from_bytes
from email.header import decode_header, make_header
from email.utils import getaddresses, parsedate_to_datetime
from pathlib import Path

HUB = Path(sys.argv[1]); VORG = Path(sys.argv[2]); OUT = Path(sys.argv[3]); SEIT = sys.argv[4] if len(sys.argv) > 4 else "01-Mar-2026"
N = 5
env = {}
for line in (HUB / "scripts/mail.env").read_text(encoding="utf-8").splitlines():
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, _, v = line.partition("="); env[k.strip()] = v.strip()
BOXES = {"info": "INFO", "info_event": "INFO_EVENT", "anfrage": "ANFRAGE", "ninox": "NINOX", "rechnung": "RECHNUNG", "rechnung_event": "RECHNUNG_EVENT"}
OWN = re.compile(r"(@(xmedia24\.com|xmedia-event\.de|xmedia-music\.de|hofbraeu-regiment\.de|vips-partyband\.de)|^dirkwoehrle@(gmail|googlemail)\.com)$", re.I)
AUTO = re.compile(r"\s*(autoreply|automatische antwort|abwesenheit|out of office|auto:|automatic reply)", re.I)
vorg = json.loads(VORG.read_text(encoding="utf-8"))
by_mail = {}
for v in vorg:
    for m in re.split(r"[,; ]+", v["email"] or ""):
        if "@" in m and not OWN.search(m): by_mail.setdefault(m.lower(), set()).add(v["id"])
nr_re = {v["nr"]: v["id"] for v in vorg if v.get("nr")}

def dec(s):
    try: return str(make_header(decode_header(s or "")))
    except Exception: return s or ""

def body_text(msg):
    plain, htm = None, None
    for part in msg.walk():
        ct = part.get_content_type()
        if part.get_content_maintype() == "multipart" or part.get("Content-Disposition", "").lower().startswith("attachment"): continue
        try: payload = part.get_payload(decode=True)
        except Exception: continue
        if not payload: continue
        txt = payload.decode(part.get_content_charset() or "utf-8", errors="replace")
        if ct == "text/plain" and plain is None: plain = txt
        elif ct == "text/html" and htm is None: htm = txt
    t = plain
    if t is None and htm:
        t = re.sub(r"(?is)<(script|style).*?</\1>", " ", htm)
        t = re.sub(r"(?i)<br\s*/?>|</p>|</div>", "\n", t); t = re.sub(r"<[^>]+>", " ", t); t = html.unescape(t)
    t = t or ""
    cut = re.search(r"(?im)^(\s*>|.*\bschrieb\b.*:\s*$|.*\bwrote\b.*:\s*$|-{2,}\s*(Original|Ursprüngliche)|\s*(Von|From|Gesendet|Sent):\s)", t)
    if cut: t = t[:cut.start()]
    t = re.sub(r"[ \t\xa0]+", " ", t); t = re.sub(r"\n\s*\n+", "\n", t).strip()
    return t[:1400]

cand = {}
for box, key in BOXES.items():
    addr = env.get(f"MAIL_{key}_ADDRESS"); pw = env.get(f"MAIL_{key}_PASSWORD")
    if not addr or not pw: continue
    try:
        M = imaplib.IMAP4_SSL(env.get("IMAP_HOST"), int(env.get("IMAP_PORT", "993"))); M.login(addr, pw)
    except Exception: continue
    for folder in ("INBOX", "Sent Items", "Sent"):
        try:
            typ, _ = M.select(f'"{folder}"', readonly=True)
            if typ != "OK": continue
        except Exception: continue
        typ, data = M.uid("SEARCH", None, "SINCE", SEIT)
        uids = data[0].split() if typ == "OK" else []
        for i in range(0, len(uids), 200):
            chunk = b",".join(uids[i:i+200])
            typ, msgs = M.uid("FETCH", chunk, "(UID BODY.PEEK[HEADER.FIELDS (FROM TO CC DATE SUBJECT)])")
            for part in msgs:
                if not isinstance(part, tuple): continue
                mu = re.search(rb"UID (\d+)", part[0]);
                if not mu: continue
                h = message_from_bytes(part[1])
                frm = [a.lower() for _, a in getaddresses([h.get("From", "")]) if a]
                to = [a.lower() for _, a in getaddresses(h.get_all("To", []) + h.get_all("Cc", [])) if a]
                subj = dec(h.get("Subject"))
                if AUTO.match(subj): continue
                try: dt = parsedate_to_datetime(h.get("Date")).astimezone(timezone.utc)
                except Exception: continue
                out = bool(frm) and bool(OWN.search(frm[0]))
                ziel = set()
                for a in (to if out else frm): ziel |= by_mail.get(a, set())
                for nr, vid in nr_re.items():
                    if nr and nr in subj: ziel.add(vid)
                for vid in ziel:
                    cand.setdefault(vid, []).append({"datum": dt.isoformat(), "richtung": "aus" if (out or box == "ninox") else "ein",
                        "postfach": box, "folder": folder, "uid": mu.group(1).decode(), "betreff": subj[:160], "von": frm[0] if frm else ""})
    M.logout()

# Dubletten (gleiche Mail in mehreren Postfaechern) raus, neueste N je Vorgang
sel = {}
for vid, lst in cand.items():
    seen, keep = set(), []
    for r in sorted(lst, key=lambda r: r["datum"], reverse=True):
        k = (r["datum"][:16], re.sub(r"^(re|aw|fw|wg|fwd):\s*", "", r["betreff"].lower()))
        if k in seen: continue
        seen.add(k); keep.append(r)
        if len(keep) >= N: break
    sel[vid] = keep

# Bodies holen, gruppiert nach Postfach/Ordner
need = {}
for vid, lst in sel.items():
    for r in lst: need.setdefault((r["postfach"], r["folder"]), []).append(r)
for (box, folder), recs in need.items():
    key = BOXES[box]
    M = imaplib.IMAP4_SSL(env.get("IMAP_HOST"), int(env.get("IMAP_PORT", "993"))); M.login(env[f"MAIL_{key}_ADDRESS"], env[f"MAIL_{key}_PASSWORD"])
    M.select(f'"{folder}"', readonly=True)
    for r in recs:
        try:
            typ, d = M.uid("FETCH", r["uid"], "(BODY.PEEK[])")
            raw = next(p[1] for p in d if isinstance(p, tuple))
            r["text"] = body_text(message_from_bytes(raw))
        except Exception as e:
            r["text"] = f"(nicht lesbar: {e})"
    M.logout()
OUT.write_text(json.dumps({str(k): v for k, v in sel.items()}, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(sel), "Vorgaenge,", sum(len(v) for v in sel.values()), "Mails gelesen")
