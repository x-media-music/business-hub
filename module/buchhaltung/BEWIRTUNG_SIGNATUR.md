# Bewirtungsbelege — Unterschrift & elektronische Genehmigung

**Stand:** 21.09.2026 · Entschieden von Dirk (Variante „A + B kombiniert")
**Nachtrag 21.09.2026:** Unterschrift **und** Firmenstempel sind jetzt beide **Pflicht**.

---

## Warum

§ 4 Abs. 5 Satz 1 Nr. 2 EStG verlangt den **unterschriebenen** Eigenbeleg. Das
BMF-Schreiben vom 30.06.2021 lässt dafür ausdrücklich eine **elektronische Unterschrift
oder eine elektronische Genehmigung** zu — Bedingung: der Zeitpunkt wird aufgezeichnet
und die Angaben sind nachträglich nicht undokumentiert änderbar.

Genau das leistet Dirks Freigabe in der Buchhaltungs-App:

| Anforderung | Was es im Hub erfüllt |
|---|---|
| Genehmigungsakt | Freigabe in der App (`dirk_entscheidung='freigegeben'`) |
| Zeitpunkt aufgezeichnet | `bh_belege.dirk_entschieden_am` |
| Unveränderbarkeit belegt | `bh_belege.pdf_hash` (SHA256 des freigegebenen PDFs) |
| Lückenlose Historie | `bh_protokoll` |

Bisher stand davon **nichts auf dem Beleg**, den DATEV bekam. Das ist jetzt behoben.

---

## Ablauf

1. `bh_ingest.py` baut das Zusatzblatt und legt den Beleg in der App ab („Wartend").
   Das Unterschriftsfeld ist zu diesem Zeitpunkt noch **leer** — richtig so, es ist
   ja noch nichts genehmigt.
2. Dirk gibt in der App frei. **Das ist der Genehmigungsakt.**
3. `bh_send.py` stempelt bei `typ='bewirtung'` vor der Auslieferung auf Seite 1:
   - **Unterschriftsbild** aus `module/signaturen/unterschrift_dirk.png`
   - **Firmenstempel** passend zur Firma des Belegs — `stempel_music.png` bzw.
     `stempel_event.png` (links neben der Unterschrift, ohne Überlappung)
   - **Genehmigungsvermerk:** Name · Zeitpunkt der Freigabe · Beleg-ID ·
     SHA256-Kurzhash · Rechtsgrundlage
   - „Ort, Datum" wird maschinell mit Stuttgart + Freigabedatum gefüllt
4. Erst dann geht der Beleg an die DATEV-Uploadmail bzw. in den Dropbox-Ordner.

---

## Regeln

- **Das PDF im Storage bleibt unangetastet.** Es hält den Stand fest, den Dirk freigegeben
  hat und auf den sich der Hash bezieht. Gestempelt wird ausschließlich die ausgehende Kopie.
- **Scheitert der Stempel, wird NICHT ausgeliefert.** Ein Bewirtungsbeleg ohne
  Genehmigungsvermerk geht nicht an DATEV — `bh_send.py` meldet den Fehler und
  überspringt den Beleg.
- **Unterschrift und Firmenstempel sind beide Pflicht** (Dirk, 21.09.2026). Fehlt eine der
  beiden Grafiken, wirft `bh_signatur.py` einen `StempelFehler` und der Beleg wird **nicht**
  ausgeliefert. Die frühere Kulanzregel („fehlt nur das Unterschriftsbild, läuft es trotzdem
  durch") ist damit **aufgehoben**.
- Der Stempel richtet sich nach `bh_belege.firma`: music → `stempel_music.png`,
  event → `stempel_event.png`. Eine unbekannte Firma ist ebenfalls ein `StempelFehler`.
- Die Unterschriftsdatei ist **gitignored** (`module/signaturen/unterschrift_*.png`) und
  bleibt lokal. Eine Unterschrift gehört nicht in ein Repo, auch nicht in ein privates.

---

## Dateien

| Datei | Rolle |
|---|---|
| `scripts/bewirtung.py` | baut das Zusatzblatt · **Geometrie-Konstanten** des Unterschriftsblocks stehen oben in der Datei |
| `scripts/bh_signatur.py` | setzt Unterschrift + Vermerk als Overlay |
| `scripts/bh_send.py` | ruft den Stempel auf, liefert danach aus |
| `module/signaturen/unterschrift_dirk.png` | ✅ vorhanden (253×153 px, transparent) |
| `module/signaturen/stempel_event.png` | ✅ vorhanden — Firmenstempel **x-media event GmbH**, seit 21.09.2026 auch auf dem Zusatzblatt (firma=event) |
| `module/signaturen/stempel_music.png` | ✅ vorhanden — Firmenstempel **x-media music GmbH**, HRB 762925 (17.09.2026 von Dirk geliefert) |

### Herkunft der Unterschriftsdatei (17.09.2026)

Die Datei musste **nicht neu gescannt** werden — sie war längst im Hub, nur unter einem
unscheinbaren Namen und ausschließlich im Backup:
`backups/eingang_archiv_2026-08-03_152918/eingang_event/_sig.png` (daneben `_stamp.png`).
Benutzt wurde sie beim Gegenzeichnen der Verträge, siehe
`module/booking/walker_22082026/_sign.py` und `module/booking/wasenopening_11042027/_sign.py`.

Beide liegen jetzt **produktiv** unter `module/signaturen/` mit sprechenden Namen, damit sie
nicht wieder verloren gehen (Backups rotieren). Gitignored bleiben sie.

Der **music**-Stempel hat am 17.09.2026 gefehlt (das wasenopening-Skript zog ihn aus einem
Upload-Ordner einer alten Sitzung). Dirk hat ihn noch am selben Tag nachgeliefert — er liegt
jetzt als `stempel_music.png` dauerhaft hier. Damit sind **alle drei** Grafiken vollständig.

**Namenskonvention ab jetzt:** Unterschriften und Stempel gehören nach `module/signaturen/`
mit sprechendem Namen — nie als `_sig.png` in einen Arbeitsordner.

⚠️ Wer die Geometrie in `bewirtung.py` verschiebt, muss `bh_signatur.py` mitziehen —
sonst landet die Unterschrift neben dem Feld.

**Voraussetzung:** `pypdf` — in der Cowork-Umgebung, in der die Läufe stattfinden, fest
installiert (6.18). `bh_ingest.py` nutzt es ohnehin schon zum Mergen von Zusatzblatt und Scan,
es ist also keine neue Abhängigkeit. **Dirk muss dafür nichts tun.**
Nur wer das Skript von Hand am Mac aufruft, braucht dort einmal
`pip3 install pypdf --break-system-packages`.

Muster erzeugen und ansehen:

```bash
python3 scripts/bh_signatur.py <bewirtungsbeleg.pdf>
```

---

## Noch zu tun

- [x] Unterschriftsdatei bereitstellen — im Backup gefunden, produktiv abgelegt (17.09.2026)
- [x] `pypdf` verfügbar — war es bereits, `bh_ingest.py` nutzt es schon (17.09.2026 geprüft)
- [x] **Steuerberatung hat abgenickt** — Dirk hat es am 17.09.2026 telefonisch geklärt.
      Das Verfahren (elektronische Genehmigung aus der App + Unterschriftsbild) gilt damit
      als abgestimmt. Keine Mail mehr nötig.
- [x] Regelblock in `.claude/rules/03_buchhaltung.md` nachgetragen (21.09.2026) —
      Abschnitt „✍️ PFLICHT: Unterschrift und Firmenstempel auf jedem Bewirtungsbeleg"
- [x] Firmenstempel wird mitgesetzt, beides verpflichtend (21.09.2026)
- [x] Firmenstempel **x-media music GmbH** beschafft (17.09.2026)
