import imaplib, re, sys, email
from email.header import decode_header, make_header
from email.utils import parsedate_to_datetime
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import bh_html2pdf as h2p
env={}
for l in open(Path(__file__).parent/"mail.env",encoding="utf-8"):
    l=l.strip()
    if l and not l.startswith("#") and "=" in l:
        k,_,v=l.partition("="); env[k.strip()]=v.strip()
def dh(s):
    try: return str(make_header(decode_header(s or "")))
    except Exception: return s or ""
KW=re.compile(r"yazzoo|higgsfield|spotify|metapay|meta platforms|meta verified|facebook|openai|chatgpt|api credit|414[.,]08|43[.,]84|44[.,]82|43[.,]66|44[.,]69|17[.,]50\b|12[.,]99|13[.,]99|\bmeta\b",re.I)
for box in ("INFO","RECHNUNG","INFO_EVENT","RECHNUNG_EVENT"):
    M=imaplib.IMAP4_SSL(env["IMAP_HOST"],int(env["IMAP_PORT"]))
    M.login(env[f"MAIL_{box}_ADDRESS"],env[f"MAIL_{box}_PASSWORD"]); M.select("INBOX",readonly=True)
    typ,d=M.search(None,'(SINCE "01-Jul-2026" BEFORE "08-Oct-2026")')
    for u in d[0].split():
        typ,raw=M.fetch(u,"(BODY.PEEK[])"); msg=email.message_from_bytes(raw[0][1])
        frm=dh(msg["From"]); subj=dh(msg["Subject"])
        if re.search(r"Spotify|Ѕ",frm) and re.search(r"Gratis|Ein Jahr|Functionality",subj): continue
        try: body=h2p.mail_body_text(msg)
        except Exception: body=""
        hay=frm+" "+subj+" "+body[:6000]
        m=KW.findall(hay)
        if m and not re.search(r"ads platform|ads manager|newsletter|testflight",frm+subj,re.I):
            try: dt=parsedate_to_datetime(msg["Date"]).strftime("%Y-%m-%d")
            except Exception: dt="?"
            pdfs=[dh(p.get_filename()) for p in msg.walk() if p.get_filename()]
            print(dt,box,u.decode(),"|",frm[:45],"|",subj[:70],"|",sorted(set(x.lower() for x in m))[:4],"|",pdfs[:3])
    M.logout()
