# Buchhaltungslauf 20.11.2026 17:00

## Ingest
7 neue Mails gezogen (info@ music 6, info@ event 1), keine neuen Belege in diesem Lauf.

## Auslieferung
- ✅ music · Bewirtung Ludwigsburg 09.11.2026 · 42,00 € · EC → DATEV Bank (gestempelt, Freigabe 19.11.)
- Zuvor schlug der Stempel fehl: pypdf 7.1 hat `replace_contents()` für Reader-Seiten entfernt.
  Fix in `scripts/bh_signatur.py` (Seite jetzt über `PdfWriter(clone_from=reader)`), Backup: `scripts/bh_signatur_BACKUP_2026-11-20_vor-pypdf7.py`.
  Vor dem Versand am echten Beleg getestet (Testdateien in `reports/_stempeltest/`, können gelöscht werden).

## Wartend in der App (3)
- ~~event · Stadtkasse Stuttgart · Mahnung S-XE 71 · 51,00 €~~ → von Dirk als ERLEDIGT gemeldet (20.11.), archiviert
- music · Apple · 29,99 € · Kreditkarte Master (19.11.)
- event · Telekom · 67,59 € · Lastschrift · XE offene Eingangsrechnungen — ⚠️ RgNr „0043" falsch erkannt (existiert mit anderem Betrag), keine Dublette; RgNr in der App korrigieren.

Keine Altlasten, kein Phishing, kein Darlehens-Rechnungssteller.
