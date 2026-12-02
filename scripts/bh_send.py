#!/usr/bin/env python3
"""
bh_send.py — Hub-Auslieferung freigegebener Buchhaltungsbelege.

Modell (ab 11.08.2026): Hub fuehrt, App = Anzeige+Freigabe.
Dirk gibt in der App frei (dirk_entscheidung='freigegeben'); DIESES Script
liefert die freigegebenen, noch nicht ausgelieferten Belege aus:
  - firma=music -> Mail an die passende DATEV-Uploadmail (via send_email.py)
  - firma=event -> PDF-Kopie in den passenden Dropbox-Ordner
  - firma=event, per SEPA-Lauf bezahlt (dirk_entscheidung='sepa_exportiert')
      -> Dropbox/XE bezahlte Eingangsrechnungen, danach 'sepa_abgelegt' (seit 04.10.2026)

Idempotent: Marker ist bh_belege.verarbeitet_am (NULL = noch nicht ausgeliefert).
Nach Erfolg: verarbeitet_am=now + bh_protokoll-Eintrag.

Aufruf:
  python3 scripts/bh_send.py --dry-run     # nur anzeigen, nichts tun
  python3 scripts/bh_send.py               # ausliefern
Nur Vorbereiten ist frei; der Versand ist durch die App-Freigabe gedeckt
(= das OWNER-GATE im neuen Modell).
"""
from __future__ import annotations
import os, re, sys, json, ssl, glob, shutil, hashlib, subprocess, urllib.request, urllib.parse
from datetime import datetime, timezone
from pathlib import Path

HUB = Path(__file__).resolve().parent.parent
KEYS = HUB / "scripts" / "buchhaltung_keys.env"
SEND = HUB / "scripts" / "send_email.py"
TMP = HUB / "logs" / "datev_send"
TMP.mkdir(parents=True, exist_ok=True)

# DATEV-Uploadmail je Box (music) — Stand 03.08.2026 (Bank unveraendert)
DATEV_BOXES = {
    "bank":              "06aa928a-7817-4bcf-a4ef-c2185efe6c35@uploadmail.datev.de",
    "rechnungseingang":  "5cc1bdc1-f56a-4718-b6da-325b7939246d@uploadmail.datev.de",
    "kreditkarte_master":"abd46470-258e-4ebd-92d2-4c18b26fe595@uploadmail.datev.de",
    "kasse":             "868708a5-cb99-4ab3-ae70-0c71199e0f8a@uploadmail.datev.de",
    "rechnungsausgang":  "9616a328-2fcb-4f57-8df0-768c803106c7@uploadmail.datev.de",
}

def load_env(p: Path) -> dict:
    env = {}
    for ln in p.read_text(encoding="utf-8").splitlines():
        ln = ln.strip()
        if ln and not ln.startswith("#") and "=" in ln:
            k, v = ln.split("=", 1); env[k.strip()] = v.strip()
    return env

ENV = load_env(KEYS)
SB_URL = ENV["SUPABASE_URL"].rstrip("/")
SB_KEY = ENV["SUPABASE_SERVICE_ROLE_KEY"]

# Go-Live des Hub-fuehrt-Modells: nur Freigaben AB diesem Datum liefert der Hub aus.
# Aeltere freigegebene-aber-nicht-ausgelieferte Belege (Altlasten aus dem App/n8n-
# Betrieb) werden NICHT automatisch verschickt, sondern separat gemeldet.
HUB_GOLIVE = os.environ.get("HUB_GOLIVE") or ENV.get("HUB_GOLIVE") or "2026-08-11"

# Entscheidungswerte, die als Freigabe gelten.
# 'box_geaendert'/'firma_geaendert' setzt die App, wenn Dirk beim Freigeben zusaetzlich
# die Box bzw. die Firma korrigiert — das ist ebenfalls eine Freigabe. Bis 29.08.2026
# hat dieses Script nur 'freigegeben' abgeholt; solche Belege blieben still liegen
# (Fall Jonas Schoof RE620280721, 1.943,84 EUR, entdeckt 29.08.2026).
FREIGABE_WERTE = ("freigegeben", "box_geaendert", "firma_geaendert")

# Fuer die nachtraeglich ergaenzten Werte gilt ein eigener Stichtag: aeltere Faelle
# sind Haenger aus der Zeit vor dem Fix und werden nur gemeldet, nicht ungefragt
# verschickt (sie brauchen erst eine Sichtpruefung mit Dirk).
BOXCHANGE_GOLIVE = os.environ.get("HUB_BOXCHANGE_GOLIVE") or ENV.get("HUB_BOXCHANGE_GOLIVE") or "2026-08-29"

# bekannte Event-Dropbox-Zielordner (zur Normalisierung des Feldes dropbox_ordner)
XE_ORDNER = ["XE offene Eingangsrechnungen", "XE bezahlte Eingangsrechnungen/Master",
             "XE bezahlte Eingangsrechnungen", "XE Kassenbelege", "XE offene Ausgangsrechnugnen"]

def norm_ordner(val: str | None) -> str:
    v = (val or "").strip()
    for o in XE_ORDNER:
        if o in v:
            return o
    return "XE offene Eingangsrechnungen"

def sb(method: str, path: str, data=None):
    h = {"apikey": SB_KEY, "Authorization": f"Bearer {SB_KEY}", "Content-Type": "application/json"}
    r = urllib.request.Request(SB_URL + path, data=(json.dumps(data).encode() if data is not None else None),
                               method=method, headers=h)
    try:
        with urllib.request.urlopen(r) as resp:
            b = resp.read(); return resp.status, (json.loads(b) if b else None)
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")

def storage_download(storage_path: str) -> bytes:
    url = f"{SB_URL}/storage/v1/object/belege/{urllib.parse.quote(storage_path)}"
    r = urllib.request.Request(url, headers={"apikey": SB_KEY, "Authorization": f"Bearer {SB_KEY}"})
    with urllib.request.urlopen(r) as resp:
        return resp.read()

def dropbox_event_base() -> Path | None:
    cands = []
    if ENV.get("HUB_DROPBOX_EVENT_BASE"): cands.append(ENV["HUB_DROPBOX_EVENT_BASE"])
    if os.environ.get("HUB_DROPBOX_EVENT_BASE"): cands.append(os.environ["HUB_DROPBOX_EVENT_BASE"])
    cands.append("/Users/dirkwoehrle/Library/CloudStorage/Dropbox/x-media EVENT GmbH/XE Buchhaltung")
    cands += sorted(glob.glob("/sessions/*/mnt/XE Buchhaltung"))
    for c in cands:
        if c and Path(c).is_dir(): return Path(c)
    return None

def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()

UMLAUT = {"ä":"ae","ö":"oe","ü":"ue","Ä":"Ae","Ö":"Oe","Ü":"Ue","ß":"ss","é":"e","è":"e","á":"a","à":"a","ó":"o","ç":"c","ñ":"n","&":"und"}

def _slug(s: str, maxlen: int = 40) -> str:
    """Absender/Text -> dateinamentauglicher ASCII-Slug mit Unterstrichen."""
    for a, b in UMLAUT.items():
        s = s.replace(a, b)
    out = []
    for ch in s:
        out.append(ch if (ch.isalnum() or ch in "-_.") else " ")
    s = " ".join("".join(out).split())          # Mehrfach-Leerzeichen weg
    s = s.strip(" ._-")[:maxlen].strip(" ._-")
    return s.replace(" ", "_")

def absender_slug(row: dict) -> str:
    """Sauberer Rechnungssteller-Name: '' und () und Mailadresse raus."""
    raw = (row.get("absender_name") or "").strip()
    raw = raw.split("<")[0].split("(")[0].strip().strip('"').strip("'")
    if "@" in raw:                               # Name war nur die Mailadresse
        raw = raw.split("@")[0]
    if not raw:
        mail = (row.get("absender_email") or "").strip()
        raw = mail.split("@")[0] if mail else ""
    return _slug(raw) or "Beleg"

def clean_name(row: dict) -> str:
    """Sprechender Dateiname fuer DATEV/Dropbox:
       <Absender>_<Datum>[_RG-<Nr>].pdf   z. B. Jessie_Rennings_2026-08-14_RG-2623.pdf
       Datum = Rechnungsdatum, sonst Eingangs-/Tagesdatum."""
    datum = (row.get("rechnungsdatum") or row.get("created_at") or "")[:10]
    if len(datum) != 10 or datum[4] != "-":
        datum = datetime.now().strftime("%Y-%m-%d")
    teile = [absender_slug(row), datum]
    rg = _slug((row.get("rechnungsnummer") or "").strip(), 20)
    if rg:
        teile.append(rg if rg.upper().startswith(("RG", "RE", "RN")) else "RG-" + rg)
    return "_".join(t for t in teile if t) + ".pdf"

def protokoll(bid, aktion, details):
    sb("POST", "/rest/v1/bh_protokoll", {"beleg_id": bid, "aktion": aktion,
       "automatisch": False, "details": details})

def mark_done(bid, notiz_add):
    st, cur = sb("GET", f"/rest/v1/bh_belege?select=notizen&id=eq.{bid}")
    old = (cur[0].get("notizen") if isinstance(cur, list) and cur else "") or ""
    sb("PATCH", f"/rest/v1/bh_belege?id=eq.{bid}",
       {"verarbeitet_am": now_iso(), "notizen": (old + f" | {notiz_add} {now_iso()[:16]}").strip(" |")})

def send_music(row, pdf_bytes, dry) -> tuple[bool, str]:
    box = row.get("datev_kategorie")
    to = row.get("datev_email") or DATEV_BOXES.get(box)
    if not to:
        return False, f"keine DATEV-Adresse (box={box})"
    name = clean_name(row)                       # sprechender Anhang-Dateiname fuer DATEV
    if dry:
        return True, f"[DRY] -> DATEV {box} ({to}) als {name}"
    # eigener Unterordner je Beleg, damit der Anhang den sprechenden Namen behaelt
    # (send_email.py uebernimmt den Dateinamen 1:1 aus dem Pfad) und nichts kollidiert
    tmp_dir = TMP / row["id"][:8]; tmp_dir.mkdir(parents=True, exist_ok=True)
    tmp_pdf = tmp_dir / name; tmp_pdf.write_bytes(pdf_bytes)
    betrag = row.get("betrag_brutto")
    rg = (row.get("rechnungsnummer") or "").strip() or "-"
    disp = absender_slug(row).replace("_", " ")   # lesbarer Name, ohne Mailadresse
    body = TMP / f"body_{row['id']}.html"
    body.write_text(f"<p>Beleg zur DATEV-Verbuchung (Box: {box}).</p>"
                    f"<p>Rechnungssteller: {row.get('absender_name','')}<br>"
                    f"Rechnungsnummer: {rg}<br>Betrag brutto: {betrag} EUR<br>"
                    f"Firma: x-media music GmbH</p>", encoding="utf-8")
    gh = hashlib.md5(body.read_text(encoding="utf-8").encode()).hexdigest()
    subj = f"{disp} – {rg} – {betrag} EUR – {box} (music)"
    cmd = [sys.executable, str(SEND), "--from", "rechnung", "--to", to,
           "--subject", subj, "--body-file", str(body), "--attach", str(tmp_pdf),
           "--gate-hash", gh, "--no-save-sent"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    ok = r.returncode == 0 and "Gesendet" in (r.stdout + r.stderr)
    return ok, (f"-> DATEV {box} ({name})" if ok else f"SENDFEHLER: {(r.stdout+r.stderr)[-200:]}")

def send_event(row, pdf_bytes, dry) -> tuple[bool, str]:
    base = dropbox_event_base()
    if not base:
        return False, "Dropbox-Basis nicht gefunden (XE Buchhaltung nicht gemountet)"
    ordner = norm_ordner(row.get("dropbox_ordner"))
    ziel = base / ordner
    if not ziel.is_dir():
        return False, f"Zielordner fehlt: {ordner}"
    dest = ziel / clean_name(row)
    if dest.exists():                            # nie eine fremde Datei ueberschreiben
        stem, n = dest.stem, 2
        while dest.exists():
            dest = ziel / f"{stem}_{n}.pdf"; n += 1
    if dry:
        return True, f"[DRY] -> Dropbox/{ordner}/{dest.name}"
    dest.write_bytes(pdf_bytes)
    return True, f"-> Dropbox/{ordner}/{dest.name}"

# ---------------------------------------------------------------------------
# SEPA-bezahlte event-Rechnungen ablegen (seit 04.10.2026, Dirk: „Die bezahlten Belege
# gehören in den Ordner XE bezahlte Eingangsrechnungen“).
# Ablauf in der App: „Zahlung vormerken“ (Beleg -> archiviert, sepa_vorgemerkt) -> SEPA-Lauf
# abschließen (-> sepa_exportiert). Hier: PDF nach XE bezahlte Eingangsrechnungen,
# dann dirk_entscheidung='sepa_abgelegt'. Idempotent über diesen Wert.
# Lag die Rechnung früher schon in „XE offene Eingangsrechnungen“ (alte Freigabe),
# wird DIESE Datei verschoben statt eine zweite Kopie anzulegen.
# ---------------------------------------------------------------------------
SEPA_ZIEL = "XE bezahlte Eingangsrechnungen"

def sepa_ablage(dry: bool) -> None:
    st, rows = sb("GET", "/rest/v1/bh_belege?select=id,firma,typ,absender_name,absender_email,rechnungsnummer,"
                  "rechnungsdatum,created_at,pdf_storage_path,notizen,verarbeitet_am"
                  "&firma=eq.event&dirk_entscheidung=eq.sepa_exportiert&order=created_at")
    if not isinstance(rows, list):
        print("SEPA-Ablage: Fehler beim Laden:", rows); return
    if not rows:
        print("SEPA-Ablage: nichts abzulegen."); return
    base = dropbox_event_base()
    ziel = base / SEPA_ZIEL if base else None
    if not ziel or not ziel.is_dir():
        print(f"SEPA-Ablage: ⚠ {len(rows)} bezahlte Rechnung(en) warten — Ordner "
              f"'{SEPA_ZIEL}' nicht erreichbar (Dropbox nicht gemountet?). Nichts verändert.")
        return
    print(f"SEPA-Ablage: {len(rows)} per SEPA bezahlte Rechnung(en){' (DRY-RUN)' if dry else ''}")
    for row in rows:
        rg = row.get("rechnungsnummer") or row["id"][:8]
        # Empfänger aus der Zahlung = sauberer Name für den Dateinamen (Absender ist oft nur eine Mailadresse)
        _, zs = sb("GET", f"/rest/v1/bh_zahlungen?select=empfaenger,lauf_id&beleg_id=eq.{row['id']}&status=eq.exportiert&limit=1")
        z = zs[0] if isinstance(zs, list) and zs else {}
        namensrow = dict(row, absender_name=z.get("empfaenger") or row.get("absender_name"))
        alt = None
        m = re.search(r"Dropbox/XE offene Eingangsrechnungen/([^|]+?\.pdf)", row.get("notizen") or "")
        if m and base:
            kand = base / "XE offene Eingangsrechnungen" / m.group(1).strip()
            if kand.is_file(): alt = kand
        dest = ziel / (alt.name if alt else clean_name(namensrow))
        if dest.exists():
            stem, n = dest.stem, 2
            while dest.exists():
                dest = ziel / f"{stem}_{n}.pdf"; n += 1
        wie = "verschoben aus XE offene Eingangsrechnungen" if alt else "abgelegt"
        if dry:
            print(f"  [DRY] {rg:14} -> Dropbox/{SEPA_ZIEL}/{dest.name} ({wie})"); continue
        try:
            if alt:
                shutil.move(str(alt), str(dest))
            else:
                if not row.get("pdf_storage_path"):
                    print(f"  ⚠ {rg}: kein PDF im Storage — übersprungen"); continue
                dest.write_bytes(storage_download(row["pdf_storage_path"]))
        except Exception as e:
            print(f"  ❌ {rg}: {e}"); continue
        st_, cur = sb("GET", f"/rest/v1/bh_belege?select=notizen&id=eq.{row['id']}")
        old = (cur[0].get("notizen") if isinstance(cur, list) and cur else "") or ""
        patch = {"dirk_entscheidung": "sepa_abgelegt",
                 "notizen": (old + f" | SEPA bezahlt -> Dropbox/{SEPA_ZIEL}/{dest.name} ({wie}) {now_iso()[:16]}").strip(" |")}
        if not row.get("verarbeitet_am"):
            patch["verarbeitet_am"] = now_iso()
        sb("PATCH", f"/rest/v1/bh_belege?id=eq.{row['id']}", patch)
        protokoll(row["id"], "verschoben", {"quelle": "bh_send/sepa", "ziel": f"Dropbox/{SEPA_ZIEL}/{dest.name}",
                                            "wie": wie, "lauf_id": z.get("lauf_id")})
        print(f"  ✅ event {rg:14} -> Dropbox/{SEPA_ZIEL}/{dest.name} ({wie})")

def main():
    dry = "--dry-run" in sys.argv
    sepa_ablage(dry)
    freigabe_in = "(" + ",".join(FREIGABE_WERTE) + ")"
    st, alle = sb("GET", "/rest/v1/bh_belege?select=id,firma,typ,absender_name,absender_email,rechnungsnummer,"
                  "rechnungsdatum,created_at,pdf_hash,"
                  "betrag_brutto,datev_kategorie,datev_email,dropbox_ordner,pdf_storage_path,zahlungsstatus,"
                  "dirk_entscheidung,dirk_entschieden_am"
                  f"&dirk_entscheidung=in.{freigabe_in}&verarbeitet_am=is.null&order=firma")
    if not isinstance(alle, list):
        print("Fehler beim Laden:", alle); sys.exit(1)

    def stichtag(row) -> str:
        # 'freigegeben' gilt ab Hub-Go-Live, die nachtraeglich ergaenzten Werte ab ihrem eigenen Stichtag
        return HUB_GOLIVE if row.get("dirk_entscheidung") == "freigegeben" else BOXCHANGE_GOLIVE

    rows, alt = [], []
    for r in alle:
        (rows if str(r.get("dirk_entschieden_am") or "")[:10] >= stichtag(r) else alt).append(r)

    # Haenger (vor dem jeweiligen Stichtag entschieden, nie ausgeliefert) melden, NICHT senden
    if alt:
        alt.sort(key=lambda a: str(a.get("dirk_entschieden_am") or ""))
        print(f"⚠ {len(alt)} HAENGER (vor Stichtag entschieden, nie ausgeliefert) — NICHT automatisch verschickt:")
        for a in alt:
            print(f"    - {a.get('firma'):5} {a.get('rechnungsnummer') or '-':14} {a.get('absender_name','')[:34]:34} "
                  f"{a.get('betrag_brutto')} € ({a.get('dirk_entscheidung')} {str(a.get('dirk_entschieden_am'))[:10]})")
    if not rows:
        print(f"bh_send: keine freigegebenen, unverarbeiteten Belege ab {HUB_GOLIVE}."); return
    print(f"bh_send: {len(rows)} freigegebene Belege ab {HUB_GOLIVE}{' (DRY-RUN)' if dry else ''}")
    done = fail = 0
    for row in rows:
        rg = row.get("rechnungsnummer") or row["id"][:8]
        if not row.get("pdf_storage_path"):
            print(f"  ⚠ {rg}: kein PDF im Storage — uebersprungen"); fail += 1; continue
        try:
            pdf = storage_download(row["pdf_storage_path"])
        except Exception as e:
            print(f"  ⚠ {rg}: PDF-Download-Fehler {e}"); fail += 1; continue

        # Bewirtungsbelege: Unterschrift + elektronischen Genehmigungsvermerk aufbringen.
        # Erst NACH Dirks App-Freigabe — die Freigabe IST der Genehmigungsakt (BMF 30.06.2021).
        # Das Original im Storage bleibt unangetastet; gestempelt wird nur die Kopie, die rausgeht.
        stempel_vermerk = None
        if str(row.get("typ") or "").lower() == "bewirtung":
            try:
                from bh_signatur import stempeln
                pdf, stempel_vermerk = stempeln(pdf, row)
                print(f"    ✍️  {rg}: {stempel_vermerk}")
            except Exception as e:
                print(f"  ❌ {rg}: Stempel fehlgeschlagen ({e}) — NICHT ausgeliefert. "
                      f"Ein Bewirtungsbeleg geht nur mit Unterschrift + Firmenstempel + "
                      f"Genehmigungsvermerk raus (Regel 03_buchhaltung.md, 21.09.2026)")
                fail += 1
                continue

        if row.get("firma") == "event":
            ok, msg = send_event(row, pdf, dry)
            aktion = "verschoben"
        else:
            ok, msg = send_music(row, pdf, dry)
            aktion = "versendet"
        print(f"  {'✅' if ok else '❌'} {row.get('firma'):5} {rg:14} {msg}")
        if ok and not dry:
            mark_done(row["id"], f"Hub ausgeliefert {msg}"
                                 + (f" · Signatur: {stempel_vermerk}" if stempel_vermerk else ""))
            det = {"quelle": "bh_send", "ziel": msg,
                   "box": row.get("datev_kategorie") or row.get("dropbox_ordner")}
            if stempel_vermerk:
                det["signatur"] = stempel_vermerk
            protokoll(row["id"], aktion, det)
            done += 1
        elif not ok:
            fail += 1
    if not dry:
        print(f"bh_send fertig: {done} ausgeliefert, {fail} Fehler.")

if __name__ == "__main__":
    main()
