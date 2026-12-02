# Archiv: Standberichte aus MEMORY.md (17.07. bis 18.09.2026)

Am 02.12.2026 aus `MEMORY.md` hierher verschoben, unveraendert. Historie zum Nachschlagen,
wird nicht mehr bei jedem Sitzungsstart gelesen.

## Stand 17.07.2026 (Morgen-Briefing + Nachlauf)

**Postfächer:** info@ heute wieder lesbar (Timeout vom 16.07. trat nicht auf), 4/4 gescannt ab 15.07.
INBOX info@ hat weiterhin ~48.000 Mails → Aufräumen bleibt empfohlen (Timeout-Risiko).

**Todoist wieder LIVE:** Connector war entfernt (nicht defekt) — Dirk hat am 17.07. neu autorisiert.
Konto x-media/info@xmedia24.com (Pro), Projekt-IDs unverändert. 15 offene Aufgaben gespiegelt;
alle 68 OFFENEN Zeilen tragen jetzt einen `[TD:]`-Marker. „Für Claude": leer.

**Gelernt (in Regeln/Skripte einbauen — Task 20.07.):**
- **CSV-Feldzahl-Check (Soll 6) ist Pflicht.** Ein Semikolon **im Titel** verschiebt alle Spalten →
  Zeile wird in jeder Auswertung unsichtbar. Am 17.07. betraf das **FF Göggelsbuch (22.07., OFFEN)** —
  wäre nie in einem Briefing aufgetaucht. Repariert; Titel dürfen kein `;` enthalten.
- **`[TD:]`-Filter per Regex** auf echte Marker prüfen, nicht auf Textvorkommen — sonst fällt eine
  Task raus, weil ihr Notiztext „[TD:" enthält (genau so passiert).

**Neue Wissensbasis-Einträge:**
- `R/Riecker-Gernot.md` — Gernot Riecker = `griecker@t-online.de`, befreundeter Fotograf,
  Stammlieferant für Bandfotos, liefert per WeTransfer (Links laufen ab). Nicht = Nadine Bayer.
- `B/Buchhaltungs-App_ruht.md` — Buchhaltungs-Automatisierung **ruht bewusst**.
  `buchhaltung.xmedia24.com` ist offline = **so gewollt**, in Hostinger-Warnungen ignorieren.
  **Befund:** Supabase-Backend löst nicht mehr auf → Zugänge in `buchhaltung_keys.env` vermutlich tot
  (Task 20.07.: Dashboard prüfen). Produktiver Beleg-Weg NICHT betroffen.

**Geklärt / nicht mehr nachfragen:**
- **Nameserver** bleiben bei Strato — keine Umstellung gewünscht. Sites laufen korrekt über A-Record
  auf der neuen Hostinger-IP 82.198.226.80 (verifiziert, HTTP 200).
- **„Alfred"** wird vom Briefing **nicht** informiert — es gibt keinen Kanal dorthin. Wer/was Alfred ist,
  ist ungeklärt (Spur: `_dach/COWORK-START-SNIPPET.md`, liegt außerhalb der freigegebenen Ordner).
  Dirk am 17.07.: vorerst nicht weiterverfolgen.

**Offene Loops mit datierter Aufgabe** (alle in aufgaben.csv + Todoist):
Todoist-Restarbeiten 20.07. · Claude-API ohne Guthaben 17.07. · Plausible-Trial 17.07. ·
Supabase Buchhaltungs-App 20.07.

---

## Stand 31.08.2026 — Modul DARLEHEN neu

**Anlass:** Janis Herb bat in seiner 2. August-Rechnung um Abzug von 150 € „Tilgung". Dahinter steht
ein Darlehen, das im Hub bis dahin nicht bekannt war.

**Sachverhalt:** Die **x-media music GmbH** hat Janis Herb am **01.04.2026 4.000 € zu 3 % p. a.**
geliehen. Getilgt wird **unregelmäßig durch Verrechnung mit seinen Gagenrechnungen** — Janis meldet
den Tilgungswunsch im Rechnungstext, wenn er zahlen kann. Schriftlicher Vertrag existiert laut Dirk,
liegt aber noch **nicht im Hub** (Aufgabe 07.09.2026).

**Prüfung von Dirks Excel (31.08.2026):** Systematik richtig (Staffelrechnung, Zins auf Restschuld,
Zins wird zugeschlagen). Drei Fehler: Tagesspalte war von Hand gefüllt → 40/20/32 statt 30/14/31 Tage;
Jahreszahl-Tippfehler 30.07.**3036**. Folge: 5,09 € zu wenig Zinsen.
**Richtig zum 31.08.2026: 2.000 € getilgt, 37,82 € Zinsen, Restschuld 2.037,82 €.**

**Neu im Hub:**

| Was | Wo |
|---|---|
| Darlehenskonto + Stammdaten | `module/darlehen/darlehen_janis_herb.csv` · `stammdaten_janis_herb.csv` |
| Modul-Regeln + Workflow | `module/darlehen/README.md` |
| Script (Stand, Buchen, PDF) | `scripts/darlehen.py` |
| Akte | `wissensbasis/D/Darlehen-Janis-Herb.md` |
| Korrigierte Excel | `module/darlehen/Darlehen_Janis_Herb_2026_korrigiert.xlsx` |
| Datenblatt-PDFs | `reports/Darlehen_Janis_Herb_Datenblatt_*.pdf` |

**Automatik verankert (31.08.2026):**

- `buchhaltung-check` (4×/Tag) meldet Belege von Darlehensnehmern mit Warnhinweis + Restschuld.
- `morgen-briefing` hat einen neuen Pflichtschritt **5c Darlehens-Wächter** (Tilgungshinweise erkennen,
  Rechnungsbetrag/Tilgung/Restbetrag getrennt nennen, ab 1.12. an die Zinsabgrenzung erinnern).
- Neue geplante Aufgabe **`darlehen-zinsabgrenzung-jahresende`** — jährlich **15.12., 9:00**: erzeugt je
  Darlehen das finanzamtfähige Datenblatt mit Zinsabgrenzung zum 31.12. und meldet offene Punkte.
- `CLAUDE.md` Modul-Routing um „Darlehen, Tilgung, Zinsen" erweitert.

**⚠️ NOCH OFFEN — von Dirk nativ zu erledigen:** Der Regelblock für `.claude/rules/03_buchhaltung.md`
liegt fertig in `module/darlehen/REGEL-PATCH_03_buchhaltung.md`. In der Cowork-Session ist `.claude/`
schreibgeschützt. Bitte den Block dort einfügen (nach `## GRUNDPRINZIP`), danach die Patch-Datei löschen.

**Grundregel:** Beleg immer in **voller Höhe** an DATEV — nur die **Zahlung** ist um die Tilgung gekürzt.
Gebucht wird erst **nach** der Überweisung, mit dem Zahltag als Datum.

---

## Stand 03.09.2026 — Obsidian, Aufgaben, Werkzeug-Register

**Kurz:** Obsidian führt jetzt die Aufgaben, Todoist „Hub Aufgaben" ruht. Neues Werkzeug-Register
im `_dach`. Aufräum-Plan liegt vor, Freigabe offen.

| Was | Wo es steht |
|---|---|
| Aufgaben (89, davon 29 heute erledigt) | `Aufgaben/*.md` · Regeln: `module/aufgaben/AUFGABEN_OBSIDIAN.md` |
| Was Claude kann | **`_dach/WERKZEUGE.md`** — vor jedem „das geht nicht" lesen |
| Obsidian-Gesamtplan | `wissensbasis/O/Obsidian-Integration-PLAN.md` |
| Aufräum-Plan Ebene 1 | `_dach/AUFRAEUM-PLAN.md` (⚠️ Freigabe offen) |
| Zuruf von unterwegs | Apple-Notiz „📥 Hub Inbox" — bei Session-Start leeren |

**Belegt funktionierend:** Dirk hat am Nachmittag selbst 29 Aufgaben in Obsidian abgehakt und
eine neue angelegt (Stadt Neckarsulm, VIPS) — beide Richtungen laufen.

**Offen für morgen:** siehe Abschnitt 8 im Obsidian-Plan und die vier Entscheidungen im
Aufräum-Plan. Nichts davon eilt. Nicht committet — steht an.

---

## Stand 11.09.2026 — Scan-Archiv + Papierpost im Morgen-Briefing

**Kurz:** Die vier neuen Scanordner vom Schreibtisch sind aufgelöst. Alles liegt jetzt in
**`~/Documents/SCAN 2026`** — 233 PDF, sortiert nach **Firma → nummerierte Kategorie**.
Ab sofort führt das Morgen-Briefing den Scan-Eingang mit.

| Was | Wo |
|---|---|
| Archiv + Eingang | `~/Documents/SCAN 2026` · `…/_Eingang` (Dirk scannt dorthin) |
| Ablagesystem, Kennzeichen-Zuordnung | `SCAN 2026/_ABLAGE-SYSTEM.md` |
| Protokoll alt→neu · Prüfsummen-Index | `SCAN 2026/_Umbenennungs-Protokoll.csv` · `_index.json` |
| Regeln | `.claude/rules/07_scans.md` |
| Skript (list/index/move/pruefen) | `scripts/scan_inbox.py` |
| Baustein für den Task-Prompt | `module/scans_BRIEFING-BAUSTEIN.md` |

**Routing (von Dirk am 11.09. festgelegt):**

- **Rechnungen/Belege:** nur im Briefing melden, Dirk entscheidet. NICHT in `bh_belege`,
  nicht an DATEV/Dropbox. **Der Altbestand bleibt komplett draußen** — Dirk sichtet selbst.
- **x-media music / event, kein Beleg:** Aufgabe + Briefing-Meldung + ggf. Wissensbasis-Akte
  + ggf. Entwurf in `module/entwuerfe/` (nie senden).
- **Privat / Virtigo / x-media publishing / Werbung:** nur umbenennen und ablegen.

**Enge OWNER-GATE-Ausnahme:** `scan_inbox.py --move` darf autonom innerhalb von `SCAN 2026`
umbenennen und einsortieren. Nichts verlässt das Archiv, nichts wird überschrieben oder
gelöscht, jede Bewegung landet im Protokoll.

**⚠️ NOCH OFFEN — von Dirk zu erledigen:** Den Block aus `module/scans_BRIEFING-BAUSTEIN.md`
in den Prompt des Scheduled Task `morgen-briefing` einfügen. Der Task-Prompt liegt in der
Claude-Desktop-App, nicht im Repo — aus der Cloud-Session nicht erreichbar.

**Korrektur 11.09.2026 (Dirk):** Beleg oder nicht wird am INHALT entschieden, nicht am
Briefkopf und nicht an der bisherigen Ablage. Der GEMA-Kontoauszug ist ein Eingangsbeleg
(Box **Bank**, weil die Auszahlung aufs Konto geht) — ich hatte ihn faelschlich als
„kein Beleg" nach `12 Sonstiges` gelegt. Faustregel jetzt in `.claude/rules/07_scans.md`
Abschnitt 4.0. Neues Werkzeug: `scripts/scan_to_buchhaltung.py` stellt einen freigegebenen
Papierbeleg in die App (Bucket + `bh_belege`, status=warte_bestaetigung). **Muss nativ auf
dem Mac laufen** — Cowork-VM und Cloud-Container erreichen Supabase nicht (Egress 403).

**Fallstricke gelernt:** Der Schreibtisch liegt in iCloud — einzelne PDFs sind „cloudOnly"
und in der Cowork-Bridge nicht lesbar („Resource deadlock avoided"); einmal `device_stage_files`
darauf ansetzen lädt sie herunter, danach gehen sie. Löschen in `~/Desktop` und
`~/Documents/SCAN 2026` braucht eine Löschfreigabe. Sicherung des Altstands liegt als
`~/Desktop/_SCAN_BACKUP_20260911` (kann weg, sobald Dirk drübergeschaut hat).

---

## Stand 15.09.2026 — Business Pilot ist live

**https://pilot.xmedia24.com** — Dirks Aufgabenbereich (Name: **Business Pilot**).
Bedienung `module/pilot/LIESMICH.md`, Konzept `module/projekte/Business-Pilot-KONZEPT.md`.

- **Datenbank:** Supabase-Projekt Buchhaltungsassistent (`hsvpjtpzsnfdpibdkxut`), Tabellen
  `pilot_aufgaben` / `pilot_verlauf` / `pilot_anhaenge` / `pilot_freigaben`, Bucket `pilot-anhaenge`.
  RLS nur `authenticated`. **`bh_*` unberuehrt** — die Buchhaltungs-App bleibt eigenstaendig.
- **Werkzeug:** `scripts/pilot.py` (inbox · liste · zeig · neu · verlauf · setz · erledigt ·
  quittieren · anhaenge · export · import-obsidian).
- **PFLICHT bei jedem Session-Start** (Punkt 6 in CLAUDE.md): `python3 scripts/pilot.py inbox`
  lesen, einarbeiten, `quittieren --alle`. Dort landen Dirks Zurufe, Kommentare, Mail-Auftraege
  (Kategorie `mail-auftrag`, Entwurf bauen, Versand nur mit OWNER-GATE) und Sprachnachrichten.
- **Sprachnachrichten:** `pilot.py anhaenge --neu --laden` → Dateien in die Cowork-Cloud stagen →
  `module/pilot/transkript.py` (faster-whisper) → Text per `pilot.py verlauf <id> --text "…"`.
- **Deploy der Seite:** Zip aus `module/pilot/index.html` + `icon.png`, dann
  `NODE_PATH=…/x-media/crm/node_modules HOSTINGER_API_TOKEN=… node deploy.js <zip> pilot.xmedia24.com`.
- **Buchhaltungs-Dashboard:** produktive Datei liegt jetzt im Hub unter
  `module/buchhaltung/dashboard/index.html` (die 95-KB-Fassung in `x-media/buchhaltungsassistent/
  live-hostinger/` ist ALT — nicht deployen!). Kopf-Knopf „← Aufgaben" fuehrt zum Pilot.
- **Obsidian** `Aufgaben/*.md` laeuft unveraendert parallel (90 offene Zeilen importiert);
  Umstellung erst nach Probebetrieb. Todoist „Fuer Claude" + Apple-Notiz „Hub Inbox" sollen
  danach ebenfalls abgeloest werden.
- **API-KEYS.md niemals ausschnittweise ausgeben (16.09.2026).** Werte nur in eine
  Shell-Variable einlesen und benutzen, nie printen. Anlass: beim Suchen des Hostinger-Tokens
  sind VPS-Root-Passwort und n8n-API-Key im Klartext in den Chat gelangt (mein Fehler).
  **Dirk hat entschieden, die Zugaenge NICHT zu wechseln** — Aufwand zu hoch, Restrisiko
  bewusst akzeptiert. Nicht erneut ansprechen (Pilot #116).
- **Hostinger-Deploy — so geht es (Stand 16.09.2026, verifiziert):** Token steht in
  **`Projects/x-media/API-KEYS.md`, Zeile 71** (NICHT in der Dropbox — der Skill
  `crm-api-verbindungen` nennt noch den alten Ort, siehe Pilot #115). Token ist gueltig,
  gegen die API geprueft (HTTP 200, Konto u666011067). Ablauf aus der Cowork-Sandbox:
  Ordner `Projects/x-media` freigeben lassen → `NODE_PATH=.../x-media/crm/node_modules`
  → `node deploy.js <zip> <domain>`. Netz zu developers.hostinger.com und FTP 82.198.227.5:21
  sind aus der Sandbox erreichbar. **Ins Pilot-Zip gehoeren index.html UND icon.png.**
  ⚠️ Ein 'Unauthenticated' heisst erfahrungsgemaess falsch kopierter Wert, nicht totes Token.
- ~~Hostinger-API-Token ist TOT (16.09.2026)~~ — **widerlegt am selben Tag.** `deploy.js` bricht mit `Unauthenticated.` ab,
  per curl gegengeprueft — Token abgelaufen oder nach dem Klartext-Vorfall vom 15.09. invalidiert.
  Neues Token: **https://hpanel.hostinger.com/profile/api** (wird nur einmal angezeigt →
  sofort in `API-KEYS.md`). ⚠️ **Die Zugangsdatei liegt seit 01.07.2026 in `Projects/x-media/`,
  NICHT mehr in der Dropbox** — der Skill `crm-api-verbindungen` nennt noch den alten Ort
  (Befund 16.09.2026, Quelle: session_protokoll.md Z. 2079). Umweg ohne Token: **FTP** 82.198.227.5:21,
  User `u666011067.<domain>`, landet direkt in `public_html` — ersetzt nur die
  hochgeladenen Dateien statt des ganzen Verzeichnisses.
  ⚠️ Ins Pilot-Zip gehoeren **index.html UND icon.png** (sonst ist das PWA-Icon weg).
- **Offen:** Dirk geht die
  Aufgaben-Altlasten seit Juli durch; Freigabe-Karten fuer Mail-Entwuerfe = Phase 2.

### Nachtrag 15.09.2026 — freie CRM-Mails ab anfrage@

Neues Werkzeug **`sende_mail`** im CRM-MCP (`x-media/mcp-crm-server/src/tools/sende_mail.js`):
freie E-Mail ab **anfrage@xmedia24.com** ueber den BESTEHENDEN n8n-Workflow
„CRM E-Mail Versand" (`gM7tOSWMmLtBQa0R`, Webhook `/crm-email-send`) — mit CRM-Signatur und
Eintrag in `kontaktverlauf_crm` (`erstellt_von='mcp'`). Ohne `bestaetigt=true` nur Vorschau.
**Aendert keine Status** an Anfragen/Angeboten und greift nicht in die Nachfass-Automatik ein.

- Wann nutzen: Rueckfragen, Nachfassen, Absprachen zu CRM-Vorgaengen — alles, was frueher
  ersatzweise ab info@ lief. Angebote/Vertraege weiterhin ueber `versende_angebot` (mit PDF).
- An n8n wurde **nichts** geaendert (18 Workflows, 17 aktiv — Stand 15.09.2026).
- Sicherung des Server-Ordners vor dem Eingriff: `x-media/mcp-crm-server_SICHERUNG_2026-09-15/`
  (der Ordner ist per .gitignore NICHT in Git — ohne diese Kopie gibt es keinen Rueckweg).
- Nach jeder Aenderung am MCP-Server muss **Claude Desktop neu gestartet** werden.

**Pilot-Eingang auch waehrend der Sitzung pruefen** (Dirk, 15.09.2026): Bei laengeren
Sitzungen von selbst wiederholt `python3 scripts/pilot.py inbox` aufrufen — nach jedem
abgeschlossenen Arbeitsschritt und vor jeder Freigabe-Frage. Dirks Zurufe erscheinen NICHT
im Chat. `quittieren --alle` quittiert nur bis zum gemerkten Lese-Zeitpunkt
(`logs/pilot_inbox_stand.txt`) und meldet spaeter Eingegangenes ausdruecklich.

## Stand 18.09.2026 — CRM-Wiedervorlagen aufgeraeumt

**Sitzung pausiert, Wiedereinstieg: `logs/session_checkpoint.md`** (bewusste Pause, kein Crash).

**Was ausgeloest hat:** Pilot #143 (Nachfass-Welle). Beim Nachprüfen, ob alles im CRM nachgezogen
ist, kam ein groesserer Pflegerueckstand zum Vorschein.

**Geschrieben (alles mit Backup unter `backups/crm/2026-09-18_*`):**
- 7 Nachfass-Vorgaenge: `wiedervorlage_datum` -> 28.09.2026 (Frist der Mails war der 25.09.)
- Anfrage #576 Anderten: Veranstaltungsname stand auf einer Telefonnummer, jetzt korrekt
- 18 abgeschlossene Vorgaenge (Verloren/Storno/keine Zeit/Fix): `wiedervorlage_datum` geleert
- 13 `kontaktverlauf_crm`-Eintraege auf `erledigt`
- Ergebnis: ueberfaellige WV `anfragen` 31 -> 13, `kontaktverlauf_crm` 22 -> 9

**⚠️ Offen bei Dirk — Pilot #155:** 10 Vorgaenge stehen auf „Vertrag versandt", der Kalender
widerspricht teils (`kalender.status` F = Vertrag zurueck, M = noch offen, leer = verdaechtig).
**Vier davon haben bereits stattgefunden** und standen noch als offen. Am dringendsten:
**#679 Waschbachstelzen, Auftritt 24.09.2026** — Vertrag kam am 15.09. zurueck, Status haengt.
Dazu #607 Aichwald (GEMA-Meldung Pilot #76 haengt daran), #602 Fruehlingswiesn, #449 Sauldorf
(Vertrag von April 2025 nie zurueck). Abarbeitungsliste als Excel:
`Ansicht Dokumente/hub_Owner/CRM_Vertraege_offen_2026-09-18.xlsx`.

**Regel gelernt:** Beim Aufraeumen von Wiedervorlagen nur abgeschlossene Vorgaenge entdaten —
lebende brauchen ein NEUES Datum, kein Leeren. `kalender.status` ist der beste Beleg fuer den
wahren Vertragsstand. Details: `wissensbasis/C/CRM-Wiedervorlagen-Pflege.md`.

**Ursache im Hintergrund:** CRM-Automatik `nachfass_auto` laeuft nicht (Pilot #150) — solange
sie stillsteht, waechst der Rueckstand wieder zu. Programmiersache, gehoert ins Projekt
„Pilot & Buchhaltung" / x-media, nicht in den operativen Hub.

**Deutsche Bank = Dirks PRIVATKONTO** (Dirk, 18.09.2026), geschaeftlich nicht relevant.
`infoservices@info.deutsche-bank.de` steht in `module/buchhaltung/ignorieren.csv`.

**Eigener Fehler, im Auge behalten:** Der Waechter-Schlussblock 09:06 fuehrte Pilot #143 als
offene Freigabe, obwohl seit 07:32 geschlossen; ein erneuter Abruf war korrekt. Ursache unklar —
bei Wiederholung `cmd_liste` in `scripts/pilot.py` gegen den Status-Filter pruefen.
