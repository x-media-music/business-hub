# Prompt für die neue Session — Supabase-Kostenumbau

> Alles ab der Trennlinie in eine neue Session kopieren.
> Erstellt am 07.09.2026. Vorarbeit: Analyse der Rechnung OSTLMN-00008 + Management-API-Auswertung.

---

Lies zuerst `/Users/dirkwoehrle/Documents/Claude/Projects/_dach/CLAUDE.md`, danach `/Users/dirkwoehrle/Documents/Claude/Projects/x-media/CLAUDE.md`. Das hier ist **technische Arbeit** — der Ordner `x-media` ist Dein Arbeitsbereich. Der Business-Hub-Ordner ist mitverbunden, aber nur für die Nachpflege am Ende.

## Auftrag

Die Supabase-Kosten der x-media music GmbH von **45 auf 25 USD im Monat** senken (240 USD/Jahr) — aber **erst absichern, dann umbauen**. Arbeite so weit wie möglich selbstständig. Ich logge mich im Browser bei Supabase ein, damit Du das Dashboard sehen und bedienen kannst. Frag mich vor jedem Klick, der etwas verändert.

## Ausgangslage (bereits ermittelt, nicht neu recherchieren)

Organisation `rcsbcluoyopcdquhhhat` „x-media music GmbH", Plan **Pro**, Region eu-central-1.

| Projekt | Ref | Größe | Edge Functions | Storage |
|---|---|---|---|---|
| x-media CRM | `vrntqlmrxlbnhetskwjw` | 21 MB | 3 | 477 Objekte / 483 MB |
| musiker-gesucht | `rnztxhbsccnldagxjryt` | 13 MB | 0 | – |
| Buchhaltungsassistent | `hsvpjtpzsnfdpibdkxut` | 14 MB | 15 | 279 Objekte / 62 MB |

Rechnung vom 06.09.2026: 25 USD Pro Plan + 30 USD für 3× Micro-Compute − 10 USD Compute-Guthaben = **45 USD**. Die Nutzung kostet **nichts** — Egress 33 von 250 GB, Functions 31 von 2 Mio., Storage 545 MB von 100 GB. Einziger Hebel ist die Anzahl der Projekte.

**Beschlossener Zielzustand:** CRM bleibt allein in der Pro-Organisation (25 USD, inkl. täglicher Backups). musiker-gesucht und Buchhaltungsassistent wandern in eine **zweite Organisation auf dem Free-Plan im selben Account** (0 USD). Das Freikontingent beträgt 2 Gratisprojekte pro Account, verteilbar auf mehrere Organisationen — die beiden passen exakt hinein.

**Nicht anfassen:** Es gibt einen zweiten Supabase-Account (BeaconIQ + Setlistmaker, beide aktiv, Free). Der ist mit seinen zwei Freiplätzen voll und spielt hier keine Rolle.

## Reihenfolge

### Phase 1 — Absicherung (vor dem Transfer, das ist der wichtige Teil)

1. **Edge Functions sichern.** Im Buchhaltungsprojekt liegen 15 Functions, im CRM 3. Laut Projektdokumentation gibt es dafür kein Git-Repo — der Code existiert möglicherweise nur in Supabase. Erst prüfen, ob er lokal schon irgendwo liegt; wenn nicht, per Supabase-CLI herunterladen, in ein Repo legen und committen. Schlag mir vor, in welches Repo. **Das ist das größte Einzelrisiko und besteht schon heute, unabhängig vom Umbau.**
2. **Nächtliches Backup bauen** für die beiden Projekte, die auf Free wandern: `pg_dump` der Datenbank plus die 62 MB Storage des Buchhaltungsprojekts, Ziel Dropbox. Bevorzugt als n8n-Workflow auf dem VPS (läuft 24/7), nicht als launchd-Job auf dem Mac — der ist nicht immer an. Aufbewahrung und Zielordner schlägst Du vor.
3. **Keep-alive-Ping** in n8n, täglich je Projekt, eine simple Abfrage. Free-Projekte pausieren nach 7 Tagen ohne Aktivität und sind 90 Tage danach endgültig weg.
4. **Vollständigen Dump beider Projekte ziehen und ablegen**, bevor irgendetwas transferiert wird.

### Phase 2 — Umbau (Dashboard, ich bin dabei)

5. Zweite Organisation auf dem **Free-Plan** anlegen.
6. `rnztxhbsccnldagxjryt` und `hsvpjtpzsnfdpibdkxut` per **Projekt-Transfer** dorthin verschieben. Laut Supabase-Doku bleiben Projekt-Ref, URLs und API-Keys gleich, PWA, n8n und Hub-Scripts müssen **nicht** angepasst werden; beim Wechsel Pro → Free sind 1–2 Minuten Downtime möglich. **Bitte vorher gegenprüfen, ob das wirklich so ist** — falls sich doch etwas ändert, brauchen wir vorher eine Liste aller Stellen mit den Keys.
7. **Danach verifizieren:** musiker-gesucht.com erreichbar, Buchhaltungs-PWA funktioniert, die n8n-Workflows laufen, die Hub-Scripts kommen durch, beide Projekte stehen auf ACTIVE_HEALTHY.

### Phase 3 — Nachpflege

8. Am **06.10.2026** die nächste Rechnung gegenprüfen: Sie muss auf 25 USD stehen.
9. Das Skill `buchhaltungsassistent` enthält noch die **alten DATEV-Uploadmail-Adressen** (b967094d…, 7dd27b65…, 1dca708b…, 00c798b5…). Die wurden am 03.08.2026 ersetzt; die gültigen stehen in `.claude/rules/03_buchhaltung.md`. Bitte korrigieren.
10. Wissensbasis, Memory und die beiden Aufgaben in `Aufgaben/sonstiges.md` (fällig 18.09. und 21.09.) aktualisieren.

## Regeln

- **Kein Projekt löschen.** Es wird nur transferiert.
- Vor jeder verändernden Aktion im Dashboard und vor jedem Deploy: kurz fragen (OWNER-GATE).
- Keine Zahlungen, keine Plan-Upgrades ohne meine ausdrückliche Freigabe.
- Wenn Du beim Absichern feststellst, dass etwas fehlt oder anders ist als hier beschrieben: sag es sofort, nicht still weitermachen.

## Warum die Buchhaltungsdaten wichtig sind

Nicht wegen des Finanzamts — die App ist meiner echten Buchhaltung vorgelagert, die aufbewahrungspflichtigen Belege liegen in DATEV und in der Dropbox. Es geht um den Betrieb: `bh_belege` enthält mit `pdf_hash` das Dublettengedächtnis für 359 Belege (ohne das gehen Belege ein zweites Mal an DATEV), `bh_regeln` und `bh_absender_regeln` die gelernte Absender-zu-Box-Zuordnung, `bh_protokoll` den Nachweis, was wohin ging.
