---
name: Ausgangsmails IMMER mit x-media-Signatur
description: Jede ausgehende x-media-music-Mail muss die offizielle HTML-Signatur (module/signaturen/signatur_music.html) inkl. Logo tragen — niemals nur "Dirk Wöhrle / x-media music GmbH" als Abschluss. Die Bandnamen in der Signatur sind wichtig, damit Empfänger (v.a. Musiker) die Agentur sofort zuordnen.
type: feedback
---
**Regel:** Ausgehende Mails (send_email.py, Postfach info/rechnung = x-media music) enden mit der vollständigen Signatur aus `module/signaturen/signatur_music.html`. NIE nur mit einer Textzeile "Dirk Wöhrle / x-media music GmbH".

**Warum:** Die Signatur enthält die **Bandnamen** (Hofbräu-Regiment, VIPS Partyband, ALARM Partyband, NOEXIT, Dirndljäger, Die neue 107.7 Partyband, Tannenzäpfle Partyband, JENNY AND THE GANG, Die Filderspatzen) sowie Logo/Adresse/Kontakt. Gerade Musiker, die sich vor längerer Zeit beworben haben, erkennen x-media oft erst über die Bands wieder. Am 04.10.2026 gingen 5 Schlagzeuger-Mails ohne Signatur raus — Dirk hat das zu Recht bemängelt.

**How to apply mit send_email.py:**
- Signatur-HTML an den Body anhängen (Inhalt von `module/signaturen/signatur_music.html`).
- Logo als Inline-Bild mitgeben: `--inline "logo=module/signaturen/logo.png"` (die Signatur referenziert `cid:logo`).
- Event-GmbH analog mit `signatur_event.html`.
