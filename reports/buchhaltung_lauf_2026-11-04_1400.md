# Hub-Buchhaltungslauf 04.11.2026 14:01 (automatisch, Cloud)

Modell: Hub führt, App ist Anzeige/Freigabe. Dirk nicht anwesend.

## 1) Ingest (bh_ingest.py)
Lief vollständig durch, Cursor gespeichert (info 141065→141084, info_event 8716→8717).

- rechnung@xmedia24.com: 0 neue Mails
- info@xmedia24.com: 17 neue Mails → 1 Beleg angelegt
- rechnung@xmedia-event.de: 0 neue Mails
- info@xmedia-event.de: 1 neue Mail (PayPal-Zahlungseingang, kein Beleg)

Angelegt (Wartend):
- music | Maximilian Schairer / PIANO-FISCHER | 595,00 € | Box rechnungseingang
  - ⚠️ Rechnungsnummer nicht erkannt
  - ⚠️ Absender unbekannt im Routing — Box war Default
  - ⚠️ **FEHLERKENNUNG**: Das PDF ist die *Mietvereinbarung Nr. 93512* vom 04.11.2026
    (leihweise Gestellung Digital-Flügel Yamaha CLP 795 GP, Veranstaltung 13.12.2026,
    Skala Ludwigsburg, Lieferung Stuttgarter Str. 2, 71638 Ludwigsburg, Kd-Nr. 30415).
    Keine Rechnung, sondern ein zu bestätigender Vertrag → **in der App ablehnen**.
    Separat: Schairer bittet um kurze Bestätigung der Mietvereinbarung (Mailtext).
    Die Rechnung kommt voraussichtlich später.

Keine Bewirtungsbelege in diesem Lauf.

## 2) Send (bh_send.py)
- Keine freigegebenen, unverarbeiteten Belege ab Go-Live 11.08.2026 → nichts ausgeliefert.
- SEPA-Ablage: nichts abzulegen.
- Altlasten (freigegeben, verarbeitet_am NULL): 0 — nichts zu melden.

## 3) Wartend in der App (status=warte_bestaetigung): 4
| angelegt | Firma | Absender | Betrag | Box |
|---|---|---|---|---|
| 04.11.2026 | music | Maximilian Schairer (PIANO-FISCHER) | 595,00 € | rechnungseingang |
| 31.10.2026 | event | BG ETEM (RgNr 5208768513) | 15,30 € | XE offene Eingangsrechnungen |
| 19.10.2026 | event | ARD ZDF Deutschlandradio Beitragsservice (506418167) | 26,36 € | XE offene Eingangsrechnungen |
| 15.10.2026 | event | Landeshauptstadt Stuttgart, Stadtkasse (5.4862.636527.8) | 51,00 € | XE offene Eingangsrechnungen |

Die drei event-Belege sind Papierscans aus Oktober und liegen weiterhin unentschieden.

## 4) Darlehen
Kein Beleg von einem Darlehensnehmer (Janis Herb) in diesem Lauf. Restschuld laut
Morgen-Briefing 04.11.2026: 0.

## 5) Phishing / Spam
Kein Phishing in diesem Lauf. Geprüft wurden die drei auffälligen Absender —
alle mit DMARC+DKIM pass, also echt:
- Netgear "Setzen Sie Ihr Kennwort zurück" (message.netgear.com) — echt, aber nicht
  angefordert; nur als Sicherheitshinweis.
- Deutsche Bank InfoServices (info.deutsche-bank.de) — echt.
- Supabase "Projekt emilyvolt pausiert" (supabase.com) — echt; betrifft NICHT die
  Buchhaltungs-DB (die antwortet normal), ist als #86 schon notiert.
Rest: Newsletter/Werbung (aosu, Lufthansa, Backstage PRO, GetMyInvoices), Bewerbung,
Google Search Console, BW-Bank Umsatzwecker, Vorgangs-Mails (Radeberger/Nossek).

## 6) Hinweis zum Lauf
Keine Script-Fehler. Nichts doppelt gesendet.
