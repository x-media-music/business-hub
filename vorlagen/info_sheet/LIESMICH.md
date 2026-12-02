# Info Sheet / Fragebogen — Vorlage

**Angelegt 22.09.2026.** Vorher gab es im Hub KEINE Info-Sheet-Vorlage — `vorlagen/email/`
und `module/booking/info_sheets/` waren leer, obwohl der Booking-Workflow
(`.claude/rules/01_booking.md`, Phase 5, Schritt 13) das Info Sheet seit jeher vorsieht.
Erstmals gebaut für Boxberg 17.10.2026 (Pilot #171).

## Generator

`info_sheet_generator.js` (Node, Paket `docx`) erzeugt das Blatt als .docx.

```bash
node vorlagen/info_sheet/info_sheet_generator.js       # schreibt infosheet.docx
soffice --headless --convert-to pdf infosheet.docx     # PDF-Ansichtsfassung
```

Für ein neues Event die Kopfzeilen und die bereits bekannten Werte im Skript anpassen,
dann nach `module/booking/info_sheets/` ablegen. Namensschema:
`[Band]-InfoSheet-[Angebots-Nr]-[Ort]-[JJJJ-MM-TT].docx`

## Aufbau (7 Abschnitte)

1. Veranstaltung · 2. Ansprechpartner vor Ort · 3. Zeitplan · 4. Bühne, Technik, Strom ·
5. Anfahrt, Parken, Anlieferung · 6. Backstage, Catering, Übernachtung · 7. Organisatorisches

## Regeln, die dabei gelten

- **Was im Vertrag steht, wird vorausgefüllt** und mit „(lt. Vertrag)" gekennzeichnet —
  der Veranstalter soll nur prüfen, nicht neu eintragen.
- **Showtime-Zeiten grundsätzlich LEER lassen.** Ausnahmen: Dirk gibt sie vor, oder sie
  gehen eindeutig aus den Unterlagen hervor (dann eintragen). NIE aus dem Kalendereintrag
  übernehmen — der enthält Zeitfenster, nicht die Showtime.
- **Versand ca. 8 Wochen vor dem Event**, OWNER-GATE.
- **Nach Rücklauf: LOGIC-CHECK** vor der Weitergabe — Soundcheck-Ende vor Technik-Ankunft?
  Catering-Zeit realistisch? Parkplatz für Tour-/Technikfahrzeug? Strom ausreichend?
  Auf-/Abbauzeiten passend zur Showtime? Danach an Technik, Veranstalter und Band verteilen.
- **Keine Gagen, Preise oder Konditionen** im Info Sheet.

## Offen

- [ ] Dirk hat evtl. eine gewachsene eigene Fassung (Ninox-Zeit) — falls ja, diese hier
      hinterlegen, sie hat Vorrang vor der neu gebauten Struktur.
