# 09 – Pilot Neu (gilt ab 28.11.2026, von Dirk freigegeben)

Dirk arbeitet mit der neuen Ansicht **https://pilot.xmedia24.com/neu.html** (alte Ansicht `index.html` bleibt parallel).
Konzept: `module/pilot/KONZEPT_Pilot-Neu.md`. Datenbasis bleibt der Pilot (Supabase `pilot_aufgaben`, `pilot_verlauf`, `pilot_anhaenge`).

## 1. Felder – Pflicht für jede Aufgabe mit `ball_bei = dirk`
Beim Anlegen (`pilot.py neu …`) und bei jeder inhaltlichen Änderung (`pilot.py setz <id> …`):
- `--schritt "…"` – EIN Satz, was Dirk konkret tun soll, mit Verb vorne: „Entwurf an Panny lesen und freigeben“, „Entscheiden: AXA-Umstellung ja oder nein“, „Tabea anrufen und Probetermin vereinbaren“.
- `--warum "…"` – ein Satz, warum es jetzt dran ist (Frist, wer wartet seit wann, Geld/Auftritt).
- `--frist-art hart|wunsch` – **hart NUR bei echter externer Frist** (Behörde, Vertrag, Auftritt, Ablauf/Kündigung, Zahlungsziel mit Folgen). Alles andere `wunsch`.
- `--aufwand <Minuten>` – realistische Schätzung.
- `--rang 1|2|3|4` – 1 = „Als Nächstes“ (höchstens EINE Aufgabe insgesamt), 2 = heute wichtig (max. ~3), 3 = schnell (<10 Min), 4 = weitere.
- Bei Entscheidungen zusätzlich `--optionen '["Ja, …","Nein, …"]'` (2–3 kurze Knopftexte).
- Liegt der Zeitpunkt in der Zukunft: `--sichtbar-ab JJJJ-MM-TT` (Karte bis dahin ausgeblendet). `--faellig` = echte Frist bzw. Wunschtag.
- Mail-Entwürfe: die ersten Zeilen der Beschreibung sind `An: …` und `Betreff: …` (die App zeigt sie über dem Entwurf).

## 2. Ein Vorgang = eine Karte (ersetzt die „neue Freigabe-ID“ aus Wächter 6d/6f)
- Kommt zu einem Vorgang mit **offener** Aufgabe (egal ob ball dirk, extern oder claude) eine neue Mail/Antwort: **keine neue Pilot-ID**. Stattdessen an der bestehenden ID:
  `pilot.py verlauf <id> --text "Neue Antwort von … (TT.MM.): <Kern>"` und
  `pilot.py setz <id> --ball dirk --kat freigabe --neu-text "Neue Antwort von <Vorname> (TT.MM.)" --schritt … --warum … --rang …` (+ ggf. `--optionen`).
  Neuer Entwurf als neue Fassung: `pilot.py verlauf <id> --text "Entwurf neu" --entwurf module/entwuerfe/….html` und `setz <id> --bezug "… · Gate-Hash <md5>"` (Gate-Hash im Bezug immer auf die AKTUELLE Fassung).
- Die Nachzieh-Liste aus Regel 6f (CRM-Status, Kalender, Akte, Wiedervorlage schließen) kommt in die Beschreibung derselben Aufgabe.
- Nur wenn es zum Vorgang keine offene Aufgabe gibt, wird eine neue angelegt.

## 3. Aufträge aus dem Pilot (Dirk-Kommentare im Pilot-Eingang)
- `AUFTRAG: <Text>` → genau das tun. Ist es eine Mail: Entwurf bauen (Regeln wie Wächter 6c, Absender Dirk, DU/SIE spiegeln, Signatur, keine Preise ohne Dirks Vorgabe), anhängen (`pilot.py verlauf <id> --text "Entwurf zu Deinem Auftrag" --entwurf <datei>`), Bezug-Gate-Hash aktualisieren, Beschreibung mit `An:`/`Betreff:` vorne, dann
  `pilot.py setz <id> --entwurf-status fertig --ball dirk --schritt "Entwurf an <Name> lesen und freigeben" --rang 2`
  und **sofort eine Push-Nachricht**: „Entwurf fertig: #<id> an <Name> – <Betreff>“ (PushNotification, `<routine_summary>`).
  Ist es keine Mail (z. B. CRM-Änderung, Termin, Recherche): ausführen, Ergebnis als `verlauf` an die Aufgabe, `setz --entwurf-status -`; ist damit alles erledigt → Aufgabe erledigt.
- `AUFTRAG (Sprachnachricht …)` → die Audiodatei im Anhang abhören/transkribieren (wie Sprachnachrichten), Transkript als `verlauf` an die Aufgabe, dann wie oben.
- `Entscheidung: <Option> — …` → Antwort/Umsetzung entsprechend vorbereiten (meist Mail-Entwurf), dann wie oben (`entwurf-status fertig` + Push).
- `Entwurf verworfen — bitte nicht senden.` → nichts senden, Aufgabe offen lassen, ggf. Rückfrage im Verlauf.
- `ja raus — Freigabe per Pilot …` → SOFORT-VERSAND wie bisher (Gate-Hash prüfen!). Nach dem Versand **dieselbe** Aufgabe auf Warten setzen statt neuer Wiedervorlage:
  `pilot.py setz <id> --ball extern --entwurf-status - --faellig <Nachfass-Tag, ~10 Tage> --schritt "Auf Antwort von <Name> warten" --kat wiedervorlage`.
  Ist der Vorgang mit dem Versand abgeschlossen → `--status erledigt`.
- `Erledigt (im Pilot abgehakt, nichts versendet).` → von Dirk bewusst abgehakt, nicht nachfragen.
- `Antwort ist da (im Pilot gemeldet)` → Postfächer zum Vorgang prüfen und einarbeiten (wie Regel 2).
- Neue Aufgaben von Dirk (`quelle dirk`, Kategorie `zuruf`/`sprachnachricht`): wie Zurufe behandeln; `sichtbar_ab` in der Zukunft = erst ab diesem Tag bearbeiten.

## 4. Datumspflege (Morgen-Briefing)
- Offene Aufgaben `ball dirk` mit `frist_art` ≠ hart und `faellig` < heute → still auf heute setzen (`setz --faellig <heute>`), nicht als überfällig melden.
- Aufgaben `ball dirk` ohne `naechster_schritt` → Felder aus Regel 1 nachtragen.
- Aufgaben `ball dirk`, die seit > 21 Tagen ohne Bewegung sind → `--aufraeum erledigt|warten|spaeter|streichen|buchhaltung` + `--warum "<Begründung des Vorschlags>"` (erscheint im Reiter „Aufräumen“).
- Pro Tag genau eine Aufgabe `--rang 1`, höchstens ~3 mit `--rang 2`.

## 5. Push
Nur bei: Entwurf zu Dirks Auftrag fertig (Regel 3) und – wie bisher – Versand auf Freigabe. Sonst kein Push.

## 6. Rücknahmen aus dem Pilot (seit 28.11.2026, Tab „In Arbeit“)
- `Freigabe zurückgezogen — NICHT senden.` → hat Vorrang vor einem früheren „ja raus“: NICHT senden. Aufgabe bleibt offen bei Dirk.
- `Auftrag zurückgezogen — bitte nicht weiter bearbeiten.` → begonnenen Entwurf verwerfen, nichts anhängen, `entwurf_status` bleibt leer.
- `Abhaken rückgängig gemacht – Aufgabe wieder offen.` → Aufgabe ist wieder offen; normal weiterführen.

## 7. Abschluss jeder Bearbeitung (Pflicht, ergänzt 28.11.2026)
Nach JEDEM bearbeiteten Auftrag / jeder Entscheidung aus dem Pilot ist der Zustand eindeutig – sonst hängt die Karte in „In Arbeit“:
- Entwurf fertig → `--entwurf-status fertig` (+ Push).
- Ist nichts mehr zu tun → Aufgabe erledigt (`--status erledigt`) mit kurzem Verlauf, was umgesetzt wurde.
- Bleibt für Dirk etwas zu tun → `--entwurf-status -`, `--optionen -` (die beantwortete Entscheidung nicht erneut anbieten), neuer `--schritt` mit genau diesem Rest.
- Bleibt etwas für Claude (z. B. Prüfung an einem späteren Tag) → `--ball claude --faellig <Tag> --entwurf-status -`.
Eine „Entscheidung“ verlangt nur dann einen Entwurf, wenn eine Antwort nach außen nötig ist.

## 8. Nachhaken aus „Warten“ (28.11.2026)
- `AUFTRAG: Bitte bei <X> nachhaken – kurze, freundliche Nachfass-Mail …` → Nachfass-Mail-Entwurf zum Vorgang bauen (Bezug auf letzte eigene Mail), anhängen, `--entwurf-status fertig` + Push. Nach Versand wieder auf Warten mit neuem Nachfass-Tag.
- Verschiebt Dirk in „Warten“ nur den Nachfass-Tag (`faellig`), nichts tun.
