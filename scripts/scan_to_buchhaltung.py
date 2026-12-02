#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scan_to_buchhaltung.py - einen Papierbeleg aus SCAN 2026 in die Buchhaltung stellen.

Laedt das PDF in den Supabase-Bucket 'belege' und legt eine bh_belege-Zeile mit
status='warte_bestaetigung' an -> erscheint im Dashboard unter "Offen".
Versendet NICHTS an DATEV/Dropbox; das passiert erst nach Dirks Freigabe.

Laeuft auch aus der Cowork-Sandbox (geprueft 14.09.2026: REST 200, Storage-Upload 200).
Frueher stand hier, es muesse nativ auf dem Mac laufen - die Egress-Sperre galt nur zeitweise.
Schlaegt die Verbindung doch fehl: Befehl an Dirk geben, er fuehrt ihn am Mac aus.
--ust ist der SATZ (19), nicht der USt-Betrag - er landet im Feld ust_satz.

Beispiel:
  python3 scripts/scan_to_buchhaltung.py \
    --pdf "$HOME/Documents/SCAN 2026/x-media music/06 Bank und Finanzen/2026-09-03_GEMA_....pdf" \
    --firma music --box bank --typ sonstige \
    --absender "GEMA" --rgnr "Kontoauszug 2026/4" --datum 2026-09-03 --betrag 30.30 \
    --notiz "..." --probe

--probe zeigt nur, was passieren wuerde. Ohne --probe wird geschrieben.
Dedup laeuft ueber pdf_hash UND Rechnungsnummer - doppelt einstellen ist nicht moeglich.
"""
import argparse, hashlib, json, os, re, sys, urllib.error, urllib.parse, urllib.request
from datetime import datetime

HUB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV = os.path.join(HUB, "scripts", "buchhaltung_keys.env")
ING = os.path.join(HUB, "scripts", "bh_ingest.py")
BOXEN = ["bank", "rechnungseingang", "kreditkarte_master", "kasse", "rechnungsausgang"]
DROPBOX = {"bank": "XE bezahlte Eingangsrechnungen",
           "kreditkarte_master": "XE bezahlte Eingangsrechnungen/Master",
           "kasse": "XE Kassenbelege",
           "rechnungsausgang": "XE offene Ausgangsrechnugnen",
           "rechnungseingang": "XE offene Eingangsrechnungen"}

def env():
    e = {}
    for line in open(ENV, encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1); e[k.strip()] = v.strip().strip('"').strip("'")
    return e

def datev_bank_boxen():
    src = open(ING, encoding="utf-8").read()
    blk = re.search(r"DATEV_BOXES\s*=\s*\{(.*?)\}", src, re.S).group(1)
    return dict(re.findall(r'"([a-z_]+)"\s*:\s*"([^"]+)"', blk))

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--pdf", required=True)
    p.add_argument("--firma", required=True, choices=["music", "event"])
    p.add_argument("--box", required=True, choices=BOXEN)
    p.add_argument("--typ", default="eingangsrechnung")
    p.add_argument("--absender", required=True)
    p.add_argument("--rgnr", required=True)
    p.add_argument("--datum", required=True, help="JJJJ-MM-TT")
    p.add_argument("--betrag", required=True, type=float)
    p.add_argument("--ust", type=float, default=None)
    p.add_argument("--notiz", default="")
    p.add_argument("--probe", action="store_true")
    a = p.parse_args()

    if not os.path.isfile(a.pdf): sys.exit(f"FEHLER: PDF nicht gefunden: {a.pdf}")
    E = env(); URL = E["SUPABASE_URL"].rstrip("/"); KEY = E["SUPABASE_SERVICE_ROLE_KEY"]

    def sb(method, path, data=None):
        h = {"apikey": KEY, "Authorization": "Bearer " + KEY,
             "Content-Type": "application/json", "Prefer": "return=representation"}
        body = json.dumps(data).encode() if data is not None else None
        r = urllib.request.Request(URL + path, data=body, method=method, headers=h)
        try:
            with urllib.request.urlopen(r, timeout=60) as x:
                b = x.read(); return x.status, (json.loads(b) if b else None)
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode()[:300]

    content = open(a.pdf, "rb").read()
    h = hashlib.sha256(content).hexdigest()
    st, d = sb("GET", f"/rest/v1/bh_belege?select=id,rechnungsnummer&pdf_hash=eq.{h}")
    if d: sys.exit(f"ABBRUCH: dieses PDF liegt schon in der Buchhaltung: {d}")
    st, d = sb("GET", f"/rest/v1/bh_belege?select=id&firma=eq.{a.firma}"
                      "&rechnungsnummer=eq." + urllib.parse.quote(a.rgnr))
    if d: sys.exit(f"ABBRUCH: Rechnungsnummer {a.rgnr} schon im Bestand: {d}")

    kurz = re.sub(r"[^A-Za-z0-9]", "", a.rgnr)[:30] or "scan"
    store = f"eingang/{datetime.now():%Y-%m}/scan_{kurz}.pdf"
    zstat = {"bank": "bezahlt_lastschrift", "kreditkarte_master": "bezahlt_kreditkarte",
             "kasse": "bezahlt_bar"}.get(a.box, "offen")
    row = dict(firma=a.firma, typ=a.typ, status="warte_bestaetigung", zahlungsstatus=zstat,
               eingangskanal="scan", absender_name=a.absender[:80], rechnungsnummer=a.rgnr,
               rechnungsdatum=a.datum, betrag_brutto=a.betrag,
               pdf_dateiname_original=os.path.basename(a.pdf),
               pdf_storage_path=store, pdf_hash=h, ki_konfidenz=0.9,
               notizen=(f"SCAN-INGEST {datetime.now():%d.%m.%Y} aus SCAN 2026. " + a.notiz).strip(),
               ki_ergebnis=dict(quelle="scan-ingest", box=a.box,
                                datei=os.path.basename(a.pdf)))
    if a.ust is not None: row["ust_satz"] = a.ust
    if a.firma == "music":
        row.update(datev_kategorie=a.box, datev_email=datev_bank_boxen()[a.box], dropbox_ordner=None)
    else:
        row.update(datev_kategorie=None, datev_email=None, dropbox_ordner=DROPBOX[a.box])

    if a.probe:
        zeig = {k: v for k, v in row.items() if k != "datev_email"}
        print("[PROBE] Dedup ok. Wuerde anlegen:")
        print(json.dumps(zeig, ensure_ascii=False, indent=1))
        print(f"[PROBE] Storage-Ziel: belege/{store}  ({len(content)} Bytes)")
        return

    hh = {"apikey": KEY, "Authorization": "Bearer " + KEY, "Content-Type": "application/pdf"}
    r = urllib.request.Request(f"{URL}/storage/v1/object/belege/{urllib.parse.quote(store)}",
                               data=content, method="POST", headers=hh)
    try:
        with urllib.request.urlopen(r, timeout=180) as x: print("Storage-Upload:", x.status)
    except urllib.error.HTTPError as e:
        sys.exit(f"ABBRUCH Storage: {e.code} {e.read().decode()[:200]}")
    st, b = sb("POST", "/rest/v1/bh_belege", data=row)
    if isinstance(b, list):
        print(f"OK  angelegt: {b[0]['id']}  |  {a.firma} · {a.box} · {a.betrag} EUR")
        print("    Steht jetzt im Dashboard unter 'Offen' — versendet wurde nichts.")
    else:
        print("DB-Insert fehlgeschlagen:", st, b)

if __name__ == "__main__":
    main()
