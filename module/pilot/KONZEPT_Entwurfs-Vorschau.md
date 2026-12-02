# Konzept: Entwurfs-Vorschau direkt im Pilot

**Anlass:** Dirk am 21.09.2026 — *„Wenn du eine E-Mail entwirfst … ist es für mich sehr
umständlich erst einmal den Entwurf zu suchen und dann eventuell korrigieren und freigeben.
Gibt es eine Möglichkeit eine Entwurfs-Datei direkt im Piloten anzuzeigen?"*

**Antwort: ja, und es ist wenig Arbeit.** Die halbe Infrastruktur steht schon.

---

## Was heute schon da ist

| Baustein | Stand |
|---|---|
| Storage-Bucket `pilot-anhaenge` | ✅ existiert, Dirk lädt dort per „📎 Anhang + Text" hoch |
| Tabelle `pilot_anhaenge` | ✅ `aufgabe_id · pfad · dateiname · mime · groesse · hochgeladen_von · gelesen_am` |
| Upload aus der App | ✅ `hochladen()` in `index.html` |
| **Anzeige der Anhänge in der Karte** | ❌ **fehlt komplett** — hochgeladene Dateien werden nirgends gerendert, nur beim Löschen mit entfernt (`loeschen()`, Zeile ~506) |
| **Upload aus dem Hub heraus** | ❌ fehlt — `pilot.py` kann keine Datei anhängen |

Genau diese zwei Lücken sind der ganze Schmerz.

---

## Stufe 1 — Vorschau (klein, sofort nützlich)

### A) `scripts/pilot.py` bekommt `--entwurf`

    python3 scripts/pilot.py neu --titel "…" --kat freigabe --ball dirk \
        --entwurf module/entwuerfe/2026-09-21_glaesser_grossmaischeid_nachfass.html \
        --betreff "Angebot XE-2026-031 — …" --an "tglaesser18@gmail.com"

Lädt die Datei nach `pilot-anhaenge/<aufgabe_id>/<dateiname>` und legt eine
`pilot_anhaenge`-Zeile an mit `hochgeladen_von='claude'`. Empfänger und Betreff kommen
zusätzlich in `beschreibung`, damit sie ohne Klick sichtbar sind.
Gleiches Flag für `pilot.py verlauf`, wenn ein Entwurf nachgereicht oder ersetzt wird.

### B) `module/pilot/index.html` rendert Anhänge in der Karte

In `karte()` nach dem Verlauf-Block einfügen — Anhänge werden wie `VERL` einmal pro
`laden()` gesammelt (ein Query auf `pilot_anhaenge` über alle sichtbaren Aufgaben):

| MIME | Darstellung |
|---|---|
| `text/html` | **`<iframe sandbox srcdoc="…">`** — der Mailentwurf erscheint gerendert direkt in der Karte, ausklappbar, Höhe ca. 320 px mit „größer" -Schalter. `sandbox` ohne `allow-scripts`. |
| `application/pdf` | `<embed type="application/pdf">` (Desktop) bzw. Download-Link (iOS zeigt PDFs im iframe nicht zuverlässig) |
| `image/*` | `<img>` mit Lightbox-Klick |
| sonst | Dateiname + Download-Link |

Signierte URL über `sb.storage.from("pilot-anhaenge").createSignedUrl(pfad, 3600)` —
der Bucket bleibt privat.

**Ergebnis:** Aufgabe aufklappen → Mail steht da, fertig formatiert, mit Empfänger und
Betreff darüber. Kein Suchen im Dateisystem mehr, kein Wechsel in den Chat.

---

## Stufe 2 — Korrigieren im Pilot (der eigentliche Zeitgewinn)

Knopf **„✏️ Text ändern"** am Entwurf: der iframe wird gegen ein `contenteditable`-Feld
getauscht, Dirk korrigiert direkt, „Speichern" legt die geänderte Fassung als **neuen**
Anhang ab (`…_v2.html`, alte Fassung bleibt liegen) und schreibt automatisch einen
Verlaufseintrag *„Entwurf von Dirk geändert"*.

⚠️ **Gate-Hash-Disziplin:** Der im Gate-Block gezeigte MD5 gilt dann nicht mehr. Regel für
den Hub: Liegt zu einer `freigabe`-Aufgabe eine Datei mit Suffix `_vN`, wird **vor dem
Versand neu gehasht**, der neue Hash in den Verlauf geschrieben und die geänderte Fassung
gesendet — niemals die alte. Das ist kein Verlust an Sicherheit, sondern gewinnt sogar:
Dirks Korrektur ist dann beweisbar die gesendete Fassung.

Optional Stufe 2b: Knopf **„Freigeben & senden"** direkt am Entwurf — setzt Status auf
erledigt und schreibt `freigabe_erteilt_am`. Der Hub sendet beim nächsten Lauf (max. 60 Min.
Verzögerung durch den Wächter-Takt). Ein echter Sofortversand bräuchte eine Edge Function;
das wäre Stufe 3 und ist bewusst **nicht** Teil dieses Vorschlags — OWNER-GATE und
Doppelversand-Schutz laufen heute über den Hub und sollen dort bleiben.

---

## Aufwand / Risiko

- Stufe 1: ein Query + ein Render-Block in `index.html`, ein Flag in `pilot.py`. Keine
  Schema-Änderung, keine Migration. Halber Tag.
- Stufe 2: contenteditable + Versionierung + eine Regelzeile in `00_core.md`. Ein Tag.
- Risiko gering: Bucket und Tabelle bestehen, der Deploy ist ein Zip auf `pilot.xmedia24.com`.
  Vor dem Deploy Backup von `index.html` (wie `index_BACKUP_vor_*` schon üblich).

---

## Zuständigkeit

**Pilot *bauen* gehört ins Projekt „Pilot & Buchhaltung"** (`_dach/CLAUDE.md`), nicht in den
operativen Hub. Dieses Konzept ist die Auftragsbeschreibung für dort.
Betroffen: `module/pilot/index.html`, `scripts/pilot.py`, ggf. `.claude/rules/00_core.md`
(Gate-Hash-Regel für geänderte Entwürfe).
