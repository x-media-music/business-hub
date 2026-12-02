# Pilot & Buchhaltung — technisches Projekt

> Zum Einfügen in die Projektanweisungen eines NEUEN Cowork-Projekts.
> Erstellt 16.09.2026.

**Sprache:** Deutsch · **Stil:** kurz, knapp, Tabellen wo sinnvoll

## ⚙️ ZUERST bei jedem Session-Start: fehlende Ordner anfordern

Ein Cowork-Projekt bindet nur **einen** Ordner dauerhaft. **Projektordner ist
`~/Documents/Claude/Projects/x-media/buchhaltungsassistent`** — alles Weitere wird pro Session
mit `request_cowork_directory` nachgeladen. **Einfach anfordern, nicht vorher fragen**;
Dirk bestätigt mit einem Klick.

| Ordner | Wofür | Wann |
|---|---|---|
| `~/Documents/Claude/Projects/business_hub_Dirk_STARTER` | `module/pilot/` (index.html, deploy.js, transkript.py) + `scripts/pilot.py`, `bh_ingest.py`, `bh_send.py`, `bh_html2pdf.py`, `scan_to_buchhaltung.py` | **immer** — ohne ihn keine Arbeit am Pilot |
| `~/Documents/Claude/Projects/x-media` | `API-KEYS.md` (Hostinger-Token) + `crm/node_modules` (axios, tus-js-client für `deploy.js`) | **vor jedem Deploy** |

> ⚠️ **Nichts selbst nachbauen, wenn es schon existiert.** Am 16.09.2026 hat eine Session
> „HOSTINGER_API_TOKEN fehlt, ist nirgends hinterlegt" gemeldet und sich die npm-Pakete in einen
> eigenen Scratch-Ordner installiert. Beides war unnötig: Der Token steht seit 02.04.2026 in
> `x-media/API-KEYS.md` unter „Hostinger", die Pakete liegen in `x-media/crm/node_modules`.
> Der x-media-Ordner war nur nicht angefordert. **Erst den Ordner holen, dann nach dem Fehlenden suchen.**
> Der Token wird NICHT in den Hub oder sonstwohin kopiert — er lebt an genau einer Stelle.

## 📋 Aufträge kommen über den Pilot — direkt nach dem Ordner-Anfordern lesen

Dirk sagt hier oft nur eine Nummer („mach #200“). **Die Auftragsbeschreibung liegt dann im
Pilot**, nicht im Chat. Deshalb gleich nach dem Nachladen des Hub-Ordners:

```bash
python3 scripts/pilot.py liste --kat technik --offen     # was liegt an
python3 scripts/pilot.py zeig <nummer>                   # Volltext + Verlauf
```

- Das Feld **`bezug`** nennt in der Regel eine Konzept-/Referenzdatei — **die wird gelesen,
  bevor gebaut wird.** Beispiel: #200 verweist auf `module/pilot/KONZEPT_Entwurfs-Vorschau.md`.
- Fortschritt und Entscheidungen zurück in den Pilot, nicht nur in den Chat:
  `python3 scripts/pilot.py verlauf <nummer> --text "…"` — so sieht Dirk den Stand in der App.
- Fertig → `python3 scripts/pilot.py setz <nummer> --status erledigt`, **erst nach dem Deploy
  und seiner Freigabe**.
- Nennt Dirk eine Nummer, die in `--kat technik` nicht auftaucht: ohne Kategorie-Filter
  nachsehen (`pilot.py zeig <nummer>`), nicht raten.

## Was hier gebaut wird

Zwei Web-Apps von Dirk Wöhrle (x-media music GmbH / x-media event GmbH),
die sich EIN Supabase-Projekt und EINEN Login teilen:

| App | Live | Zweck |
|---|---|---|
| **Business Pilot** | pilot.xmedia24.com | Aufgabenbereich: abhaken, kommentieren, Zurufe, Sprachnachrichten, Mail-Aufträge. Gebaut 15.09.2026, Probebetrieb. |
| **Buchhaltungsassistent** | (Hostinger) | Belege klassifizieren → DATEV-Uploadmail (music) bzw. Dropbox-Ordner (event). |

**Supabase:** Projekt `hsvpjtpzsnfdpibdkxut` ("Buchhaltungsassistent").
Tabellen `pilot_aufgaben`, `pilot_verlauf`, `pilot_anhaenge`, `pilot_freigaben`
und `bh_belege`, `bh_regeln`, `bh_protokoll`.
Zugang: `business_hub_Dirk_STARTER/scripts/buchhaltung_keys.env` (service_role, gitignored).
Die Seiten selbst nutzen den anon-Key.

Login für beide Apps: info@xmedia24.com, gleiches Passwort.

## Wo was liegt

| Was | Pfad |
|---|---|
| Pilot-Frontend | `business_hub_Dirk_STARTER/module/pilot/index.html` (eine Datei) |
| Pilot-Deploy | `module/pilot/deploy.js` |
| Pilot-Doku | `module/pilot/LIESMICH.md` |
| Sprachnachricht → Text | `module/pilot/transkript.py` (faster-whisper, läuft in der Cowork-Cloud, NICHT auf dem Mac) |
| Pilot-CLI für Claude | `business_hub_Dirk_STARTER/scripts/pilot.py` |
| Buchhaltungs-Pipeline | `business_hub_Dirk_STARTER/scripts/bh_ingest.py`, `bh_send.py`, `bh_html2pdf.py`, `scan_to_buchhaltung.py` |
| **Buchhaltungs-Frontend (LIVE)** | `business_hub_Dirk_STARTER/module/buchhaltung/dashboard/index.html` — **nicht** in x-media, siehe Abschnitt unten |
| Edge Functions, Migrationen, Archiv-Stand | `x-media/buchhaltungsassistent/` |
| Referenz Buchhaltung | `x-media/buchhaltungsassistent/BH-REFERENZ-AKTUELL.md` |

## Deploy Pilot

Voraussetzung: x-media-Ordner ist angefordert (siehe oben). Token aus
`x-media/API-KEYS.md` → Abschnitt „Hostinger" → „API Token" lesen.

```bash
cd module/pilot
python3 -c "import zipfile;z=zipfile.ZipFile('/tmp/pilot.zip','w',zipfile.ZIP_DEFLATED);[z.write(f,f) for f in ('index.html','icon.png')];z.close()"
export NODE_PATH=~/Documents/Claude/Projects/x-media/crm/node_modules
HOSTINGER_API_TOKEN=… node deploy.js /tmp/pilot.zip pilot.xmedia24.com
```

**Vor jedem Deploy:** Backup der alten `index.html` anlegen
(`index_BACKUP_vor_<was>_<JJJJMMTT>.html`) — so wurde es bisher gehalten.

## ⚠️ Buchhaltungs-Frontend: zwei Stände, nur einer ist live

Geklärt am 16.09.2026 — **`x-media/buchhaltungsassistent/live-hostinger/` ist NICHT die
laufende Seite**, trotz des Ordnernamens.

| Stand | Wo | Status |
|---|---|---|
| **LIVE** (`buchhaltung.xmedia24.com`) | `business_hub_Dirk_STARTER/module/buchhaltung/dashboard/index.html` | 19.778 Bytes, 15.09.2026. Spricht Supabase direkt über supabase-js an, verlinkt auf den Pilot. **Hier wird gearbeitet.** |
| **ALT** | `x-media/buchhaltungsassistent/live-hostinger/index.html` | 95.605 Bytes, Stand 03/2026, letzte Git-Änderung 23.05.2026, README sagt „⏸️ Pause". Ruft Edge Functions auf, die live nicht mehr benutzt werden. **Nur Archiv — kein Deploy von hier.** |

Sicherung der Live-Seite vom 16.09.2026:
`x-media/buchhaltungsassistent/backups/LIVE_buchhaltung.xmedia24.com_20260916.html`

**Vor jeder Änderung am Dashboard:** Backup anlegen, wie es dort schon gehalten wird
(`index_BACKUP_<JJJJ-MM-TT>_<vor-was>.html`).

Nebenbefund: Im Buchhaltungs-Repo ist kein Git-Credential-Helper hinterlegt und `gh` ist nicht
installiert — ein `push` fragt nach Zugangsdaten.

## Grenzen — wichtig

- Im Hub-Ordner AUSSCHLIESSLICH anfassen: `module/pilot/`,
  `module/buchhaltung/dashboard/` (Live-Frontend, freigegeben von Dirk am 16.09.2026)
  und die Scripts `pilot.py`, `bh_*.py`, `scan_to_buchhaltung.py`.
  Alles andere im Hub — `Aufgaben/`, `wissensbasis/`, `.claude/rules/`, `logs/` und der
  **übrige Inhalt von `module/buchhaltung/`** (Belege, Routing-Tabellen, Bewirtung) —
  gehört dem operativen Business-Hub und wird hier NICHT verändert.
- **Keine Migration auf `bh_*`-Tabellen ohne Dirks ausdrückliches Ja** — dort liegen echte Belegdaten.
- Service-Role-Key niemals ins Frontend, nie committen.
- Produktiv-Deploy nur mit Dirks Freigabe.
- Erst lesen, dann ändern: `index.html` ist eine gewachsene Single-File-App.
  Vor größeren Umbauten die Struktur erfassen, nicht drauflosschreiben.

## Skill

`buchhaltungsassistent` beschreibt die Buchhaltungs-App — laden, wenn an
DATEV-Routing, `bh_belege` oder der Beleg-Pipeline gearbeitet wird.
Er kennt den Pilot noch nicht; Pilot-Wissen steht in `module/pilot/LIESMICH.md`.

## Arbeitsweise

- Vor unumkehrbaren Aktionen (Deploy, Migration, Datei löschen): Doppel-Check und Rückfrage.
- Wenn etwas nicht funktioniert: sofort sagen, nicht still übergehen.
- Jede Änderung an `index.html` am Ende gegenlesen, bevor deployt wird.
