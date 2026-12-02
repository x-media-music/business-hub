# Aufgaben-Führung ab 03.09.2026 — Obsidian löst Todoist ab

**Ersetzt:** `TODOIST_SYNC.md` (dort steht der alte, jetzt ruhende Weg)

## Prinzip

`Aufgaben/*.md` im Hub-Root ist die **Quelle der Wahrheit**. Markdown-Checkboxen im Format des
Obsidian-**Tasks**-Plugins. Dirk und Claude schreiben beide direkt in dieselben Dateien.

```
Aufgaben/DASHBOARD.md   ← Tasks-Queries, füllt sich selbst
Aufgaben/booking.md · zahlungen.md · wiedervorlagen.md · akquise.md
         event-orga.md · sonstiges.md
Aufgaben/LIESMICH.md    ← Bedienung für Dirk
```

## Regeln für Claude

1. **Neue Aufgabe** → in die Datei der passenden Kategorie, unter `## Überfällig` oder
   `## Terminiert`, chronologisch einsortiert. Format:
   `- [ ] Titel 📅 JJJJ-MM-TT <Prio> #kategorie` plus eingerückt `**Bezug:**` und `**Notiz:**`.
2. **Priorität:** `⏫` wenn überfällig oder heute · `🔼` wenn in ≤ 7 Tagen · sonst keine.
3. **Erledigt** → `- [x]`, Datum und Grund an die Notiz anhängen. Nicht löschen.
4. **Abhaken durch Dirk ist KEIN OWNER-GATE-Ersatz.** Mails, Zahlungen und alles nach außen
   brauchen weiterhin die ausdrückliche Freigabe.
5. **Vor jedem Anlegen querprüfen** (Mail-Ausgang, Wissensbasis, verarbeitet.csv) — sonst
   entstehen Aufgaben für längst Erledigtes.
6. **Keine Doppelführung.** Nichts mehr nach Todoist „Hub Aufgaben" spiegeln, keine `[TD:]`-IDs
   mehr vergeben. Die alten `[TD:]`-Marker in den Notizen bleiben als Historie stehen.

## Was ruht

- `module/aufgaben/aufgaben.csv` — **Archiv**, wird nicht fortgeschrieben (287 Zeilen Historie).
- Todoist-Projekt „Hub Aufgaben" (`6h5pJ7fgQrJqM9C4`) — ruht, wird **nicht gelöscht**.
- Todoist-Projekt „Für Claude" (`6h33QX2Rp3VQCM6j`) — **bleibt aktiv**, Dirks Zuruf-Kanal.

## Rückweg

Probebetrieb 2–4 Wochen. Bei Abbruch: `aufgaben.csv` und die Todoist-Tasks stehen auf dem Stand
vom 03.09.2026; die seither in Obsidian entstandenen Aufgaben müssten zurückgeschrieben werden.

## Eingangskorb vom Handy: Apple-Notiz „📥 Hub Inbox"

Dirk erfasst unterwegs in der Apple-Notiz **„📥 Hub Inbox"** (tippen, per Siri, oder
WhatsApp → Teilen → Notizen). Claude liest sie **bei jedem Session-Start** (verankert in
`.claude/rules/00_core.md`, Punkt 4):

1. `list_notes` → `get_note_content` für „📥 Hub Inbox"
2. Je Zeile entscheiden: Aufgabe → `Aufgaben/<kategorie>.md` · Vorgang → passende Akte ·
   Dauerwissen → `wissensbasis/`
3. Notiz per `update_note_content` auf den leeren Kopf zurücksetzen
4. Dirk kurz berichten, was daraus geworden ist

**Nie kommentarlos verwerfen.** Unklare Zeilen bleiben stehen und werden nachgefragt.
Der Kopftext der Notiz (Anleitung + Trennlinie) bleibt beim Leeren erhalten.
