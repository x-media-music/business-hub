---
name: CRM nachziehen = immer auch Vertrag in die CRM-Akte
description: Bei jedem unterschriebenen/gegengezeichneten Vertrag gehört die Ablage in der CRM-Akte (Bucket angebote-pdfs/<angebot_id>/) zwingend zum "CRM nachziehen" — ohne Nachfrage.
type: feedback
---
**Regel (Dirk, 14.11.2026):** „Zum CRM nachziehen gehört auch immer die Ablage des unterschriebenen Vertrages in die Akte. Jeder Datensatz hat eine Akte."

- Akte = CRM-Tab „📂 Akte" = Storage-Bucket `angebote-pdfs/<angebot_id>/`. Dateien: `<Nr>_Vertrag_signiert-Veranstalter.pdf` + `<Nr>_Vertrag_gegengezeichnet.pdf`. `vertrag_pdf_url` auf die gegengezeichnete Fassung.
- Dazu Hub-Ordner `module/booking/vertraege/`, CRM-Status → Fix, Kalender → F.
- Kein eigener Freigabe-Schritt nötig; läuft im selben Arbeitsgang wie Versand/Statusänderung.
- Anlass: #422 Brütsch XE-2026-039 — Status + Kalender gesetzt, Akte vergessen; Dirk musste erinnern (Regel stand schon seit 21.09. im Abschluss-Dreisatz).
- Quelle: `.claude/rules/00_core.md` (Abschnitt „CRM NACHZIEHEN …") + `01_booking.md` (ABSCHLUSS-DREISATZ).
