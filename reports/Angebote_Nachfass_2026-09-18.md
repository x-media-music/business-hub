# Angebote der letzten sechs Wochen — Stand + Nachfass-Vorschlag

**Erstellt:** 18.09.2026 · **Quelle:** CRM (Supabase `angebote` / `anfragen` / `kontaktverlauf_crm`)
**Fenster:** 07.08.2026 – 18.09.2026 (Versanddatum des Angebots)
**Gegengeprüft:** Sent-Ordner info@ und info@xmedia-event.de ab 10.08.2026 — außer bei Stotz kein eigener Nachfass.

## 1. Alle versandten Angebote im Fenster (13)

| Nr | Veranstalter | Band | Veranstaltung | Event | versandt | res. bis | Status |
|---|---|---|---|---|---|---|---|
| XM-2026-044 | Erbenheimer Kerbegesellschaft | Hofbräu-Regiment | Oktoberfest Wiesbaden | 24.09.2026 | 11.09. | 15.09. | Vertrag versandt |
| XE-2026-031 | Kirmesverein Großmaischeid | V.I.P.S. | Quätschekärmes | 11.09.2027 | 10.09. | 01.10. | Angebot versandt |
| XE-2026-029 | MV Fronhofen (Stotz) | V.I.P.S. | Sommerfest | 18.06.2027 | 25.08. | 15.09. | **ausgenommen — im Gespräch** |
| XE-2026-024 | Plan-events GmbH | V.I.P.S. | Oktoberfest St. Ingbert | 15.10.2027 | 17.08. | 07.09. | Fix |
| XM-2026-043 | Vfr Großbottwar | Hofbräu-Regiment | Vfr Sommerfest | 05.06.2027 | 15.08. | **15.09. abgelaufen** | Angebot versandt |
| XM-2026-041 | WWP Weirather-Wenzel | Hofbräu-Regiment | Firmen-Oktoberfest | 21.10.2026 | 14.08. | 04.09. | Verloren |
| XM-2026-042 | TagOn GmbH | Hofbräu-Regiment | TagOn Jubiläum | 25.09.2026 | 14.08. | 24.08. | Abgelehnt |
| XM-2026-040 | SV Höchenschwand | Tannenzäpfle | 100 Jahre SV | 01.07.2028 | 13.08. | 30.11. | Angebot versandt |
| XE-2026-028 | KLJB Unterbechingen | V.I.P.S. | Spiel ohne Grenzen | 16.07.2027 | 12.08. | **02.09. abgelaufen** | Angebot versandt |
| XE-2026-023 | Müller Live-Kommunikation | V.I.P.S. | Oktoberfest Boxberg | 17.10.2026 | 11.08. | 04.08. | Vertrag versandt |
| XM-2026-037 | TSV Wolfschlugen | Hofbräu-Regiment | Sennerpokal 2028 | 22.07.2028 | 11.08. | 01.12. | Angebot versandt |
| XM-2026-039 | Rothaus AG | Tannenzäpfle | 150 J. Spritzenhäuschen | 28.08.2026 | 11.08. | 15.08. | Verloren |
| XM-2026-038 | Berkheimer Erlenwölf | Hofbräu-Regiment | Wasenopening | 11.04.2027 | 11.08. | 01.09. | Fix |

**Nicht versandt (nur zur Info):** XE-2026-032 Plüderhausen (mündliche Zusage, Rechnungsweg wird geklärt) ·
XE-2026-030 Stadt Neckarsulm (Entwurf, wartet auf Deine Preisentscheidung, Pilot #21/#22).
**XE-2026-033 TSV Weiler** existiert im CRM nicht — läuft außerhalb (Bühne/Technik über Mediapool), ohnehin ausgenommen.

## 2. Überfällig / ohne Reaktion — Nachfass-Kandidaten (5)

| Nr | Veranstalter | Ansprechpartner | seit Versand | Reservierung | Pilot | Dringlichkeit |
|---|---|---|---|---|---|---|
| XE-2026-028 | KLJB Unterbechingen | Leon Baindl (DU) | **37 Tage** | 02.09. abgelaufen | #41 überfällig | **hoch** |
| XM-2026-043 | Vfr Großbottwar | Marc-Kevin Arnold (SIE) | **34 Tage** | 15.09. abgelaufen | #42 überfällig | **hoch** |
| XM-2026-037 | TSV Wolfschlugen | Nick Bayer (SIE) | **38 Tage** | 01.12. | #13 (veraltet formuliert) | mittel |
| XM-2026-040 | SV Höchenschwand | Daniel Matt (SIE) | **36 Tage** | 30.11. | **keiner — Lücke** | mittel |
| XE-2026-031 | Kirmesverein Großmaischeid | Tim Gläßer (SIE) | 8 Tage | 01.10. | #28 (Backstop 21.09.) | niedrig — noch warten |

Bei allen fünf steht im `kontaktverlauf_crm` genau **ein** Eintrag: das Angebot selbst, ausgehend.
Keine eingehende Reaktion, kein eigener Nachfass von Dirk im Sent-Ordner.

## 3. Vorgeschlagene Nachfass-Aktion über das CRM

Werkzeug: CRM-Template **`nachfassen_1`** („1. Nachfassen", Pipeline-Schritt 2), Versand ab
**anfrage@xmedia24.com**, damit der Thread beim Angebot bleibt. Danach CRM-Status je Anfrage auf
**„Angebot versandt 1x nachgehakt"**.

**Welle 1 — sofort (Reservierung abgelaufen):** Unterbechingen (DU), Großbottwar (SIE).
**Welle 2 — gleicher Lauf, anderer Text (Reservierung läuft noch):** Wolfschlugen, Höchenschwand.
**Nicht mitnehmen:** Großmaischeid (erst 8 Tage alt, Pilot #28 greift am 21.09.), Fronhofen/Stotz, TSV Weiler.

### Zwei Textstellen müssen vor dem Versand geändert werden

1. Das Template schreibt „Die Reservierung läuft am {reserviert_bis} aus." Bei Unterbechingen (02.09.)
   und Großbottwar (15.09.) liegt das Datum in der **Vergangenheit** — so darf die Mail nicht raus.
   Vorschlag: „Der Termin war bis zum … für Sie reserviert. Wir halten ihn derzeit noch frei —
   bitte sagen Sie uns bis <Datum>, ob wir ihn weiter blocken oder freigeben sollen."
2. Der Schlusssatz „Sollten Sie noch Fragen haben oder eine Fristverlängerung benötigen …" ist genau
   die Hintertür, die `00_core.md` in Nachfass-Mails untersagt. Ersatz: eine klare Bitte um Rückmeldung
   mit Datum.

**Keine Preisnachlässe.** Falls „Nachlass" wörtlich gemeint war: Konditionen sind Owner-Sache und
gehören nicht in eine automatisierte Welle — dann bitte pro Fall einzeln entscheiden.

---

# NACHTRAG (18.09.2026) — Recherche erweitert auf „seit Mitte Mai"

Auf Dirks Wunsch ausgeweitet auf alle Angebote **ab 15.05.2026**, zusätzlich Vollabgleich aller
Angebote mit **noch bevorstehendem Veranstaltungsdatum**, unabhängig vom Versanddatum.

## 4. Angebote 15.05. – 06.08.2026 (12 weitere)

Erledigt/abgeschlossen: XM-2026-036 Neresheim (Vertrag) · XE-2026-027 TB Beinstein (abgelehnt) ·
XM-2026-035 Hexenball Löffingen (abgelehnt) · XM-2026-030 Walker (Fix) · XM-2026-032 SG Bettringen
(Vertrag) · XM-2026-031 Motocross Aichwald (Vertrag) · XE-2026-019 Flaconi (abgelehnt) ·
XM-2026-020 FG Laudonia (Vertrag).

**Noch offen — vier Stück:**

| Nr | Kunde | Band | Event | versandt | 1. Nachfass | Lage |
|---|---|---|---|---|---|---|
| XE-2026-022 | TV Stetten (Michael Lang) | V.I.P.S. | 16.05.2027 | 01.07. | 14.08. | **Zusage mündlich — Vertrag fehlt** |
| XE-2026-025 | Kaierder Dorffest (Timo Möhle) | V.I.P.S. | 26.06.2027 | 21.07. | 14.08. | 59 Tage still |
| XE-2026-026 | Drachä Brunnä Chrächzer (S. Peyer) | V.I.P.S. | 11.02.2027 | 28.07. | 14.08. | 52 Tage still |
| XE-2026-020 | Landsberger Spaßverein (Janin Ehe) | Dirndljäger | 11.06.2027 | 02.06. | 14.08. | 108 Tage still |

## 5. Wichtigster Fund: TV Stetten XE-2026-022 → Pilot #145

CRM sagt: Angebot **„Angenommen"** (gesetzt am **17.09.2026**), Anfrage **„Zusage mündlich"**,
Kalender #338 auf **M**, Kundennotiz *„wie bereits per Email / telefonisch besprochen"*.
Zugleich: **keine Vertragsnummer, kein Vertragsdatum, kein Vertrags-PDF, `termin_bestaetigt = false`.**
Im Hub gab es zu diesem Vorgang **weder Aufgabe noch Wiedervorlage** — er wäre liegengeblieben.
8.955,90 € Auftragswert. Nach Booking Phase 2 muss jetzt der Vertrag raus.

## 6. Es gab bereits eine Nachfass-Welle am 14.08.2026

13 Vorgänge wurden an dem Tag automatisch per `nachfassen_1` angeschrieben. Die vier aus Abschnitt 2
waren **nicht** dabei — ihre Angebote waren damals erst ein bis drei Tage alt. Die Welle vom 14.08. ist
also kein Ersatz, sondern ein zweiter, älterer Stapel.

**Fünf davon sind bis heute unbeantwortet und betreffen künftige Termine → Stufe 2, Pilot #146:**

| Kunde | Nr | Event | seit Versand | Hub-Aufgabe? |
|---|---|---|---|---|
| Kaierder Dorffest | XE-2026-025 | 26.06.2027 | 59 Tage | Pilot #6 (Titel war veraltet, korrigiert) |
| Drachä Brunnä Chrächzer | XE-2026-026 | 11.02.2027 | 52 Tage | Pilot #14 (Titel war veraltet, korrigiert) |
| Landsberger Spaßverein | XE-2026-020 | 11.06.2027 | 108 Tage | **keine** |
| Feuerwehr Sulzgries | XE-2026-014 | 30.04.2027 | 142 Tage | **keine** |
| Schützenverein Anderten | XE-2026-007 | Datum fehlerhaft | 164 Tage | **keine** |

Nebenbefund Landsberg: Janin Ehe hat im Anfragetext ausdrücklich als Alternative das
**Oktoberfest am 18.09.2027** genannt (2 × 45 Minuten) — das ist nie aufgegriffen worden.

Nebenbefund Anderten: Im CRM steht als Veranstaltungsname eine **Telefonnummer** und als Datum
**06.07.2030**. Das ist ein Datenfehler und muss vor einem Nachfass geklärt werden.

**Empfehlung:** Kaierder, Drachä Brunnä und Landsberg nachfassen (bei Landsberg zugleich das
Oktoberfest 2027 anbieten). Sulzgries und Anderten **nicht** — fünf bzw. sechs Monate Schweigen nach
zwei Kontakten heißt in der Regel Nein; dort lieber als Wiedervorlage für die nächste Saison parken.

## 7. Altbestand aus der Ninox-Zeit (ohne Versanddatum) — nur zur Kenntnis

XE-2258 NMC Booking (Party Dorf Münsterland 25.09.2027) · XE-2234 MV Liebersbronn (Stadtjubiläum
Esslingen 08.05.2027) · XM-2517 TSV Schmiden (03.07.2027, Pilot #55 parkt bis 2027) ·
XE-2262 Zoller-Hexen (Ringtreffen 15.01.2027) · XE-2249 TSV Sparwiesen (2× nachgehakt, Pilot #54
parkt bis 2027) · XE-2246 Trachtenkapelle Buch (Status „keine Zeit" = erledigt) ·
XM-2533 DJ Sunrise (kein Veranstalter, Datensatz prüfen).
Diese Datensätze haben kein Versanddatum und keine Reservierungsfrist — vor jeder Aktion müsste
erst der Stand geklärt werden. **Nicht Teil des Nachfass-Vorschlags.**

## 8. Lücken-Bilanz

Fünf laufende Vorgänge standen im CRM, hatten aber **keine Entsprechung im Hub**: TV Stetten,
SV Höchenschwand, Landsberger Spaßverein, Feuerwehr Sulzgries, Schützenverein Anderten.
Drei Pilot-Titel waren sachlich überholt (#6, #13, #14) — sie behaupteten, es müsse noch ein Angebot
erstellt werden, obwohl es längst draußen war. Alle korrigiert bzw. neu angelegt.

---

## 9. KORREKTUR zu Abschnitt 5 (Dirk, 18.09.2026) — TV Stetten ist kein Versäumnis

Der Vorgang ist **bewusst angehalten**, nicht liegengeblieben:

- Michael Lang hat am **17.09.2026 angerufen** und den Termin **fix zugesagt**.
- Er möchte zusätzlich ein Angebot für **Licht- und Tonanlage für das komplette Wochenende** —
  deckt sich mit der Anfrage („Licht/Ton vorhanden: Nein").
- Dirk hat **Falk Gruber (Mediapool Stuttgart)** mündlich beauftragt, dieses Angebot zu erstellen.
- Der Vertrag wird erst gebaut, wenn die Technik geklärt ist, damit Band und Technik in **einem**
  Papier stehen.

**Der 16.05.2027 ist für die V.I.P.S. Partyband gesperrt** — kein zweites Booking.
Warteschleife: Pilot **#147**, Backstop 25.09.2026, dann bei Gruber nachfassen
(fg@mediapool-stuttgart.de, 0152 07337462).

Was bleibt: Der Vorgang hatte bis zum 18.09. **keine Aufgabe im Hub** — die Bewertung „liegengeblieben"
war falsch, die Lücke in der Erfassung war echt. Jetzt als #145 und #147 geführt.
