# Buchhaltung / Belege — Eingangsrechnungen, Belege, DATEV

Gilt für: Eingangsrechnungen (Musiker, Geschäftspartner, technische Dienstleister),
laufende/wiederkehrende Rechnungen, Belege sammeln (Amazon, Facebook, sonstige
Portale), Belegsortierung, Überweisungs-Vorbereitung, Übergabe an DATEV.

> ⭐ **Dirks größter Zeitfresser.** Erstes echtes Projekt nach dem Onboarding.

---

## GRUNDPRINZIP

- **OWNER-GATE vor JEDER Außenwirkung:** Beleg an DATEV weiterleiten, Datei
  verschieben, Überweisung auslösen. **Vorbereiten/Sortieren ist frei —
  Auslösen braucht Dirks JA.**
- **NIE eine Überweisung selbst auslösen** (Absolute Regel 4). Ich bereite nur
  die Übersicht vor (Empfänger, IBAN, Betrag, Zweck, Fälligkeit).

---

## ⚠️ DARLEHENS-CHECK VOR JEDER ZAHLUNGSVORBEREITUNG (seit 31.08.2026)

Bei **jeder** Eingangsrechnung eines Darlehensnehmers gilt: **erst Darlehen prüfen, dann
den Zahlbetrag nennen.** Sonst wird der volle Rechnungsbetrag überwiesen und die Tilgung
geht verloren.

**Aktive Darlehensnehmer:** Janis Herb (`module/darlehen/README.md` führt die Liste)

Ablauf:

1. Rechnungssteller steht in `module/darlehen/` → Stand ziehen:
   `python3 scripts/darlehen.py <slug> --status`
2. Rechnungstext auf einen **Tilgungshinweis** prüfen („bitte X € als Tilgung abziehen").
   Janis Herb meldet Tilgungen ausschließlich so — er tilgt unregelmäßig, wenn er kann.
3. In der Zahlungs-Aufgabe **beide Beträge** nennen: Rechnungsbetrag, Tilgung, tatsächlich
   zu überweisender Restbetrag.
4. **Der Beleg selbst geht in voller Höhe an DATEV/Dropbox** — die Tilgung verändert die
   Rechnung nicht, nur die Zahlung.
5. **Nach der Überweisung** die Tilgung buchen (Buchungsdatum = Zahltag, nicht Rechnungsdatum):
   `python3 scripts/darlehen.py <slug> --buchen --datum … --vorgang TILGUNG --betrag … --beleg …`
6. Zum Jahreswechsel: `--pdf --stichtag 31.12.JJJJ` für die Steuerberatung.

Details, Rechenweg und Jahresabschluss-Pflichten: `module/darlehen/README.md`

---

## EINGANG — zentrale Rechnungs-Mailadresse

- **rechnung@xmedia24.com** — hier laufen die **Musikerrechnungen** und die
  Rechnungen der **Geschäftspartner** auf.
- Dirk leitet die Rechnungen per **DATEV Upload** weiter — entweder über die
  **DATEV-App** oder per **E-Mail-Link** an die passende DATEV-Uploadmail.

---

## DATEV UPLOADMAIL-ADRESSEN — x-media music GmbH

| Kategorie | Uploadmail-Adresse |
|---|---|
| **Bank 405070673** | `06aa928a-7817-4bcf-a4ef-c2185efe6c35@uploadmail.datev.de` |
| **Rechnungseingang** | `5cc1bdc1-f56a-4718-b6da-325b7939246d@uploadmail.datev.de` |
| **Kreditkarte Master** | `abd46470-258e-4ebd-92d2-4c18b26fe595@uploadmail.datev.de` |
| **Kasse** | `868708a5-cb99-4ab3-ae70-0c71199e0f8a@uploadmail.datev.de` |
| **Rechnungsausgang** | `9616a328-2fcb-4f57-8df0-768c803106c7@uploadmail.datev.de` |

> **⚠️ Adress-Update 03.08.2026:** DATEV hatte einen internen Fehler; die Uploadmail-Adressen für **Rechnungseingang, Kreditkarte Master, Kasse und Rechnungsausgang** wurden neu vergeben (von Dirk bestätigt + mit den DATEV-Zieladress-Mails gegengeprüft). **Bank** (`06aa928a-…`) ist unverändert. Alte Adressen (b967094d / 7dd27b65 / 1dca708b / 00c798b5) NICHT mehr verwenden.


---

## ROUTING-LOGIK (final)

Belege gehen **nach Zahlweg** an die passende Box:

| Belegart / Zahlweg | Ziel-Uploadmail |
|---|---|
| Offene Musiker-/Dienstleister-/Geschäftspartner-Rechnung (noch **zu bezahlen**) | **Rechnungseingang** |
| Wiederkehrend, per **Lastschrift vom Bankkonto** abgebucht | **Bank** |
| Per **Mastercard** abgebucht | **Kreditkarte Master** |
| Barbeleg | **Kasse** |
| Eigene Ausgangsrechnung | **Rechnungsausgang** |

---

## LERNENDE ZUORDNUNG (Absender → Box)

Der Hub merkt sich pro Rechnungssteller, wohin der Beleg gehört, damit Dirk
nicht jedes Mal neu entscheiden muss.

- **Datei:** `module/buchhaltung/datev_routing.csv`
  (Spalten: `Rechnungssteller;Zahlweg;Zielbox;Notiz`, Semikolon/UTF-8)
- **Ablauf:**
  1. Neuer Beleg → Rechnungssteller in `datev_routing.csv` nachschlagen.
  2. **Bekannt** → Ziel-Box steht fest, direkt in den Gate-Block (Vorschlag) übernehmen.
  3. **Unbekannt** → Dirk **einmalig** fragen: „Welche Box?" → Antwort sofort in
     die CSV schreiben (lernen). Ab dann automatisch.
- Der eigentliche DATEV-Versand bleibt **immer hinter dem OWNER-GATE**.
- Ändert sich ein Zahlweg (z. B. Anbieter wechselt von Bank auf Karte), Eintrag
  in der CSV aktualisieren.

---

## SONDERFÄLLE / MEHRERE PDFs PRO BELEG

- **UTA Edenred (Tankkarte):** Die Mail enthält **immer 3 PDFs**, alle werden
  für die Buchhaltung gebraucht (Fahrzeug-Aufschlüsselung). → **Zu EINEM PDF
  zusammenführen** (Rechnung zuerst, dann Aufschlüsselungen), sauber benennen
  (`UTA_Tankkarte_JJJJ-MM.pdf`), Originale behalten, das zusammengeführte PDF an
  Box **Bank** weiterleiten (Lastschrift).
- Allgemein: Gehören mehrere PDFs zu **einem** Beleg → zu einem PDF zusammenführen,
  bevor an DATEV weitergeleitet wird (ein Beleg = ein Dokument).

---

## WORKFLOW

1. **Eingang erfassen** — Rechnung liegt in rechnung@xmedia24.com (oder Scan/Download).
2. **Klassifizieren** — Rechnungssteller in `datev_routing.csv` prüfen → Ziel-Box.
   Offene Zahlung (Rechnungseingang) oder bereits per Lastschrift/Karte bezahlt?
3. **Prüfen** — Betrag, Rechnungssteller, Leistungszeitraum, USt korrekt?
4. **Weiterleiten an DATEV** — an die passende Uploadmail (App oder E-Mail-Link)
   → OWNER-GATE.
5. **Überweisung vorbereiten** (nur offene Posten) — Übersicht Empfänger/IBAN/
   Betrag/Zweck/Fälligkeit → OWNER-GATE, Dirk zahlt selbst.
6. **Zahlung überwachen** — offene Posten als datierte Aufgabe (Wenn-Dann-Pflicht).

---

## x-media event GmbH — Belegweg über Dropbox

Andere Firma, **anderer Weg**: KEINE DATEV-Uploadmail. Belege werden in
**Dropbox-Ordner** einsortiert, auf die der **Steuerberater direkt zugreift**.
Kein Mailversand → Beleg wird **in den passenden Ordner kopiert/verschoben**
(Ablegen/Verschieben = OWNER-GATE).

**Basis-Pfad:** `…/Dropbox/x-media EVENT GmbH/XE Buchhaltung/`
(im Hub angebunden; Routing-Tabelle: `module/buchhaltung/event_routing.csv`)

| Belegart / Zahlweg | Ziel-Ordner |
|---|---|
| Offene Eingangsrechnung (zu zahlen) | `XE offene Eingangsrechnungen` |
| Bezahlte Eingangsrechnung (Überweisung/Lastschrift) | `XE bezahlte Eingangsrechnungen` |
| Bezahlt per Mastercard | `XE bezahlte Eingangsrechnungen/Master` |
| Barbeleg / Kasse | `XE Kassenbelege` |
| Eigene Ausgangsrechnung | `XE offene Ausgangsrechnugnen` (sic — Ordnername mit Tippfehler) |

- **Nach Zahlung:** offene ER von `XE offene Eingangsrechnungen` → `XE bezahlte
  Eingangsrechnungen` verschieben (event-basiert, nach Überweisung).
- **Mail-Eingang event:** sobald `rechnung@xmedia-event.de` / `info@xmedia-event.de`
  bei Strato existieren, in `mail.env` einbinden → dann laufen event-Belege
  automatisch ein (Firma über Empfängeradresse). Bis dahin kommen event-Rechnungen
  über info@ oder werden direkt übergeben.

---

## BELEGE AUS PORTALEN HOLEN (Amazon, Facebook & Co.)

Wiederkehrender Schmerzpunkt: bei Portalen einloggen und Belege herunterladen.

- Ablauf beim ersten Durchgang festlegen (welche Portale, Zeiträume, Zielordner).
- Login/Downloads über Browser-Tools — **Zugangsdaten gibt Dirk aktiv ein**,
  ich speichere keine Passwörter im Hub.

---

## BEWIRTUNGSBELEGE (iPhone-Scan + Zusatzblatt)

Dirk erfasst Bewirtungsbelege unterwegs per iPhone-Kurzbefehl „Bewirtungsbeleg":
Beleg scannen → Angaben diktieren → Mail an **rechnung@**.

**Firma über die Empfängeradresse** (nicht über den Betreff):
- **music** → `rechnung@xmedia24.com` → DATEV
- **event** → `rechnung@xmedia-event.de` → Dropbox *(Postfach noch einzurichten)*

**Betreff:** nur der **Zahlweg** nötig — `bar` oder `EC` (Wortlaut flexibel, z. B.
„Bewirtungsbeleg Bar"). **Der Zahlweg im Betreff ist MASSGEBLICH** — NICHT die
Kartenzeile auf dem Beleg (Dirk zahlt evtl. privat und entnimmt das Geld aus der
Kasse → dann zählt „bar"/Kasse). Nicht gegen den Beleg gegenprüfen.

**Auslesen:** Ort/Datum/Beleg-Summe kommen aus dem Beleg-PDF; Teilnehmer, Anlass
und der maßgebliche Betrag (inkl. Trinkgeld) aus dem Mailtext (auch `inline`-Teil
beachten!).

**Body-Konvention** (der Kurzbefehl schreibt beschriftete Zeilen):
```
Ort: <Gaststätte, Ort>
Datum: <TT.MM.JJJJ>        (fehlt → Mail-Datum)
Betrag: <z. B. 84,50>
Teilnehmer: <Name (Firma); Name (Firma)>
Anlass: <konkreter Anlass>
```

### Ablauf im Hub — über die Buchhaltungs-App (seit 11.09.2026)

**Bewirtungsbelege laufen wie jeder andere Beleg durch die App, nicht per Direktversand
an DATEV.** Dirks Anweisung vom 11.09.2026: *„Bitte Bewirtungsbelege in Zukunft über die
Buchhaltung App ziehen — dann kann ich da noch Veränderungen vornehmen und du brauchst
nicht zu viel zurückfragen."*

1. `bh_ingest.py` erkennt die Mail am Betreff (`bewirtung`) in rechnung@ / info@.
2. Der Hub zieht die Angaben aus dem **Mailtext** (führend) und dem Beleg-PDF (Rückfall für
   Datum, Betrag, Rechnungsnummer), baut das **Zusatzblatt** (§ 4 Abs. 5 EStG) und merged
   es mit dem Scan zu **einem PDF**.
3. Der Beleg landet in `bh_belege` mit `typ='bewirtung'`, `status='warte_bestaetigung'`
   → in der App unter **„Wartend"**. Die Zielbox ist aus dem Zahlweg vorbelegt:
   **bar → Kasse**, **EC → Bank** (music) bzw. die entsprechenden Dropbox-Ordner (event).
4. **Dirk korrigiert in der App** (Firma, Box, Betrag) und gibt frei oder lehnt ab.
5. `bh_send.py` liefert nach der Freigabe aus — music an die Uploadmail, event nach Dropbox.
   Die App-Freigabe **ist** das OWNER-GATE, kein zusätzliches Chat-Gate.

**Nicht mehr nachfragen, sondern anlegen und warnen.** Unsichere oder fehlende Angaben
schreibt der Hub als `⚠️`-Hinweis in die `notizen` des Belegs (in der App sichtbar) und in
den Report — Dirk entscheidet dort. Konkret:

| Fall | Verhalten |
|---|---|
| Zahlweg fehlt in Betreff **und** Mailtext | aus dem Beleg geraten, Warnung „Box bitte prüfen" |
| **Ort** fehlt im Mailtext | **nicht** per OCR raten — Zusatzblatt sagt „laut beigefügtem Beleg". Handy-Scans lesen falsch (11.09.2026: „Buschpilot" wurde als „Athoht,Magesko" gelesen) |
| Datum fehlt | aus dem Beleg, sonst Maildatum. **Der Beleg-Parser erkennt seit 21.09.2026 auch ausgeschriebene Monate** (`21 September 2026`, `21. Sept. 2026`, `September 21, 2026`) sowie ISO (`2026-09-21`) — vorher nur `TT.MM.JJJJ`, deshalb kam beim Gottlieb-Bon vom 21.09.2026 die falsche Warnung „Datum weder im Mailtext noch im Beleg". Helfer: `datum_aus_text()` in `bh_ingest.py`; Zukunftsdaten und Zahlenketten wie Telefon-/Steuernummern werden verworfen. |
| **Teilnehmer oder Anlass fehlt** | Pflichtangabe nach § 4 Abs. 5 EStG — Beleg wird angelegt, Warnung sagt „in der App ablehnen und nachreichen" |
| kein Scan im Anhang | nicht verarbeitbar, nur im Report melden |

Empfehlung an Dirk für sauberere Zusatzblätter: im iPhone-Kurzbefehl eine Zeile
`Ort: <Gaststätte, Stadt>` mitdiktieren — dann steht der Ort korrekt auf dem Zusatzblatt.

### ✍️ PFLICHT: Unterschrift **und** Firmenstempel auf jedem Bewirtungsbeleg (seit 21.09.2026)

**Kein Bewirtungsbeleg verlässt den Hub ohne Unterschriftsbild und den zur Firma passenden
Firmenstempel.** Beides ist verpflichtend — nicht „wenn die Datei zufällig da ist".

Anlass: Dirk am 21.09.2026 — *„Du hast den Bewirtungsbeleg nicht unterschrieben. […] Bitte
füge die Regel ein, dass bei einem Bewirtungsbeleg immer die Unterschrift und der passende
Stempel dazugehört."* Bis dahin setzte `bh_signatur.py` nur die Unterschrift — und die war
zusätzlich als optional dokumentiert.

| Firma | Unterschrift | Firmenstempel |
|---|---|---|
| **music** | `module/signaturen/unterschrift_dirk.png` | `module/signaturen/stempel_music.png` |
| **event** | `module/signaturen/unterschrift_dirk.png` | `module/signaturen/stempel_event.png` |

**Wann gestempelt wird:** erst **nach** Dirks Freigabe in der App, durch `bh_send.py`
(ruft `bh_signatur.stempeln()` auf). Das ist kein Versäumnis, sondern der rechtliche Kern:
die App-Freigabe **ist** der Genehmigungsakt (BMF-Schreiben 30.06.2021), Unterschrift und
Stempel dokumentieren ihn. Ein Beleg im Status „Wartend" ist deshalb korrekterweise noch blank.

**Harte Regeln:**

- Fehlt Unterschrift **oder** Stempel → `StempelFehler`; `bh_send.py` liefert **nicht** aus
  und meldet es im Report. Lieber gar nichts an DATEV als ein Beleg ohne Unterschrift.
- Das PDF im Supabase-Storage bleibt **unangetastet** — gestempelt wird nur die ausgehende
  Kopie, damit der Hash weiter auf den freigegebenen Stand zeigt.
- Neben Unterschrift und Stempel steht der **Genehmigungsvermerk** (Name · Freigabezeitpunkt ·
  Beleg-ID · SHA256-Kurzhash · Rechtsgrundlage) sowie maschinell „Stuttgart, <Freigabedatum>".
- Muster ansehen: `python3 scripts/bh_signatur.py <beleg.pdf> <out.pdf> music|event`

Geometrie und Hintergrund: `module/buchhaltung/BEWIRTUNG_SIGNATUR.md`.
⚠️ Wer die Positionen in `bewirtung.py` verschiebt, muss `bh_signatur.py` mitziehen.

Routing-Referenz (setzt `bh_ingest.py` selbst, hier nur zum Nachlesen):
**music bar → Kasse** `868708a5-cb99-4ab3-ae70-0c71199e0f8a@uploadmail.datev.de` ·
**music EC → Bank** `06aa928a-7817-4bcf-a4ef-c2185efe6c35@uploadmail.datev.de` ·
**event** → Dropbox `XE Kassenbelege` (bar) bzw. `XE bezahlte Eingangsrechnungen` (EC).

`scripts/bewirtung.py` bleibt für **Einzelfälle von Hand** (Papierbeleg ohne Mail,
Nachträge). Es erzeugt nur das PDF in `module/buchhaltung/bewirtung/` — ein Versand daraus
bleibt OWNER-GATE-pflichtig.

---

## GEMISCHTES POSTFACH info@ — RECHNUNGS-DETEKTOR

info@ enthält Rechnungen gemischt mit Newslettern, Anfragen, GEMA usw. Deshalb
**konservativ** vorgehen mit `scripts/ist_rechnung.py`:

- Merkmal-Scoring im PDF (Rechnungsnummer, USt/MwSt, Netto/Brutto, Gesamtbetrag,
  USt-IdNr, IBAN, Zahlungsziel) + bekannter Absender (`datev_routing.csv`) +
  Ignorier-Liste (`module/buchhaltung/ignorieren.csv`).
- **RECHNUNG** → normal klassifizieren. **GRENZFALL** → Dirk bestätigen lassen,
  dann lernen (Ja → Routing-Tabelle, Nein → Ignorier-Liste). **KEINE** → ignorieren.
- Ein info@-Beleg wird **nie** ohne Bestätigung weitergeleitet, wenn nicht sicher
  RECHNUNG. rechnung@ dagegen offensiv (dediziertes Belegpostfach).

---

## OFFENE PUNKTE

- [ ] **event GmbH:** konkrete Dropbox-Ordnerstruktur + Pfad hinterlegen
- [ ] Ordnerstruktur + Dateinamen-Schema (music)
- [ ] Welche Portale für Beleg-Download (Amazon, Facebook, …)
- [ ] Format der Überweisungs-Übersicht
