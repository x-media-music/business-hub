# So funktionieren die Aufgaben ab jetzt

**Umgestellt am 03.09.2026.** Vorher lagen die Aufgaben in `module/aufgaben/aufgaben.csv`
und wurden nach Todoist gespiegelt. Jetzt liegen sie hier als Markdown — **eine Datei, in die
Dirk und Claude beide direkt schreiben.** Kein Sync, keine IDs, kein zweites Programm.

## Einmalig einrichten: Tasks-Plugin

1. `Cmd` + `,` → **Community-Plugins**
2. Falls „Eingeschränkter Modus" aktiv ist: **ausschalten**
3. **Durchsuchen** → nach `Tasks` suchen → **Installieren** → **Aktivieren**
4. `Aufgaben/DASHBOARD.md` öffnen

Ohne das Plugin funktionieren die Aufgaben trotzdem — nur das Dashboard bleibt leer.

## Die Dateien

| Datei | Inhalt |
|---|---|
| `DASHBOARD.md` | Überblick, füllt sich selbst |
| `booking.md` | Anfragen, Angebote, Verträge |
| `zahlungen.md` | Eingangsrechnungen, Zahlungseingänge |
| `wiedervorlagen.md` | Wenn-Dann-Schleifen, Nachfassen |
| `akquise.md` · `event-orga.md` · `sonstiges.md` | der Rest |

## Eine Aufgabe anlegen

```markdown
- [ ] Was zu tun ist 📅 2026-09-15 ⏫ #booking
    - **Bezug:** woher das kommt
    - **Notiz:** Details, Historie
```

| Zeichen | Bedeutung |
|---|---|
| `- [ ]` | offen · `- [x]` erledigt |
| `📅 2026-09-15` | Fälligkeitsdatum, immer JJJJ-MM-TT |
| `⏫` | hoch (überfällig) · `🔼` mittel (nächste 7 Tage) |
| `🔁 every year on December 15th` | wiederkehrend |
| `#booking` | Kategorie |

Die Zeichen musst du dir nicht merken: Im Dashboard oder in einer Datei `Cmd` + `P` →
„Tasks: Create or edit task" öffnet eine Eingabemaske.

## Wer macht was

- **Du** hakst ab, schreibst neue Aufgaben dazu, änderst Termine.
- **Claude** legt neue Aufgaben aus Mails und Vorgängen an, ergänzt Notizen, schließt Erledigtes.
- Beide arbeiten in derselben Datei. Was du am Mac oder am Handy änderst, sieht Claude sofort.

## Was mit den alten Systemen ist

- **`module/aufgaben/aufgaben.csv`** ist ab jetzt **Archiv**. Die vollständige Historie aller
  287 Vorgänge bleibt dort erhalten, sie wird aber nicht mehr fortgeschrieben.
- **Todoist-Projekt „Hub Aufgaben"** ruht. Es wird nicht gelöscht — falls der Probebetrieb
  nicht überzeugt, ist der Rückweg offen.
- **Todoist-Projekt „Für Claude"** bleibt unverändert dein Zuruf-Kanal.

## Probebetrieb

2 bis 4 Wochen. Danach entscheiden: bleibt es so, oder zurück zu Todoist.
