# Prompt für die x-media-Technik-Session — Pilot #150

> Erstellt 22.09.2026 im business_hub. Den Block unterhalb der Linie in die Technik-Session kopieren.
> Hub-Gegenstück: Pilot **#150** · betroffener Live-Vorgang: Pilot **#217** (Liggersdorf).

---

Die automatische Nachfass-Kette im CRM ist seit dem 14.08.2026 tot. Bitte finde die Ursache und repariere sie.

## Ausgangslage

CRM-Supabase `vrntqlmrxlbnhetskwjw`, Tabelle `anfragen`. Relevante Spalten:
`nachfass_auto` (bool) · `nachfass_stufe` (int) · `nachfass_1_am` (date) · `nachfass_2_am` (date) · `wiedervorlage_datum` (date).

Zuständig ist laut Skill `xmedia-n8n` der Workflow **`j6QrZZuKLRAQ0CkN` — „Auto Nachfass Check"**, Schedule täglich 09:00, SMTP-Credential `6APPQTDYHSVdPpIc`, auf dem VPS `n8n.srv1596684.hstgr.cloud`. Der manuelle Bruder ist `iHh6Nh9ERhIlVdhe` („Nachfass Email", Webhook `/nachfass-email`) — der funktioniert.

## Befund (Stand 22.09.2026, per SQL erhoben)

1. **Genau ein Lauf, danach nichts.** Jedes `nachfass_1_am` im gesamten Bestand trägt dasselbe Datum: **2026-08-14**. Neun Vorgänge stehen auf `nachfass_stufe = 1`, alle vom 14.08. Seitdem hat die Automatik nie wieder ausgelöst — obwohl laufend Wiedervorlagedaten ablaufen.
2. **Stufe 2 hat nie funktioniert.** `nachfass_2_am` ist im gesamten Bestand **ausnahmslos NULL**. Auch am 14.08. wurde nur Stufe 1 versandt. Die Bedingung aus der Doku (`nachfass_stufe < 2 AND NOW() - nachfass_1_am > INTERVAL '3 days'`) hat also entweder nie gegriffen oder der Zweig existiert nicht.
3. **Status und `nachfass_stufe` laufen auseinander.** Anfragen **576** und **599** stehen im Status „Angebot versandt 2x nachgehakt", haben aber `nachfass_stufe = 1`. Das Nachfassen wurde von Hand gemacht, der Zähler blieb stehen. Wenn die Automatik wieder anläuft, zählt sie ab einem falschen Stand weiter.
4. **Neu auflaufende Vorgänge hängen alle bei 0:** Anfragen **649, 658, 675, 682, 686, 663** — `nachfass_auto = true`, Wiedervorlage gesetzt, `nachfass_stufe = 0`, `nachfass_1_am` NULL.

## ⚠️ Das Wichtigste zuerst: kein Massenversand beim Reparieren

Sobald der Workflow wieder läuft, findet er einen **Berg abgelaufener Wiedervorlagen** — darunter Vorgänge, die längst erledigt sind. Konkret stehen mit `nachfass_auto = true` und abgelaufenem `wiedervorlage_datum` unter anderem:

- **Status `Fix`:** 544, 679, 634, 516 — gebuchte Auftritte
- **Status `Verloren`:** 613, 640, 643, 657 — abgesagte Vorgänge
- **Status `Vertrag versandt`:** 645, 607, 568, 608, 602
- **Status `Zusage mündlich`:** 631

Ein Nachfass „wie ist Ihr Stand zum Angebot?" an einen Kunden, mit dem der Vertrag längst steht, ist ein handfester Imageschaden. **Deshalb:**

- Den Workflow **erst im Trockenlauf** analysieren (Node deaktivieren, der die Mail sendet, oder auf eine Testadresse umbiegen) und die Trefferliste ausgeben lassen.
- **Vor der Reaktivierung** die Trefferliste an Dirk geben — erst nach seiner Freigabe scharf schalten.
- Die Auswahlbedingung muss abgeschlossene Vorgänge **ausschließen**. Vorschlag zur Diskussion: nur `status IN ('Angebot versandt', 'Angebot versandt 1x nachgehakt')` nachfassen; bei jedem Wechsel auf `Fix`, `Verloren`, `Storno`, `Archiv`, `Vertrag versandt` oder `Zusage mündlich` das Feld `nachfass_auto` automatisch auf `false` setzen.

## Auftrag

1. **Diagnose.** Läuft der Workflow `j6QrZZuKLRAQ0CkN` überhaupt noch (aktiv/deaktiviert)? Was sagen die Execution-Logs seit dem 14.08.2026 — gar keine Läufe, oder Läufe mit null Treffern, oder Fehler? Ist es der Schedule-Trigger, die Supabase-Abfrage, das SMTP-Credential oder die Filterbedingung?
2. **Ursache benennen**, bevor etwas geändert wird. Kein Blind-Fix.
3. **Stufe 2 mitprüfen** — dass `nachfass_2_am` im gesamten Bestand leer ist, deutet auf einen zweiten, älteren Fehler, unabhängig vom Ausfall seit August.
4. **Auswahlbedingung härten** wie oben beschrieben, damit abgeschlossene Vorgänge nie wieder in die Kette geraten.
5. **Trockenlauf** mit Trefferliste → an Dirk.
6. Erst nach seiner Freigabe reaktivieren, danach **einen echten Lauf beobachten** und das Ergebnis gegen die Trefferliste halten.
7. **Datenbereinigung vorschlagen** (nicht eigenmächtig ausführen): `nachfass_stufe` bei 576 und 599 an den tatsächlichen Status angleichen, `nachfass_auto` bei allen abgeschlossenen Vorgängen auf `false`.
8. **Monitoring.** Ein Ausfall dieser Art darf nicht wieder fünf Wochen unbemerkt bleiben. Vorschlag: der Workflow schreibt bei jedem Lauf eine Zeile mit Zeitstempel und Trefferzahl; bleibt sie mehrere Tage aus, meldet sich das System.

## Randbedingungen

- **Live-System.** Vor Änderungen am Workflow ein JSON-Backup nach `n8n-workflows/` ziehen.
- **OWNER-GATE:** kein scharfer Lauf, keine Mail an einen echten Kunden ohne Dirks ausdrückliches Ja.
- Keine Secrets committen.
- Ergebnis über `alfred_handoff.py` melden, wenn daraus eine dauerhafte Architekturentscheidung wird.

## Definition of Done

- Ursache schriftlich benannt.
- Workflow läuft wieder, ein beobachteter Lauf belegt es.
- Abgeschlossene Vorgänge können nicht mehr nachgefasst werden.
- Stufe 2 löst nachweislich aus oder ist als bewusst nicht genutzt dokumentiert.
- Monitoring steht.
- Rückmeldung an den Hub, damit **Pilot #150** geschlossen und die Handüberwachung (u. a. **#217** Liggersdorf) zurückgebaut werden kann.
