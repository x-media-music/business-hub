# Aufgaben & Fristen — Wiedervorlagen, Zahlungsziele, GEMA

Gilt für: To-dos aller Art, Wiedervorlagen, Zahlungsziele, Optionsfristen,
GEMA-Meldungen, Reminder.

---

## WO DIE AUFGABEN LEBEN (Stand 17.09.2026)

**Der PILOT ist die Quelle der Wahrheit** — `scripts/pilot.py`, Aufgabenbereich `module/pilot/`.
Dort hakt Dirk ab, dort ruft er zu, dort erteilt er Freigaben. Was im Pilot auf `erledigt`
steht, IST erledigt — egal was anderswo noch steht.

`Aufgaben/*.md` bleibt als **Spiegel und Textarchiv** bestehen (lange Notizen, Historie,
Obsidian-Ansicht). Es ist **nicht mehr führend**.

### ⚠️ PFLICHT-ABGLEICH VOR JEDEM BERICHT

**Bevor irgendein Lauf — Morgen-Briefing, Tagsüber-Wächter, Ad-hoc-Frage — meldet, was offen
ist: erst Pilot → Markdown abgleichen.**

```bash
python3 scripts/pilot.py liste          # alle
python3 scripts/pilot.py liste --offen  # nur offene
```

Jeder Pilot-Eintrag, der **geschlossen** ist, dessen Markdown-Zeile aber noch auf `- [ ]` steht,
wird sofort auf `- [x]` gesetzt mit dem Vermerk
`✅ JJJJ-MM-TT [Pilot #N von Dirk abgehakt — Hub nachgezogen]`.
Erst danach wird berichtet. **Ohne diesen Schritt meldet der Hub Dirk Dinge zurück, die er
längst abgehakt hat.**

Anlass der Regel: Am 17.09.2026 hat Dirk gefragt, warum abgehakte Vorgänge wieder auftauchen.
Befund: 10 im Pilot abgehakte Vorgänge standen in `Aufgaben/*.md` noch offen (u. a. Höhen Hotel
177 EUR, STRATO-Passwort, DIE NEUE 107.7). Der Rückfluss Pilot → Markdown fehlte komplett.
Dirks Vorgabe: *„Dass der Pilot die Wahrheit ist, haben wir eigentlich schon seit längerem
festgelegt."* — bis dahin stand das nirgends geschrieben, deshalb jetzt hier.

### ⚠️ ZWEITER PFLICHTSCHRITT: gegen den eigenen Mail-Ausgang prüfen

Eine Zeile gilt auch dann als erledigt, wenn die Sache **in einer von Dirk selbst gesendeten
Mail bereits geregelt ist** — auch wenn niemand sie abgehakt hat. Vor dem Melden einer offenen
Aufgabe den Sent-Ordner im betroffenen Zeitraum lesen und den Inhalt gegenprüfen, nicht nur
den Betreff.

Anlass: Am 17.09.2026 meldete das Briefing „Sinan — Zustiegspunkt Koblenz festlegen" als offen,
obwohl der Zustieg seit dem 16.09. in Dirks Ablauf-Mail an die Band stand (12:20 P+M Rauenberg).

### Wie viel im Tagesbericht steht

Ein Bericht mit 40 offenen Punkten ist wertlos. In den Tagesbericht kommen nur:

1. was **heute fällig** ist,
2. was eine **echte Frist** hat (Behörde, Vollstreckung, Vertrag, Auftritt in den nächsten Tagen),
3. was **neu** hereingekommen ist.

Der Altbestand bleibt im Pilot und wird **einmal pro Woche** in einer Aufräum-Runde
durchgegangen — nicht täglich wiederholt. (Dirk, 17.09.2026: *„zu viele Infos führen dazu,
dass ich gar nichts mehr überblicke."*)

### Abgrenzung der Läufe — damit nichts doppelt läuft

| Lauf | Zeit | Zuständig für | NICHT zuständig |
|---|---|---|---|
| **Morgen-Briefing** | 07:21 | Tagesauftakt: Pilot-Abgleich, Scan-Eingang, Nachtpost, heute Fälliges | keine Belege (macht `buchhaltung-check`) |
| **Tagsüber-Wächter** | stündl. 9–18, Mo–Sa | neue Mails im Tagesverlauf, Freigaben als Pilot-Aufgabe anlegen | kein Scan-Eingang, keine Tagesübersicht |
| **buchhaltung-check** | 10/13/15/18 | alle Belege und Rechnungen, DATEV/Dropbox-Routing | keine Korrespondenz |

**Ein Vorgang, der vom Wächter schon als Pilot-Aufgabe angelegt wurde, wird vom Briefing
NICHT erneut aufgerollt** — das Briefing nennt ihn höchstens mit seiner Pilot-Nummer in der
Zeile „⏳ Bei Dir". Keine zweiten Entwürfe zu einer Sache, für die schon einer liegt.

Anlass: Am 17.09.2026 hat der Wächter abends Pilot #124 (Café Stöckle) samt Entwurf angelegt,
das Briefing hat am Morgen dieselbe Sache nochmals aufgegriffen und zwei weitere Entwürfe gebaut.

### ⚠️ WAS IM PILOT STEHEN DARF — nur Aktives und Aktuelles (seit 21.09.2026)

**Der Pilot ist Dirks Arbeitsoberfläche, kein Archiv.** Eine Wiedervorlage, die ausschließlich
den Hub betrifft und erst in Monaten fällig wird, gehört dort **nicht** hinein.

Anlass: Dirk am 21.09.2026 — *„Wiedervorlagen, die nur dich betreffen, sollten nicht in Pilot
erscheinen. Du kannst sie dann zu gegebener Zeit in den Piloten einstellen. Aber ich möchte gern
Übersichtlichkeit und daher nur aktive und aktuelle Dinge im Pilot sehen."* Befund an dem Tag:
zwölf reine Hub-Wiedervorlagen mit Fälligkeit 2027 standen dauerhaft in der Liste.

| Gehört in den Pilot | Gehört NICHT in den Pilot |
|---|---|
| `--ball dirk` — Dirk muss etwas tun oder entscheiden | reine Hub-Wiedervorlage (`--ball claude`), fällig in mehr als **14 Tagen** |
| `--ball extern` — wir warten auf einen Dritten, Rücklauf ist zu überwachen | Reaktivierungen und Akquise-Wiedervorlagen für kommende Jahre |
| alles, was in den nächsten **14 Tagen** fällig ist | Vorgänge, bei denen bis zur Fälligkeit nichts passieren kann |
| alles mit echter Frist (Behörde, Vertrag, Vollstreckung, naher Auftritt) | |

**Der Ablageort ist `Aufgaben/wiedervorlagen.md`** — dort steht die Zeile mit `- [ ]`,
Fälligkeitsdatum, **Bezug:** und **Notiz:** vollständig. Nichts geht verloren; der Pilot-Eintrag
ist nur die *Anzeige*, nicht der Vorgang.

**Ablauf:**

1. Entsteht eine Wiedervorlage, die nur den Hub betrifft und weiter als 14 Tage weg ist:
   Zeile in `Aufgaben/wiedervorlagen.md` schreiben — **keine** Pilot-Aufgabe anlegen.
2. Steht schon eine im Pilot: Verlaufseintrag „aus dem Pilot geparkt, lebt in
   `Aufgaben/wiedervorlagen.md` weiter", dann `pilot.py setz <id> --status erledigt`.
   ⚠️ **Vor dem Schließen prüfen, dass die Markdown-Zeile wirklich existiert** — sonst ist der
   Vorgang weg. `pilot.py zeig <id>` nennt im Feld `herkunft` die Quellzeile.
3. **Einstellen in den Pilot** macht der Hub selbst, sobald die Fälligkeit näher als 14 Tage
   rückt — oder früher, wenn vorher etwas hereinkommt (Antwort des Kunden, neue Frist, Dirk
   fragt danach). Dann `pilot.py neu` mit dem Stand aus der Markdown-Zeile.
4. Der **wöchentliche Aufräum-Lauf** prüft beides: Steht im Pilot etwas, das dort nicht
   hingehört? Ist in `wiedervorlagen.md` etwas fällig geworden, das noch nicht im Pilot steht?

Das ändert **nichts** an den Freigaben: jede Freigabe bekommt weiterhin sofort ihre Pilot-ID
(siehe `00_core.md`, „Freigabe-Warteschlange im Pilot").

### Kategorien im Pilot

| Kategorie | wofür |
|---|---|
| `freigabe` | braucht ein Ja/Nein von Dirk (Mailversand, CRM-Schreibvorgang) — erscheint im Block „⏳ Bei Dir" |
| `zahlung` · `booking` · `akquise` · `event-orga` · `wiedervorlage` · `frist` · `gema` · `technik` · `sonstiges` | normale Vorgänge |
| `zuruf` | was Dirk von unterwegs in den Pilot-Eingang wirft |

`--ball dirk` = Dirk ist dran · `--ball claude` = Hub ist dran · `--ball extern` = wir warten auf Dritte.
⚠️ Beim Suchen nach offenen Freigaben immer **alle drei** Schalter setzen:
`--kat freigabe --ball dirk --offen`.

### Markdown-Format (Spiegel)

```
- [ ] Titel 📅 JJJJ-MM-TT ⏫ #kategorie
    - **Bezug:** woher das kommt
    - **Notiz:** Details, Historie
```
Priorität: `⏫` überfällig oder heute · `🔼` in ≤ 7 Tagen · sonst keine.

| Datei | Kategorie / Tag |
|---|---|
| `Aufgaben/booking.md` | `#booking` |
| `Aufgaben/zahlungen.md` | `#zahlung` |
| `Aufgaben/wiedervorlagen.md` | `#wiedervorlage` |
| `Aufgaben/akquise.md` | `#akquise` |
| `Aufgaben/event-orga.md` | `#event-orga` |
| `Aufgaben/sonstiges.md` | `#frist` `#technik` `#gema` `#buchhaltung` |

### Was ruht

- `module/aufgaben/aufgaben.csv` = **Archiv** (287 Zeilen Historie), wird nicht fortgeschrieben.
  ⚠️ Ältere Task-Beschreibungen nennen diese Datei noch als „Vorgangs-Wächter" — **überholt**.
- **Todoist ruht vollständig (seit 20.09.2026).** Beide Projekte — „Hub Aufgaben" **und**
  „Für Claude" — werden vom Hub **nicht mehr abgefragt**. Kein Lauf liest Todoist, kein Lauf
  schreibt hinein. `TODOIST_SYNC.md` bleibt nur als Rückweg dokumentiert.
  Anlass: Dirk am 20.09.2026 — „ja rausnehmen". Drei Zuruf-Kanäle waren einer zu viel;
  Todoist lief faktisch leer nur noch mit.
- **Dirks Zuruf-Kanäle sind damit genau zwei:**
  Pilot-Eingang (`python3 scripts/pilot.py inbox`) und die Apple-Notiz „📥 Hub Inbox".
  Wirft Dirk doch einmal etwas in Todoist, kommt es **nicht** beim Hub an — dann muss er es
  ausdrücklich sagen.

---

## GRUNDPRINZIP

- **Wenn-Dann-Pflicht (aus 00_core):** Jeder offene Loop bekommt SOFORT eine
  datierte Aufgabe. Ein Prosa-Vermerk in der Akte reicht NICHT.
- **Wiedervorlagen NIE in den Buchungskalender** — der bleibt sauber für echte
  Buchungen. Wiedervorlagen leben in `Aufgaben/`.
- **Vor dem Anlegen querprüfen** (Mail-Ausgang, Wissensbasis, verarbeitet.csv) — sonst
  entstehen Aufgaben für längst Erledigtes.
- **Abhaken durch Dirk ist KEIN OWNER-GATE-Ersatz.** Es schließt nur die Aufgabe;
  Mails, Zahlungen und alles nach außen brauchen weiterhin die ausdrückliche Freigabe.
- **Erledigtes nicht löschen:** `- [x]`, Datum und Grund an die Notiz anhängen.

---

## GEMA-MELDUNGEN

Wiederkehrende Meldepflicht (GEMA-Bögen). Beim ersten Durchgang festlegen:

- Welche Veranstaltungen/Bands sind meldepflichtig?
- Meldeweg + Frist (wann nach dem Event?)
- Vorlage/Formular, wo abgelegt
- als wiederkehrende Aufgabe pro Event anlegen (`🔁` im Tasks-Format)

---

## AUFGABEN-QUELLEN (typisch bei Dirk)

- Vertrag gesendet → Wiedervorlage Rücklauf (~2 Wochen, siehe Booking)
- Rechnung offen → Zahlungsüberwachung (siehe Buchhaltung)
- Event bestätigt → GEMA-Meldung nach dem Event
- Telefonat/WhatsApp → Rückruf/Nachfass als Aufgabe festhalten
- Absagen aus Akquise → Wiedervorlage-Fristen (siehe 02_akquise Bounce-Handling)

---

## STAND

- **03.09.2026:** Triage durchgeführt (66 überfällige gesichtet, 32 erledigt, 1 gestrichen),
  danach Umstellung von CSV/Todoist auf `Aufgaben/*.md`. Probebetrieb 2–4 Wochen.

### ⚠️ DIRKS AUSSAGE ZU ZAHLUNGEN GILT (seit 10.10.2026)

Der Hub sieht Dirks Bankkonten nicht. Sagt Dirk, eine Überweisung sei erfolgt, oder kündigt er an, er überweise selbst („ich überweise", „Tilgung ziehe ich ab"), dann gilt die Zahlung als **geleistet bzw. in Dirks Hand** — der Hub hakt die Zahlungsaufgabe ab, verrechnet (z. B. Darlehenstilgung) und fragt **nicht** nach Bestätigung. Formulierungen wie „Nichts buchen, solange nicht überwiesen" gehören nicht mehr in Zahlungsaufgaben. Anlass: Dirk am 10.10.2026 zu Pilot #283 (Janis Herb RG 13/2026): Überweisung am 30.09. erfolgt, das Briefing führte sie trotzdem offen.
Gleiches gilt für Freigaben in der Buchhaltungs-App: Sagt Dirk, etwas sei erledigt, wird es nicht als „liegt noch bei Dir" aufgeführt. Im Zweifel nichts als offen behaupten, was der Hub nicht belegen kann.
