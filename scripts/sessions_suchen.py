#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
sessions_suchen.py — Volltextsuche über alle Claude-Sessions.

Wozu: Wenn Dirk weiss "das haben wir doch schon mal gemacht", aber nicht mehr,
in welcher Sitzung. Durchsucht die Transkript-Dateien der Claude-App nach
Stichworten und zeigt Session-ID, Datum und Fundstelle.

    python3 scripts/sessions_suchen.py Mundelsheim
    python3 scripts/sessions_suchen.py "Koblenz" "Zustieg"      # beide Begriffe
    python3 scripts/sessions_suchen.py Mundelsheim --tage 30    # nur letzte 30 Tage
    python3 scripts/sessions_suchen.py Mundelsheim --kontext 5  # mehr Zeilen zeigen

WICHTIG: laeuft nur NATIV AUF DEM MAC, nicht aus der Cowork-Sandbox — der
Session-Ordner liegt in ~/Library/Application Support/ und ist dort geschuetzt.

Mit der gefundenen Session-ID kann Claude die Sitzung dann direkt oeffnen
(Werkzeug read_transcript).
"""
import argparse, json, os, sys, time
from datetime import datetime, timedelta
from pathlib import Path

BASIS = Path.home() / "Library/Application Support/Claude/local-agent-mode-sessions"

def finde_transkripte(basis: Path):
    """Alle .jsonl-Transkripte einsammeln (die App legt je Session eine Datei an)."""
    if not basis.exists():
        print(f"FEHLER: {basis} nicht gefunden.", file=sys.stderr)
        print("Laeuft dieses Skript vielleicht in der Cowork-Sandbox? Es braucht den Mac.", file=sys.stderr)
        sys.exit(2)
    for p in basis.rglob("*.jsonl"):
        yield p
    for p in basis.rglob("*.json"):
        if p.name not in ("syncs.json",):
            yield p

def text_aus_zeile(zeile: str) -> str:
    """Aus einer JSONL-Zeile den lesbaren Text ziehen; faellt auf Rohtext zurueck."""
    try:
        d = json.loads(zeile)
    except Exception:
        return zeile
    teile = []
    def sammle(x):
        if isinstance(x, str):
            teile.append(x)
        elif isinstance(x, dict):
            for k in ("text", "content", "input", "output", "message"):
                if k in x: sammle(x[k])
        elif isinstance(x, list):
            for e in x: sammle(e)
    sammle(d)
    return " ".join(teile) if teile else zeile

def main():
    ap = argparse.ArgumentParser(description="Volltextsuche ueber alle Claude-Sessions")
    ap.add_argument("begriffe", nargs="+", help="Suchbegriffe (alle muessen vorkommen)")
    ap.add_argument("--tage", type=int, default=0, help="nur Sessions der letzten N Tage")
    ap.add_argument("--kontext", type=int, default=2, help="Zeilen Kontext je Treffer (Standard 2)")
    ap.add_argument("--max", type=int, default=15, help="max. Anzahl Sessions im Ergebnis")
    a = ap.parse_args()

    begriffe = [b.lower() for b in a.begriffe]
    grenze = time.time() - a.tage * 86400 if a.tage else 0

    treffer = []
    geprueft = 0
    for datei in finde_transkripte(BASIS):
        try:
            if grenze and datei.stat().st_mtime < grenze:
                continue
            roh = datei.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        geprueft += 1
        klein = roh.lower()
        if not all(b in klein for b in begriffe):
            continue

        # Session-ID aus dem Pfad ziehen (Ordnername mit local_… oder UUID)
        sid = ""
        for teil in datei.parts[::-1]:
            if teil.startswith("local_") or (len(teil) == 36 and teil.count("-") == 4):
                sid = teil; break
        stand = datetime.fromtimestamp(datei.stat().st_mtime).strftime("%d.%m.%Y %H:%M")

        # Fundstellen einsammeln
        zeilen = roh.splitlines()
        stellen = []
        for i, z in enumerate(zeilen):
            if begriffe[0] in z.lower():
                txt = text_aus_zeile(z)
                pos = txt.lower().find(begriffe[0])
                if pos >= 0:
                    stellen.append(txt[max(0, pos-120):pos+220].replace("\n", " "))
                if len(stellen) >= a.kontext:
                    break
        treffer.append((datei.stat().st_mtime, sid, stand, datei, stellen))

    treffer.sort(reverse=True)
    print(f"\n🔎 SESSION-SUCHE: {' + '.join(a.begriffe)}")
    print(f"   {geprueft} Transkripte durchsucht · {len(treffer)} Session(s) mit allen Begriffen\n")
    if not treffer:
        print("   Nichts gefunden. Andere Schreibweise probieren, oder --tage weglassen.\n")
        return
    for _, sid, stand, datei, stellen in treffer[:a.max]:
        print("─" * 78)
        print(f"📅 {stand}")
        print(f"   Session-ID: {sid or '(unbekannt)'}")
        print(f"   Datei:      {datei}")
        for s in stellen:
            print(f"   » …{s.strip()}…")
        print()
    if len(treffer) > a.max:
        print(f"   … {len(treffer)-a.max} weitere. Mit --max erhoehen.\n")
    print("Naechster Schritt: Claude die Session-ID nennen —")
    print("er liest die Sitzung dann mit read_transcript und holt den Inhalt zurueck.\n")

if __name__ == "__main__":
    main()
