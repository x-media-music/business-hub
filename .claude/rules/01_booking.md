# Booking — Anfrage, Angebot, Vertrag, Event, Nachbereitung

Gilt für: Kundenanfragen, Angebote, Vertragsverhandlung, Vertragserstellung, Event-Vorbereitung, Nachbereitung

---

## GRUNDPRINZIP

- **OWNER-GATE vor JEDER Aktion nach außen** (Email, Angebot, Vertragsversand, Kalender-Eintrag ändern, Rechnung). Vorbereiten ist frei — Auslösen braucht das explizite JA von `Dirk Wöhrle`.
- Der Künstler/die Band ist unser Produkt, der Veranstalter/das Venue ist der Kunde.
- Nie Preise/Gagen ohne Freigabe kommunizieren.

### CRM-Status mitziehen — fester Workflow-Schritt (seit 13.08.2026)

Bei **jeder** Status-Änderung eines Booking-Vorgangs wird der Anfrage-Status im CRM sofort
mitgesetzt. Kein Vorgang bleibt verwaist.

1. Anfrage finden: `mcp__xmedia-crm__lies_anfragen` (Freitext, z. B. Name / Ort / Band)
2. Status setzen: `mcp__xmedia-crm__aktualisiere_anfrage_status`
   - Ohne `bestaetigt=true` gibt es nur eine Vorschau; erst der zweite Aufruf schreibt.
   - Vor dem Schreiben **kurze Bestätigung von Dirk** — ein CRM-Schreibvorgang ist OWNER-GATE-nah.
3. Im Abschlussbericht vermerken, z. B. „CRM-Status → Verloren".

**Status-Mapping (exakte DB-Schreibweise):**

| Hub-Ereignis | CRM-Status |
|---|---|
| Kunde sagt ab / Vorgang verloren | `Verloren` |
| Angebot raus | `Angebot versandt` |
| 1× / 2× nachgehakt | `Angebot versandt 1x nachgehakt` / `Angebot versandt 2x nachgehakt` |
| Mündliche Zusage | `Zusage mündlich` |
| Vertrag versandt | `Vertrag versandt` |
| Fix bestätigt | `Fix` |
| GEMA gemeldet | `GEMA gemeldet` |
| Storno / Archiv | `Storno` / `Archiv` |
| (weiter) | `NEU`, `Rückfrage` |

⚠️ **`Rückfrage` gibt es nur VOR dem Angebot** (Dirk, 27.09.2026). Fragt der Kunde nach einem versandten Angebot nach und wir passen das Angebot an, bleibt der Status auf `Angebot versandt` — nur das Angebot im CRM wird geändert (Anlass: Liggersdorf XE-2026-034).

Anlass: Absage Hofmeier/Löffingen (XM-2026-035) — Dirk hat den Status im CRM von Hand
gesetzt und gewünscht, dass der Hub das künftig mitmacht.
Herkunft und Langfassung: `module/booking/CRM_STATUS_SYNC.md`.

---

### Auslandsangebote: MwSt 0 %, Steuerhinweis nur im Anschreiben (seit 30.09.2026)

Angebote an Kunden im Ausland (FR, AT, CH, NL …) werden mit **MwSt-Satz 0 %** angelegt. Das PDF bekommt
**keinen** automatischen Steuer-Textbaustein. Der passende Hinweis (T.V.A./Reverse Charge, UID, MWST …) wird
**je Land individuell im Anschreiben** formuliert — der Hub schlägt ihn im Entwurf vor, Dirk gibt frei.
Dirk am 30.09.2026: *„einfach die Mehrwertsteuer auf null zu setzen und in der E-Mail-Anschrift das jeweils
individuell zu formulieren. Es kommt nicht so oft vor."* Muster Frankreich: Angebot XE-2026-035 (Hochfelden).

## BOOKING-WORKFLOW (Phasen)

### Phase 1: Anfrage + Angebot
1. **Kontakt prüfen/anlegen** — bestehende Akte suchen, sonst neu → OWNER-GATE
2. **Anfrage klären** — Event-Typ, Datum, Ort, Rahmen, welcher Künstler passt
3. **Angebot** (optional) — PDF/Word oder formelle Email → OWNER-GATE
4. **Verhandlung** — Notizen in die Akte, Kalender-Status: **RES** wenn reserviert

### Phase 2: Vertrag
5. **Zusage → Vertrag erstellen**
   - Vorlage aus `/Users/dirkwoehrle/Documents/Claude/Projects/business_hub_Dirk_STARTER/vorlagen/` verwenden
   - Dateiname-Schema: `[Künstler]-Vertrag-[Ort]-[Datum].docx/.pdf`
   - Mehrfach-Ablage: Word im Arbeitsordner, PDF im Versand-Ordner + Ansicht-Kopie
   - → OWNER-GATE
6. **Technik / Rider klären**
   - [ ] Backline (wir buchen)
   - [ ] Tourtechnik (wir buchen)
   - [ ] Externer Dienstleister (welcher?)
   - [ ] Veranstalter stellt
   - → passenden technischen Rider / Bühnenanweisung wählen
7. **Rider anhängen** (technische Anweisung / Bühnenplan)
8. **Email an Kunde** — Vertrag + Rider → „Bitte unterschrieben zurücksenden"
   - Email-Text IMMER erst `Dirk Wöhrle` zeigen
   - → OWNER-GATE

### Phase 3: Kalender + Doppelbuchungs-Schutz
9. **Kalender-Status auf TBA** (Vertrag gesendet)
   - **⚠️ DOPPELBUCHUNGS-SCHUTZ:** VOR Versand Kalender prüfen! Liegt für denselben Künstler am selben Datum schon ein Eintrag (RES/TBA/TBC)? → STOPP, nicht doppelt buchen!
   - Ab **TBA gilt: kein zweites Booking** für dieses Datum/diesen Künstler.
   - → OWNER-GATE

### Phase 4: Bestätigung
10. **Vertrag zurück** (unterschrieben) — ablegen, Status: **TBC** → OWNER-GATE
11. **Gegengezeichnet an Kunde** — finale Version per Email → OWNER-GATE

---

## ✅ ABSCHLUSS-DREISATZ: jeder gegengezeichnete Vertrag (seit 21.09.2026)

> 📌 **Bekräftigt 14.11.2026 (Dirk):** „CRM nachziehen" schließt die Ablage in der CRM-Akte IMMER ein — auch wenn Dirk nur „CRM nachziehen" sagt und auch in jeder Pilot-Nachzieh-Liste. Siehe `00_core.md` → „CRM NACHZIEHEN HEISST IMMER AUCH: VERTRAG IN DIE AKTE".

**Sobald ein gegengezeichneter Vertrag nach außen geht, sind DREI Dinge im selben Arbeitsgang
zu erledigen — nicht „bei Gelegenheit“, sondern bevor der Vorgang als erledigt gemeldet wird.**

Anlass: Dirk am 21.09.2026 — *„Bitte immer wenn du einen Vertrag gegengezeichnet nach außen
schickst, immer auch in der Akte ablegen. Wenn es mal zu Problemen kommt, muss ich immer
schnellen Zugriff auf unterschriebene Verträge haben. Dann natürlich auch immer schauen, ob
das CRM nachgezogen ist und ob der Kalendereintrag.“*

| # | Schritt | Wo / Wie |
|---|---|---|
| **1a** | **Ablage im Hub-Ordner** — beide Fassungen als PDF, **nach Schema benannt** | `module/booking/vertraege/` · Schema `[Künstler]-Vertrag-[Nr]-[Ort]-[JJJJ-MM-TT]_gegengezeichnet.pdf` bzw. `…-signiert-Veranstalter.pdf`; Bühnenanweisung/Rider daneben. Bei mehreren Dokumenten eigener Unterordner (z. B. `quint_erbenheim/`). |
| **1b** | **Ablage in der CRM-AKTE** — der Tab „📂 Akte“, den Dirk im Alltag öffnet | ⚠️ Bucket **`angebote-pdfs`**, Pfad **`<angebot_id>/<Datei>`** (Dokumente zum Angebot/Vertrag) bzw. `anfrage-<anfrage_id>/<Datei>` (Lead-Dokumente). Die Akte zeigt **beliebig viele** Dateien je Vorgang. Namensschema `<Vertrags-Nr>_Vertrag_signiert-Veranstalter.pdf` / `_gegengezeichnet.pdf` / `_Buehnenanweisung_signiert-Veranstalter.pdf`; **nur `A-Za-z0-9._-`**, das CRM ersetzt alles andere durch `_`. Zusätzlich `angebote.vertrag_pdf_url` auf die **gegengezeichnete** Fassung zeigen lassen (das ist der Ein-Klick-Button „Gespeichertes Vertrag-PDF öffnen“, er liegt im Bucket `crm-app/vertraege/`). Der Hub-Ordner allein reicht NICHT. |
| **2** | **CRM-Status nachziehen** | `mcp__xmedia-crm__lies_anfragen` → `aktualisiere_anfrage_status` auf **`Fix`**. Erst Vorschau, dann `bestaetigt=true`. |
| **3** | **Kalendereintrag prüfen** | Eintrag für Band + Datum muss auf **`F`** stehen (nicht A/M). Steht er anders oder fehlt er → korrigieren bzw. anlegen (OWNER-GATE). |

### 🔓 Die Versand-Freigabe schließt den Dreisatz ein (seit 23.09.2026)

**Gibt Dirk den Versand eines gegengezeichneten Vertrages frei, ist das zugleich die Freigabe für
alle drei Schritte.** Der Hub fragt sie **nicht mehr einzeln nach** — auch nicht für die
CRM-Schreibvorgänge (Status → `Fix`, Bucket-Upload, `vertrag_pdf_url`) und nicht für die
Kalenderkorrektur auf `F`.

Anlass: Dirk am 23.09.2026 — *„In der Zukunft brauchst du den Dreisatz nicht mehr explizit von mir
anfordern, sondern du kannst ihn als Freigabe für das Versenden eines Vertrages sehen."* Vorher
lief jeder Dreisatz als eigene Pilot-Freigabe (zuletzt #230 Leipzig), was den Vorgang künstlich
zweigeteilt hat.

- **Keine eigene Pilot-Freigabe mehr** für den Dreisatz. Er wird im selben Arbeitsgang ausgeführt
  und im Abschlussbericht als `Ablage ✅ · CRM → Fix ✅ · Kalender → F ✅` ausgewiesen.
- **Ausnahme — trotzdem fragen:** wenn der Befund vom Erwarteten abweicht. Etwa: die Anfrage steht
  auf einem unerwarteten Status (`Verloren`, `Storno`), der Kalendereintrag fehlt ganz oder gehört
  zu einer anderen Band / einem anderen Datum, es gibt mehrere in Frage kommende Angebote, oder im
  Bucket liegt bereits eine abweichende Fassung. Dann **nicht raten** — Rückfrage an Dirk.
- Der **Mailversand selbst** bleibt unverändert OWNER-GATE-pflichtig. Freigegeben wird der Versand;
  der Dreisatz hängt daran, nicht umgekehrt.

- ⚠️ **„Akte“ heißt CRM-Akte.** Wenn Dirk von der Akte spricht, meint er den Vorgang im CRM — nicht den
  Ordner `module/booking/vertraege/`. Der Hub-Ordner ist das Arbeitsarchiv, die CRM-Akte ist das, was er im
  Alltag öffnet. **Ein Vertrag, der nur im Hub-Ordner liegt, existiert für ihn nicht.**
  (Anlass: Dirk am 21.09.2026 — *„Mit ‚Akte‘ meine ich die Akte im CRM. dort sehe ich immer noch nichts!“*)
- ✅ **KORREKTUR 23.09.2026 — es gibt KEINE Strukturlücke.** Hier stand bis heute, das CRM habe „kein Feld für den
  unterschriebenen Rücklauf". Das ist **falsch** und hat zu einer Ablage am falschen Ort geführt. Richtig ist:
  der Tab **„📂 Akte"** (`UnifiedDokumenteTab`) führt **beliebig viele Dokumente** je Vorgang — Lead-Dokumente unter
  `anfrage-<id>/`, Angebots-/Vertragsdokumente unter `<angebot_id>/`, beides im Bucket **`angebote-pdfs`**. Kein
  Schema-Umbau nötig, kein Deploy. Die URL-Felder in `angebote` (`vertrag_pdf_url` …) sind nur **Schnellzugriffs-Buttons**
  in der Detailansicht, nicht die Akte.
  Anlass: Dirk am 23.09.2026 — *„Das ist nur ein Slot gibt's stimmt nicht … Es gibt viele Akten mit mehreren
  Verträgen, Bühnenanweisungen und auch Angeboten."* Zuvor waren die Leipzig-PDFs nach `crm-app/vertraege/` geladen
  worden; dort sieht Dirk sie nicht, weil die Akte diesen Bucket gar nicht liest.
- 🔎 **Prüfen statt annehmen:** ob eine Datei wirklich in der Akte liegt, beantwortet nur ein Storage-Listing auf
  `angebote-pdfs` mit dem Prefix des Vorgangs. Ein gesetztes `vertrag_pdf_url` ist **kein** Beleg dafür.
- ⚠️ **Der Dateiname ist Teil der Ablage, nicht Kosmetik.** Eine Datei, die zwar im richtigen Ordner liegt, aber `Vertrag_XM-2026-044_Oktoberfest_Wiesbaden.pdf` heißt, ist für Dirk **nicht auffindbar** — man sieht ihr nicht an, ob sie die blanke Versandfassung, der Rücklauf oder die gegengezeichnete Fassung ist. Ohne den Zusatz `_signiert-Veranstalter` bzw. `_gegengezeichnet` gilt Schritt 1 als **nicht erledigt**. (Anlass: Dirk am 21.09.2026 — *„ich sehe den unterschriebenen Vertrag NICHT in der Akte!“*; der Vertrag lag da, nur unter einem nichtssagenden Namen.)
- **Der Vorgang gilt erst dann als abgearbeitet, wenn alle drei Haken sitzen.** Im Abschlussbericht
  werden sie einzeln genannt: `Ablage ✅ · CRM → Fix ✅ · Kalender → F ✅`.
- Ist ein Schritt nicht ohne Dirk machbar (Datei-Bewegung, CRM-Schreibvorgang, Kalender ändern),
  wird er als **eigene Pilot-Freigabe** angelegt — nicht stillschweigend offengelassen.
- Gleiches gilt für den **Rücklauf** (Schritt 10): der vom Veranstalter unterschriebene Scan wird
  sofort aus der Mail gezogen und abgelegt, nicht nur im Postfach liegen gelassen. Genau daran sind
  2026 zwei Fehlnachfässe entstanden (Quint 20.09., Magstadt 21.09.) — ein Vertrag, der nur als
  Mailanhang existiert, ist für den Hub unsichtbar.

---

### Phase 5: Event-Vorbereitung
12. **Promo-Material** (ca. 12 Wochen vor Event) — Download-Link + Zugangsdaten → OWNER-GATE
13. **Info Sheet / Fragebogen raus** (ca. 8 Wochen vor Event)
    - Vorausgefüllter Fragebogen an den Veranstalter — er ergänzt nur die offenen Felder
    - Showtime-Zeiten leer lassen, außer sie stehen eindeutig in den Unterlagen
    - → OWNER-GATE
14. **Info Sheet zurück → LOGIC-CHECK** (Plausibilität vor Weitergabe):
    - Soundcheck-Ende VOR Technik-Ankunft? = FEHLER
    - Catering-Zeit realistisch?
    - Parkplatz für Tour-/Technikfahrzeug vorhanden?
    - Strom ausreichend / Anschluss vorhanden?
    - Auf-/Abbauzeiten passen zur Showtime?
    - → OWNER-GATE
15. **Info Sheet verteilen** — an Technik/Dienstleister, Veranstalter, Künstler → OWNER-GATE

### Phase 6: Abrechnung + Nachbereitung
16. **Rechnung** (ca. 5 Werktage vor Event) — Zahlung fällig vor dem Event → OWNER-GATE
17. **Nachbereitung** — Danke-Email + evtl. Lizenz-/Meldedaten (z. B. Musiknutzung) + Anfrage auf Wiederholung → OWNER-GATE

### Storno (jederzeit möglich)
1. Storno-Rechnung nötig? [JA/NEIN]
2. Kalender-Eintrag löschen
3. Notiz: Grund in die Akte
→ OWNER-GATE

---

## SCAN-WORKFLOW (unterschriebener Vertrag zurück)

`Dirk Wöhrle` druckt → unterschreibt → scannt → Datei liegt in Downloads:
1. Umbenennen (korrektes Dateiname-Schema)
2. Original-PDF ersetzen
3. Per Email an den Veranstalter senden → OWNER-GATE

---

## KALENDER-STATUS

| Status | Bedeutung | Mehrfach erlaubt? |
|--------|-----------|-------------------|
| RES | Reserviert (Interesse) | JA — ältester Interessent hat Priorität |
| TBA | Vertrag gesendet | NEIN — kein zweites Booking! |
| TBC | Bestätigt (unterschrieben) | NEIN |

**Kalender-Spaltenformat (Beispiel):**

| Betreff | Status | Land | PLZ | Ort | Location | Technik | Begin | Ende |
|---------|--------|------|-----|-----|----------|---------|-------|------|
| [Künstler] | TBA | DE | 88000 | [Ort] | [Venue] | x / TT | Fr 19:00 | Fr 23:30 |

- Technik: **x** = Backline, **TT** = Tourtechnik
- Der Buchungskalender enthält **ausschließlich echte Buchungen** (RES/TBA/TBC) — keine Reminder!

---

## RÜCKLAUF: SCAN ODER ORIGINAL — KEIN FOTO (seit 18.09.2026)

Beim Nachfassen nach einem unterschriebenen Vertrag wird **immer** formuliert:
**„als Scan per Mail oder im Original per Post"**. Ein abfotografierter Vertrag reicht Dirk
nicht (Lesbarkeit, Ablage, Beweiswert).

Anlass: Dirk am 18.09.2026 zur Nachfass-Welle — *„Ein Foto genügt mir nicht. Ich möchte einen
Scan oder den Originalvertrag."* Die Formulierung „ein Foto per Mail genügt" ist damit **tabu**.

---

## WIEDERVORLAGEN — Prinzip

- **Nach Vertragsversand:** Wiedervorlage ca. 2 Wochen → „Rücklauf prüfen"
- **Kontakt-Notiz** nach jedem Versand aktualisieren

### ⚠️ Wiedervorlagen NIE in den Buchungskalender!

Der Buchungskalender ist **nur** für echte Buchungen/Events. Reminder verwässern den Doppelbuchungs-Check.

- **Wiedervorlage selbst** → in die **Aufgaben-/Task-Liste** (mit Fälligkeitsdatum + Reminder, Kategorie „Wiedervorlage"). Leitsatz: *„die Akte auf Termin"*.
- **Inhalt** (Status, Kontakt, nächster Schritt) → in die **Akte** (Kontaktnotiz + Wissensbasis).
- **Niemals** Gagen/Preise in Kalendereinträge schreiben.
- Vor dem Aufräumen alter Reminder: Status in der Akte querprüfen (erledigt → löschen; offen → in Task + Akte überführen), vorher Backup ziehen.

---

## DEFAULTS (generisch — projektspezifisch füllen)

- **Standard-Technik-Ansprechpartner** (Tonmeister / Backliner): in den projekteigenen Defaults hinterlegen.
- **Standard-Spielzeit:** projektabhängig (z. B. 4,5 Stunden + Zugaben).
- **Showtime-Zeiten in Info Sheet / Fragebogen:** IMMER **leer lassen** — der Veranstalter trägt sie ein.
  - Ausnahme 1: `Dirk Wöhrle` gibt die Zeiten explizit vor
  - Ausnahme 2: Die Zeiten gehen eindeutig aus den Unterlagen hervor (Vertrag, Email, früheres Info Sheet, Flyer)
  - **Nicht aus dem Kalendereintrag übernehmen** — der Kalender enthält Zeitfenster (Aufbau bis Ende), nicht die reine Showtime!

---

## EMAIL-TEMPLATES

Templates liegen als Dateien in `/Users/dirkwoehrle/Documents/Claude/Projects/business_hub_Dirk_STARTER/vorlagen/email/` (DU- + SIE-Varianten):

| Anlass | Datei |
|--------|-------|
| Vertrag + Rider senden | `vertrag_senden.md` |
| Promo-Material (12 Wo.) | `promo_material.md` |
| Info Sheet / Fragebogen (8 Wo.) | `info_sheet.md` |
| Nachbereitung | `nachbereitung.md` |

→ Bei Bedarf Template-Datei lesen, Platzhalter ersetzen, DU/SIE passend wählen.
