# Generator Technik-Angebot TV Stetten (Pilot #270) — Basis Mediapool D12652/1 (28.09.2026) + 5 % je Position
# Layout nach Vorbild XE-2026-033 (TSV Weiler). Aufruf: python3 gen_angebot_XE-2026-036.py
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor

HUB = Path(__file__).resolve().parents[3]
LOGO = HUB / "module/signaturen/logo.png"
OUT = HUB / "module/booking/tv_stetten"
NR, DATUM, GUELTIG = "XE-2026-036", "30.09.2026", "09.11.2026"
AUF = D("1.05")
def r(x): return (D(x) * AUF).quantize(D("0.01"), ROUND_HALF_UP)
def eur(x):
    s = f"{x:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return s + " €"

# (Menge, Bezeichnung, Mediapool-Gesamtpreis netto)
GRUPPEN = [
 ("PA-System und Mischpult", [
  (6, "Subbass 2 × 18\"", 540), (12, "Line-Array-Topteil", 900), (4, "Bühnenmonitor 15\"", 120),
  (1, "Monitor-Endstufenrack", 90), (2, "Nahfeldlautsprecher (Nearfill)", 90),
  (1, "Systemendstufenrack (3 × Endstufe 4-Kanal, Stromverteiler 16 A)", 150),
  (1, "Kabelmaterial komplett inkl. Bühnenstromverkabelung", 45),
  (1, "Digitalmischpult inkl. Digitalstagebox und Multicore", 225)]),
 ("Fronttraverse (Aufhängung Lautsprecheranlage)", [
  (4, "Traverse 3 m", 120), (2, "Schwerlaststativ inkl. Trussadapter", 120)]),
 ("Lichtanlage, Traversen und Lichtpult", [
  (2, "Schwerlaststativ inkl. Trussadapter", 120), (3, "Traverse 3 m", 90), (1, "Traverse 2 m", 21),
  (8, "Moving Head Wash", 600), (8, "Moving Head Spot/Beam", 720), (4, "LED-Bar", 150),
  (4, "Stufenlinsenscheinwerfer", 90), (4, "Blinder 2-light", 90),
  (1, "Drehstromverteiler CEE 63 A", 24), (1, "Lichtsteuerung inkl. Faderwing", 120),
  (1, "Kabelmaterial komplett", 120)]),
 ("Personal und Transport", [
  (1, "Tontechniker (Dipl.-Toningenieur) inkl. Betreuung, 3 Tage", 1200),
  (1, "Lichttechniker inkl. Betreuung, 3 Tage", 1200),
  (1, "Auf- und Abbauhelfer, 2 Tage", 600),
  (1, "Koffer-LKW 7,5 t inkl. Kraftstoff und Maut (100 km)", 145)]),
]
LED = ("Optional: LED-Wand 4 × 2 m und Floorlights", [
  (16, "LED-Panel 0,5 × 0,5 m, Pixelpitch 3,91 mm (Wand 4 × 2 m)", 1200),
  (4, "Flugrahmen inkl. Anschlagmaterial", 90), (1, "LED-Controller", 30),
  (3, "Traverse 2 m inkl. Bodenplatte (Truss-Stempel)", 135),
  (4, "LED-Spot CMY (Floorlights)", 540)])

def summe(gr): return sum(r(p) for _, _, p in gr)
BASIS = sum(summe(g) for _, g in GRUPPEN); LEDS = summe(LED[1])
MW = D("0.19")
def mwst(x): return (x * MW).quantize(D("0.01"), ROUND_HALF_UP)

W, H = A4; L, R = 62, W - 62
GR, DK = HexColor("#777777"), HexColor("#222222"); LINE = HexColor("#cccccc")
FOOT1 = "x-media event GmbH · Obere Str. 13 · 70190 Stuttgart · Geschäftsführer: Dirk Wöhrle, Alexander Doczi"
FOOT2 = "USt-IdNr. DE312349150 · HRB 760905 · info@xmedia-event.de · Tel. 0711 50435306 · Büro Backnang: Hummelbühl 8/1 · 71522 Backnang · 07191-9143683"

def kopf(c, titel=True):
    c.drawImage(str(LOGO), R - 85, H - 105, width=85, height=64, mask="auto")
    c.setFont("Helvetica", 7.5); c.setFillColor(GR)
    y = H - 128
    for t in ["x-media event GmbH · die eventprofis", "Obere Str. 13 · 70190 Stuttgart",
              "Tel. 0711 50435306 · Mobil 0176-42508631", "info@xmedia-event.de · www.xmedia-event.de"]:
        c.drawRightString(R, y, t); y -= 9.5
    if titel:
        c.setFillColor(DK); c.setFont("Helvetica-Bold", 15); c.drawString(L, H - 95, "ANGEBOT")
def fuss(c):
    c.setFont("Helvetica", 6.5); c.setFillColor(GR)
    c.drawCentredString(W / 2, 38, FOOT1); c.drawCentredString(W / 2, 29, FOOT2)
def hline(c, y): c.setStrokeColor(LINE); c.setLineWidth(0.6); c.line(L, y, R, y)
def txt(c, x, y, s, f="Helvetica", sz=9.5, col=DK, right=False):
    c.setFont(f, sz); c.setFillColor(col)
    (c.drawRightString if right else c.drawString)(x, y, s)

def seite_angebot(c):
    kopf(c)
    txt(c, L, H - 132, "x-media event GmbH · Obere Str. 13 · 70190 Stuttgart", sz=6.5, col=GR)
    y = H - 148
    for t in ["TV Stetten", "z. Hd. Herrn Michael Lang", "Grüntorstraße 16", "71394 Kernen i. R."]:
        txt(c, L, y, t, sz=10); y -= 13
    y = H - 175
    for k, v in [("Angebots-Nr.:", NR), ("Datum:", DATUM), ("Ansprechpartner:", "Dirk Wöhrle"), ("Gültig bis:", GUELTIG)]:
        txt(c, R - 95, y, k, sz=9, right=True); txt(c, R, y, v, sz=9, right=True); y -= 12
    y = H - 250
    txt(c, L, y, "Angebot – Licht- und Tontechnik für drei Veranstaltungstage", "Helvetica-Bold", 11.5); y -= 15
    txt(c, L, y, "51. Stetten-Stetten-Turnier · Freitag bis Sonntag, 14.–16. Mai 2027 · Sportplatz Kernen-Stetten", sz=9.5, col=GR); y -= 26
    txt(c, L, y, "Hallo Michael,"); y -= 17
    for t in ["wie besprochen erhältst Du unser Angebot für die komplette Licht- und Tontechnik für Euer",
              "Turnierwochenende. Die LED-Wand haben wir als optionale Position gesondert ausgewiesen:"]:
        txt(c, L, y, t); y -= 13
    y -= 12; hline(c, y + 10)
    txt(c, L, y - 4, "Pos.", "Helvetica-Bold", 9); txt(c, L + 38, y - 4, "Leistung", "Helvetica-Bold", 9)
    txt(c, R, y - 4, "Betrag netto", "Helvetica-Bold", 9, right=True); y -= 12; hline(c, y); y -= 18
    def pos(y, nr, titel, betrag, zeilen):
        txt(c, L, y, nr, "Helvetica-Bold", 10); txt(c, L + 38, y, titel, "Helvetica-Bold", 10)
        txt(c, R, y, betrag, "Helvetica-Bold", 10, right=True); y -= 14
        for z in zeilen: txt(c, L + 38, y, "· " + z, sz=8.3, col=GR); y -= 11
        return y - 10
    y = pos(y, "1", "Licht- und Tontechnik inkl. Personal und Transport – 3 Tage", eur(BASIS), [
        "PA-System (Line Array) mit Subbässen, Nearfill und Bühnenmonitoren, digitale Mischpultanlage",
        "Fronttraverse zur Aufhängung der Lautsprecheranlage",
        "Licht- und Traversenanlage inkl. Moving Heads (Wash und Spot/Beam), LED-Bars, Stufenlinsen, Blinder",
        "Ton- und Lichttechniker für alle drei Tage, Auf- und Abbauhelfer",
        "Transport inkl. Kraftstoff und Maut · Anlieferung Do 13.05.2027, Abbau So 16.05.2027",
        "Die vollständige Aufstellung aller Positionen findest Du in der beiliegenden Technikaufstellung."])
    y = pos(y, "2", "Optional: LED-Wand 4 × 2 m inkl. Floorlights", eur(LEDS), [
        "16 LED-Panels (Pixelpitch 3,91 mm) inkl. Flugrahmen, Controller und Truss-Stempel",
        "4 LED-Spots als Floorlights",
        "Nur bei gesonderter Beauftragung – nicht in der Zwischensumme enthalten."])
    hline(c, y + 4); y -= 14
    def zeile(y, k, v, bold=False, sz=9.5):
        f = "Helvetica-Bold" if bold else "Helvetica"
        txt(c, R - 115, y, k, f, sz, right=True); txt(c, R, y, v, f, sz, right=True); return y - 14
    y = zeile(y, "Zwischensumme netto (Pos. 1)", eur(BASIS))
    y = zeile(y, "zzgl. 19 % MwSt.", eur(mwst(BASIS)))
    y = zeile(y, "Gesamtbetrag brutto (Pos. 1)", eur(BASIS + mwst(BASIS)), True, 10.5); y -= 4
    y = zeile(y, "mit Option LED-Wand (Pos. 1 + 2) netto", eur(BASIS + LEDS), sz=8.8)
    y = zeile(y, "brutto", eur(BASIS + LEDS + mwst(BASIS + LEDS)), sz=8.8); y -= 10
    txt(c, L, y, "Hinweise", "Helvetica-Bold", 9.5); y -= 13
    for t in ["Die Anlage steht über alle drei Veranstaltungstage (14.–16.05.2027).",
              "Stromversorgung bauseits; die Anschlusswerte stimmen wir vorab mit Euch ab.",
              "Der Auftritt der V.I.P.S. Partyband ist nicht Bestandteil dieses Angebots (siehe Angebot XE-2026-022).",
              "GEMA-Anmeldung und -Gebühren obliegen dem Veranstalter.",
              "Zahlungsziel und weitere Details werden im Vertrag geregelt."]:
        txt(c, L, y, "· " + t, sz=8.5); y -= 11.5
    y -= 10
    for t in ["Über eine positive Rückmeldung freuen wir uns sehr. Für Rückfragen stehen wir Dir jederzeit gerne",
              "zur Verfügung."]:
        txt(c, L, y, t); y -= 13
    y -= 8; txt(c, L, y, "Viele Grüße"); y -= 13; txt(c, L, y, "Dirk Wöhrle"); y -= 13
    txt(c, L, y, "x-media event GmbH", col=GR)
    fuss(c)

def seite_aufstellung(c):
    kopf(c, titel=False)
    y = H - 172
    txt(c, L, y, f"Technikaufstellung zu Angebot {NR}", "Helvetica-Bold", 12.5); y -= 15
    txt(c, L, y, "51. Stetten-Stetten-Turnier · 14.–16. Mai 2027 · Anlieferung 13.05.2027, Abbau 16.05.2027", sz=9, col=GR); y -= 18
    hline(c, y); y -= 12
    txt(c, L, y, "Menge", "Helvetica-Bold", 8.5); txt(c, L + 45, y, "Leistung", "Helvetica-Bold", 8.5)
    txt(c, R, y, "Betrag netto", "Helvetica-Bold", 8.5, right=True); y -= 6; hline(c, y); y -= 14
    def gruppe(y, name, pos):
        txt(c, L, y, name, "Helvetica-Bold", 9); y -= 12
        for m, b, p in pos:
            txt(c, L, y, f"{m} ×", sz=8.5); txt(c, L + 45, y, b, sz=8.5); txt(c, R, y, eur(r(p)), sz=8.5, right=True); y -= 11
        txt(c, R - 100, y, "Zwischensumme", "Helvetica-Oblique", 8.3, GR, right=True)
        txt(c, R, y, eur(summe(pos)), "Helvetica-Oblique", 8.3, GR, right=True); return y - 13
    for n, p in GRUPPEN: y = gruppe(y, n, p)
    hline(c, y + 6); y -= 8
    for k, v, b in [("Summe Technik netto (Pos. 1)", eur(BASIS), False), ("zzgl. 19 % MwSt.", eur(mwst(BASIS)), False),
                    ("Summe Technik brutto (Pos. 1)", eur(BASIS + mwst(BASIS)), True)]:
        f = "Helvetica-Bold" if b else "Helvetica"
        txt(c, R - 100, y, k, f, 9, right=True); txt(c, R, y, v, f, 9, right=True); y -= 12
    y -= 10
    y = gruppe(y, LED[0] + " (Pos. 2)", LED[1])
    txt(c, R - 100, y + 4, "zzgl. 19 % MwSt. / brutto", sz=8.3, col=GR, right=True)
    txt(c, R, y + 4, f"{eur(mwst(LEDS))} / {eur(LEDS + mwst(LEDS))}", sz=8.3, col=GR, right=True); y -= 12
    for t in [f"Diese Aufstellung ist Bestandteil des Angebots {NR} vom {DATUM}.",
              "Die LED-Wand (Pos. 2) ist optional und nur bei gesonderter Beauftragung enthalten.",
              "Technische Änderungen im Einzelgerät bleiben vorbehalten, sofern Leistung und Qualität gleichwertig sind."]:
        txt(c, L, y, "· " + t, sz=8); y -= 10.5
    fuss(c)

if __name__ == "__main__":
    for name, fn in [(f"2026-09-30_Angebot_{NR}_TV-Stetten_Technik.pdf", seite_angebot),
                     (f"2026-09-30_Technikaufstellung_{NR}_TV-Stetten.pdf", seite_aufstellung)]:
        c = canvas.Canvas(str(OUT / name), pagesize=A4); c.setTitle(name[:-4]); c.setAuthor("x-media event GmbH")
        fn(c); c.showPage(); c.save(); print("OK", OUT / name)
    print("Basis", BASIS, "LED", LEDS, "Basis brutto", BASIS + mwst(BASIS), "mit LED brutto", BASIS + LEDS + mwst(BASIS + LEDS))
