# -*- coding: utf-8 -*-
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, Image)
from reportlab.lib.enums import TA_LEFT

LOGO = "/sessions/modest-relaxed-noether/mnt/business_hub_Dirk_STARTER/module/signaturen/logo.png"
OUT = "/tmp/Leistungsaufstellung_Sponsoring_Hofbraeu-Regiment.pdf"

ss = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=ss["Title"], fontName="Helvetica-Bold",
                    fontSize=16, leading=20, alignment=TA_LEFT, spaceAfter=2)
SUB = ParagraphStyle("SUB", parent=ss["Normal"], fontName="Helvetica",
                     fontSize=10.5, textColor=colors.HexColor("#666666"), spaceAfter=14)
N = ParagraphStyle("N", parent=ss["Normal"], fontName="Helvetica", fontSize=10, leading=14)
NB = ParagraphStyle("NB", parent=N, fontName="Helvetica-Bold")
SMALL = ParagraphStyle("SMALL", parent=ss["Normal"], fontName="Helvetica", fontSize=8.5,
                       leading=11.5, textColor=colors.HexColor("#666666"))
TH = ParagraphStyle("TH", parent=N, fontName="Helvetica-Bold", fontSize=9.5, leading=12,
                    textColor=colors.white)
TD = ParagraphStyle("TD", parent=N, fontSize=9.5, leading=12.5)
TDR = ParagraphStyle("TDR", parent=TD, alignment=2)
H2 = ParagraphStyle("H2", parent=N, fontName="Helvetica-Bold", fontSize=11.5,
                    leading=14, spaceBefore=14, spaceAfter=5)

doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=20*mm, rightMargin=20*mm,
                        topMargin=16*mm, bottomMargin=16*mm,
                        title="Leistungsaufstellung Sponsoring Hofbraeu-Regiment",
                        author="x-media music GmbH")
S = []

S.append(Image(LOGO, width=45*mm, height=45*mm*0.30, kind="proportional"))
S.append(Spacer(1, 10))
S.append(Paragraph("Sponsoring Hofbräu-Regiment", H1))
S.append(Paragraph("Aufstellung der Leistungen und Gegenleistungen &ndash; bisheriges Engagement Stuttgarter Hofbräu", SUB))

S.append(Paragraph(
    "Partner: <b>Stuttgarter Hofbräu</b> (Radeberger Gruppe) &nbsp;·&nbsp; "
    "Band: <b>Hofbräu-Regiment</b> &nbsp;·&nbsp; Agentur: <b>x-media music GmbH</b>", N))
S.append(Spacer(1, 12))

head = [Paragraph("Position", TH), Paragraph("Leistung Stuttgarter Hofbräu", TH),
        Paragraph("Gegenleistung x-media music / Hofbräu-Regiment", TH)]

rows = [
    ("Frühlingsfest Stuttgart", "980,00 €",
     "Auftritt des Hofbräu-Regiments auf der Bühne zu vergünstigter Gage (Sonderkondition gegenüber der regulären Gage)."),
    ("Cannstatter Volksfest", "980,00 €",
     "Auftritt des Hofbräu-Regiments auf der Bühne zu vergünstigter Gage (Sonderkondition gegenüber der regulären Gage)."),
    ("Werbekostenzuschuss Bandbus", "980,00 €",
     "Ganzjährige Außenwerbung auf dem Mannschaftsbus der Band: Fahrzeug ist mit dem Schriftzug <b>Hofbräu-Regiment</b> gebrandet und im gesamten Einsatzgebiet der Band im Straßenverkehr sichtbar."),
    ("Werbekostenzuschuss Instrumentenbus", "980,00 €",
     "Ganzjährige Außenwerbung auf dem Instrumententransporter: Fahrzeug ist ebenfalls mit dem Schriftzug <b>Hofbräu-Regiment</b> gebrandet und bei jedem Auftritt an der Spielstätte präsent."),
]

data = [head]
for pos, bet, geg in rows:
    data.append([Paragraph(pos, TD), Paragraph(bet, TDR), Paragraph(geg, TD)])
data.append([Paragraph("Gesamt", NB), Paragraph("<b>3.920,00 €</b>", TDR), Paragraph("", TD)])

t = Table(data, colWidths=[44*mm, 24*mm, 102*mm], repeatRows=1)
t.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#1f3a5f")),
    ("VALIGN", (0,0), (-1,-1), "TOP"),
    ("TOPPADDING", (0,0), (-1,-1), 6),
    ("BOTTOMPADDING", (0,0), (-1,-1), 6),
    ("LEFTPADDING", (0,0), (-1,-1), 7),
    ("RIGHTPADDING", (0,0), (-1,-1), 7),
    ("GRID", (0,0), (-1,-1), 0.4, colors.HexColor("#c8c8c8")),
    ("ROWBACKGROUNDS", (0,1), (-1,-2), [colors.white, colors.HexColor("#f4f6f9")]),
    ("BACKGROUND", (0,-1), (-1,-1), colors.HexColor("#e4e9f0")),
    
]))
S.append(t)

S.append(Paragraph("Ergänzende Hinweise", H2))
for txt in [
    "Die genannten Beträge entsprechen dem <b>bisherigen, in dieser Form jährlich wiederkehrenden Engagement</b> und werden je Position separat abgerechnet.",
    "Die Fahrzeugwerbung auf Band- und Instrumentenbus besteht <b>ganzjährig und unabhängig von einzelnen Veranstaltungen</b>; beide Fahrzeuge tragen den Namen Hofbräu-Regiment dauerhaft nach außen.",
    "Die vergünstigten Gagen für Frühlingsfest und Cannstatter Volksfest werden im Rahmen der jeweiligen Einzelbuchung vereinbart.",
]:
    S.append(Paragraph("&bull;&nbsp;&nbsp;" + txt, N))
    S.append(Spacer(1, 4))

S.append(Spacer(1, 16))
S.append(Table([[""]], colWidths=[170*mm],
               style=TableStyle([("LINEABOVE", (0,0), (-1,0), 0.6, colors.HexColor("#c8c8c8"))])))
S.append(Spacer(1, 4))
S.append(Paragraph(
    "<b>x-media music GmbH</b> &nbsp;·&nbsp; Musikagentur · Musikverlag · Management<br/>"
    "Obere Str. 13 · 70190 Stuttgart · HRB 762925 · Geschäftsführer: Dirk Wöhrle<br/>"
    "Mobil 0176 42508631 · Tel 0711 50435306 · info@xmedia24.com · www.xmedia24.com<br/>"
    "Büro Backnang · Hummelbühl 8/1 · 71522 Backnang · 07191 9143682", SMALL))
S.append(Spacer(1, 6))
S.append(Paragraph("Stand: 17.09.2026", SMALL))

doc.build(S)
print("OK ->", OUT)
