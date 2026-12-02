# Erbenheimer Kerbegesellschaft „Die Wäschbachstelzen 1960 e.V."
**Typ:** Veranstalter
**Zuletzt_gesynct:** 2026-09-28 12:15

## Das Wichtigste

- Ansprechpartnerin: **Franziska Quint**, `Veranstaltungen@waeschbachstelzen.de`, 0171-8702317
  (ältere Akte #122 nennt noch FranziskaBeltz@gmx.de — nicht mehr verwenden)
- Stammkunde für das **Erbenheimer Oktoberfest** in Wiesbaden mit dem **Hofbräu-Regiment**:
  2022 (#122), 2023 (#256), 2025 (#485), **2026 (#679)**
- **Rechnungsadresse (ab sofort, lt. Kasse S. Bergel 28.09.2026):** „Die Wäschbachstelzen" Erbenheimer Kerbegesellschaft 1960 e. V., Am Bürgerhaus 8, 65205 Wiesbaden-Erbenheim · Kasse: `Kasse@waeschbachstelzen.de` (Markus Krämer / S. Bergel)
- Anrede: **SIE**. Kommunikation läuft über Dirk persönlich.
- CRM: Anfrage **#679** (Status **Fix**), Veranstalter **#731**, Location **#456**,
  Kalendereintrag **#209** (Status **F**, Band-id 22)

## Aktueller Vorgang — Oktoberfest Wiesbaden, Do 24.09.2026

| Was | Wo |
|---|---|
| Vertrag XM-2026-044, vom Veranstalter unterschrieben | `module/booking/vertraege/quint_erbenheim/Vertrag_XM-2026-044_Oktoberfest_Wiesbaden.pdf` |
| Vertrag, gegengezeichnet (Versandfassung) | `module/booking/vertraege/quint_erbenheim/Hofbraeu-Regiment-Vertrag-XM-2026-044-Wiesbaden-2026-09-24_gegengezeichnet.pdf` |
| Bühnenanweisung (vom Veranstalter unterschrieben) | `module/booking/vertraege/quint_erbenheim/buehnenanweisung 2025.pdf` |

Offen vor dem Auftritt: **Bühnenanweisung an Technik + Band** (Pilot #195) — Verteiler steht im Hub nicht.

## ⚠️ Lehre aus diesem Vorgang

Am 20.09.2026 ging aus Pilot-Freigabe #174 ein Vertrags-Nachfass an Frau Quint heraus — und zwar
**doppelt** (Sent UID 5465 um 11:45:46 und UID 5466 um 11:45:57) — obwohl ihr unterschriebener
Vertrag seit dem **15.09.2026 13:20** vorlag (info@ UID 139868) und der Vermerk dazu seit dem
15.09. in `Aufgaben/booking.md` stand.

Zwei getrennte Fehler:
1. **Stand-Check fehlte.** Die Freigabe wurde ausgeführt, geprüft wurde nur der Gate-Hash.
   → *Eine Pilot-Freigabe bestätigt den Entwurf, nicht den Sachstand.* Vor dem Versand immer
   erneut Akte + Posteingang gegenlesen.
2. **Doppelversand.** Dieselbe Mail ging 11 Sekunden hintereinander zweimal raus. Nach jedem
   Versand gehört ein Blick in den Sent-Ordner, bevor die Aufgabe geschlossen wird.

Gleicher Fehlertyp am selben Wochenende bei FFW Magstadt (`wissensbasis/F/FFW-Magstadt-150-Jahre.md`).

## Verlauf

| Datum | Wer | Was |
|---|---|---|
| 11.09.2026 | x-media | Buchungsbestätigung + Engagementvertrag XM-2026-044 + Bühnenanweisung über anfrage@ an Frau Quint (ninox@ UID 545) |
| 15.09.2026 11:14 | Dirk | Nachfass ab info@ (Sent UID 5432) |
| 15.09.2026 13:20 | Franziska Quint | Unterschriebener Vertrag + Bühnenanweisung zurück (info@ UID 139868) |
| 20.09.2026 11:45 | Hub (Fehler) | Zwei unbegründete Nachfass-Mails (Sent UID 5465 + 5466), Freigabe #174 |
| 21.09.2026 | Hub/Dirk | Vertrag gegengezeichnet (Stempel music, Stuttgart 21.09.26) · Entschuldigung + gegengezeichneter Vertrag an Frau Quint gesendet (Gate-Hash 63edf5cc124706f8b547f33c7bf38664, Pilot #194) · CRM #679 → **Fix** · Kalender #209 stand bereits auf F · Pilot #176 geschlossen |

## Nächste Schritte

- **Bühnenanweisung an Technik + Band** (Pilot #195) — vor Do 24.09.
- Nach dem Event: GEMA-Meldung + Nachbereitung / Anfrage für 2027
| 2026-09-28 | Kasse (S. Bergel) | Dank für den Auftritt; neue Rechnungsadresse für künftige Rechnungen (s. oben), info@ UID 140150. Gleichentags 12:09 BW-Bank *0673 Eingang „Die Wäs." 7.210,73 EUR — Zuordnung zur Rechnung vom 25.09. von Dirk zu bestätigen. |
| 2026-09-28 | Hub (Auftrag Dirk) | CRM Veranstalter #731 aktualisiert: Firma „"Die Wäschbachstelzen" Erbenheimer Kerbegesellschaft 1960 e. V.“, Adresse Am Bürgerhaus 8, 65205 Wiesbaden-Erbenheim (vorher „Erbenheimer Kerbegesellschaft Die Waschbachstelzen 1960 e.V.“, Mühlhöhle 6b). Backup: backups/crm/veranstalter_731_2026-09-28_vor_adressaenderung.json |
| 2026-09-28 | Dirk | Zahlungseingang 7.210,73 EUR bestätigt = Rechnung Oktoberfest 24.09.2026 vollständig bezahlt. Zahlungs-WV geschlossen. |
