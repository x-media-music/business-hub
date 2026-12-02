# Obsidian-Integration in den Business-Hub — PLAN

**Typ:** Thema / Technik-Setup
**Status:** ⚠️ ENTWURF — Freigabe durch Dirk offen
**Erstellt:** 03.09.2026
**Auslöser:** Video „Obsidian + Claude Code: So baust du dein zweites Gehirn" (Julian Ivanov, 36 min)

---

## Das Wichtigste in drei Sätzen

Der Hub **ist** bereits ein Obsidian-Vault — Markdown, Ordner, lokal. Obsidian fügt kein neues
System hinzu, sondern ein **Fenster + eine Handy-Hand** auf das, was schon da liegt.
Der eigentliche Gewinn ist nicht „zweites Gehirn", sondern: **Infos, die heute an Claude
vorbeilaufen (Apple Notes, WhatsApp, Gedanken unterwegs), landen endlich im Hub.**

---

## 1. Befund — was die Analyse ergeben hat

| Messung | Wert | Bedeutung |
|---|---|---|
| Hub-Größe | 544 MB | davon 257 MB `module/`, 110 MB `backups/` |
| Markdown-Dateien | 87 | der eigentliche „Gehirn"-Anteil |
| Wissensbasis-Einträge | 27 (128 KB) | klein — aber gut gepflegt |
| PDFs / HTML-Entwürfe | 429 / 363 | Aktenschrank, gehört NICHT in den Vault-Index |
| Aufgaben gesamt | 287 | in `module/aufgaben/aufgaben.csv` |
| **davon OFFEN** | **119** | viele fällig seit Juli 2026 → **überfällig** |
| Apple Notes | ~60+, bis 2013 zurück | gemischt: Business, Repertoire, Zugangsdaten, Privat |

### Die Kernerkenntnis zu den Aufgaben

119 offene Aufgaben, ein großer Teil seit sechs Wochen überfällig. Das ist **kein reines
Werkzeugproblem** — aber die Werkzeugkette macht es schlimmer:

```
aufgaben.csv  →  (MCP-Sync, IDs, Kommentare)  →  Todoist  →  Dirk
   Claude schreibt hier          Reibung           Dirk hakt hier ab
```

Drei Orte, zwei Richtungen, ein Sync, der bei jeder Session laufen muss. Todoist ist ein
**separates Silo**, das Dirk aktiv aufsuchen muss — und in dem eine Aufgabe ohne den
zugehörigen Vorgang dasteht.

---

## 2. Entscheidung: Aufgaben nach Obsidian (Korrektur der ersten Einschätzung)

> In der ersten Analyse hatte ich abgeraten („drittes System"). **Das war falsch**, weil ich
> nicht wusste, dass Dirk mit Todoist nicht arbeiten mag. Richtig ist: Obsidian **ersetzt**
> Todoist, es kommt nicht dazu. Aus drei Orten werden zwei.

### Zielbild

```
Markdown-Checkbox im Hub  ←→  Dirk (Mac + Handy)
        ↑
     Claude schreibt/liest direkt — keine IDs, kein Sync, kein MCP
```

### Kann Obsidian das? — Ja.

Das **Tasks-Plugin** (Community, kostenlos, Mac + iOS) kann alles, was hier gebraucht wird:

| Anforderung | Tasks-Syntax |
|---|---|
| Fälligkeitsdatum | `📅 2026-09-15` |
| Priorität | `⏫` hoch · `🔽` niedrig |
| Wiederholung (GEMA, Zinsabgrenzung) | `🔁 every year on December 15th` |
| Kategorie | `#booking` `#zahlung` `#wiedervorlage` `#frist` |
| Erledigt-Datum | wird automatisch gesetzt |
| Abfrage über alle Dateien | ` ```tasks `-Block mit Filter |

Beispiel einer echten Aufgabe:

```markdown
- [ ] Tospann/TS Veranstaltungstechnik — Eingangsrechnung Backline Rothaus prüfen + überweisen
      📅 2026-09-10 ⏫ #zahlung
      - Bezug: [[TS-Veranstaltungstechnik]] · RE liegt in module/buchhaltung/eingang
      - ⚠️ Darlehens-Check nicht nötig (kein Darlehensnehmer)
```

Und ein Dashboard, das sich selbst füllt:

````markdown
## Überfällig
```tasks
not done
due before today
sort by due
```
````

### Vorgeschlagene Struktur

```
Aufgaben/
  DASHBOARD.md        ← überfällig / heute / 7 Tage / nach Kategorie (Tasks-Queries)
  booking.md
  zahlungen.md
  wiedervorlagen.md
  event-orga.md
  fristen.md
  archiv/2026.md      ← erledigte Aufgaben mit Historie
```

Später (Ausbaustufe): Aufgaben wandern in die **Vorgangs-Notiz** selbst — die Aufgabe zum
Weinfest Breisach steht dann in `wissensbasis/W/Weinfest-Breisach.md`, das Dashboard sammelt
sie trotzdem ein. Das ist der eigentliche Obsidian-Vorteil: **Aufgabe steht neben ihrem Kontext.**

### ⚠️ Vor der Migration: Durchforsten

119 Aufgaben mit sechs Wochen Rückstand in ein neues Tool zu schieben, verschiebt nur das
schlechte Gewissen. **Erst Triage, dann Umzug:**

1. Claude legt eine Liste aller 119 offenen Aufgaben vor, gruppiert nach Kategorie
2. Dirk entscheidet pro Block: **weiter / erledigt / gestrichen**
3. Nur was übrigbleibt, zieht um

Erfahrungswert: von 119 überleben erfahrungsgemäß 40–60. Mit denen lässt sich arbeiten.

### Was mit `aufgaben.csv` und Todoist passiert

- `aufgaben.csv` wird zum **Archiv** (bleibt für die Historie, wird nicht mehr fortgeschrieben)
- Todoist-Projekt „Hub Aufgaben" wird **stillgelegt** (nicht gelöscht — erst nach 4 Wochen Probebetrieb)
- Todoist-Projekt **„Für Claude" bleibt** — das ist Dirks Zuruf-Kanal und funktioniert
- `module/aufgaben/TODOIST_SYNC.md` wird durch `AUFGABEN_OBSIDIAN.md` ersetzt
- `.claude/rules/04_aufgaben_fristen.md` wird angepasst

---

## 3. Apple Notes → Obsidian

### Warum das der wertvollste Teil ist

Claude kann Apple Notes zwar heute schon über den MCP **lesen** — aber:
- niemand schaut dort systematisch rein
- die Notizen sind nicht mit dem Hub verknüpft
- Claude kann sie nicht strukturieren, nur zitieren

In den Notizen liegt echtes Hub-Material, das bisher nirgends ankommt. Stichproben:
`Homepages:` · `CRM x-media` · `DATEV Upload - NEU` · `Musiker-Gesucht:` · `Fotografen upload:`
· `Ideen Websites` · `Startprompt: Google-Ads-Kampagne Veranstalter-Akquise` · `VR Bank
Sommerfest Spielzeiten:` · `Rechtsanwalt Poser, Hamburg` · `Beaconiq SEO Tool` ·
`Einlasspiktogramme Verbotene Gegenstände` · diverse Songtitel (= Repertoire-Material)

### Wie

Offizielles **Importer-Plugin** von Obsidian (Einstellungen → Community-Plugins):

- macOS only (läuft also auf dem Mac, nicht am Handy)
- übernimmt Tabellen, Bilder, Handschrift, Scans, PDFs, Links
- **passwortgeschützte Notizen werden übersprungen**
- Ordnerstruktur wird nur eingeschränkt übernommen

### 🔴 KRITISCH — vor dem Import

In den Apple Notes liegen **Zugangsdaten**. Mindestens diese zwei sind aufgefallen:

- `Supabase Datenbank Passwort`
- `Wiederherstellung Schlüssel`

Der Hub ist ein **Git-Repo mit Push nach GitHub**. Würden diese Notizen mitimportiert und
committet, wären die Zugangsdaten dauerhaft in der Git-Historie — auch nach dem Löschen.

**Ablauf deshalb zwingend:**

1. Import **nicht** direkt in den Hub, sondern in einen **Zwischenordner außerhalb** des Repos
   (z. B. `~/Desktop/notes_import/`)
2. Claude sichtet und sortiert: Business / Repertoire / **Zugangsdaten** / Privat
3. Zugangsdaten → Dirk trägt sie manuell in den **Schlüsselbund** oder `scripts/*.env` ein,
   sie kommen **nie** in den Vault
4. Privates → bleibt draußen oder in einen separaten, nicht-git-Ordner
5. Erst der geprüfte Rest wandert in `wissensbasis/` bzw. das passende Modul
6. Danach: **Apple Notes wird stillgelegt** (nur noch Privates), sonst entsteht ein viertes Silo

---

## 4. WhatsApp

Hier laufen viele Absprachen mit Musikern, Technikern und Veranstaltern — und **nichts davon
kommt im Hub an.** Drei Wege, unterschiedlich aufwendig:

| Weg | Aufwand | Wofür | Empfehlung |
|---|---|---|---|
| **A · iOS-Teilen-Menü → Obsidian** | 0 € · 10 Min | einzelne Nachrichten unterwegs in `00_Inbox/` schieben, Claude sortiert ein | ⭐ **sofort machen** |
| **B · Chat-Export (.txt)** | 0 € · pro Fall 2 Min | eine komplette Event-Absprache in den Vorgang übernehmen | auf Zuruf |
| **C · WhatsApp Business Cloud API + n8n** | mehrere Tage · Meta-Verifizierung · laufende Kosten | Veranstalter-Anfragen automatisch ins CRM | **eigenes Projekt, später** |

Wichtig: Die WhatsApp-App auf dem Mac ist **nicht auslesbar** — es gibt keinen automatischen
Weg an die Nachrichten heran. Weg A ist deshalb nicht der Notbehelf, sondern die realistische
Dauerlösung für den Alltag.

---

## 5. Vault-Zuschnitt, Sync und Sicherheit

### Vault = Hub-Ordner, mit Ausschlussliste

```
Vault-Root: /Users/dirkwoehrle/Documents/Claude/Projects/business_hub_Dirk_STARTER

Ausgeschlossen (Einstellungen → Dateien & Links → Ausgeschlossene Dateien):
  backups/    logs/    .git/    scripts/    module/buchhaltung/eingang/
```

`.obsidian/` kommt in die `.gitignore` (Plugin-Einstellungen gehören nicht ins Repo).

### Handy-Sync — nur ausgewählte Ordner

**Obsidian Sync**, 4 $/Monat bei Jahreszahlung. Selektiv, und zwar bewusst:

| Synchronisieren ✅ | NICHT synchronisieren ❌ | Grund |
|---|---|---|
| `Aufgaben/` | `scripts/` | Zugangsdaten in `*.env` |
| `wissensbasis/` | `module/kontakte/` | personenbezogene Daten, DSGVO |
| `00_Inbox/` | `module/booking/vertraege/` | Verträge Dritter |
| `MEMORY.md` | `module/buchhaltung/` | 429 PDFs, 257 MB |
| Modul-READMEs | `backups/` `logs/` | Ballast |

iCloud Drive als Alternative wäre kostenlos, ist aber auf einem Git-Repo konfliktanfällig —
**nicht empfohlen.**

### Plugins

| Plugin | Zweck | Pflicht? |
|---|---|---|
| **Tasks** | Aufgaben mit Datum, Wiederholung, Abfragen | ✅ ja |
| **Importer** | Apple-Notes-Import | ✅ ja (einmalig) |
| **Templater** | Vorlagen für Vorgangs-Notizen | optional |
| ~~Claudian~~ | Claude Code in Obsidian | ❌ **nein** — siehe unten |

---

## 5b. Vault-Zuschnitt: Warum NICHT `_dach` (geprüft 03.09.2026)

Dirk fragte, ob `_dach` der bessere Vault wäre — „dann wäre auch Alfred integriert".
Nachgeschaut: **beides trifft nicht zu.**

### Die tatsächliche Ablage

```
~/Alfred-Wissensbasis/                 ← Alfred (Ebene 1) — im BENUTZERORDNER,
                                          nicht unter Projects/
~/Documents/Claude/Projects/
   ├── _dach/                          ← 160 KB, 4 Dateien, eigenes Repo
   │                                     (ki-betriebssystem-dach) — reiner Wegweiser
   ├── business_hub_Dirk_STARTER/      ← 544 MB, eigenes Repo (business-hub)
   └── x-media/                        ← technisches Gehirn, eigenes Repo
```

- **`_dach` ist kein Dachordner, sondern ein Geschwister-Ordner.** Als Vault geöffnet
  zeigte er ganze **drei Markdown-Dateien** (CLAUDE.md, dessen Backup, COWORK-START-SNIPPET.md).
- **Alfred liegt außerhalb von `Projects/`.** Auch ein Vault über `Projects/` erfasst ihn nicht.
  Alle Alfred-Pfade in `_dach/CLAUDE.md` zeigen auf `~/Alfred-Wissensbasis/…`.

### Bewertung der Möglichkeiten

| Vault | Enthält | Urteil |
|---|---|---|
| `_dach` | 3 MD-Dateien | ❌ bringt nichts |
| `business_hub_Dirk_STARTER` | operatives Gehirn | ✅ richtig für den Probebetrieb |
| `Projects/` | `_dach` + business_hub + x-media | ⭐ das eigentliche Ziel |
| `~/` (Benutzerordner) | alles inkl. Alfred | ❌ viel zu groß, Sync unbeherrschbar |

### Entscheidung

1. **Probebetrieb im Hub** — dort liegt alles Geplante (Aufgaben, Wissensbasis, Apple Notes).
2. **Danach auf `Projects/` erweitern.** Voraussetzung: **x-media muss für Claude freigegeben
   werden**, sonst sieht Dirk in Obsidian mehr, als Claude erreichen kann.
3. **Die `00_Inbox/` gehört nach `_dach/`.** Der Wegweiser ist genau der richtige Ort für
   Notizen, deren Ziel noch nicht feststeht — Routing ist die Aufgabe des Dachs.
4. **Alfred bekommt einen eigenen, zweiten Vault** (`~/Alfred-Wissensbasis/`), falls gewünscht.
   Obsidian kann mehrere Vaults, Umschalten unten links. Das spiegelt die Architektur:
   Alfred ist Ebene 1, die Gehirne sind Ebene 2 — sie bleiben getrennt.

### Zu beachten bei `Projects/` als Vault

- `.obsidian/` läge dann in `Projects/` und damit in **keinem** Repo → Obsidian-Einstellungen
  werden von GitHub nicht mitgesichert. Beim Mac-Umzug daran denken (→ `UMZUG.md`).
- Drei Repos in einem Vault ist technisch unproblematisch, aber die Git-Disziplin bleibt
  **pro Repo** bestehen.
- Die Ausschlussliste muss dann auch x-media abdecken (`node_modules/`, Build-Ordner o. ä.).


---

## 6. Was ausdrücklich NICHT gemacht wird

| Nicht machen | Begründung |
|---|---|
| **Claudian-Plugin** | Claude im Obsidian-Fenster hat **keine MCPs**: kein Supabase-CRM, kein Kalender, keine Kontakte, kein Mailversand. Das wäre ein Rückschritt. Dirk arbeitet weiter über Cowork. |
| **CRM nach Obsidian** | Supabase bleibt die Quelle der Wahrheit für Anfragen/Angebote/Verträge. |
| **Buchhaltung nach Obsidian** | DATEV-Kette und Belegfluss bleiben unberührt. |
| **Todoist-Projekt „Für Claude" abschalten** | Funktioniert, ist Dirks Zuruf-Kanal. |
| **Vault-Neubau nach Video-Vorlage** | Der Hub ist gewachsen und besser als jede Vorlage. |

---

## 7. Phasenplan

| Phase | Wer | Aufwand | Inhalt | Risiko |
|---|---|---|---|---|
| **0 · Anschauen** | Dirk | 30 Min | Obsidian installieren, Hub-Ordner als Vault öffnen, Ausschlussliste setzen, `.obsidian/` in `.gitignore` | **null** — auf der Platte ändert sich nichts |
| **1 · Aufgaben-Triage** | Claude + Dirk | 1 Session | 119 offene Aufgaben durchgehen: weiter / erledigt / gestrichen | null (nur CSV, mit Backup) |
| **2 · Aufgaben umziehen** | Claude | ~1 h | Tasks-Plugin, `Aufgaben/`-Struktur, Dashboard, überlebende Aufgaben als Markdown, Regel 04 anpassen | gering — CSV bleibt als Archiv |
| **3 · Probebetrieb** | Dirk | 2–4 Wochen | Aufgaben nur noch in Obsidian abhaken. Todoist „Hub Aufgaben" ruht, wird nicht gelöscht | gering — Rückweg offen |
| **4 · Apple Notes** | Claude + Dirk | 1–2 Sessions | Import in Zwischenordner, Sichtung, **Zugangsdaten aussortieren**, Rest einsortieren | ⚠️ **Secrets** — siehe Abschnitt 3 |
| **5 · Handy + Inbox** | Dirk + Claude | 1 h | Obsidian Sync selektiv, `00_Inbox/`, iOS-Teilen für WhatsApp, neue Regel „Inbox bei Session-Start leeren" | gering |
| **6 · Wikilinks** | Claude | ~1 h | Wissensbasis auf `[[Wikilinks]]` + Frontmatter, `wissensbasis_index.py` anpassen | gering |
| *später* | — | — | WhatsApp Business API via n8n | eigenes Projekt |

**Phase 0 kann Dirk heute machen, ohne dass irgendetwas kaputtgehen kann.**

---

## 8. Offene Entscheidungen für Dirk

1. **Aufgaben-Umzug: ja?** → dann startet Phase 1 mit der Triage-Liste
2. **Obsidian Sync für 4 $/Monat: ja?** → sonst bleibt alles Mac-only, und der halbe Nutzen fällt weg
3. **Apple Notes: komplett stilllegen oder für Privates behalten?**
4. **WhatsApp: Weg A reicht — oder soll das Business-API-Projekt auf die Liste?**
5. **`Ansicht Dokumente/hub_Owner/`** — soll das das Staging für Obsidian werden, oder bleibt es wie es ist?

---

## Anhang: Quelle

- Video: „Obsidian + Claude Code: So baust du dein zweites Gehirn" — Julian Ivanov,
  36:23, 178.233 Aufrufe, Kapitel: 5 Vorteile · Setup · Ordnerstruktur · CLAUDE.md-Onboarding ·
  Tägliche Arbeit · Fortgeschrittene Workflows · Compound-Effekt · 5 Praxistipps
  <https://youtu.be/NVUCQ-pzBn4>
- Tasks-Plugin: <https://github.com/obsidian-tasks-group/obsidian-tasks>
- Apple-Notes-Import: <https://obsidian.md/help/import/apple-notes>
- Preise: <https://obsidian.md/pricing> — App kostenlos, Sync 4 $/Monat (jährlich)
