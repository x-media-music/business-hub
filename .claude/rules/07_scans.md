# 07_scans.md — Papierpost & Scans

> Gilt ab 11.09.2026. Auslöser: Dirk hat das Scan-Archiv `~/Documents/SCAN 2026`
> aufgebaut und will, dass das Morgen-Briefing es täglich mitführt.

**Schlüsselwörter:** Scan, Papierpost, Briefpost, Eingangsordner, SCAN 2026, Bescheid,
Beleg auf Papier

---

## 1. Wo was liegt

| Was | Pfad |
|---|---|
| Archiv | `~/Documents/SCAN 2026` |
| Eingang (Dirk scannt hierhin) | `~/Documents/SCAN 2026/_Eingang` |
| Ablagesystem (Firmen, Kategorien, Namensschema) | `SCAN 2026/_ABLAGE-SYSTEM.md` |
| Protokoll alt→neu | `SCAN 2026/_Umbenennungs-Protokoll.csv` |
| Prüfsummen-Index (Dublettenerkennung) | `SCAN 2026/_index.json` |
| Skript | `scripts/scan_inbox.py` |

Die Scanner-PDFs tragen eine OCR-Textebene — `pdftotext` genügt, kein OCR nötig.

---

## 2. Ablauf im Morgen-Briefing (Schritt „Scan-Eingang")

1. `python3 scripts/scan_inbox.py --index` — Index auffrischen.
2. `python3 scripts/scan_inbox.py --list` — neue PDFs mit Text und Dublettenhinweis.
   **Eingang leer → ein Satz im Briefing, fertig.** Nicht künstlich Arbeit erzeugen.
3. Je PDF bestimmen: **Firma · Kategorie · Datum · Absender · Dokumenttyp · Betrag ·
   Aktenzeichen**. Firmenzuordnung notfalls über das Kfz-Kennzeichen
   (Tabelle in `_ABLAGE-SYSTEM.md`).
4. Einsortieren: `python3 scripts/scan_inbox.py --move "<Datei>" "<Firma>/<Kategorie>/<Name>.pdf"`
   Das Skript prüft Firma und Kategorie, entschärft Umlaute, überschreibt nie und
   schreibt ins Protokoll. Vorher mit `--probe` gegenlesen, wenn du unsicher bist.
5. `python3 scripts/scan_inbox.py --pruefen` — Abschlusskontrolle.
6. Im Briefing melden: wie viele einsortiert, was davon relevant ist (Abschnitt 4).

### Sonderfälle

| Fall | Ziel |
|---|---|
| identisch schon im Archiv (Skript meldet es) | `98 Duplikate/…_ZWEITSCAN.pdf` |
| Absender/Zweck nicht erkennbar, leere Seite | `99 Zur Klaerung/` + im Briefing nennen |
| reine Werbung | `Werbung/` |
| Gesundheit (nur Dirk privat) | `Privat/14 Gesundheit/` |
| **private Rechnung / Zahlungsaufforderung, noch zu zahlen** | `Privat/16 Offene Rechnungen/` (Details 4.4) |

---

## 3. Datei-Bewegung: enge Ausnahme vom OWNER-GATE

`scan_inbox.py --move` darf **autonom und unbeaufsichtigt** umbenennen und einsortieren,
auch im Morgen-Briefing, **ohne OWNER-GATE**. Begründung: Dirks ausdrückliche Anweisung
vom 11.09.2026. Die Ausnahme ist eng:

- Bewegt wird **ausschließlich innerhalb** von `SCAN 2026`. Nichts verlässt das Archiv.
- **Nie überschreiben** — bei Namensgleichheit hängt das Skript „(1)" an.
- **Nie löschen.** Auch Duplikate werden nur verschoben, nie entfernt.
- Jede Bewegung landet im Protokoll.
- Jede andere Datei-Bewegung außerhalb dieses Skripts bleibt OWNER-GATE-pflichtig.

---

## 4. Routing: was passiert danach mit dem Inhalt?

### 4.0 Was ist ein Beleg? (Korrektur 11.09.2026)

Nicht am Briefkopf entscheiden, sondern am Inhalt. **Beleg ist jedes Dokument mit einer
Geldbewegung** — auch dann, wenn es „Kontoauszug", „Abrechnung", „Gutschrift" oder
„Vergütungsabrechnung" heißt und nicht „Rechnung".

| Sieht harmlos aus | ist aber ein Beleg, weil |
|---|---|
| GEMA-Kontoauszug | enthält Tantiemengutschrift **und** eine Belastung (RG-Nummer); die Auszahlung landet auf dem Bankkonto → Box **Bank** |
| Radeberger-Vergütungsabrechnung | Geldeingang aus dem Sponsoring |
| Kreditkartenabrechnung | Sammelbeleg der Monatsumsätze → Box **Kreditkarte Master** |
| Kontoauszug der Bank | Box **Bank** |
| Quittung, Kassenbon, Parkbeleg | Kleinbetrag ist trotzdem Beleg |

**Faustregel:** Steht ein Betrag drauf, der auf ein Konto geht oder von einem abgeht,
ist es ein Beleg. Nur-Information (Bescheid ohne Zahlung, Fragebogen, Werbung,
Einladung, Rückruf) ist keiner.

Anlass der Korrektur: Ich hatte am 11.09.2026 den GEMA-Kontoauszug 2026/4 als
„kein Beleg" nach `12 Sonstiges` gelegt, weil die früheren dort lagen. Dirk hat
korrigiert — die Ablage der Vergangenheit ist kein Beweis für die richtige Einordnung.

### 4.1 Rechnungen und Belege → **laufen mit in die Buchhaltungs-App** (geändert 17.09.2026)

**Neuzugänge im Scan-Eingang mit Beleg-Charakter gehen automatisch in die App**, genauso wie
Mail-Belege. Kein Zwischenschritt über eine Nachfrage im Chat mehr.

Anlass (Dirk, 17.09.2026): *„Es müssten eigentlich alle in die Buchhaltung App. […] Da viele
Papierrechnungen eingescannt werden und mit in den Buchhaltungslauf sollten."*

⚠️ **Wichtig zu wissen: `bh_ingest.py` sieht den Scan-Ordner NICHT.** Seine Quellenschleife ist
`for box in ["rechnung","info","rechnung_event","info_event"]` — vier Postfächer per IMAP, sonst
nichts. Ein Papierbeleg kommt NIE von allein in die App, egal wie oft der `buchhaltung-check`
läuft. Die Übergabe macht ausschließlich `scan_to_buchhaltung.py`, und die stößt der Hub beim
Einsortieren an.

**Ablauf je neuem Beleg — direkt nach dem `--move`:**

    python3 scripts/scan_to_buchhaltung.py --pdf "<Pfad im Archiv>" --firma music|event \
        --box bank|rechnungseingang|kreditkarte_master|kasse|rechnungsausgang \
        --typ sonstige --absender "…" --rgnr "…" --datum JJJJ-MM-TT --betrag 00.00 \
        --notiz "PAPIERSCAN. …" --probe

Erst `--probe`, dann ohne. Das Script lädt das PDF in den Bucket `belege` und legt eine
`bh_belege`-Zeile mit `status='warte_bestaetigung'` an → erscheint in der App unter „Offen".
**Es versendet nichts.** DATEV/Dropbox passiert erst nach Dirks Freigabe in der App —
die App-Freigabe IST das OWNER-GATE.

Die Felder liegen ohnehin vor: beim Einsortieren wurden Firma, Absender, Datum, Betrag und
Aktenzeichen bereits bestimmt. Die Übergabe ist ein Zusatzschritt ohne Mehraufwand.

**Dublettenschutz — der eigentliche Grund der alten Handbremse:**
`scan_to_buchhaltung.py` dedupt über **`pdf_hash` UND Rechnungsnummer**. Ein Papierscan hat einen
anderen `pdf_hash` als das Mail-PDF derselben Rechnung, die **Rechnungsnummer greift aber**.
Problematisch sind nur Dokumente **ohne Rechnungsnummer** — Mahnungen und Bescheide haben oft nur
ein Aktenzeichen oder Buchungszeichen. Dann gilt:

- Aktenzeichen/Buchungszeichen als `--rgnr` eintragen (besser als nichts),
- und in `--notiz` ausdrücklich `PAPIERSCAN … bitte auf Doppel zu einem Mail-Beleg prüfen`
  schreiben, damit Dirk es beim Freigeben in der App sieht.

**Immer mit `PAPIERSCAN.` beginnen** — daran erkennt Dirk in der App sofort die Herkunft.

**Was NICHT übergeben wird:**
- **Der Altbestand vom 11.09.2026** in `x-media music` und `x-media event` — Dirk sichtet ihn
  selbst, nicht ungefragt anfassen. Nur Neuzugänge laufen mit.
- Dokumente **ohne Geldbewegung** (Bescheid ohne Zahlung, Fragebogen, Werbung, Einladung) —
  siehe 4.0, die sind keine Belege.
- Alles aus `Privat/`, `Virtigo Publishing`, `x-media publishing` und `Werbung`.

**Mehrere PDFs zu einem Beleg** (Kassenbon + Rechnung, UTA-Aufschlüsselungen): erst einzeln
einsortieren, dann mit `qpdf --empty --pages A B -- OUT` zusammenführen — **Rechnung zuerst**.
Das zusammengeführte PDF nach `module/buchhaltung/scan_merge/` und von dort in die App; die
Originale bleiben im Archiv.

**Zahlweg: Dirks Angabe schlägt den Beleg.** Steht auf dem Papier „Mastercard", heißt das nicht
Box *Kreditkarte Master* — eine **Debit Mastercard ist eine EC-/Debitkarte → Box Bank**. Sagt Dirk
„EC", gilt das, auch wenn die Rechnung „Per Kreditkarte" schreibt (Fall Rothaus AR1702897,
14.09.2026). Die Diskrepanz in die `notizen` schreiben.

⚠️ **Achtung bei `--ust`:** Der Parameter landet im Feld `ust_satz` — dort gehört der **Satz** hin
(`--ust 19`), nicht der USt-Betrag.

**Das Script läuft auch aus der Cowork-Sandbox** (bestätigt 14.09. und erneut 17.09.2026 mit fünf
Belegen). Schlägt die Verbindung doch einmal fehl, den fertigen Befehl in den Bericht schreiben,
damit Dirk ihn am Mac ausführen kann.

**Im Bericht** trotzdem auflisten (Absender · Datum · Betrag · Firma · Box) mit dem Hinweis, dass
sie in der App unter „Offen" auf seine Freigabe warten.

### 4.2 x-media music / x-media event, kein Beleg → **in den Hub aufnehmen**

Bescheide, Fristen, Verträge, Behördenpost, Versicherungssachen:

1. **Aufgabe** in `Aufgaben/*.md` anlegen (Regeln: `.claude/rules/04_aufgaben_fristen.md`)
   — mit Fälligkeit, Priorität und dem Dateinamen der PDF als Fundstelle.
2. **Im Briefing melden** — ein bis zwei Sätze, auch wenn keine Aufgabe daraus wird.
3. **Wissensbasis** ergänzen, wenn es einen bekannten Vorgang oder Partner betrifft
   (AXA, GEMA, Rothaus, Radio L12 …): ein Absatz in der passenden Akte unter `wissensbasis/`.
4. **Entwurf** in `module/entwuerfe/` vorbereiten, wenn eine Antwort nötig ist
   (Fragebogen, Widerspruch, Rückfrage) — **niemals senden**, OWNER-GATE gilt unverändert.

Woran man Handlungsbedarf erkennt: eine genannte Frist · „Zwangsgeld", „Vollstreckung",
„Ordnungsgeld", „Untersagung" · ein beigefügter Fragebogen oder Meldebogen · eine
Vertragsänderung oder Kündigung · eine Rechtsbehelfsbelehrung.

### 4.3 Privat (außer 16/17), Virtigo Publishing, x-media publishing, Werbung → **nur ablegen**

Wird umbenannt und einsortiert, sonst nichts. Keine Aufgabe, keine Akte, kein Entwurf,
keine Erwähnung im Briefing außer in der Stückzahl. Ausnahme: etwas ist erkennbar
existenziell (Vollstreckung, Gerichtstermin, Kündigung) — dann ein Satz im Briefing,
mehr nicht.

### 4.4 Private offene Rechnungen → **Ordner 16 + Überwachung** (seit 24.09.2026)

Auftrag Dirk, 24.09.2026: private Rechnungen von Dirk Wöhrle sollen in einem eigenen Ordner
abgelegt und **überwacht** werden, mit Liste auf Anforderung; bezahlte in einen zweiten Ordner.

| Was | Wo |
|---|---|
| noch zu zahlen | `SCAN 2026/Privat/16 Offene Rechnungen/` |
| bezahlt | `SCAN 2026/Privat/17 Bezahlte Rechnungen/` |
| Register (Frist, Betrag, Status, Notiz) | `SCAN 2026/Privat/_Rechnungsregister.csv` |
| Werkzeug | `scripts/privat_rechnungen.py` |

**Einsortieren:** Ein privater Scan mit Zahlungsaufforderung an Dirk persönlich (Rechnung,
Mahnung, Beitragsrückstand, Inkasso-Forderung) geht per `scan_inbox.py --move` nach
`Privat/16 Offene Rechnungen/` statt in die Themenkategorie. Danach sofort
`python3 scripts/privat_rechnungen.py` laufen lassen — das nimmt die Datei ins Register auf und
liest die Frist aus dem PDF. Findet es keine Frist (`⚪ Frist ?`), das PDF lesen und mit
`--faellig "<Datei>" JJJJ-MM-TT` nachtragen.

**Liste auf Anforderung** („offene Privatrechnungen", „was muss ich privat zahlen"):
`python3 scripts/privat_rechnungen.py` → Tabelle im Chat zeigen (Ampel · Betrag · Absender · Datei).

**Bezahlt:** Nur auf Dirks Ansage („ist bezahlt") →
`python3 scripts/privat_rechnungen.py --bezahlt "<Datei>" --am JJJJ-MM-TT`.
Nie selbst schließen, nur weil Zeit vergangen ist.

**Grenzen:** Keine Zahlung, keine Mail, keine Übergabe an die Buchhaltungs-App/DATEV (privat,
nicht Firma). Register und PDFs bleiben im Scan-Archiv, **nicht** im Git-Repo. Keine Beträge
oder Absender in Gedächtnis oder Wissensbasis. Im Briefing nur, wenn Dirk das festlegt
(Stand 24.09.2026: Liste nur auf Anforderung).

---

## 5. Was nie passiert

- **Kein Beleg ohne Dirks Freigabe an DATEV oder Dropbox.** (Seit 17.09.2026 dürfen Neuzugänge
  mit Beleg-Charakter autonom ins **Dashboard** gestellt werden — Status `warte_bestaetigung`,
  siehe 4.1. Das ist nur die Vorbereitung; die Auslieferung bleibt an Dirks App-Freigabe gebunden.)
- Keine Zahlung, keine Mail nach außen — auch nicht bei „Vollstreckung angekündigt".
- Kein Löschen im Archiv, auch keine Duplikate.
- Keine Gesundheits-, Religions- oder Finanzdetails aus `Privat/` in Briefing,
  Aufgaben, Wissensbasis oder Gedächtnis. Der Ordner wird befüllt, nicht ausgewertet —
  **Ausnahme:** `16 Offene Rechnungen` / `17 Bezahlte Rechnungen` werden auf Dirks Auftrag überwacht (4.4).
