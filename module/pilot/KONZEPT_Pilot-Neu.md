# Pilot Neu – Konzept (Stand 28.11.2026, mit Dirk abgestimmt)

Klickbare Vorschau: https://claude.ai/artifact/73DtczgGa4DiXFmkh5p8p9 (nur Vorschau, ändert nichts am Pilot)

## Warum der Umbau
- 123 offene Aufgaben, 94 „überfällig“ (Freigaben bekommen Datum = heute, Datum wandert nie) → alles rot.
- Pro neuer Mail eine neue Freigabe statt eine pro Vorgang (z. B. Rothaus 4×) → wirkt wie „taucht wieder auf“.
- Karten sagen nicht, was zu tun ist; kein Ausblenden bis Datum; keine Reihenfolge.

## Beschlossen / gewünscht (Dirk)
1. Jede Karte: ein Satz „was tun“ + „Warum jetzt“ + passender Knopf (Freigeben / A–B entscheiden / Erledigt); Details nur aufgeklappt (Hintergrund, „Fertig, wenn …“, Verlauf).
2. Ein Vorgang = eine Karte; neue Antworten hängen sich an („Neue Antwort“).
3. Drei Orte: Jetzt · Später (ausgeblendet bis Datum: morgen / 3 Tage / Montag / Datum) · Warten auf andere (mit Nachfass-Tag).
4. Rot nur bei echter Frist; Wunschtermine rutschen still weiter.
5. „Jetzt“: Als Nächstes (eine Karte) · Heute wichtig · Schnell erledigt (<10 Min) · Rest eingeklappt. Buchhaltung/Zahlungen eigener eingeklappter Bereich.
6. Einmalige Aufräumrunde mit Vorschlag je Alt-Eintrag (erledigt / warten / später / streichen / Buchhaltung).
7. „Erledigt“-Knopf auch in Später und Warten; in Warten zusätzlich „Antwort ist da“.
8. „+ Neu“: tippen oder Sprachnachricht; Für wen: **An Claude** (Claude entscheidet selbst Pilot/CRM/beides) oder **Nur für mich**; Wann: heute / morgen / ab Montag.
9. „↻ Abrufen“: startet den Wächter sofort.
10. Pro Karte „✎ Auftrag geben“ (tippen/diktieren), z. B. „Schreib Tobi, dass …“ → Claude baut Entwurf → Karte zeigt „Claude schreibt …“ → fertig: Karte blau, oben „● Entwurf fertig“, Bereich „Bereit zur Freigabe“ mit An/Betreff/Text und Freigeben & senden / Ändern … / Verwerfen.
11. **Push aufs Handy, wenn ein Entwurf fertig ist** (Dirk: „push … ja!“).

## Nächster Schritt
Umbau der echten Pilot-App (pilot.xmedia24.com) nach diesem Muster + Anpassung Wächter/Briefing (Vorgang statt Mail, Datumslogik, Push bei fertigem Entwurf). Danach Lagebild-Funktionen in den Pilot übernehmen.

## Umgesetzt 28.11.2026 (Testphase)
- Neue Ansicht live: https://pilot.xmedia24.com/neu.html (alte `index.html` bleibt; Backup `index_BACKUP_vor_pilot-neu_20261128.html`).
- Supabase `pilot_aufgaben` um Felder ergänzt: naechster_schritt, warum, frist_art, sichtbar_ab, aufwand_min, rang, entwurf_status, neu_seit, neu_text, aufraeum_vorschlag, optionen.
- `scripts/pilot.py neu/setz` kennen die neuen Schalter (--schritt, --warum, --frist-art, --sichtbar-ab, --aufwand, --rang, --entwurf-status, --optionen, --neu-text, --aufraeum).
- Regeln: `.claude/rules/09_pilot_neu.md`; Wächter- und Morgen-Briefing-Prompt angepasst (Vorgang statt Mail, Aufträge, Push bei fertigem Entwurf, Datumspflege).
- Erstbefüllung: 13 Aufgaben mit Schritt/Warum/Rang, 13 Aufräum-Vorschläge.
- „↻ Abrufen“ öffnet das Lagebild (dort startet „Jetzt abrufen“ den Wächter) – direkt aus der Web-App ist kein Start möglich.
