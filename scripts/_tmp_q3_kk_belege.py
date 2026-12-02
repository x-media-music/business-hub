import imaplib, re, sys, json, email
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
OUT=Path(sys.argv[1]); OUT.mkdir(parents=True,exist_ok=True)
PAT=re.compile(r"apple\.com|supabase|anthropic|openai|higgsfield|spotify\.com|meta|facebook|yazzoo|paypal|metapay|stripe|paddle",re.I)
SUBJ=re.compile(r"rechnung|invoice|receipt|beleg|payment|zahlung|quittung|bestell|order",re.I)
def dh(s):
    try: return str(make_header(decode_header(s or "")))
    except Exception: return s or ""
rows=[]
for box in ("INFO","RECHNUNG"):
    M=imaplib.IMAP4_SSL(env["IMAP_HOST"],int(env["IMAP_PORT"]))
    M.login(env[f"MAIL_{box}_ADDRESS"],env[f"MAIL_{box}_PASSWORD"]); M.select("INBOX",readonly=True)
    typ,d=M.search(None,'(SINCE "01-Jul-2026" BEFORE "04-Oct-2026")')
    for u in d[0].split():
        typ,hd=M.fetch(u,"(BODY.PEEK[HEADER.FIELDS (FROM SUBJECT DATE)])")
        hm=email.message_from_bytes(hd[0][1]); frm=dh(hm["From"]); subj=dh(hm["Subject"])
        if not PAT.search(frm) or not SUBJ.search(subj): continue
        if re.search(r"newsletter|sign-in|testflight|invited|Cashback|webinar",subj,re.I): continue
        typ,raw=M.fetch(u,"(BODY.PEEK[])"); msg=email.message_from_bytes(raw[0][1])
        try: dt=parsedate_to_datetime(msg["Date"]).strftime("%Y-%m-%d")
        except Exception: dt="?"
        pdfs=[]
        for part in msg.walk():
            fn=part.get_filename()
            if fn and dh(fn).lower().endswith(".pdf"):
                pdfs.append(dh(fn)); (OUT/"_roh").mkdir(exist_ok=True)
                (OUT/"_roh"/f"{dt}_{box}_{u.decode()}_{re.sub(r'[^A-Za-z0-9._-]','_',dh(fn))}").write_bytes(part.get_payload(decode=True))
        body=h2p.mail_body_text(msg)
        amt=None
        try:
            t=h2p.erkenne_beleg(re.search(r'<([^>]+)>',frm).group(1) if '<' in frm else frm,subj,body)
            amt=t and t.get("betrag")
        except Exception: pass
        if not amt:
            m=re.findall(r"(?:€|EUR|\$|USD)\s?([0-9]+[.,][0-9]{2})|([0-9]+[.,][0-9]{2})\s?(?:€|EUR|\$|USD)",body)
            amt=", ".join(sorted({(a or b) for a,b in m}))[:40]
        rows.append(dict(box=box,uid=u.decode(),datum=dt,von=frm[:50],betreff=subj[:70],pdfs=pdfs,betrag=amt))
    M.logout()
rows.sort(key=lambda r:r["datum"])
for r in rows: print(r["datum"],r["box"],r["uid"],"|",r["von"],"|",r["betreff"],"|",r["pdfs"],"|",r["betrag"])
json.dump(rows,open(OUT/"_roh_liste.json","w"),ensure_ascii=False,indent=1)
