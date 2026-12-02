---
name: Ausgangsmails über send_email.py (info@) mit Gesendet-Kopie
description: Ausgehende Geschäfts-/Bewerber-Mails NICHT über n8n-SMTP verschicken, sondern über scripts/send_email.py — sonst fehlt die Kopie im Gesendet-Ordner. Standard-Absender ist info@xmedia24.com.
type: feedback
---
**Regel:** Ausgehende Mails laufen über `scripts/send_email.py`, nicht über einen n8n-SMTP-Webhook. Grund: n8n-SMTP-Versand legt **keine Kopie im „Gesendet"-Ordner** ab — Dirk sieht die Mail dann nicht in seinem E-Mail-Programm. `send_email.py` sendet per Strato-SMTP **und** legt via IMAP automatisch eine Kopie im Gesendet-Ordner des Absenderpostfachs ab.

**Standard-Absender:** `--from info` (info@xmedia24.com, Anzeigename „Dirk Wöhrle"). Von Dirk am 10.09.2026 als Standard für Bewerber-/Ausgangsmails festgelegt. Antworten landen dann bei info@; die Kopie im „Gesendet" von info@.

**Konkret:**
- `python3 scripts/send_email.py --from info --to <...> --subject "..." --body-file <html> --gate-hash <md5>`
- Kopie im Gesendet-Ordner ist Standard; **nur** bei Akquise-/Massmails `--no-save-sent` setzen.
- Externe Mails immer als HTML (siehe feedback_externe_mails_immer_html).
- OWNER-GATE: Entwurf zeigen → Freigabe → Versand mit `--gate-hash` (MD5 des freigegebenen Bodys), damit gesendeter Text == freigegebener Text.

**Anderer Absender (z. B. anfrage@xmedia24.com):** In `mail.env` hinterlegt, aber die MAILBOXES-Auswahl in `send_email.py` kennt nur info/rechnung/info_event/rechnung_event. Für anfrage@ müsste `"anfrage": "ANFRAGE"` im MAILBOXES-Dict ergänzt werden.

**Why:** Am 10.09.2026 gingen 7 Bewerberinnen-Mails über einen n8n-Mailer raus — korrekt zugestellt, aber ohne Gesendet-Kopie, daher im Mailprogramm unsichtbar. Deshalb künftig immer der Hub-Sender.
