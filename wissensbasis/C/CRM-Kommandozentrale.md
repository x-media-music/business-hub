# CRM-Kommandozentrale (Artifact)

**Typ:** Werkzeug
**Angelegt:** 29.11.2026
**Link:** https://claude.ai/artifact/6KMPFhcbzBfgaA8DwmEJYH

## Was sie ist
Seite mit allen laufenden Vorgaengen aus dem CRM (Status `Angebot*`, `Zusage muendlich`, `Vertrag versandt`):
Angebots-Nr., erstellt/versandt, Wiedervorlage (ueberfaellig markiert), Nachfass-Stufe.
Pro Vorgang vier Buttons: **Nachhaken**, **Aufgabe erteilen**, **Status aendern**, **Wiedervorlage setzen**.
Dazu je Vorgang der **Mailverkehr**: letzte Mail vom Kunden, letzte Mail von uns, Signal „Kunde wartet“ / „Wir warten“, Verlauf (max. 8).
Die Buttons fuehren nichts selbst aus — sie legen einen Auftrag in der Artifact-Datenbank ab.

## Datenbank des Artifacts (ArtifactData-Tool, url = Link oben)
- `angebote/<anfrage_id>` — gespeicherter Stand der Vorgaenge (Felder = SQL-Zeile). Live-Button auf der Seite liest zusaetzlich direkt per Supabase `execute_sql`.
- `meta/stand` — `aktualisiert_am` des gespeicherten Stands.
- `mails/<anfrage_id>` — Mail-Abgleich (`letzter_eingang`, `letzter_ausgang`, `anzahl`, `verlauf`); `meta/mails` — Zeitpunkt.
  Erzeugt von `scripts/mail_abgleich_crm.py <hub> module/crm_zentrale/vorgaenge_match.json module/crm_zentrale/mail_abgleich.json 01-Mar-2026` (alle 6 Strato-Postfaecher, INBOX + Sent, nur Kopfzeilen; Zuordnung ueber Kunden-Mailadresse und Angebots-Nr. im Betreff; ninox@ = CRM-Ausgang; Autoreplies und Dirks Gmail ausgefiltert). `vorgaenge_match.json` vorher aus der Vorgangs-Abfrage neu erzeugen (id, email, nr, kunde).
- `lage/<anfrage_id>` — **Stand der Dinge** je Vorgang: `ball` (wir|kunde|dritte|erledigt|unklar), `dringend`, `punkte` (Stichworte), `naechstes`, `stand`. Von Claude geschrieben aus Mailwortlaut (`scripts/mail_lage_crm.py`), CRM-Notizen/Kontaktverlauf und Hub-Aufgaben.
  `mail_lage_crm.py` in Schritten laufen lassen (sonst Timeout): `... 01-Mar-2026 scan info`, dann `scan info_event,anfrage,ninox,rechnung,rechnung_event`, dann `bodies <postfach>` je Postfach (Cache in `module/crm_zentrale/_lage_tmp/`). Ergebnis `module/crm_zentrale/mail_lage.json`.
- `auftraege/<id>` — Warteschlange: `typ` (nachhaken|aufgabe|wiedervorlage|status), `status` (offen|erledigt|abgelehnt|rueckfrage), `anfrage_id`, `angebots_nr`, `kunde`, `text`, `neues_datum`, `neuer_status`, `crm_status`, `erstellt_am`; beim Abarbeiten setzen: `status`, `ergebnis`, `erledigt_am`.

## Befehl „Fuehre die Auftraege aus der CRM-Kommandozentrale aus"
1. `auftraege` lesen, nur `status = offen`.
2. Je Auftrag ueber das CRM erledigen:
   - **nachhaken:** Mailverlauf querpruefen (Regel querpruefen_vor_nachfassen, WhatsApp-Luecke beachten) → Entwurf im Chat im Volltext zeigen → nach Dirks OK ueber `xmedia-crm sende_mail` (anfrage@) senden → Status auf naechste Nachfass-Stufe (`aktualisiere_anfrage_status`) + neue Wiedervorlage (~10–14 Tage) per SQL.
   - **aufgabe:** Text ausfuehren; alles, was nach aussen geht, vorher zeigen (OWNER-GATE).
   - **status:** `neuer_status` ueber `xmedia-crm aktualisiere_anfrage_status` setzen und mitziehen (Fix → Kalender F, Verloren/Storno → Kalender freigeben nach OWNER-GATE fuer Loeschen, Wiedervorlage leeren bei abgeschlossenen).
   - **wiedervorlage:** `anfragen.wiedervorlage_datum` (+ Notiz) per SQL setzen.
3. Auftrag auf `erledigt` (oder `rueckfrage`/`abgelehnt`) mit kurzem `ergebnis` setzen (if_version mitgeben).
4. Gespeicherten Stand `angebote/*` + `meta/stand` mit frischer SQL-Abfrage neu schreiben (gleiche Abfrage wie im Artifact, `LIVE_SQL`); Vorgaenge, die rausgefallen sind, loeschen.
5. Mail-Abgleich neu laufen lassen und `mails/*` + `meta/mails` neu schreiben.
6. `lage/*` der bearbeiteten Vorgaenge aktualisieren (Stichworte, Ball, naechster Schritt) — mit if_version.
