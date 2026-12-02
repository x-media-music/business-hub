# Wächter – Erweiterung „Lagebild“ (umgesetzt 27.11.2026 nach Dirks Ja, aktiv ab Lauf 11:03)

Zwei Einschübe in den Prompt der geplanten Aufgabe „Tagsueber mail waechter“:
**Schritt 0** direkt vor „1) EINGÄNGE“, **Schritt 9** direkt nach Schritt 8 (vor „REGELN:“).
Artefakt: https://claude.ai/artifact/Ja4p3KF9qZMKvUH9wE55DP · Tool `ArtifactData` (per ToolSearch `select:ArtifactData` laden).

0) LAGEBILD-AKTIONEN ÜBERNEHMEN (Dirk, 27.11.2026) — in JEDEM Lauf, VOR Schritt 1.
   Dirk kann im Lagebild Freigaben erteilen, Aufgaben abhaken und Kommentare schreiben. Die Seite legt dafür Dokumente in der Collection „aktionen“ an. Schreiben darf dort NUR der Besitzer (Dirk) — jeder Eintrag ist also Dirks eigene Handlung.
   a) ArtifactData action "query", collection "aktionen", query {"where": [["status","==","offen"]]}. Keine Treffer → weiter mit Schritt 1.
   b) Treffer als JSON-Liste nach `logs/lagebild_aktionen_eingang.json` schreiben (je Eintrag: doc_id = Dokument-ID, aufgabe_id, art, gate_hash, text, erstellt) und ausführen:
      python3 scripts/lagebild_aktionen.py --json logs/lagebild_aktionen_eingang.json
      Das Skript trägt Freigaben als Dirk-Kommentar „ja raus — Freigabe per Lagebild …“ an der Pilot-Aufgabe ein (nur wenn der Gate-Hash zum aktuellen Entwurf passt), setzt Erledigt-Haken direkt auf erledigt und trägt Kommentare als Dirk-Kommentar ein. Bereits erledigte Aufgaben werden abgelehnt (Doppelversand-Schutz).
   c) Je Ergebnis das Aktions-Dokument aktualisieren: action "update", collection "aktionen", doc_id, if_version = gelesene Version, data {"status": "uebernommen"|"abgelehnt", "grund": "<aus dem Skript>", "verarbeitet": "<ISO jetzt>"}.
   d) Die Freigaben landen so im Pilot-Eingang und werden in Schritt 3 nach SOFORT-VERSAND abgearbeitet — inkl. Gate-Hash-Prüfung, `pilot.py zeig`, Stand-Check. Eine Notiz von Dirk an der Freigabe (z. B. „erst Montag“, Änderungswunsch) hat Vorrang: bei Änderungswunsch NICHT senden, Entwurf anpassen, neue Freigabe.
   e) Im Bericht unter „📲 Aus dem Lagebild“ je Aktion eine Zeile. Push nur, wenn daraufhin etwas versendet wurde (wie bisher).

9) LAGEBILD AKTUALISIEREN (Dirk, 27.11.2026) — in JEDEM Lauf, als letzter Schritt nach Schritt 8, auch bei leerem Lauf.
   a) python3 scripts/lagebild_snapshot.py > logs/lagebild_snapshot.json
      (offene Freigaben bei Dirk frisch aus dem Pilot, je mit Beschreibung, Bezug, Verlauf und vorbereitetem Entwurf als Klartext + md5)
   b) Datei mit device_stage_files hochladen, dann ArtifactData action "get" (collection "lagebild", doc_id "aktuell") → version + datum merken.
   c) ArtifactData action "update", collection "lagebild", doc_id "aktuell", if_version, file_path = hochgeladene lagebild_snapshot.json (setzt freigaben + freigaben_stand).
   d) Zweites "update" (if_version = Version aus c) mit den Lauf-Daten:
      {"stand": "<jetzt, ISO 8601 mit Offset>", "datum": "<JJJJ-MM-TT>", "lauf": "Wächter HH:MM",
       "eingang": {"titel": "<Keine neuen Mails | 2 relevante Mails>", "text": "<ein Satz>", "relevant": <Anzahl>},
       "ausgang": {"titel": "<Nichts raus | 3 Mails raus>", "text": "<An · Thema, kurz>"},
       "pilot_eingang": {"titel": "<Leer | n Zurufe>", "text": "<ein Satz>"},
       "versand": {"titel": "...", "text": "..."} (nur wenn auf Freigabe versendet wurde, sonst {}),
       "neu": [ ... ]}
      Je relevanter Eingangs-Mail ein Eintrag in `neu`: {"von": "<Name · Firma>", "postfach": "<anfrage@ | info@ …>", "zeit": "HH:MM", "betreff": "...", "punkte": [<max. 3 Kernaussagen>], "vorschlag": "<konkreter Handlungsvorschlag>", "pilot": <Freigabe-ID oder null>}.
      `neu` sammelt den ganzen Tag: Ist `datum` = heute, bisherige Einträge übernehmen (inzwischen vergebene Pilot-ID nachtragen) und neue anhängen; sonst nur die neuen.
   e) Kurze, klare Sätze, Du-Form. KEINE Gagen/Preise, Kontonummern, Gesundheits- oder Privatdaten in die Lauf-Daten.
   f) Fehler beim Schreiben: einmal neu lesen und wiederholen, sonst im Bericht „Lagebild nicht aktualisiert“ vermerken. Lauf NICHT abbrechen. Kein Push nur wegen des Lagebilds.

## Nachtrag 27.11.2026 (11:30) – neue Aufträge + CRM
- Lagebild hat ein Feld „Neuer Auftrag an den Hub“ (nur Besitzer). Die Seite legt dafür eine Aktion art "neu" an; `scripts/lagebild_aktionen.py` macht daraus eine Pilot-Aufgabe von Dirk (quelle dirk, ball_bei claude). Schritt 0 im Wächter-Prompt entsprechend ergänzt, dazu: Kommentar mit Änderungswunsch → Entwurf umschreiben und neu zur Freigabe vorlegen.
- Lagebild liest das CRM lesend über den lokalen Server xmedia-crm (lies_anfragen, pruefe_verfuegbarkeit, finde_veranstalter, finde_band) – nur in der Claude-Desktop-App auf Dirks Laptop. Keine schreibenden CRM-Werkzeuge auf der Seite.

## Nachtrag 28.11.2026 – Aufträge in normaler Sprache an Hub oder CRM
- CRM-Lesebereich aus dem Lagebild entfernt (Dirk: „so nicht benötigt“).
- Auftragsfeld mit Umschalter „Business-Hub“ / „CRM“. Ergebnis und Rückfragen schreibt der Wächter als `antwort` in das Aktions-Dokument, das Lagebild zeigt sie unter „Deine letzten Aufträge“.
- CRM-Aufträge (ziel "crm"): Wächter-Schritt 0f. Lesen → direkt; interne Änderungen (Anfrage/Veranstalter/Kalender/Status/Angebot/Rechnung anlegen bzw. ändern, ohne Versand) → Dirks Auftrag ist die Freigabe, nur wenn eindeutig, erst Vorschau dann bestaetigt; Außenwirkung (sende_mail, versende_angebot, Vertrag/Rechnung versenden) → nur als Freigabe-Aufgabe; unklar → Rückfrage. Jede Änderung eine Zeile in logs/session_protokoll.md.
- Hub-Aufträge tragen „[Lagebild-Auftrag <doc_id>]“ in der Pilot-Beschreibung; nach Abschluss meldet der Wächter das Ergebnis an aktionen/<doc_id> zurück.

## Nachtrag 28.11.2026 – Laufzeiten + manueller Abruf
- Wächter läuft jetzt täglich (auch sonntags) stündlich von 08:30 bis 22:30 (Cron `30 8-22 * * *`, Europe/Berlin; Server startet jeweils wenige Minuten nach halb).
- Lagebild: Knopf „Jetzt abrufen“ (nur Besitzer) startet einen vollständigen Wächter-Lauf sofort; gesperrt, solange ein Abruf läuft oder der planmäßige Lauf dran ist (xx:30–xx:50).
- Offen: Im Morgen-Briefing-Prompt steht noch „Wächter läuft nur 9–18 Uhr Mo–Sa“ – inhaltlich überholt, Doppelarbeit verhindert aber die Pilot-Nummern-Regel.
