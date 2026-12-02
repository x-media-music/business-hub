# Business Pilot — Konzept

> Stand 15.09.2026 · Status: **Entwurf zur Entscheidung, noch nichts gebaut**
> Autor: Claude (Hub) im Auftrag von Dirk Wöhrle

---

## 1. Worum es wirklich geht

Dirks Auslöser war: *„Wenn ich eine Aufgabe abarbeite, möchte ich dir manchmal etwas dazu sagen
können und nicht nur klicken."*

Das ist der Kern. Das Problem ist **nicht** die Aufgabenverwaltung — die funktioniert seit dem
03.09.2026 mit Obsidian ordentlich. Das Problem ist der **Rückkanal**: Es fehlt ein Ort, an dem
Dirk unterwegs in 20 Sekunden Kontext loswerden kann, den der Hub sonst nie erfährt.

Drei belegte Lücken aus dem laufenden Betrieb:

| Lücke | Beleg aus dem Hub |
|---|---|
| **Telefon/WhatsApp ist blind** | Memory-Regel „Dirk klärt vieles per WhatsApp" — der Hub fasst nach, obwohl längst geklärt |
| **Kontext hängt an Riesen-Notizzeilen** | Einzelne Zeilen in `wiedervorlagen.md` tragen 5–6 `[UPDATE …]`-Blöcke hintereinander |
| **Freigaben blockieren alles** | Entwürfe warten tagelang, weil das „ja" nur im Chat am Mac möglich ist (Fall Eberhard/107.7: 7 Tage) |

Ein eigenes Werkzeug lohnt sich also **genau dann**, wenn es diese drei Dinge löst — nicht,
wenn es nur eine weitere Aufgabenliste wird.

---

## 2. Macht das Sinn? — ehrliche Abwägung

### Dafür

- Alle Zutaten liegen fertig da: Supabase, Hostinger-Deploy, Login-Muster, Storage für Anhänge.
  Das **Buchhaltungs-Dashboard** (`buchhaltung.xmedia24.com`) ist exakt dieses Muster und läuft.
- Der Hub kann heute schon autonom in Supabase lesen und schreiben — kein neuer Connector,
  keine fremde API, kein Abo, keine Sync-IDs.
- Es ersetzt **drei** Kanäle durch einen: Todoist „Für Claude", Apple-Notiz „📥 Hub Inbox",
  Obsidian-Aufgaben. Weniger Orte = weniger Vergessen.
- Der Hub bekommt Informationen, die er heute strukturell nicht hat (siehe Abschnitt 5).

### Dagegen

- **Noch ein System**, das gebaut, gepflegt und bei Fehlern repariert werden muss.
- Der Obsidian-Probebetrieb läuft erst seit dem 03.09. und **funktioniert** — ihn abzubrechen,
  bevor er ausgewertet ist, wäre das dritte Systemwechsel-Experiment in drei Monaten
  (CSV → Todoist → Obsidian → ?).
- Abhängigkeit von Supabase. Das Buchhaltungs-Projekt war im Juli schon einmal tot
  (`buchhaltung.xmedia24.com` offline, Keys abgelaufen). Ohne Backup-Pflicht wäre das riskant.
- Die günstige Alternative wäre **Obsidian Sync (4 $/Monat)**: Kommentieren am Handy ginge dann
  auch. Aber: Anhänge, Freigaben und Bedienkomfort am iPhone bleiben schwach, und der Vault
  müsste dafür nach iCloud umziehen (Konflikt mit dem Git-Repo des Hubs).

### Empfehlung

**Ja — aber als Ersatz, nicht als Ergänzung.** Der Business Pilot wird gebaut mit dem
ausdrücklichen Ziel, Obsidian-Aufgaben, Todoist „Für Claude" und die Apple-Notiz abzulösen.
Erst wenn er das kann, wird umgestellt. Bis dahin läuft Obsidian unverändert weiter.

Zeitlich passt das gut: Der Obsidian-Probebetrieb endet ohnehin Anfang Oktober. Die Entscheidung
lautet dann nicht mehr „Obsidian oder Todoist", sondern „Obsidian oder Business Pilot".

---

## 3. Bauform — wie das CRM, weil es sich bewährt hat

```
   iPhone / Mac  ──►  pilot.xmedia24.com  ──►  Supabase (Datenbank + Dateien)
   (Browser,                (eine Seite,              ▲
    Icon am Homescreen)      Login wie beim           │  liest + schreibt
                             Buchhaltungs-Dashboard)  │
                                                  Claude / Hub
                                            (scripts/pilot.py, jede Session)
```

| Baustein | Entscheidung | Warum |
|---|---|---|
| Datenbank | **Supabase**, im bestehenden Buchhaltungs-Projekt, eigene Tabellen `pilot_*` | ein Login, ein Deploy-Weg; Buchhaltungs-Freigabe kann später als Tab einziehen |
| Oberfläche | **eine einzelne HTML-Datei**, gehostet auf Hostinger unter `pilot.xmedia24.com` | identisch zum Buchhaltungs-Dashboard, Update = Datei neu hochladen |
| Zugang | Supabase-Login (info@xmedia24.com), RLS aktiv, nichts öffentlich | wie gehabt; das Ding enthält Gagen und Kundendaten |
| Handy | Seite in Safari öffnen → „Zum Home-Bildschirm" → sieht aus wie eine App | keine App-Store-Hürde, kein Abo |
| Claude-Zugriff | `scripts/pilot.py` (lesen / schreiben / kommentieren / quittieren) | funktioniert in **jeder** Session, auch in der Cowork-Cloud, ohne MCP |
| Anhänge | Supabase-Storage-Bucket `pilot-anhaenge` | Claude kann Bilder/PDFs über signierte Links selbst ansehen |
| Sicherheitsnetz | **nächtlicher Export** aller Zeilen als Markdown + JSON in den Hub, mit im Git-Backup | wenn Supabase ausfällt, ist nichts weg — der Hub bleibt lesbar |

**Quelle der Wahrheit wird die Datenbank.** Das ist die wichtigste Entscheidung. Zwei parallele
Wahrheiten (Datei *und* Datenbank) waren schon beim Todoist-Sync die Fehlerquelle. Obsidian
bekommt stattdessen eine **Lesekopie**, die nachts neu geschrieben wird.

---

## 4. Was drin ist

### 4.1 Aufgaben (das Grundgerüst)

Jede Zeile hat: Titel · Fälligkeit · Priorität · Kategorie (#booking, #zahlung, …) ·
**„Ball liegt bei"** (Dirk / Claude / Kunde / extern) · Bezug (CRM-Anfrage #678, Mail, Akte) ·
Verlauf · Kommentare · Anhänge.

Neu gegenüber heute:

- **Verlauf statt Notiz-Wurst.** Die heutigen `[UPDATE 31.08. …][UPDATE 07.09. …]`-Ketten werden
  zu einzelnen, datierten Einträgen. Man sieht auf einen Blick, was wann passiert ist.
- **„Ball liegt bei"** — Dirk filtert auf „liegt bei mir" und sieht die 5 Dinge, die wirklich er
  entscheiden muss, statt 60 offener Zeilen.
- **Wenn-Dann sichtbar:** das Feld „falls bis TT.MM. nichts passiert → …" ist eigenes Feld,
  nicht im Fließtext vergraben.

### 4.2 Kommentieren (der eigentliche Auslöser)

Unter jeder Aufgabe ein Feld: *„Dazu sagen…"*. Am iPhone diktiert, zwei Sätze, fertig.
Der Kommentar bekommt die Markierung **„für Claude ungelesen"**. Jede Hub-Session liest diese
Kommentare **zuerst**, arbeitet sie ein und quittiert sie sichtbar („gelesen, erledigt am …").

Beispiel aus dem echten Betrieb:
> *„Mit Pausch telefoniert — Hofbräu gibt den Nachlass direkt an die Feuerwehr, Variante B.
> Angebot bleibt wie es ist."*

Diese eine Zeile hätte im August drei Wiedervorlagen erspart.

### 4.3 Zuruf-Eingang („was mir gerade eingefallen ist")

Ein Knopf, vier Sorten: **Aufgabe · Info · Idee · Frage an Claude**.
Ersetzt Todoist „Für Claude" und die Apple-Notiz „📥 Hub Inbox".

Claude sortiert den Zuruf in der nächsten Session ein: wird Aufgabe, wird Akte in der
Wissensbasis, wird Kalendereintrag, wird beantwortet.

### 4.4 Anhänge

Foto, Screenshot, PDF, Sprachnotiz — direkt aus der iPhone-Kamera. Claude kann sie öffnen und
auswerten (Rider, Hallenplan, Papierrechnung, Bühnenfoto).

### 4.5 Freigaben — der größte Hebel

Alles, was heute an einem „ja" im Chat hängt, bekommt eine **Freigabe-Karte**:
Mail-Entwurf im **Volltext**, Zahlungsfreigabe, CRM-Schreibvorgang.
Dirk liest, drückt **Freigeben** / **Ändern** (mit Kommentar) / **Verwerfen** — vom Sofa, vom Auto,
vom Fest.

> ⚠️ **Regel-Berührung:** Die Hub-Regel „Entwürfe im Chat zeigen" (08.09.2026) verbietet
> Ansichtskopien und Pfade, weil Dirk den Text lesen will, statt klicken zu müssen. Die
> Freigabe-Karte zeigt den **kompletten Text direkt** — der Sinn der Regel bleibt gewahrt. Die
> Regel muss aber bewusst nachgezogen werden, sonst widersprechen sich Konzept und Regelwerk.
>
> Die **absoluten Regeln bleiben unangetastet**: Freigabe heißt weiterhin ein ausdrückliches „ja"
> von Dirk, mit Gate-Hash im Protokoll. Der Pilot ändert nur *wo* das „ja" gegeben wird,
> nicht *ob*.

### 4.6 Rückfragen von Claude

Statt dass eine Rückfrage im Chat verwaist, sobald Dirk das Fenster schließt: Claude legt sie als
Karte ab, mit Antwortmöglichkeiten (A / B / eigener Text). Dirk beantwortet sie, wenn er Zeit hat.

### 4.7 Später: Dashboard

Kacheln auf der Startseite: heute fällig · Ball bei mir · offene Freigaben · offene Posten ·
Booking-Ampel · nächste Termine. Danach kann das bestehende **Buchhaltungs-Dashboard als weiterer
Tab** einziehen — dann ist der Business Pilot die zentrale Anlaufstelle, wie von Dirk angedacht.

---

## 5. Was der Hub dadurch neu erfährt

| Heute unsichtbar | Künftig |
|---|---|
| Telefonate und WhatsApp-Absprachen | Dirk diktiert drei Sätze in die Aufgabe |
| Warum Dirk etwas so entschieden hat | steht als Kommentar am Vorgang |
| Ideen unterwegs | Zuruf-Eingang, Typ „Idee" |
| Papier, Hallenpläne, Bühnenfotos | Anhang aus der Kamera |
| Was Dirk selbst für wichtig hält | Priorität und „Ball liegt bei" setzt er selbst |

Das ist der eigentliche Gewinn: nicht schnelleres Abhaken, sondern **ein Hub, der weiß,
was wirklich läuft.**

---

## 6. Umsetzung in Phasen

| Phase | Inhalt | Aufwand (Claude) | Dirk |
|---|---|---|---|
| **0 — Entscheidung** | Umfang + Quelle der Wahrheit festlegen (dieses Papier) | — | 15 Min lesen |
| **1 — MVP** | Tabellen, Seite, Login, Aufgaben + Abhaken + Kommentieren + Zuruf-Eingang, Migration der offenen Obsidian-Zeilen, `scripts/pilot.py`, Homescreen-Icon | ca. 1 Arbeitstag | 30 Min testen |
| **2 — Alltagstauglich** | Anhänge, Freigabe-Karten, Rückfragen, Wenn-Dann-Felder, täglicher Export ins Git-Backup | ca. 1 Tag | laufend testen |
| **3 — Zentrale** | Dashboard-Kacheln, Buchhaltungs-App als Tab, Suche in der Wissensbasis, Erinnerungen | später | — |
| **4 — offen** | Zugriff für Alexander Doczi / Ute? Mehrere Firmen getrennt? | nicht vor 2027 | — |

**Probebetrieb:** Phase 1 zwei Wochen **parallel** zu Obsidian (Obsidian bleibt Quelle, der Pilot
wird nur befüllt). Erst wenn Dirk sagt „ich nehme das lieber", wird umgeschaltet — dann aber
vollständig, ohne Doppelpflege.

---

## 7. Risiken und wie sie abgesichert werden

| Risiko | Absicherung |
|---|---|
| Supabase fällt aus / Zugang läuft ab | nächtlicher Export (Markdown + JSON) in den Hub, im Git-Backup; Hub bleibt arbeitsfähig |
| Doppelpflege Obsidian ↔ Pilot | nur **eine** Quelle; Obsidian bekommt eine Lesekopie |
| „Noch ein System, das einschläft" | harte Auswertung nach 2 Wochen: wird es benutzt, oder nicht? Rückweg bleibt offen |
| Dirk sieht Kommentare als erledigt, Claude hat sie nie gelesen | jeder Kommentar wird sichtbar quittiert; ungelesene Kommentare erscheinen im Morgen-Briefing |
| Sicherheit (Gagen, Kundendaten im Browser) | Supabase-Login + RLS, keine öffentliche Seite, Keys gitignored wie bei CRM/Buchhaltung |
| Aufwand läuft aus dem Ruder | Phase 1 ist bewusst klein; nach Phase 1 wird neu entschieden |

---

## 8. Was zu entscheiden ist

1. **Bauen wir Phase 1?** (ca. 1 Arbeitstag Claude-Zeit)
2. **Quelle der Wahrheit:** Datenbank (Empfehlung) oder weiterhin Markdown-Dateien?
3. **Ablösung:** Sollen Todoist „Für Claude" und die Apple-Notiz „📥 Hub Inbox" mit abgelöst
   werden — oder bleiben sie als Zuruf-Kanal bestehen?
4. **Freigaben in der App:** ja (dann Regel „Entwürfe im Chat zeigen" nachziehen) oder
   bewusst nur im Chat?
5. **Name und Adresse:** `pilot.xmedia24.com`? Oder `hub.xmedia24.com`?

---

## 9. Verweise

- Aufgaben heute: `Aufgaben/*.md`, Regeln `module/aufgaben/AUFGABEN_OBSIDIAN.md`,
  `.claude/rules/04_aufgaben_fristen.md`
- Bauvorbild Oberfläche + Deploy: Memory `buchhaltung-dashboard-hosting`
- Bauvorbild Datenzugriff: Memory `crm-supabase-zugang`
- Obsidian-Stand: Memory `obsidian-integration-geplant`
- Zuruf-Kanäle heute: Memory `hub-inbox-apple-notiz`, `todoist-aufgaben-uebergabe`

---

## 10. Entscheidungen Dirk, 15.09.2026

| Punkt | Entscheidung |
|---|---|
| Quelle der Wahrheit | **Datenbank führt.** Obsidian bekommt eine nächtliche Lesekopie. |
| Ablösung | **Alle drei Kanäle** — Todoist „Für Claude", Apple-Notiz „📥 Hub Inbox", Obsidian-Aufgaben. |
| Freigaben in der App | **Ja**, Entwurf im Volltext + Freigabe-Knopf. Regel „Entwürfe im Chat zeigen" (08.09.2026) wird beim Umbau nachgezogen. Gate-Hash und ausdrückliches „ja" bleiben Pflicht. |
| Richtung | **Buchhaltungs-App bleibt separat und unverändert**, der Aufgabenbereich wird daneben gebaut (Dirk, 15.09.2026) → Abschnitt 11. |
| Offen | Bau von Phase 1 freigeben · Adresse/Name · Zeitpunkt, wann die Beleg-Freigabe umzieht |

---

## 11. Zwei Bereiche, nebeneinander — Entscheidung Dirk 15.09.2026

> Dirk: *„Ich bin mit der Buchhaltungs-App sehr zufrieden, die bleibt separat. Das neue System
> bauen wir drum herum. Also: ein Aufgabenbereich und ein Buchhaltungsbereich."*

**Die Buchhaltungs-App wird nicht angefasst.** Kein Umbau, kein Umzug in Reiter, kein Einziehen
in eine neue Hülle. Sie bleibt unter `buchhaltung.xmedia24.com` genau so, wie sie ist — sie
funktioniert, sie ist eingespielt, sie hängt am produktiven DATEV-Weg. Das ist die risikoärmste
Variante und sie kostet nichts an Funktion.

Erlaubt sind lediglich **optische Verbesserungen** an der bestehenden App, wenn Dirk welche
möchte — getrennt vom Bau des neuen Bereichs und nur nach Freigabe.

### So hängen die beiden zusammen

| | Aufgabenbereich (neu) | Buchhaltungsbereich (bestehend) |
|---|---|---|
| Adresse | z. B. `hub.xmedia24.com` | `buchhaltung.xmedia24.com` — unverändert |
| Inhalt | Aufgaben, Kommentare, Zuruf, Freigaben von Mails/Zahlungen | Belege freigeben und routen |
| Datenbank | eigene Tabellen `pilot_*` | bestehende `bh_*` — unberührt |
| Login | **derselbe Supabase-Login** | derselbe Supabase-Login |
| Aussehen | gleiche Schrift, Farben, Knöpfe | wie gehabt (ggf. später angeglichen) |

Drei kleine Brücken sorgen dafür, dass es sich trotzdem wie ein System anfühlt — ohne einen
einzigen Eingriff in die Buchhaltungs-App:

1. **Ein Passwort.** Beide nutzen denselben Supabase-Login, also einmal anmelden.
2. **Ein Link im Kopf der neuen Seite:** „→ Belege". Ein Antippen, man ist drüben.
3. **Eine Kachel auf der Startseite:** „3 Belege warten auf dich" — die Zahl wird nur gelesen,
   geklickt wird in der Buchhaltungs-App wie bisher.

Am iPhone landen beide als eigenes Symbol auf dem Home-Bildschirm. Zwei Symbole, ein Passwort —
in der Bedienung kein Unterschied zu einer App mit zwei Reitern, aber ohne jedes Risiko für die
laufende Buchhaltung.

**Später möglich, nicht geplant:** Wenn sich der Aufgabenbereich bewährt und du irgendwann doch
alles unter einem Dach willst, ist der Weg weiterhin offen — die Datenbank ist dieselbe. Es ist
dann eine reine Design-Entscheidung, keine technische.
