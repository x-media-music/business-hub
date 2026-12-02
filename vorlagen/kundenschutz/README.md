# Quellenschutz – Vereinbarung mit Bands („Spielregeln unserer Zusammenarbeit“)

Stand: 20.11.2026 · Vertragspartner: **x-media music GmbH** (nicht event)

**Was das ist:** Rahmenvereinbarung mit Bands/Künstlern, Titel im Dokument „Spielregeln unserer Zusammenarbeit“.
Kernaussage: Kunden, die über x-media kommen, sind Kunden von x-media. Folgebuchungen laufen über x-media,
auch bei Direktabrechnung mit Provision. Bei Missbrauch endet die Zusammenarbeit; dazu eine schlanke
Absicherung (36 Monate Kundenschutz, 12 Monate nach reinem Angebot; Ausgleich 50 % der Netto-Gage,
mind. 2.000 €, höchstens die volle Netto-Gage).

**Stichworte von Dirk:** „Quellenschutz“, „Bandvereinbarung“, „Spielregeln“, „Kundenschutz“.
„Bandvertrag“ ist etwas anderes: der Vertrag für einen einzelnen Auftritt aus dem CRM.

## Inhalt dieses Ordners

| Datei | Zweck |
|---|---|
| `quellenschutz_pdf.py` | Erzeugt das PDF (Blanko oder mit Banddaten) |
| `xmedia-logo.png`, `fonts/` | Logo und Schrift, die der Generator braucht |
| `Quellenschutz_x-media_Blanko.pdf` | Neutrale, nicht ausgefüllte Version zum Vorab-Versenden |
| `ausgefuellt/` | Fertige PDFs, je Band eins |

## Ablauf, wenn Dirk „Quellenschutz / Bandvereinbarung für <Band>“ sagt

1. Banddaten aus dem CRM holen (Supabase, Tabelle `bands`): `bandname`, `strasse`, `plz_ort`,
   `bandleader` (+ `nachname`, falls `bandleader` nur der Vorname ist), `firma`, wenn befüllt.
   Fehlt die Anschrift: bei Dirk nachfragen, nichts erfinden.
2. `python3 quellenschutz_pdf.py --band "<Bandname>" --anschrift "<Straße>, <PLZ Ort>" --vertreten "<Name>"`
3. PDF liegt in `ausgefuellt/Quellenschutz_x-media_<Band>.pdf` → Dirk zeigen / schicken.
4. Versand an die Band nur nach OWNER-GATE.

Textquelle zum Bearbeiten: Claude-Doc „Kundenschutz-Vereinbarung x-media – Künstler“
(https://claude.ai/artifact/33HZ7b4NZL5jirSToDgzTT). Bei Textänderungen den Generator mit anpassen.
Nicht über den Export im Doc als PDF ausgeben: dort fehlen Logo und Zeilenumbrüche.

Offen: anwaltliche Prüfung (v. a. 36 Monate und Höhe der Ausgleichszahlung); § 8 im CRM-Bandvertrag
ggf. durch Verweis auf diese Vereinbarung ersetzen.
