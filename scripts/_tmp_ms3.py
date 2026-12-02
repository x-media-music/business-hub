#!/usr/bin/env python3
"""
mail_suche.py — gezielt nach Mails EINER Adresse suchen (read-only).

Fuer den Stand-Check vor jedem Nachfassen: „Hat sich X seit dem Vertragsversand
ueberhaupt gemeldet?" Sucht per IMAP-SEARCH FROM in mehreren Postfaechern und
gibt nur Datum, Postfach und Betreff aus — nie den ganzen Posteingang.

  python3 scripts/mail_suche.py --adresse tobi.wischnewski@web.de --seit 2026-04-01
  python3 scripts/mail_suche.py --adresse a@b.de,c@d.de --seit 2026-01-01 --boxen info,anfrage
  python3 scripts/mail_suche.py --betreff "Vertrag" --seit 2026-09-01

Liest ausschliesslich. Angelegt 18.09.2026.
"""
from __future__ import annotations

import argparse
import email
import imaplib
import sys
import time
from email.header import decode_header, make_header
from pathlib import Path

HUB = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HUB / "scripts"))
from check_inbox import FOLDERS, MAILBOXES, load_env, mailbox_creds  # noqa: E402

ENV_FILE = HUB / "scripts" / "mail.env"
MONATE = {"01": "Jan", "02": "Feb", "03": "Mar", "04": "Apr", "05": "May", "06": "Jun",
          "07": "Jul", "08": "Aug", "09": "Sep", "10": "Oct", "11": "Nov", "12": "Dec"}


def imap_datum(s: str) -> str:
    j, m, t = s.split("-")
    return f"{int(t):02d}-{MONATE[m]}-{j}"


def klar(wert) -> str:
    try:
        return str(make_header(decode_header(wert or "")))
    except Exception:  # noqa: BLE001
        return str(wert or "")


def text_aus(msg, limit: int = 3500) -> str:
    """Kurzer Klartext-Auszug (nur wenn --body gewuenscht ist)."""
    teil = msg
    if msg.is_multipart():
        for p in msg.walk():
            if p.get_content_type() == "text/plain":
                teil = p
                break
    try:
        roh = teil.get_payload(decode=True) or b""
        txt = roh.decode(teil.get_content_charset() or "utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        txt = ""
    zeilen = [z.strip() for z in txt.splitlines() if z.strip() and not z.strip().startswith(">")]
    return " ".join(zeilen)[:limit]


def suche(box: str, ordner: str, kriterien: list[str], env: dict, mit_body: bool = False) -> list[tuple[str, str, str, str]]:
    addr, pw = mailbox_creds(env, box)
    treffer = []
    try:
        M = imaplib.IMAP4_SSL(env.get("IMAP_HOST", "imap.strato.de"),
                              int(env.get("IMAP_PORT", "993")))
        M.login(addr, pw)
    except Exception as exc:  # noqa: BLE001
        print(f"⚠️  {box}: Login fehlgeschlagen ({exc})")
        return treffer
    try:
        ziel = FOLDERS[ordner]
        if ordner == "sent":
            typ, boxen = M.list()
            vorhanden = set()
            if typ == "OK":
                for b in boxen or []:
                    vorhanden.add(b.decode(errors="replace").split(' "." ')[-1].strip().strip('"'))
            for kandidat in ("Sent Items", "Sent", "Gesendet", "INBOX.Sent"):
                if kandidat in vorhanden:
                    ziel = kandidat
                    break
        # Strato meldet [INUSE], wenn eine andere Sitzung dasselbe Postfach offen
        # hat (z. B. ein parallel laufender Wächter). Kurz warten und erneut versuchen.
        for versuch in range(1, 5):
            typ, antw = M.select(f'"{ziel}"', readonly=True)
            if typ == "OK":
                break
            if versuch < 4:
                time.sleep(4 * versuch)
        else:
            grund = (antw[0].decode(errors="replace") if antw and antw[0] else "unbekannt")
            print(f"⚠️  {box}: Ordner '{ziel}' nicht zu oeffnen — {grund}")
            return treffer
        typ, daten = M.uid("search", None, *kriterien)
        if typ != "OK":
            return treffer
        uids = (daten[0] or b"").split()
        for uid in uids[-60:]:
            teil = "(RFC822)" if mit_body else "(BODY.PEEK[HEADER.FIELDS (DATE FROM SUBJECT)])"
            typ, roh = M.uid("fetch", uid, teil)
            if typ != "OK" or not roh or not roh[0]:
                continue
            msg = email.message_from_bytes(roh[0][1])
            betreff = klar(msg.get("Subject"))[:80]
            if mit_body:
                betreff += "\n      → " + text_aus(msg)
            treffer.append((klar(msg.get("Date"))[:31], f"{box}/{ordner}",
                            klar(msg.get("From"))[:45], betreff))
    finally:
        try:
            M.logout()
        except Exception:  # noqa: BLE001
            pass
    return treffer


def main() -> None:
    p = argparse.ArgumentParser(description="Gezielte Mailsuche (read-only)")
    p.add_argument("--adresse", help="Absenderadresse(n), mit Komma getrennt")
    p.add_argument("--betreff", help="Text im Betreff")
    p.add_argument("--seit", required=True, help="Ab Datum JJJJ-MM-TT")
    p.add_argument("--boxen", default="info,anfrage,info_event",
                   help=f"Postfaecher, Komma-getrennt. Moeglich: {', '.join(MAILBOXES)}")
    p.add_argument("--ordner", default="inbox", choices=list(FOLDERS))
    p.add_argument("--body", action="store_true", help="Kurzen Textauszug mit ausgeben")
    args = p.parse_args()
    if not args.adresse and not args.betreff:
        sys.exit("Bitte --adresse oder --betreff angeben.")

    env = load_env(ENV_FILE)
    adressen = [a.strip() for a in (args.adresse or "").split(",") if a.strip()] or [None]
    gesamt = 0
    for adresse in adressen:
        kopf = adresse or f"Betreff ~ {args.betreff}"
        zeilen = []
        for box in [b.strip() for b in args.boxen.split(",") if b.strip()]:
            krit = ["SINCE", imap_datum(args.seit)]
            if adresse:
                krit += ["FROM", f'"{adresse}"']
            if args.betreff:
                krit += ["SUBJECT", f'"{args.betreff}"']
            zeilen += suche(box, args.ordner, krit, env, args.body)
        gesamt += len(zeilen)
        if zeilen:
            print(f"\n📨 {kopf} — {len(zeilen)} Treffer seit {args.seit}:")
            for d, wo, von, betreff in sorted(zeilen):
                print(f"   {d} | {wo} | {von} | {betreff}")
        else:
            print(f"\n∅  {kopf} — KEINE Mail seit {args.seit}.")
    print(f"\nFertig. {gesamt} Treffer insgesamt.")


if __name__ == "__main__":
    main()
