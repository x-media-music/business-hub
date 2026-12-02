# CRM-Wiedervorlagen — Pflege und Aufraeumen

**Typ:** Thema
**Zuletzt_gesynct:** 2026-09-18 10:10

## Das Wichtigste

Zwei Stellen im CRM tragen Wiedervorlagen, und beide verwahrlosen, wenn der Status eines
Vorgangs nicht mitgezogen wird:

| Tabelle | Feld | Was drinsteht |
|---|---|---|
| `anfragen` | `wiedervorlage_datum` | Wiedervorlage am Vorgang selbst |
| `kontaktverlauf_crm` | `wiedervorlage` + `erledigt` | je Kontakt, oft Kuenstler-Anfragen an Fremdbands |

**Faustregel beim Aufraeumen:** Das Datum leeren bzw. abhaken darf man NUR bei Vorgaengen, deren
Status abgeschlossen ist — `Verloren`, `Storno`, `keine Zeit`, `Fix`. Alles andere lebt und braucht
ein NEUES Datum, kein Leeren. Vor jedem Schreibvorgang Backup nach `backups/crm/`.

**`kalender.status` ist der beste Beleg fuer den wahren Stand eines Vertrags:**
`F` = FIX (Vertrag zurueck) · `M` = muendlich (Vertrag noch offen) · kein Eintrag = verdaechtig,
meist ein Vorgang, der nie nachgezogen wurde.

## Wiederkehrende Ursache

Die CRM-Automatik **`nachfass_auto` laeuft nicht** (Pilot #150). Solange sie stillsteht, bleiben
abgelaufene Wiedervorlagen einfach liegen und der Bestand waechst wieder zu. Die Reparatur ist
eine Programmiersache und gehoert ins Projekt „Pilot & Buchhaltung" / x-media, nicht in den
operativen Hub.

## Verlauf

| Datum | Wer | Was |
|---|---|---|
| 18.09.2026 | Claude | Grossreinemachen: 18 abgeschlossene Vorgaenge entdatet, 13 Kontaktverlauf-Eintraege abgehakt, 7 Nachfass-Wiedervorlagen auf 28.09. gesetzt, Anfrage #576 Veranstaltungsname repariert. Ueberfaellige: `anfragen` 31 -> 13, `kontaktverlauf_crm` 22 -> 9. Backups unter `backups/crm/2026-09-18_*`. |
| 18.09.2026 | Claude | Dabei gefunden: 10 Vorgaenge stehen auf „Vertrag versandt", der Kalender widerspricht teils. Als Pilot #155 zur Entscheidung vorgelegt, Abarbeitungsliste als Excel in `Ansicht Dokumente/hub_Owner/CRM_Vertraege_offen_2026-09-18.xlsx`. Vier davon haben bereits STATTGEFUNDEN und standen noch als offen. |
