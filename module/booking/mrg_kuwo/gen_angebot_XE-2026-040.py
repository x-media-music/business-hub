# Generator Angebot MRG / KuWo Crailsheim 2027 (Pilot #335) — frei erstellt, Layout nach XE-2026-022-T / XE-2026-022 (CWF)
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
HUB = Path(__file__).resolve().parents[3]
LOGO = HUB / "module/signaturen/logo.png"; OUT = HUB / "module/booking/mrg_kuwo"
NR, DATUM, GUELTIG = "XE-2026-040", "14.10.2026", "11.11.2026"
STAGE, TRANS = D("2200.00"), D("550.00")
NETTO = STAGE + TRANS; MW = (NETTO * D("0.19")).quantize(D("0.01"), ROUND_HALF_UP); BRUTTO = NETTO + MW
def eur(x):
    return f"{x:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") + " €"
W, H = A4; L, R = 62, W - 62
GR, DK, LINE = HexColor("#777777"), HexColor("#222222"), HexColor("#cccccc")
FOOT1 = "x-media event GmbH · Obere Str. 13 · 70190 Stuttgart · Geschäftsführer: Dirk Wöhrle, Alexander Doczi"
FOOT2 = "USt-IdNr. DE312349150 · HRB 760905 · info@xmedia-event.de · Tel. 0711 50435306 · Büro Backnang: Hummelbühl 8/1 · 71522 Backnang · 07191-9143683"
def txt(c, x, y, s, f="Helvetica", sz=9.5, col=DK, right=False):
    c.setFont(f, sz); c.setFillColor(col); (c.drawRightString if right else c.drawString)(x, y, s)
def hline(c, y): c.setStrokeColor(LINE); c.setLineWidth(0.6); c.line(L, y, R, y)
def seite(c):
    c.drawImage(str(LOGO), R - 85, H - 105, width=85, height=64, mask="auto")
    y = H - 128
    for t in ["x-media event GmbH · die eventprofis", "Obere Str. 13 · 70190 Stuttgart", "Tel. 0711 50435306 · Mobil 0176-42508631", "info@xmedia-event.de · www.xmedia-event.de"]:
        txt(c, R, y, t, sz=7.5, col=GR, right=True); y -= 9.5
    txt(c, L, H - 95, "ANGEBOT", "Helvetica-Bold", 15)
    txt(c, L, H - 132, "x-media event GmbH · Obere Str. 13 · 70190 Stuttgart", sz=6.5, col=GR)
    y = H - 148
    for t in ["Media Resource Group GmbH & Co. KG", "z. Hd. Herrn Sebastian Kindermann", "Roßfelder Straße 54/5", "74564 Crailsheim"]:
        txt(c, L, y, t, sz=10); y -= 13
    y = H - 175
    for k, v in [("Angebots-Nr.:", NR), ("Datum:", DATUM), ("Ansprechpartner:", "Dirk Wöhrle"), ("Gültig bis:", GUELTIG)]:
        txt(c, R - 95, y, k, sz=9, right=True); txt(c, R, y, v, sz=9, right=True); y -= 12
    y = H - 250
    txt(c, L, y, "Angebot – Stagemobil XXL inkl. PA-Wings", "Helvetica-Bold", 11.5); y -= 15
    txt(c, L, y, "KuWo Crailsheim 2027 · Aufbau 22.07.2027 · Abbau 26.07.2027", sz=9.5, col=GR); y -= 26
    txt(c, L, y, "Hallo Basti,"); y -= 17
    for t in ["vielen Dank für Deine Anfrage und Dein Verständnis für die Verzögerung. Gerne unterbreiten wir Dir",
              "folgendes Angebot für die Bereitstellung unseres Stagemobil XXL inkl. PA-Wings:"]:
        txt(c, L, y, t); y -= 13
    y -= 12; hline(c, y + 10)
    txt(c, L, y - 4, "Pos.", "Helvetica-Bold", 9); txt(c, L + 38, y - 4, "Leistung", "Helvetica-Bold", 9)
    txt(c, R, y - 4, "Betrag netto", "Helvetica-Bold", 9, right=True); y -= 12; hline(c, y); y -= 18
    for nr, t, b in [("1", "Stagemobil XXL inkl. PA-Wings, inkl. Auf- und Abbau", STAGE), ("2", "Transportkostenpauschale", TRANS)]:
        txt(c, L, y, nr, "Helvetica-Bold", 10); txt(c, L + 38, y, t, "Helvetica-Bold", 10); txt(c, R, y, eur(b), "Helvetica-Bold", 10, right=True); y -= 24
    hline(c, y + 8); y -= 8
    def zeile(y, k, v, bold=False, sz=9.5):
        f = "Helvetica-Bold" if bold else "Helvetica"
        txt(c, R - 115, y, k, f, sz, right=True); txt(c, R, y, v, f, sz, right=True); return y - 14
    y = zeile(y, "Gesamt netto", eur(NETTO)); y = zeile(y, "zzgl. 19 % MwSt.", eur(MW)); y = zeile(y, "Gesamt brutto", eur(BRUTTO), True, 10.5); y -= 14
    txt(c, L, y, "Hinweise", "Helvetica-Bold", 9.5); y -= 13
    for t in ["Aufbau: 22.07.2027 · Abbau: 26.07.2027 · Veranstaltung: KuWo Crailsheim 2027.",
              "Wir verfügen über ein Stagemobil XXL; das Angebot umfasst daher eine Bühne.",
              "Veranstalter stellt jeweils einen Helfer für Auf- und Abbau (ca. 2 Stunden).",
              "Falls kein Helfer gestellt werden kann: Zusatzkosten 400,00 € netto.",
              "Stromversorgung bauseits; Details stimmen wir rechtzeitig mit Euch ab."]:
        txt(c, L, y, "· " + t, sz=8.5); y -= 11.5
    y -= 12
    for t in ["Über eine positive Rückmeldung freuen wir uns. Bei Rückfragen melde Dich jederzeit gerne."]:
        txt(c, L, y, t); y -= 13
    y -= 8; txt(c, L, y, "Viele Grüße"); y -= 13; txt(c, L, y, "Dirk Wöhrle"); y -= 13; txt(c, L, y, "x-media event GmbH", col=GR)
    c.setFont("Helvetica", 6.5); c.setFillColor(GR); c.drawCentredString(W / 2, 38, FOOT1); c.drawCentredString(W / 2, 29, FOOT2)
if __name__ == "__main__":
    name = f"2026-10-14_Angebot_{NR}_MRG_KuWo-Crailsheim-2027.pdf"
    c = canvas.Canvas(str(OUT / name), pagesize=A4); c.setTitle(name[:-4]); c.setAuthor("x-media event GmbH"); seite(c); c.showPage(); c.save()
    print("OK", name, NETTO, MW, BRUTTO)
