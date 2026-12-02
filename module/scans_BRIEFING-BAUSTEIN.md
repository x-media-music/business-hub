# Textbaustein für den Scheduled Task `morgen-briefing`

Diesen Block als neuen Schritt in den Task-Prompt einfügen — sinnvoll **vor** der
Mail-Triage, damit Papierpost und Mailpost im selben Briefing zusammenlaufen.
(Der Task-Prompt liegt in der Claude-Desktop-App unter den geplanten Aufgaben,
nicht im Hub-Repo — deshalb muss er dort von Hand ergänzt werden.)

---

## SCHRITT X — SCAN-EINGANG (Papierpost)

Regeln: `.claude/rules/07_scans.md` — vor der Arbeit lesen.

1. `python3 scripts/scan_inbox.py --index`
2. `python3 scripts/scan_inbox.py --list`
   Leerer Eingang → im Briefing nur "Scan-Eingang: leer." und weiter zum nächsten Schritt.
3. Je neuem PDF aus dem ausgegebenen Text bestimmen: Firma · Kategorie · Datum ·
   Absender · Dokumenttyp · Betrag · Aktenzeichen. Firma notfalls über das
   Kfz-Kennzeichen (Tabelle in `SCAN 2026/_ABLAGE-SYSTEM.md`).
4. Einsortieren:
   `python3 scripts/scan_inbox.py --move "<Datei>" "<Firma>/<Kategorie>/JJJJ-MM-TT_Absender_Typ_Detail_Betrag.pdf"`
   Meldet das Skript eine Dublette → nach `98 Duplikate/…_ZWEITSCAN.pdf`.
   Nicht erkennbar → nach `99 Zur Klaerung/` und im Briefing nennen.
5. `python3 scripts/scan_inbox.py --pruefen`
6. Routing des Inhalts:
   - **Rechnung/Beleg:** NUR in der Briefing-Liste nennen (Absender, Datum, Betrag, Firma)
     und fragen, welche in die Buchhaltung sollen. NICHT nach `bh_belege`, NICHT an DATEV,
     NICHT nach Dropbox. Der Altbestand vom 11.09.2026 bleibt unangetastet.
   - **x-media music / x-media event, kein Beleg:** Aufgabe in `Aufgaben/*.md` mit Frist,
     ein bis zwei Sätze im Briefing, ggf. Absatz in der `wissensbasis/`-Akte, ggf.
     Mailentwurf in `module/entwuerfe/` — ohne Versand.
   - **Privat / Virtigo Publishing / x-media publishing / Werbung:** nur ablegen,
     im Briefing nur die Stückzahl. Keine Auswertung.
7. Briefing-Zeile: "Scan-Eingang: N eingegangen, M einsortiert, D Duplikate,
   K zur Klärung. Relevant: …"

**Grenzen:** Das Skript bewegt nur innerhalb von `SCAN 2026`, überschreibt nie und löscht
nie. Alles andere (Mail, Zahlung, DATEV, Dropbox) bleibt OWNER-GATE-pflichtig.
