#!/usr/bin/env python3
"""
kalender_check.py — Abgleich CRM-Kalender <-> Anfragen, Ausgabe als Excel.

Liest die Tabellen kalender, bands und anfragen aus Supabase (read-only, REST),
verknuepft jeden Kalendereintrag mit seiner Anfrage (direkt ueber anfrage_id,
sonst ueber strengen Namensvergleich am selben Datum) und schreibt eine
Pruefliste als .xlsx, in der Dirk direkt arbeiten kann.

  python3 scripts/kalender_check.py                      # ab heute
  python3 scripts/kalender_check.py --ab 2026-01-01      # anderer Start
  python3 scripts/kalender_check.py --out /pfad/datei.xlsx

Nur LESEN — es wird nichts in der Datenbank veraendert.
Angelegt 18.09.2026 (Auftrag Dirk: Kalender pruefen + Excel zum Bearbeiten).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

HUB = Path(__file__).resolve().parent.parent
KEYS = HUB / "scripts" / "crm_keys.env"

BELEGEND = {"F", "M"}           # blockieren den Termin
STATUS_KLAR = {"F": "FIX", "M": "Muendlich", "A": "Anfrage"}
TOT = {"Verloren", "Storno", "Archiv"}
WEIT = {"Fix", "Zusage mündlich", "Vertrag versandt", "GEMA gemeldet"}
FRUEH = {"NEU", "Rückfrage", "Angebot versandt", "Angebot versandt 1x nachgehakt",
         "Angebot versandt 2x nachgehakt"}
WOCHENTAG = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]


def keys() -> tuple[str, str]:
    if not KEYS.exists():
        sys.exit(f"Zugangsdaten fehlen: {KEYS}")
    env = {}
    for line in KEYS.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    url = env.get("SUPABASE_URL", "").rstrip("/")
    key = env.get("SUPABASE_SERVICE_ROLE_KEY", "")
    if not url or not key:
        sys.exit("SUPABASE_URL oder SUPABASE_SERVICE_ROLE_KEY fehlt in crm_keys.env")
    return url, key


def hole(url: str, key: str, tabelle: str, select: str, filter_: str = "") -> list[dict]:
    """Alle Zeilen einer Tabelle seitenweise holen."""
    out: list[dict] = []
    schritt = 1000
    while True:
        q = f"{url}/rest/v1/{tabelle}?select={urllib.parse.quote(select)}"
        if filter_:
            q += "&" + filter_
        req = urllib.request.Request(q, headers={
            "apikey": key,
            "Authorization": f"Bearer {key}",
            "Range": f"{len(out)}-{len(out) + schritt - 1}",
            "Accept": "application/json",
        })
        with urllib.request.urlopen(req, timeout=60) as r:
            teil = json.loads(r.read().decode("utf-8"))
        out.extend(teil)
        if len(teil) < schritt:
            return out


def norm(t) -> str:
    if not t:
        return ""
    t = str(t).lower()
    for a, b in (("ä", "a"), ("ö", "o"), ("ü", "u"), ("ß", "s"), ("é", "e"), ("è", "e")):
        t = t.replace(a, b)
    return re.sub(r"[^a-z0-9]", "", t)


def passt(kal: dict, anf: dict) -> bool:
    """Strenger Namensvergleich — lieber keine Zuordnung als eine falsche."""
    kv, kg = norm(kal.get("veranstalter")), norm(kal.get("veranstaltung"))
    av, ag = norm(anf.get("firma_verein")), norm(anf.get("veranstaltung_name"))
    if kv and av and (kv == av or (len(kv) >= 8 and kv in av) or (len(av) >= 8 and av in kv)):
        return True
    if kg and ag and (kg == ag or (len(kg) >= 8 and kg in ag) or (len(ag) >= 8 and ag in kg)):
        return True
    return False


def befund(kal_status, anf_status, verkn: str, doppelt: bool,
           schiefe_verknuepfung: str = "", mehrtaegig: str = "") -> tuple[str, str]:
    """(Befund, Empfehlung) — was an diesem Eintrag auffaellt."""
    hinweise, tipps = [], []
    if doppelt:
        hinweise.append("DOPPELBELEGUNG: Band an diesem Tag mehrfach belegt")
        tipps.append("Beide Eintraege ansehen, einen aufloesen")
    if not kal_status:
        hinweise.append("Kalender-Status fehlt")
        tipps.append("Status setzen (F/M/A)")
    if schiefe_verknuepfung:
        # Der Kalender zeigt auf eine Anfrage mit anderem Veranstaltungsdatum.
        # Dann sagt deren Status NICHTS ueber diesen Termin aus — nicht loeschen!
        hinweise.append(f"FALSCHE VERKNUEPFUNG: Anfrage gehoert zum {schiefe_verknuepfung}")
        tipps.append("Verknuepfung im CRM korrigieren — Status der Anfrage gilt hier NICHT")
        return " · ".join(hinweise), " · ".join(tipps)
    if mehrtaegig:
        # Eine Anfrage, mehrere Spieltage (Oktoberfest-Engagements) — voellig normal.
        hinweise.append(f"Weiterer Spieltag zur Anfrage vom {mehrtaegig}")
    if anf_status in TOT:
        hinweise.append(f"Anfrage steht auf '{anf_status}'")
        tipps.append("Eintrag loeschen, Termin freigeben")
    elif anf_status:
        if kal_status == "A" and anf_status in WEIT:
            hinweise.append(f"Kalender nur 'Anfrage', Anfrage schon '{anf_status}'")
            tipps.append("Kalender auf M bzw. F hochstufen")
        elif kal_status in BELEGEND and anf_status in FRUEH:
            hinweise.append(f"Kalender '{STATUS_KLAR.get(kal_status, kal_status)}', "
                            f"Anfrage erst '{anf_status}'")
            tipps.append("Einer von beiden stimmt nicht — klaeren")
    elif verkn == "keine":
        hinweise.append("Ohne Anfrage im CRM")
        tipps.append("Alt-Import oder Fremdtermin — pruefen, ob er bleiben soll")
    if verkn == "vorschlag":
        hinweise.append("Verknuepfung fehlt (Zuordnung geraten)")
        tipps.append("Anfrage-Nr. pruefen und im CRM verknuepfen")
    if not hinweise:
        return "ok", ""
    return " · ".join(hinweise), " · ".join(tipps)


def main() -> None:
    p = argparse.ArgumentParser(description="CRM-Kalender pruefen und als Excel ausgeben")
    p.add_argument("--ab", default=dt.date.today().isoformat(), help="Startdatum (JJJJ-MM-TT)")
    p.add_argument("--bis", default=None, help="Enddatum (JJJJ-MM-TT), optional")
    p.add_argument("--out", default=None, help="Zieldatei (.xlsx)")
    args = p.parse_args()

    url, key = keys()
    filt = f"datum=gte.{args.ab}" + (f"&datum=lte.{args.bis}" if args.bis else "")
    kalender = hole(url, key, "kalender",
                    "id,datum,band_id,anfrage_id,status,typ,veranstaltung,veranstalter,ort,notiz",
                    filt)
    bands = {b["id"]: b.get("bandname") for b in hole(url, key, "bands", "id,bandname")}
    anfragen = hole(url, key, "anfragen",
                    "id,status,firma_verein,veranstaltung_name,konkrete_band,"
                    "datum_veranstaltung,vorname,nachname,email")
    nach_id = {a["id"]: a for a in anfragen}
    nach_datum: dict[str, list[dict]] = {}
    for a in anfragen:
        nach_datum.setdefault(a.get("datum_veranstaltung"), []).append(a)

    # Doppelbelegungen: gleiche Band, gleiches Datum, beide belegend
    zaehler: dict[tuple, int] = {}
    for k in kalender:
        if k.get("status") in BELEGEND:
            zaehler[(k.get("band_id"), k.get("datum"))] = \
                zaehler.get((k.get("band_id"), k.get("datum")), 0) + 1

    zeilen = []
    for k in sorted(kalender, key=lambda x: (x.get("datum") or "", bands.get(x.get("band_id")) or "")):
        anf, verkn = None, "keine"
        if k.get("anfrage_id") and k["anfrage_id"] in nach_id:
            anf, verkn = nach_id[k["anfrage_id"]], "direkt"
        else:
            treffer = [a for a in nach_datum.get(k.get("datum"), []) if passt(k, a)]
            if treffer:
                anf, verkn = sorted(treffer, key=lambda a: a["id"])[-1], "vorschlag"
        a_status = (anf or {}).get("status")
        schief = mehrtag = ""
        if anf and verkn == "direkt" and anf.get("datum_veranstaltung") != k.get("datum"):
            ad = anf.get("datum_veranstaltung")
            if ad and k.get("datum"):
                abstand = abs((dt.date.fromisoformat(k["datum"]) - dt.date.fromisoformat(ad)).days)
                hübsch = dt.date.fromisoformat(ad).strftime("%d.%m.%Y")
                # Ein Oktoberfest-Engagement laeuft ueber mehrere Tage an EINER Anfrage.
                # Erst ein grosser Abstand ist wirklich eine falsche Verknuepfung.
                if abstand <= 21:
                    mehrtag = hübsch
                else:
                    schief = hübsch
            else:
                schief = "ohne Datum"
        doppelt = k.get("status") in BELEGEND and \
            zaehler.get((k.get("band_id"), k.get("datum")), 0) > 1
        bf, tipp = befund(k.get("status"), a_status, verkn, doppelt, schief, mehrtag)
        d = dt.date.fromisoformat(k["datum"]) if k.get("datum") else None
        ansprech = " ".join(x for x in [(anf or {}).get("vorname"), (anf or {}).get("nachname")] if x)
        zeilen.append([
            k["id"], d, WOCHENTAG[d.weekday()] if d else "",
            bands.get(k.get("band_id")) or f"(Band-ID {k.get('band_id')})",
            k.get("status") or "", STATUS_KLAR.get(k.get("status"), ""), k.get("typ") or "",
            k.get("veranstaltung") or "", k.get("veranstalter") or "", k.get("ort") or "",
            (anf or {}).get("id") or "", a_status or "",
            {"direkt": "verknuepft", "vorschlag": "geraten", "keine": "—"}[verkn],
            ansprech, bf, tipp, "",
            (k.get("notiz") or "").replace("\n", " | "),
        ])

    ziel = Path(args.out) if args.out else \
        HUB / "reports" / f"kalender_check_{dt.date.today().isoformat()}.xlsx"
    ziel.parent.mkdir(parents=True, exist_ok=True)
    schreibe(zeilen, ziel, args.ab)
    auff = sum(1 for z in zeilen if z[14] != "ok")
    print(f"{len(zeilen)} Kalendereintraege ab {args.ab} geprueft, {auff} mit Befund.")
    print(f"Datei: {ziel}")


def schreibe(zeilen: list[list], ziel: Path, ab: str) -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation

    kopf = ["Kal-ID", "Datum", "Tag", "Band", "St.", "Status", "Typ", "Veranstaltung",
            "Veranstalter", "Ort", "Anfrage", "Anfrage-Status", "Verknüpfung",
            "Ansprechpartner", "Befund", "Vorschlag", "Erledigt?", "Notiz"]
    breiten = [7, 11, 5, 20, 5, 10, 9, 32, 30, 24, 8, 26, 12, 20, 46, 40, 10, 28]

    wb = Workbook()
    ws = wb.active
    ws.title = "Kalender"
    ws.append(kopf)
    for z in zeilen:
        ws.append(z)

    kopfzeile = PatternFill("solid", fgColor="1F3864")
    rot = PatternFill("solid", fgColor="FCE4E4")      # Anfrage tot / Doppelbelegung
    gelb = PatternFill("solid", fgColor="FFF4CE")     # Statuskonflikt
    grau = PatternFill("solid", fgColor="F2F2F2")     # ohne Anfrage
    for i, c in enumerate(ws[1], start=1):
        c.fill = kopfzeile
        c.font = Font(bold=True, color="FFFFFF")
        c.alignment = Alignment(vertical="center", wrap_text=True)
        ws.column_dimensions[get_column_letter(i)].width = breiten[i - 1]
    ws.row_dimensions[1].height = 28
    ws.freeze_panes = "C2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(kopf))}{ws.max_row}"

    for r in range(2, ws.max_row + 1):
        ws.cell(r, 2).number_format = "DD.MM.YYYY"
        bf = str(ws.cell(r, 15).value or "")
        fill = None
        if "DOPPELBELEGUNG" in bf or "steht auf" in bf or "FALSCHE VERKNUEPFUNG" in bf:
            fill = rot
        elif "Kalender" in bf and bf != "ok":
            fill = gelb
        elif "Ohne Anfrage" in bf or "Verknuepfung fehlt" in bf or "Weiterer Spieltag" in bf:
            fill = grau
        if fill:
            for c in range(1, len(kopf) + 1):
                ws.cell(r, c).fill = fill
        for c in (8, 9, 15, 16, 18):
            ws.cell(r, c).alignment = Alignment(wrap_text=True, vertical="top")

    dv = DataValidation(type="list", formula1='"erledigt,behalten,löschen,später"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"Q2:Q{ws.max_row}")

    info = wb.create_sheet("Lies mich")
    for zeile in [
        ["CRM-Kalender — Prüfliste"],
        [f"Erstellt am {dt.date.today().strftime('%d.%m.%Y')} · Einträge ab {ab} · nur gelesen, nichts geändert"],
        [],
        ["Spalte 'St.'", "F = FIX (gebucht) · M = mündlich zugesagt · A = Anfrage (blockiert den Termin nicht)"],
        ["Spalte 'Verknüpfung'", "verknüpft = Kalender zeigt selbst auf die Anfrage · geraten = über Name und Datum zugeordnet, bitte prüfen · — = keine Anfrage gefunden"],
        ["Spalte 'Erledigt?'", "Deine Spalte: erledigt / behalten / löschen / später (Auswahlliste)"],
        [],
        ["Farben"],
        ["rot", "Anfrage ist verloren, storniert oder archiviert · Band doppelt belegt · oder der Eintrag zeigt auf eine Anfrage mit ganz anderem Datum. Hier zuerst hinsehen."],
        ["", "Wichtig bei 'FALSCHE VERKNÜPFUNG': der Status der Anfrage sagt dann nichts über diesen Termin aus — den Eintrag NICHT löschen, sondern die Verknüpfung richtigstellen."],
        ["gelb", "Kalender-Status und Anfrage-Status passen nicht zusammen."],
        ["grau", "Kein Vorgang im CRM dahinter — meist Alt-Import aus Ninox oder ein Fremdtermin."],
        ["weiß", "Unauffällig."],
        [],
        ["Erneut erzeugen", "python3 scripts/kalender_check.py"],
    ]:
        info.append(zeile)
    info.column_dimensions["A"].width = 18
    info.column_dimensions["B"].width = 110
    info["A1"].font = Font(bold=True, size=14)
    for r in (4, 5, 6, 9, 10, 11, 12, 14):
        info.cell(r, 1).font = Font(bold=True)
        info.cell(r, 2).alignment = Alignment(wrap_text=True, vertical="top")
    info["A8"].font = Font(bold=True)

    wb.save(ziel)


if __name__ == "__main__":
    main()
