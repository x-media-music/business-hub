#!/usr/bin/env python3
"""
bh_signatur.py — setzt Unterschrift + elektronischen Genehmigungsvermerk auf
Seite 1 eines Bewirtungs-PDFs, NACHDEM Dirk den Beleg in der App freigegeben hat.

Warum ueberhaupt:
  § 4 Abs. 5 Satz 1 Nr. 2 EStG verlangt den unterschriebenen Eigenbeleg. Das
  BMF-Schreiben vom 30.06.2021 laesst dafuer ausdruecklich eine elektronische
  Unterschrift ODER eine elektronische Genehmigung zu — Bedingung: der Zeitpunkt
  wird aufgezeichnet und die Angaben sind nachtraeglich nicht undokumentiert
  aenderbar. Genau das ist Dirks Freigabe in der Buchhaltungs-App:
  dirk_entschieden_am (Zeitpunkt) + pdf_hash (Unveraenderbarkeit) + bh_protokoll.
  Dieses Modul bringt diesen Vorgang sichtbar auf den Beleg, den DATEV bekommt.

Was gestempelt wird (seit 21.09.2026 ALLE DREI verpflichtend):
  1. Unterschriftsbild aus module/signaturen/unterschrift_dirk.png.
  2. Firmenstempel passend zur Firma des Belegs —
     music -> module/signaturen/stempel_music.png,
     event -> module/signaturen/stempel_event.png.
  3. Genehmigungsvermerk: Name · Zeitpunkt der App-Freigabe · Beleg-ID ·
     SHA256-Kurzhash des freigegebenen PDFs · Rechtsgrundlage.

Fehlt eine der beiden Grafiken, wird StempelFehler geworfen und der Beleg NICHT
ausgeliefert (Dirk, 21.09.2026: "bei einem Bewirtungsbeleg gehoert immer die
Unterschrift und der passende Stempel dazu"). Frueher war das Unterschriftsbild
optional — das ist damit aufgehoben.

Wichtig: Das PDF im Supabase-Storage bleibt UNANGETASTET. Gestempelt wird nur
die Kopie, die rausgeht — der Storage haelt damit weiter exakt den Stand fest,
den Dirk freigegeben hat (und auf den sich der Hash bezieht).

Braucht: reportlab + pypdf — beides in der Hub-Laufumgebung vorhanden
(bh_ingest.py nutzt pypdf ebenfalls). Nur bei Aufruf von Hand anderswo ggf.
  pip3 install reportlab pypdf --break-system-packages
"""
from __future__ import annotations

import hashlib
import re
import io
from datetime import datetime
from pathlib import Path

from bewirtung import (
    DATUM_X_MM,
    DATUM_W_MM,
    SIG_LABEL_Y_MM,
    SIG_LINE_Y_MM,
    SIG_W_MM,
    SIG_X_MM,
    VERMERK_Y_MM,
)

HUB = Path(__file__).resolve().parent.parent
SIGNATUR_PNG = HUB / "module" / "signaturen" / "unterschrift_dirk.png"
STEMPEL_PNG = {
    "music": HUB / "module" / "signaturen" / "stempel_music.png",
    "event": HUB / "module" / "signaturen" / "stempel_event.png",
}

# Firmenstempel: links neben dem Unterschriftsfeld, oberhalb der "Ort, Datum"-Linie.
# Bewusst KEINE Ueberlappung mit dem Unterschriftsbild (das beginnt bei SIG_X_MM=120),
# damit beides lesbar bleibt.
STEMPEL_X_MM = 70.0
STEMPEL_Y_MM = 57.0
STEMPEL_MAX_W_MM = 46.0
STEMPEL_MAX_H_MM = 21.0

UNTERZEICHNER = "Dirk Wöhrle"
RECHTSGRUNDLAGE = ("Elektronische Genehmigung gemäß § 4 Abs. 5 Satz 1 Nr. 2 EStG "
                   "i. V. m. BMF-Schreiben vom 30.06.2021.")


class StempelFehler(RuntimeError):
    pass


def _berlin():
    """Zeitzone Europe/Berlin — oder None, wenn tzdata fehlt."""
    try:
        from zoneinfo import ZoneInfo
        return ZoneInfo("Europe/Berlin")
    except Exception:  # pragma: no cover
        return None


def _de_zeit(iso: str | None) -> str:
    """ISO-Zeitstempel aus Supabase -> '17.09.2026 15:12 Uhr' in DEUTSCHER Zeit.

    Supabase liefert UTC. Umgerechnet wird fest nach Europe/Berlin, NICHT nach der
    lokalen Zeitzone des Rechners: die Laeufe passieren teils in einer UTC-Sandbox,
    teils auf Dirks Mac. Auf einem Beleg fuers Finanzamt muss der Genehmigungs-
    zeitpunkt derselbe sein, egal wo das Skript lief. (Gefunden 21.09.2026 — der
    Vermerk zeigte 13:19 statt 15:19 Uhr.)
    """
    tz = _berlin()
    if not iso:
        return (datetime.now(tz) if tz else datetime.now()).strftime("%d.%m.%Y %H:%M Uhr")
    s = str(iso).replace("Z", "+00:00")
    # Supabase liefert die Sekundenbruchteile mit beliebig vielen Stellen ("...41.98+00:00").
    # datetime.fromisoformat() akzeptiert bis Python 3.10 nur exakt 3 oder 6 — sonst ValueError,
    # und der alte Rueckfall auf s[:19] warf die Zeitzone weg (Ergebnis: UTC-Uhrzeit auf dem
    # Beleg). Deshalb die Bruchteile hier auf 6 Stellen normalisieren.
    m = re.match(r'^(.*?)(?:\.(\d+))?([+-]\d{2}:?\d{2})?$', s)
    if m:
        kopf, frac, off = m.group(1), m.group(2), m.group(3) or ""
        s = kopf + (("." + (frac + "000000")[:6]) if frac else "") + off
    try:
        dt = datetime.fromisoformat(s)
    except ValueError:
        try:
            dt = datetime.fromisoformat(s[:19])
        except ValueError:
            return str(iso)[:16]
    if dt.tzinfo is not None and tz is not None:
        dt = dt.astimezone(tz)
    elif dt.tzinfo is not None:
        dt = dt.astimezone()
    return dt.strftime("%d.%m.%Y %H:%M Uhr")


def _bild(c, pfad: Path, x_mm: float, y_mm: float, max_w_mm: float, max_h_mm: float) -> None:
    """Grafik proportional in den Kasten (x,y,max_w,max_h) setzen — alles in mm."""
    from reportlab.lib.units import mm
    from reportlab.lib.utils import ImageReader
    ir = ImageReader(str(pfad))
    iw, ih = ir.getSize()
    skala = min((max_w_mm * mm) / iw, (max_h_mm * mm) / ih)
    c.drawImage(ir, x_mm * mm, y_mm * mm, iw * skala, ih * skala,
                preserveAspectRatio=True, mask="auto")


def _overlay(breite: float, hoehe: float, zeilen: list[str],
             sig: Path, stempel: Path) -> bytes:
    from reportlab.lib import colors
    from reportlab.lib.units import mm
    from reportlab.pdfgen import canvas

    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=(breite, hoehe))

    # Unterschriftsbild: Groesse wie bei den gegengezeichneten Vertraegen (ca. 38 x 22 mm) —
    # bewusst NICHT auf die volle Feldbreite gezogen: die Datei ist 253 px breit, gestreckt
    # wuerde sie sichtbar weich. Die Hoehe muss unter der Trennlinie (SEP_Y_MM) bleiben.
    _bild(c, sig, SIG_X_MM, SIG_LINE_Y_MM + 1.0, min(38.0, SIG_W_MM), 22.0)

    # Firmenstempel links daneben, gleiche Hoehe wie die Unterschrift.
    _bild(c, stempel, STEMPEL_X_MM, STEMPEL_Y_MM, STEMPEL_MAX_W_MM, STEMPEL_MAX_H_MM)

    # "Ort, Datum" links maschinell eintragen
    c.setFont("Helvetica", 10)
    c.drawString(DATUM_X_MM * mm, (SIG_LINE_Y_MM + 2.5) * mm, zeilen[0])

    # Genehmigungsvermerk unter dem Unterschriftsblock
    c.setFillColor(colors.HexColor("#333333"))
    y = VERMERK_Y_MM * mm
    c.setFont("Helvetica-Bold", 7.5)
    c.drawString(DATUM_X_MM * mm, y, zeilen[1])
    c.setFont("Helvetica", 7)
    for zeile in zeilen[2:]:
        y -= 3.6 * mm
        c.drawString(DATUM_X_MM * mm, y, zeile)

    c.showPage()
    c.save()
    return buf.getvalue()


def stempeln(pdf_bytes: bytes, row: dict, signatur: Path | None = None,
             stempel: Path | None = None) -> tuple[bytes, str]:
    """PDF-Bytes -> (gestempelte PDF-Bytes, Vermerk fuers Protokoll).

    row: Zeile aus bh_belege (id, dirk_entschieden_am, pdf_hash, firma ...).
    Wirft StempelFehler, wenn pypdf/reportlab fehlen, das PDF unlesbar ist ODER
    Unterschrift bzw. Firmenstempel fehlen (beides ist seit 21.09.2026 Pflicht).
    """
    try:
        from pypdf import PdfReader, PdfWriter
    except ImportError as e:  # pragma: no cover
        raise StempelFehler(
            "pypdf fehlt in dieser Umgebung — 'pip3 install pypdf --break-system-packages'. "
            "Im normalen Hub-Lauf ist es vorhanden (bh_ingest.py nutzt es ebenfalls)."
        ) from e

    sig = signatur if signatur is not None else SIGNATUR_PNG
    firma = str(row.get("firma") or "music").lower()
    if stempel is not None:
        stp = stempel
    else:
        stp = STEMPEL_PNG.get(firma)
        if stp is None:
            raise StempelFehler(
                f"Kein Firmenstempel fuer firma='{firma}' hinterlegt — "
                f"bekannt sind {', '.join(sorted(STEMPEL_PNG))}."
            )
    if not sig.exists():
        raise StempelFehler(
            f"Unterschriftsbild fehlt ({sig}). Ein Bewirtungsbeleg geht nicht ohne "
            f"Unterschrift raus (Regel seit 21.09.2026)."
        )
    if not stp.exists():
        raise StempelFehler(
            f"Firmenstempel fehlt ({stp}). Ein Bewirtungsbeleg geht nicht ohne "
            f"passenden Firmenstempel raus (Regel seit 21.09.2026)."
        )

    zeit = _de_zeit(row.get("dirk_entschieden_am"))
    bid = str(row.get("id") or "")
    # Hash des freigegebenen Dokuments — bevorzugt der in der DB hinterlegte
    kurz = (row.get("pdf_hash") or hashlib.sha256(pdf_bytes).hexdigest())[:16]

    zeilen = [
        f"Stuttgart, {zeit.split(' ')[0]}",
        f"Elektronisch genehmigt durch {UNTERZEICHNER} am {zeit}",
        f"{RECHTSGRUNDLAGE} Freigabe in der x-media Buchhaltungs-App.",
        f"Beleg-ID {bid} · Dokument-Hash (SHA256, gekürzt) {kurz}",
    ]

    try:
        reader = PdfReader(io.BytesIO(pdf_bytes))
        # pypdf >= 7: Seite muss einem Writer gehoeren, bevor merge_page geht
        writer = PdfWriter(clone_from=reader)
        seite = writer.pages[0]
    except Exception as e:
        raise StempelFehler(f"PDF nicht lesbar: {e}") from e

    breite = float(seite.mediabox.width)
    hoehe = float(seite.mediabox.height)
    ov = PdfReader(io.BytesIO(_overlay(breite, hoehe, zeilen, sig, stp)))
    seite.merge_page(ov.pages[0])

    out = io.BytesIO()
    writer.write(out)

    wie = f"Unterschriftsbild + Firmenstempel ({firma}) + Genehmigungsvermerk"
    return out.getvalue(), f"{wie}, genehmigt {zeit}, Hash {kurz}"


def _demo() -> int:
    """Muster erzeugen: python3 scripts/bh_signatur.py <bewirtungs.pdf> [out.pdf] [music|event]"""
    import sys
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    quelle = Path(sys.argv[1])
    ziel = Path(sys.argv[2]) if len(sys.argv) > 2 else quelle.with_name(quelle.stem + "_gestempelt.pdf")
    firma = sys.argv[3] if len(sys.argv) > 3 else "music"
    row = {"id": "demo-0000-0000", "firma": firma,
           "dirk_entschieden_am": datetime.now().isoformat(),
           "pdf_hash": hashlib.sha256(quelle.read_bytes()).hexdigest()}
    daten, vermerk = stempeln(quelle.read_bytes(), row)
    ziel.write_bytes(daten)
    print(f"✅ {ziel}\n   {vermerk}")
    return 0


if __name__ == "__main__":
    raise SystemExit(_demo())
