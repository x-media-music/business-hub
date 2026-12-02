#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
privat_rechnungen.py — offene PRIVATE Rechnungen von Dirk Woehrle ueberwachen.

Ablage (im Scan-Archiv, NICHT im Git-Repo des Hubs):
    SCAN 2026/Privat/16 Offene Rechnungen/    <- hier liegen die noch zu zahlenden
    SCAN 2026/Privat/17 Bezahlte Rechnungen/  <- hierhin wandern sie nach Zahlung
    SCAN 2026/Privat/_Rechnungsregister.csv   <- Faelligkeiten, Status, Notizen

Befehle:
    python3 scripts/privat_rechnungen.py                      # Liste offene (Standard)
    python3 scripts/privat_rechnungen.py --bezahlte           # Liste bezahlte
    python3 scripts/privat_rechnungen.py --faellig "<Datei>" 2026-10-05
    python3 scripts/privat_rechnungen.py --notiz "<Datei>" "Ratenzahlung vereinbart"
    python3 scripts/privat_rechnungen.py --bezahlt "<Datei>" [--am 2026-09-24]
    python3 scripts/privat_rechnungen.py --warnung            # nur ueberfaellig / <= 7 Tage

<Datei> darf ein Teil des Dateinamens sein, solange er eindeutig ist.

Regeln:
  - Es wird nie etwas geloescht oder bezahlt. Das Skript verschiebt nur zwischen
    16 und 17 und schreibt jede Bewegung ins _Umbenennungs-Protokoll.csv.
  - Faelligkeit: erst aus dem Register, sonst aus dem PDF-Text ("zahlbar bis",
    "faellig am", "bis zum ..."), sonst leer (= "Frist ?").
  - Betrag: erst aus dem Register, sonst aus dem Dateinamen (..._236-66EUR.pdf).
"""
import argparse, csv, os, re, shutil, subprocess, sys
from datetime import date, datetime, timedelta

KANDIDATEN = [os.path.expanduser("~/Documents/SCAN 2026"), os.path.expanduser("~/mnt/SCAN 2026")]

def archiv_root():
    if os.environ.get("SCAN_ARCHIV"):
        return os.environ["SCAN_ARCHIV"]
    for p in KANDIDATEN:
        if os.path.isdir(p):
            return p
    sys.exit("FEHLER: Archiv 'SCAN 2026' nicht gefunden (SCAN_ARCHIV setzen).")

ROOT      = archiv_root()
PRIVAT    = os.path.join(ROOT, "Privat")
OFFEN     = os.path.join(PRIVAT, "16 Offene Rechnungen")
BEZAHLT   = os.path.join(PRIVAT, "17 Bezahlte Rechnungen")
REGISTER  = os.path.join(PRIVAT, "_Rechnungsregister.csv")
PROTOKOLL = os.path.join(ROOT, "_Umbenennungs-Protokoll.csv")
FELDER    = ["Datei", "Absender", "Rechnungsdatum", "Betrag_EUR", "Faellig_bis",
             "Status", "Bezahlt_am", "Notiz"]
WARN_TAGE = 7

# ------------------------------------------------------------------ Register
def reg_laden():
    if not os.path.isfile(REGISTER):
        return {}
    with open(REGISTER, encoding="utf-8-sig", newline="") as f:
        return {r["Datei"]: r for r in csv.DictReader(f, delimiter=";")}

def reg_speichern(reg):
    tmp = REGISTER + ".tmp"
    with open(tmp, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FELDER, delimiter=";")
        w.writeheader()
        for k in sorted(reg):
            w.writerow({x: reg[k].get(x, "") for x in FELDER})
    os.replace(tmp, REGISTER)

def protokoll(alt, neu):
    neu_datei = not os.path.isfile(PROTOKOLL)
    with open(PROTOKOLL, "a", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        if neu_datei:
            w.writerow(["Zeitpunkt", "Alt", "Neu"])
        w.writerow([datetime.now().strftime("%Y-%m-%d %H:%M"), alt, neu])

# ------------------------------------------------------------------ Erkennen
def pdf_text(pfad):
    try:
        return subprocess.run(["pdftotext", "-l", "3", pfad, "-"], capture_output=True,
                              text=True, errors="replace", timeout=60).stdout
    except Exception:
        return ""

DATUM = r"(\d{1,2})\.(\d{1,2})\.(\d{2,4})"
FRIST_MUSTER = [
    r"zahlbar\s+(?:bis\s+)?(?:zum\s+|spätestens\s+|spaetestens\s+)?" + DATUM,
    r"f[äa]llig(?:keit)?\s*(?:am|bis|zum|:)?\s*(?:zum\s+)?" + DATUM,
    r"(?:spätestens|spaetestens)\s+(?:bis\s+)?(?:zum\s+|am\s+)?" + DATUM,
    r"bis\s+(?:zum|spätestens|spaetestens)\s+" + DATUM,
]

def _d(t, m, j):
    j = int(j); j = j + 2000 if j < 100 else j
    try:
        return date(j, int(m), int(t))
    except ValueError:
        return None

def frist_aus_text(txt):
    txt = re.sub(r"\s+", " ", txt)
    for muster in FRIST_MUSTER:
        for m in re.finditer(muster, txt, re.I):
            d = _d(*m.groups()[-3:])
            if d and date(2020, 1, 1) < d < date(2035, 1, 1):
                return d.isoformat()
    return ""

def aus_dateiname(fn):
    stamm = os.path.splitext(fn)[0]
    datum = ""
    m = re.match(r"(\d{4}-\d{2}(?:-\d{2})?)_", stamm)
    if m:
        datum = m.group(1)
    teile = stamm.split("_")
    absender = teile[1] if datum and len(teile) > 1 else stamm.split(" - ")[0]
    betrag = ""
    m = re.search(r"(\d+(?:\.\d{3})*)-(\d{2})\s?EUR", stamm)
    if m:
        betrag = f"{m.group(1).replace('.', '')}.{m.group(2)}"
    return absender.replace("-", " "), datum, betrag

def pdfs(ordner):
    if not os.path.isdir(ordner):
        return []
    return sorted(f for f in os.listdir(ordner) if f.lower().endswith(".pdf") and not f.startswith("."))

def abgleichen(reg):
    """Neue PDFs in 16/17 ins Register aufnehmen, Status an den Ordner angleichen."""
    for ordner, status in ((OFFEN, "offen"), (BEZAHLT, "bezahlt")):
        for fn in pdfs(ordner):
            r = reg.get(fn)
            if r is None:
                absender, datum, betrag = aus_dateiname(fn)
                r = {"Datei": fn, "Absender": absender, "Rechnungsdatum": datum,
                     "Betrag_EUR": betrag, "Faellig_bis": "", "Status": status,
                     "Bezahlt_am": "", "Notiz": ""}
                if status == "offen":
                    r["Faellig_bis"] = frist_aus_text(pdf_text(os.path.join(ordner, fn)))
                reg[fn] = r
            r["Status"] = status
    vorhanden = set(pdfs(OFFEN)) | set(pdfs(BEZAHLT))
    for fn, r in reg.items():
        if fn not in vorhanden and r.get("Status") in ("offen", "bezahlt"):
            r["Status"] = "fehlt"      # nie still loeschen — sichtbar machen
    return reg

# ------------------------------------------------------------------ Ausgabe
def eur(s):
    try:
        return f"{float(s):,.2f} €".replace(",", "X").replace(".", ",").replace("X", ".")
    except (TypeError, ValueError):
        return "?"

def ampel(r, heute):
    f = r.get("Faellig_bis")
    if not f:
        return "⚪ Frist ?", 9999
    try:
        d = date.fromisoformat(f)
    except ValueError:
        return "⚪ Frist ?", 9999
    tage = (d - heute).days
    if tage < 0:
        return f"🔴 überfällig seit {-tage} T", tage
    if tage <= WARN_TAGE:
        return f"🟡 in {tage} T fällig", tage
    return f"🟢 {d.strftime('%d.%m.%Y')}", tage

def liste_offen(reg, nur_warnung=False):
    heute = date.today()
    zeilen = []
    for r in reg.values():
        if r.get("Status") != "offen":
            continue
        txt, tage = ampel(r, heute)
        if nur_warnung and tage > WARN_TAGE:
            continue
        zeilen.append((tage, txt, r))
    zeilen.sort(key=lambda z: (z[0], z[2]["Datei"]))
    titel = "Private Rechnungen — Warnungen" if nur_warnung else "Offene private Rechnungen"
    print(f"{titel} (Stand {heute.strftime('%d.%m.%Y')})\n")
    if not zeilen:
        print("Keine." if nur_warnung else "Keine offenen Rechnungen im Ordner '16 Offene Rechnungen'.")
        return
    summe, ohne = 0.0, 0
    for n, (_, txt, r) in enumerate(zeilen, 1):
        try:
            summe += float(r["Betrag_EUR"])
        except (TypeError, ValueError):
            ohne += 1
        print(f"{n:>2}. {txt:<24} {eur(r['Betrag_EUR']):>12}  {r['Absender'][:34]:<34}  {r['Datei']}")
        if r.get("Notiz"):
            print(f"    ↳ {r['Notiz']}")
    print(f"\n{len(zeilen)} offen · Summe {eur(summe)}" + (f" (+ {ohne} ohne Betrag)" if ohne else ""))
    fehlt = [r["Datei"] for r in reg.values() if r.get("Status") == "fehlt"]
    if fehlt:
        print("\n⚠ Im Register, aber Datei nicht mehr gefunden:", *fehlt, sep="\n  ")

def liste_bezahlt(reg):
    zeilen = sorted((r for r in reg.values() if r.get("Status") == "bezahlt"),
                    key=lambda r: r.get("Bezahlt_am") or "", reverse=True)
    print("Bezahlte private Rechnungen\n")
    for r in zeilen:
        print(f"  {r.get('Bezahlt_am') or '—':<10}  {eur(r['Betrag_EUR']):>12}  {r['Absender'][:34]:<34}  {r['Datei']}")
    print(f"\n{len(zeilen)} bezahlt")

# ------------------------------------------------------------------ Aktionen
def finde(reg, teil, status=None):
    treffer = [k for k, r in reg.items() if teil.lower() in k.lower()
               and (status is None or r.get("Status") == status)]
    if len(treffer) != 1:
        sys.exit(f"FEHLER: '{teil}' passt auf {len(treffer)} Dateien: {treffer}")
    return treffer[0]

def cmd_bezahlt(reg, teil, am):
    fn = finde(reg, teil, "offen")
    quelle = os.path.join(OFFEN, fn)
    os.makedirs(BEZAHLT, exist_ok=True)
    ziel, n = os.path.join(BEZAHLT, fn), 1
    while os.path.exists(ziel):                       # nie ueberschreiben
        b, e = os.path.splitext(fn)
        ziel = os.path.join(BEZAHLT, f"{b} ({n}){e}"); n += 1
    shutil.move(quelle, ziel)
    protokoll(os.path.relpath(quelle, ROOT), os.path.relpath(ziel, ROOT))
    r = reg.pop(fn)
    r.update(Datei=os.path.basename(ziel), Status="bezahlt", Bezahlt_am=am)
    reg[r["Datei"]] = r
    print(f"OK  bezahlt am {am}:  {fn}  ->  17 Bezahlte Rechnungen/")

def main():
    ap = argparse.ArgumentParser(description="Offene private Rechnungen ueberwachen")
    ap.add_argument("--bezahlte", action="store_true", help="bezahlte Rechnungen auflisten")
    ap.add_argument("--warnung", action="store_true", help="nur ueberfaellig / bald faellig")
    ap.add_argument("--bezahlt", metavar="DATEI", help="als bezahlt markieren und nach 17 verschieben")
    ap.add_argument("--am", default=date.today().isoformat(), help="Zahldatum JJJJ-MM-TT (Standard: heute)")
    ap.add_argument("--faellig", nargs=2, metavar=("DATEI", "JJJJ-MM-TT"), help="Faelligkeit setzen")
    ap.add_argument("--betrag", nargs=2, metavar=("DATEI", "BETRAG"), help="Betrag setzen, z. B. 236.66")
    ap.add_argument("--notiz", nargs=2, metavar=("DATEI", "TEXT"), help="Notiz setzen")
    a = ap.parse_args()

    for o in (OFFEN, BEZAHLT):
        os.makedirs(o, exist_ok=True)
    reg = abgleichen(reg_laden())

    if a.bezahlt:
        date.fromisoformat(a.am)
        cmd_bezahlt(reg, a.bezahlt, a.am)
    elif a.faellig:
        k = finde(reg, a.faellig[0]); date.fromisoformat(a.faellig[1])
        reg[k]["Faellig_bis"] = a.faellig[1]; print(f"OK  Frist {a.faellig[1]}:  {k}")
    elif a.betrag:
        k = finde(reg, a.betrag[0]); float(a.betrag[1].replace(",", "."))
        reg[k]["Betrag_EUR"] = a.betrag[1].replace(",", "."); print(f"OK  Betrag {a.betrag[1]}:  {k}")
    elif a.notiz:
        k = finde(reg, a.notiz[0]); reg[k]["Notiz"] = a.notiz[1]; print(f"OK  Notiz:  {k}")
    elif a.bezahlte:
        reg_speichern(reg); liste_bezahlt(reg); return
    reg_speichern(reg)
    if not (a.bezahlt or a.faellig or a.betrag or a.notiz):
        liste_offen(reg, nur_warnung=a.warnung)

if __name__ == "__main__":
    main()
