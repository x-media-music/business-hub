# Prompt für die CRM-Technik-Session (x-media) — MwSt 0 % im Angebots-PDF

Erstellt 30.09.2026 im Hub (Anlass: Angebot XE-2026-035 Hochfelden, Pilot #266/#267). Zum Kopieren in die x-media-Session:

---

**Aufgabe: Bug im CRM-Angebotsbereich beheben — PDF-Erzeugung setzt 7 % MwSt ein, obwohl das Angebot in der DB auf 0 % steht. Außerdem muss man ein Angebot ohne MwSt überhaupt anlegen und als PDF erzeugen können.**

Lies zuerst die Skills `xmedia-crm` und `crm-angebote`.

**Befund (30.09.2026, Angebot XE-2026-035, `angebote.id = 649`, Firma XE, Band V.I.P.S. id 25):**
- In der DB steht `mwst_satz = 0`, `gage_netto = 10880`, `gesamtpreis = 10880` (angelegt per MCP `erstelle_angebot` mit `mwst_satz: 0`, danach per SQL Tag 2 / Übernachtung ergänzt).
- Dirk hat das Angebot im CRM geöffnet und „PDF erzeugen" gedrückt. Das PDF (jsPDF 2.5.2, gespeichert unter `crm-app/angebote/XE-2026-035.pdf` und `angebote-pdfs/649/Angebot_XE-2026-035.pdf`) zeigt „Zuzüglich **7 %** Mehrwertsteuer 761,60 €" und „Gesamtbetrag brutto 11.641,60 €".
- Dirk: Er **kann im CRM kein Angebot ohne Mehrwertsteuer erstellen**. Vermutlich lässt das MwSt-Feld/Dropdown 0 nicht zu oder ein falsy-Default (`mwst_satz || 7`) macht aus 0 wieder 7.
- Verwandt: Pilot #215 — die PDF-Erzeugung rendert aus dem React-Formular-State statt aus der DB (am 22.09. bei XE-2026-034 schon aufgefallen).

**Anwendungsfall:** Auslandskunden (hier Elsass/Frankreich) bekommen Angebote ohne MwSt / T.V.A. mit Hinweis auf das Reverse-Charge-Verfahren. Das kommt regelmäßig vor (2025 schon XE-2229, ebenfalls 0 %).

**Bitte:**
1. Ursache finden: wo im Angebots-Formular und im PDF-Generator der MwSt-Satz gesetzt bzw. vorbelegt wird. Nach `|| 7`, `|| 19`, `?? 7`, Default-States und Dropdown-Optionen suchen. `0` muss als gültiger Wert durchkommen (Nullish-Check, nicht Falsy-Check).
2. Im Formular MwSt-Optionen **0 % / 7 % / 19 %** anbieten. Beim Laden eines bestehenden Angebots immer den DB-Wert übernehmen, auch wenn er 0 ist.
3. PDF bei 0 %: **keine** Zeile „Zuzüglich 0 % Mehrwertsteuer" und **keinen automatischen Hinweistext** (kein T.V.A.-/Reverse-Charge-Baustein). Nur schlicht „Gesamtbetrag (Gesamtgage), ohne MwSt." mit dem Nettobetrag. Hintergrund: Wir spielen in Frankreich, Österreich, der Schweiz und den Niederlanden — der passende Steuerhinweis ist je Land verschieden und wird bewusst **individuell im Anschreiben (E-Mail)** formuliert, nicht im PDF.
4. Gleiche Prüfung für die Vertrags-PDF (`wandle_angebot_in_vertrag` / Vertrag erzeugen) und für Rechnungen — dort muss 0 % ebenfalls durchgehen, ebenfalls ohne automatische Textbausteine.
5. Wenn machbar gleich #215 mit erledigen: vor „PDF erzeugen" den Datensatz frisch aus der DB laden, damit Änderungen aus Parallel-Sessions (SQL/MCP) nicht vom alten Formular-State überschrieben werden.
6. Test: Angebot 649 im CRM öffnen → PDF erzeugen → muss 0 % zeigen, Gesamt 10.880,00 €. ⚠️ **Das aktuelle PDF zu 649 wurde am 30.09. im Hub von Hand korrigiert und am selben Tag an den Kunden versandt** (MD5 `c091ad9dc79363b7c4ecc46a1f0edf11`). Den Test also NICHT an 649 speichern bzw. danach die Hub-Fassung zurückladen (`business_hub…/module/booking/angebote/VIPS-Angebot-XE-2026-035-Hochfelden-2027-09-10_ohne-MwSt.pdf`) — besser ein Test-Angebot anlegen und hinterher löschen.
7. Deploy wie üblich (Hostinger), danach kurzer Bericht: Ursache · Änderung · Test.

---

Nach Erledigung: Pilot #215 und die neue Technik-Aufgabe schließen.
