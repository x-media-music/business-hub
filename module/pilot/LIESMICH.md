# Business Pilot — Aufgabenbereich (Phase 1)

**Gebaut am 15.09.2026.** Probebetrieb — Obsidian läuft parallel unverändert weiter.

## Was das ist

Eine Seite für Aufgaben, auf der du **abhaken, kommentieren, verschieben und Zurufe loswerden**
kannst — am Mac wie am iPhone. Alles, was du dort hineinschreibst, liest Claude beim nächsten Lauf.
Die Buchhaltungs-App bleibt davon unberührt und läuft weiter wie bisher.

## Aufmachen

**https://pilot.xmedia24.com** — live seit 15.09.2026.
Anmelden mit **info@xmedia24.com** und dem Passwort der Buchhaltungs-App — es ist derselbe Zugang.

Neu veröffentlichen nach einer Änderung an `index.html`:

```bash
cd module/pilot
python3 -c "import zipfile;z=zipfile.ZipFile('/tmp/pilot.zip','w',zipfile.ZIP_DEFLATED);[z.write(f,f) for f in ('index.html','icon.png','.htaccess')];z.close()"
export NODE_PATH=/Users/dirkwoehrle/Documents/Claude/Projects/x-media/crm/node_modules
HOSTINGER_API_TOKEN=… node deploy.js /tmp/pilot.zip pilot.xmedia24.com
```

## Was du damit machen kannst

| Bereich | Was |
|---|---|
| **Heute** | alles, was in den nächsten 7 Tagen fällig ist |
| **Ball bei mir** | nur die Dinge, die wirklich du entscheiden musst |
| **Alle offenen** | die vollständige Liste |
| **+ Zuruf** | Aufgabe · Info · Idee · Frage an Claude — auch diktiert |
| **Erledigt** | die letzten 60 abgehakten |

Auf jeder Karte: **Dazu sagen…** (dein Kommentar an Claude) · Erledigt · +1 Woche ·
Ball an Claude / zu mir · 📎 Anhang (Foto, Screenshot, PDF).

Oben auf jeder Seite zwei Knöpfe:

- **🎤 Sprachnachricht** — antippen, sprechen, nochmal antippen. Während der Aufnahme zeigt ein
  Balken den Pegel: schlägt er nicht aus, hört dich das Mikrofon nicht. Ist die Aufnahme fast
  lautlos, fragt die Seite vor dem Speichern nach. Die Aufnahme landet sofort als
  eigene Notiz im Eingang; Claude hört sie beim nächsten Lauf ab und schreibt den Inhalt als Text
  in die Notiz. Gedacht für „gerade telefoniert, hier das Ergebnis".
  Läuft über https, das Mikrofon ist damit freigegeben — beim ersten Mal fragt Safari einmal nach.
- **✉️ Mail-Auftrag** — „Bitte schreib eine Mail an … mit folgendem Inhalt …". Du gibst Empfänger,
  Betreff und Stichpunkte an, Claude baut den Entwurf und legt ihn dir vor.
  **Gesendet wird nichts ohne dein ausdrückliches Ja.**

Statt zu tippen kannst du überall das Mikrofon der iPhone-Tastatur benutzen — das funktioniert
auch lokal und der Text steht sofort da.

## Wer ist dran?

Jede Aufgabe trägt, bei wem der Ball liegt. Die Listen sind danach gruppiert:

| Abschnitt | Was da steht |
|---|---|
| **Du bist dran** | wartet auf deine Entscheidung, deine Unterschrift, dein Telefonat |
| **Claude arbeitet daran** | hast du abgegeben — z. B. ein Mail-Auftrag, an dem ich sitze |
| **Warten auf andere** | Ball beim Kunden, bei der Technik, bei einer Behörde |

Ein Mail-Auftrag bleibt also sichtbar, steht aber unter „Claude arbeitet daran". Sobald der
Entwurf fertig ist, schiebe ich ihn zu **Du bist dran** — dann liegt er zur Freigabe bei dir.
Mit dem Knopf **→ zu mir / → an Claude** kannst du den Ball jederzeit selbst verschieben.
Der Reiter **Ball bei mir** zeigt nur deine Seite, ohne alles andere.

## Meine eigenen To-dos und „mit X besprechen"

Zwei Felder trennen deine Welt von der Hub-Welt, ohne dass du zwei Programme brauchst:

| Feld | Wirkung |
|---|---|
| **Für wen?** → *nur für mich* | Landet im Reiter **Meins**. Claude sieht es nicht in seinem Eingang, fasst es nicht an und nimmt es nicht in die Lesekopie auf. |
| **Besprechen mit** (z. B. *Alex*, *Emily*, *Werkstatt*) | Landet im Reiter **Besprechen**, nach Person oder Ort gruppiert. |

Beides ist beim Anlegen (**+ Neu**) und jederzeit unter **✏️ Ändern** einstellbar.

Wichtig für den Überblick: In **Heute** und **Diese Woche** steht weiterhin nur, was ein Datum hat —
egal ob Hub-Vorgang oder eigene To-do. Punkte, die du „bei Gelegenheit mit Alex" klären willst,
lässt du einfach ohne Datum; dann stehen sie nur in der Besprechen-Liste und stören nirgends.
In der kurzen Zeile erkennst du sie an 👥 (besprechen) und 🔒 (nur für mich).

**Ein Hinweis in aller Deutlichkeit:** „nur für mich" heißt *Claude arbeitet nicht damit* — nicht
*Claude kann es nicht sehen*. Alles liegt in derselben Datenbank. Für wirklich Privates ist der
Business Pilot nicht der richtige Ort.

## Entwürfe und Anhänge direkt in der Aufgabe (seit 21.09.2026, #200)

Klappst du eine Aufgabe auf, stehen ihre Anhänge gleich darin — kein Suchen im Dateisystem mehr:

| Art | Darstellung |
|---|---|
| **Mailentwurf (HTML)** | fertig formatiert, darüber **An** und **Betreff**. **⤢ größer** zieht ihn auf fast volle Höhe. Ältere Fassungen per „ältere Fassung anzeigen". |
| **PDF** | eingebettet am Mac; am iPhone über **⬇︎ öffnen** |
| **Foto / Screenshot** | als Bild, Antippen öffnet es groß |
| **Sprachnachricht** | mit Abspielknopf |
| sonst | **⬇︎ öffnen** lädt die Datei |

In der kurzen Zeile zeigt 📄, dass ein Entwurf dranhängt, 📎 einen sonstigen Anhang.
Skripte in Entwürfen laufen nicht (abgeschottete Vorschau); der Speicher bleibt privat.

Claude hängt Entwürfe so an:

```bash
python3 scripts/pilot.py neu --titel "Freigabe: …" --kat freigabe --ball dirk \
    --entwurf module/entwuerfe/<datei>.html --an "…" --betreff "…"
python3 scripts/pilot.py verlauf <nr> --text "Entwurf überarbeitet" --entwurf <neue_fassung>.html
```

Korrigieren direkt im Pilot (Stufe 2) folgt noch — bis dahin Änderungswünsche über „Dazu sagen …".

## Hell oder dunkel

Der Knopf **☀︎ / ☾** oben im Kopf schaltet um. Die Wahl bleibt auf dem jeweiligen Gerät
gespeichert — am Mac dunkel und am iPhone hell ist also möglich.

## Bereiche (Kategorien)

Unter den Reitern steht eine Leiste mit allen vorkommenden Bereichen: **alle Bereiche · booking ·
crm · zahlung · wiedervorlage · akquise · event-orga · technik · frist · …**
Ein Tipp filtert, nochmal tippen hebt den Filter auf. Beim Zuruf und beim Ändern einer Aufgabe
lässt sich der Bereich frei setzen — **crm** ist für Rückfragen aus dem CRM und aus der
Tannenbaum-Akquise gedacht.

## Damit es übersichtlich bleibt

- Die Liste zeigt **eine Zeile pro Aufgabe**: Datum, Titel, ein Punkt für die Wichtigkeit
  (rot = wichtig) und 💬, wenn dort noch ein ungelesener Kommentar von dir liegt.
- **Antippen klappt die Aufgabe auf** — erst dann erscheinen Notiz, Verlauf, Kommentarfeld und
  Knöpfe. Nochmal antippen schließt sie wieder.
- **Suchfeld** oben: durchsucht Titel, Notizen und Bezüge. Bei 90 offenen Vorgängen der
  schnellste Weg zu einem bestimmten.
- **Die vier Kacheln sind Filter**: überfällig · 7 Tage · bei mir · Belege.
- **Heute** ist die Startansicht: alles Überfällige und die nächsten sieben Tage — nicht mehr.
  Der ganze Rest steht unter *Alle offenen*, wenn du ihn sehen willst.

## Ändern, löschen, zurücknehmen

- **✏️ Ändern** — Titel, Notiz, Datum, Kategorie, Wichtigkeit und Ball bearbeiten. Genau richtig,
  wenn dir fünf Minuten später noch etwas Wichtiges einfällt.
- **🗑 Löschen** — zweimal antippen (die Sicherheitsabfrage steckt im Knopf selbst).
  Was du selbst angelegt hast und ich noch nicht gelesen habe, wird **wirklich gelöscht**,
  mitsamt Anhängen. Alles andere wandert in den Papierkorb und steht unter
  **Erledigt & gelöscht** — von dort kannst du es wieder öffnen.
- **✕ am Kommentar** — ein eigener Kommentar lässt sich zurücknehmen, solange ich ihn noch
  nicht gelesen habe.
- Im Zuruf-Formular gibt es **Zurücksetzen**, wenn du neu anfangen willst.

Die Kachel **Belege** oben rechts zeigt, wie viele Belege in der Buchhaltungs-App auf dich warten,
und führt mit einem Tipp dorthin.

## Aufs iPhone legen

In **Safari** `pilot.xmedia24.com` öffnen → Teilen-Symbol → **Zum Home-Bildschirm**.
Dann liegt Business Pilot als Symbol neben den Apps. Safari, nicht Chrome — nur so klappt
das Ablegen und der Mikrofon-Zugriff für Sprachnachrichten.

## Was Claude macht

- Legt neue Aufgaben an, ergänzt den Verlauf, schließt Erledigtes.
- Liest bei **jedem Lauf** deine Kommentare und Zurufe (`python3 scripts/pilot.py inbox`)
  und quittiert sie sichtbar, sobald sie eingearbeitet sind.
- Schreibt eine **Lesekopie** nach `module/pilot/AUFGABEN_LESEKOPIE.md` und eine vollständige
  Sicherung nach `module/pilot/export.json` — falls Supabase je ausfällt, ist nichts verloren.

## Zahlungen überwacht der Pilot nicht

Regel von Dirk, 20.09.2026:

- Ist eine Eingangsrechnung im **Buchhaltungsassistent freigegeben** und weitergeleitet
  (DATEV-Uploadmail bei *music* bzw. Dropbox-Ordner bei *event*), gilt die Sache als **erledigt**.
- Claude legt dafür **keine Überweisungs-Aufgabe** mehr an und erinnert nicht an die Zahlung.
  Ob wirklich überwiesen wurde, ist nicht Sache des Pilots — das hält der Pilot schlank.
- Betrifft nur **ausgehende** Zahlungen aus freigegebenen Belegen. **Zahlungseingänge**
  (offene Ausgangsrechnungen) und Fristen außerhalb der App (z. B. Finanzamt) bleiben Aufgaben.

## Werkzeug für Claude

```bash
python3 scripts/pilot.py inbox            # was Dirk Neues hereingegeben hat
python3 scripts/pilot.py liste --offen    # offene Aufgaben
python3 scripts/pilot.py zeig 12          # eine Aufgabe mit Verlauf
python3 scripts/pilot.py neu --titel "…" --faellig 2026-09-20 --kat booking --ball dirk
python3 scripts/pilot.py verlauf 12 --text "Mail raus, Backstop 25.09."
python3 scripts/pilot.py erledigt 12
python3 scripts/pilot.py quittieren --alle
python3 scripts/pilot.py anhaenge --neu --laden   # Fotos + Sprachnachrichten holen
python3 scripts/pilot.py export
```

**Sprachnachricht abhören:** `module/pilot/transkript.py` — läuft in der Cowork-Cloud
(dort gibt es ffmpeg), nicht auf dem Mac. Ablauf steht oben im Skript.

## Technik in zwei Sätzen

Datenbank: Supabase-Projekt „Buchhaltungsassistent", Tabellen `pilot_aufgaben`, `pilot_verlauf`,
`pilot_anhaenge`, `pilot_freigaben` — die `bh_*`-Tabellen der Buchhaltung werden nicht angefasst.
Zugang für Claude über `scripts/buchhaltung_keys.env` (service_role, gitignored), die Seite selbst
nutzt den öffentlichen anon-Key und zeigt ohne Anmeldung nichts.

## Stand

- 90 offene Aufgaben aus `Aufgaben/*.md` übernommen (Stand 15.09.2026).
- **Live unter https://pilot.xmedia24.com** (Hostinger-Addon-Domain, DNS bei Strato auf 82.198.226.80).
- Freigabe-Karten für Mail-Entwürfe (Tabelle steht bereits) folgen in Phase 2.
