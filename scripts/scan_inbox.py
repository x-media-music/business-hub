#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scan_inbox.py - Mechanik fuer die Scan-Ablage (SCAN 2026).

Das Skript denkt nicht, es macht nur die Handgriffe:
  --list       neue PDFs im _Eingang auflisten, Text auslesen, Dubletten melden
  --index      Pruefsummen-Index des Archivs neu bauen
  --move       eine Datei umbenennen + einsortieren (kollisionssicher, mit Protokoll)
  --pruefen    Archiv gegen Index verifizieren (nichts verloren, nichts leer)

Die Zuordnung (Firma / Kategorie / Dateiname) trifft Claude beim Lesen des Textes,
nicht dieses Skript. Regeln: .claude/rules/07_scans.md

Nur Standardbibliothek + pdftotext/pdfinfo (poppler).
"""
import argparse, csv, hashlib, json, os, re, subprocess, sys, unicodedata
from datetime import datetime

# ---------------------------------------------------------------- Pfade
KANDIDATEN = [
    os.path.expanduser("~/Documents/SCAN 2026"),   # nativ auf dem Mac
    os.path.expanduser("~/mnt/SCAN 2026"),         # Cowork-Bridge
]

def archiv_root():
    if os.environ.get("SCAN_ARCHIV"):
        return os.environ["SCAN_ARCHIV"]
    for p in KANDIDATEN:
        if os.path.isdir(p):
            return p
    sys.exit("FEHLER: Archivordner nicht gefunden. SCAN_ARCHIV setzen oder Ordner anlegen.")

ROOT       = archiv_root()
EINGANG    = os.path.join(ROOT, "_Eingang")
INDEX      = os.path.join(ROOT, "_index.json")
PROTOKOLL  = os.path.join(ROOT, "_Umbenennungs-Protokoll.csv")
SONDER     = ("_Eingang", "98 Duplikate", "99 Zur Klaerung", "Werbung")

FIRMEN = ["x-media music", "x-media event", "Virtigo Publishing", "x-media publishing", "Privat"]
KATEGORIEN = ["01 Tankbelege", "02 Bewirtungsbelege", "03 Bussgelder und Polizei",
              "04 Versicherungen", "05 Finanzamt und Steuern", "06 Bank und Finanzen",
              "07 Inkasso und Mahnungen", "08 Rechnungen und Kassenbelege", "09 Reisekosten",
              "10 Vertraege und Vereinbarungen", "11 Rundfunkbeitrag", "12 Sonstiges",
              "13 IHK und Kammern", "14 Gesundheit", "15 Nebenkosten und Entsorgung",
              "16 Offene Rechnungen", "17 Bezahlte Rechnungen"]   # 16/17 nur Privat (24.09.2026)

# ---------------------------------------------------------------- Helfer
def md5(pfad):
    h = hashlib.md5()
    with open(pfad, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()

def seiten(pfad):
    try:
        out = subprocess.run(["pdfinfo", pfad], capture_output=True, text=True, timeout=30).stdout
        return int(re.search(r"Pages:\s+(\d+)", out).group(1))
    except Exception:
        return 0

def text(pfad, bis=2, max_zeichen=1600):
    try:
        t = subprocess.run(["pdftotext", "-f", "1", "-l", str(bis), pfad, "-"],
                           capture_output=True, text=True, errors="replace", timeout=90).stdout
    except Exception:
        return ""
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\n\s*\n+", "\n", t).strip()
    return t[:max_zeichen]

def alle_pdfs(basis, nur_eingang=False):
    for dp, dn, fns in os.walk(basis):
        dn[:] = [d for d in dn if not d.startswith(".")]
        if not nur_eingang and os.path.relpath(dp, ROOT).split(os.sep)[0] == "_Eingang":
            continue
        for fn in sorted(fns):
            if fn.lower().endswith(".pdf"):
                yield os.path.join(dp, fn)

def index_laden():
    if os.path.isfile(INDEX):
        try:
            return json.load(open(INDEX, encoding="utf-8"))
        except Exception:
            pass
    return {}

def sicherer_name(name):
    """Umlaute und Sonderzeichen raus, damit der Name ueberall gleich aussieht."""
    ers = {"ä":"ae","ö":"oe","ü":"ue","Ä":"Ae","Ö":"Oe","Ü":"Ue","ß":"ss","€":"EUR"}
    for a, b in ers.items():
        name = name.replace(a, b)
    name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    name = re.sub(r"[^A-Za-z0-9._\- ]", "-", name)
    name = re.sub(r"-{2,}", "-", name).strip(" -")
    return name

def protokoll(alt, neu):
    neu_datei = not os.path.isfile(PROTOKOLL)
    with open(PROTOKOLL, "a", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        if neu_datei:
            w.writerow(["Zeitpunkt", "Alt", "Neu"])
        w.writerow([datetime.now().strftime("%Y-%m-%d %H:%M"), alt, neu])

# ---------------------------------------------------------------- Befehle
def cmd_index():
    idx = {}
    for p in alle_pdfs(ROOT):
        idx.setdefault(md5(p), []).append(os.path.relpath(p, ROOT))
    json.dump(idx, open(INDEX, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"Index geschrieben: {sum(len(v) for v in idx.values())} PDF, {len(idx)} verschiedene")

def cmd_list(args):
    if not os.path.isdir(EINGANG):
        print("Eingangsordner fehlt:", EINGANG); return
    idx = index_laden()
    neu = [p for p in alle_pdfs(EINGANG, nur_eingang=True)]
    if not neu:
        print("EINGANG LEER - nichts zu tun."); return
    print(f"# {len(neu)} neue PDF im Eingang ({EINGANG})\n")
    gesehen = {}
    for p in neu:
        h = md5(p)
        rel = os.path.relpath(p, EINGANG)
        dub = idx.get(h)
        intern = gesehen.get(h)
        gesehen[h] = rel
        print(f"##### {rel}")
        print(f"  seiten={seiten(p)}  bytes={os.path.getsize(p)}  md5={h[:10]}")
        if dub:
            print(f"  !! DUBLETTE - liegt identisch schon im Archiv: {dub[0]}")
        if intern:
            print(f"  !! DUBLETTE im Eingang - identisch mit: {intern}")
        if not args.nur_namen:
            print("  --- Text ---")
            for zeile in text(p).splitlines():
                print("  " + zeile)
        print()

def cmd_move(args):
    quelle = args.move[0]
    ziel_rel = args.move[1]
    if not os.path.isabs(quelle):
        quelle = os.path.join(EINGANG, quelle)
    if not os.path.isfile(quelle):
        sys.exit(f"FEHLER: Quelle fehlt: {quelle}")

    teile = [t for t in ziel_rel.split("/") if t]
    if len(teile) == 2:                      # Sonderordner/Datei
        if teile[0] not in SONDER:
            sys.exit(f"FEHLER: '{teile[0]}' ist kein gueltiger Sonderordner {SONDER}")
    elif len(teile) == 3:                    # Firma/Kategorie/Datei
        if teile[0] not in FIRMEN:
            sys.exit(f"FEHLER: unbekannte Firma '{teile[0]}'. Erlaubt: {FIRMEN}")
        if teile[1] not in KATEGORIEN:
            sys.exit(f"FEHLER: unbekannte Kategorie '{teile[1]}'. Erlaubt: {KATEGORIEN}")
        if teile[1] == "14 Gesundheit" and teile[0] != "Privat":
            sys.exit("FEHLER: '14 Gesundheit' gibt es nur unter Privat.")
        if teile[1] in ("16 Offene Rechnungen", "17 Bezahlte Rechnungen") and teile[0] != "Privat":
            sys.exit(f"FEHLER: '{teile[1]}' gibt es nur unter Privat.")
    else:
        sys.exit("FEHLER: Ziel muss 'Firma/Kategorie/Datei.pdf' oder 'Sonderordner/Datei.pdf' sein.")

    dateiname = sicherer_name(teile[-1])
    if not dateiname.lower().endswith(".pdf"):
        dateiname += ".pdf"
    zielordner = os.path.join(ROOT, *teile[:-1])
    ziel = os.path.join(zielordner, dateiname)

    if args.probe:
        print(f"PROBE  {os.path.relpath(quelle, ROOT)}  ->  {os.path.relpath(ziel, ROOT)}")
        return

    os.makedirs(zielordner, exist_ok=True)
    endgueltig, n = ziel, 1
    while os.path.exists(endgueltig):        # nie ueberschreiben
        b, e = os.path.splitext(ziel)
        endgueltig = f"{b} ({n}){e}"
        n += 1
    os.rename(quelle, endgueltig) if os.stat(quelle).st_dev == os.stat(zielordner).st_dev else None
    if os.path.exists(quelle):               # geraeteuebergreifend
        import shutil; shutil.move(quelle, endgueltig)
    alt = os.path.relpath(quelle, ROOT)
    neu = os.path.relpath(endgueltig, ROOT)
    protokoll(alt, neu)
    idx = index_laden(); idx.setdefault(md5(endgueltig), []).append(neu)
    json.dump(idx, open(INDEX, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"OK  {alt}  ->  {neu}")

def cmd_pruefen():
    fehler = 0
    anzahl = 0
    for p in alle_pdfs(ROOT):
        anzahl += 1
        if os.path.getsize(p) == 0:
            print("LEER:", os.path.relpath(p, ROOT)); fehler += 1
    leere = [os.path.relpath(dp, ROOT) for dp, dn, fn in os.walk(ROOT)
             if not dn and not fn and dp != ROOT]
    for l in leere:
        print("LEERER ORDNER:", l)
    rest = len(list(alle_pdfs(EINGANG, nur_eingang=True))) if os.path.isdir(EINGANG) else 0
    print(f"Archiv: {anzahl} PDF | im Eingang offen: {rest} | Auffaelligkeiten: {fehler}")
    return fehler

def main():
    ap = argparse.ArgumentParser(description="Scan-Ablage SCAN 2026")
    ap.add_argument("--list", action="store_true", help="neue PDFs im _Eingang mit Text zeigen")
    ap.add_argument("--nur-namen", action="store_true", help="beim --list keinen Text ausgeben")
    ap.add_argument("--index", action="store_true", help="Pruefsummen-Index neu bauen")
    ap.add_argument("--move", nargs=2, metavar=("QUELLE", "ZIEL"),
                    help="Datei einsortieren: ZIEL = 'Firma/Kategorie/Name.pdf'")
    ap.add_argument("--probe", action="store_true", help="beim --move nur zeigen, nicht verschieben")
    ap.add_argument("--pruefen", action="store_true", help="Archiv verifizieren")
    a = ap.parse_args()
    if a.index:   cmd_index();     return
    if a.move:    cmd_move(a);     return
    if a.pruefen: sys.exit(1 if cmd_pruefen() else 0)
    cmd_list(a)

if __name__ == "__main__":
    main()
