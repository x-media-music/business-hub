# Quellenschutz (Titel im Dokument: Spielregeln unserer Zusammenarbeit) – PDF-Generator x-media music GmbH
# Aufruf:  python3 quellenschutz_pdf.py --band "Knallerbande" --anschrift "Zavelsteiner Weg 4, 71106 Magstadt" --vertreten "Marc Hassler"
# Ohne Parameter entsteht die Blanko-Version. Ausgabe: ./ausgefuellt/Quellenschutz_x-media_<Band>.pdf
# Benoetigt: python3 + reportlab (pip install reportlab), Schriften in ./fonts, Logo ./xmedia-logo.png
import os, sys, re, argparse
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image,
                                Table, TableStyle, KeepTogether, ListFlowable, ListItem)

HERE = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(HERE, "fonts") + "/"
pdfmetrics.registerFont(TTFont("Fira", F + "FiraSans-Regular.ttf"))
pdfmetrics.registerFont(TTFont("FiraB", F + "FiraSans-SemiBold.ttf"))
pdfmetrics.registerFontFamily("Fira", normal="Fira", bold="FiraB")

ORANGE = HexColor("#E8502A")
DARK = HexColor("#222222")
GREY = HexColor("#666666")

body = ParagraphStyle("body", fontName="Fira", fontSize=10.5, leading=15, textColor=DARK, spaceAfter=7)
h1 = ParagraphStyle("h1", fontName="FiraB", fontSize=20, leading=25, textColor=DARK, spaceBefore=4, spaceAfter=2)
sub = ParagraphStyle("sub", fontName="Fira", fontSize=12, leading=16, textColor=GREY, spaceAfter=14)
h2 = ParagraphStyle("h2", fontName="FiraB", fontSize=13, leading=17, textColor=ORANGE, spaceBefore=12, spaceAfter=6)
center = ParagraphStyle("c", parent=body, spaceAfter=4)
small = ParagraphStyle("small", parent=body, fontSize=9, leading=12, textColor=GREY, spaceAfter=0)

def P(t, s=body): return Paragraph(t, s)

ap = argparse.ArgumentParser(description="Spielregeln/Kundenschutz-PDF x-media; ohne Angaben = Blanko-Version")
ap.add_argument("--band", default="")
ap.add_argument("--anschrift", default="")
ap.add_argument("--vertreten", default="")
ap.add_argument("--out", default="")
A = ap.parse_args()
def esc(x): return x.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
def feld(label, wert, bold=False):
    if wert:
        w = f"<b>{esc(wert)}</b>" if bold else esc(wert)
        return f"{label} {w}"
    return label + " " + "_" * (54 if label.startswith("Band") else 59 if label.startswith("Anschrift") else 54)

def footer(c, doc):
    c.saveState()
    c.setFont("Fira", 8); c.setFillColor(GREY)
    c.drawString(20*mm, 12*mm, "x-media music GmbH · Obere Str. 13 · 70190 Stuttgart · Spielregeln unserer Zusammenarbeit")
    c.drawRightString(190*mm, 12*mm, f"Seite {doc.page}")
    c.restoreState()

s = []
logo = Image(os.path.join(HERE, "xmedia-logo.png"), width=48*mm, height=48*mm*79/384)
logo.hAlign = "LEFT"
s += [logo, Spacer(1, 10*mm)]
s += [P("Spielregeln unserer Zusammenarbeit", h1), P("Partnerschafts- und Kundenschutzvereinbarung", sub)]

s += [P("zwischen", center),
      P("<b>x-media music GmbH</b><br/>Obere Str. 13, 70190 Stuttgart<br/>(nachstehend „x-media“)"),
      P("und", center),
      P(feld("<b>Band / Künstler:</b>", A.band, True) + ("<br/>" if A.band else "<br/><br/>") +
        feld("Anschrift:", A.anschrift) + ("<br/>" if A.anschrift else "<br/><br/>") +
        feld("vertreten durch:", A.vertreten)),
      P("(nachstehend „Künstler“; bei Bands gilt die Vereinbarung für die Band und alle Personen, die für sie handeln)", small),
      Spacer(1, 4)]

s += [P("1. Worum es uns geht", h2),
      P("Unsere Zusammenarbeit lebt von gegenseitigem Vertrauen. x-media findet Kunden, schreibt Angebote, verhandelt und organisiert – der Künstler sorgt mit seinem Auftritt dafür, dass die Kunden begeistert sind und wiederkommen. Beide Seiten profitieren davon, solange klar ist: <b>Kunden, die über x-media kommen, sind Kunden von x-media.</b> Diese Spielregeln halten das fest – fair, verständlich und ohne den Künstler in seiner normalen künstlerischen Arbeit einzuschränken.")]

s += [P("2. Unsere Spielregeln", h2)]
rules = [
 ("2.1 Unsere Kunden.", "Kunden von x-media sind alle Veranstalter, Agenturen, Locations und deren Ansprechpartner, die x-media dem Künstler im Rahmen einer Anfrage, eines Angebots oder einer Buchung bekannt gemacht hat."),
 ("2.2 Folgeanfragen laufen über x-media.", "Weitere Auftritte bei diesen Kunden werden über x-media vereinbart. Meldet sich ein Kunde direkt beim Künstler, verweist der Künstler ihn freundlich an x-media und gibt x-media innerhalb von 5 Werktagen Bescheid. Mit dem Kunden zu sprechen ist völlig in Ordnung – nur die Vereinbarung läuft über x-media."),
 ("2.3 Auch bei Direktabrechnung.", "Rechnet der Künstler einen über x-media vermittelten Auftritt selbst mit dem Kunden ab und erhält x-media dafür eine Provision, bleibt der Kunde trotzdem ein Kunde von x-media. Jeder weitere Auftritt bei diesem Kunden wird vor Abschluss mit x-media abgestimmt und ist zu denselben Bedingungen provisionspflichtig wie der vermittelte Auftritt – auch wenn der Kunde sich direkt beim Künstler meldet."),
 ("2.4 Keine aktive Ansprache.", "Der Künstler spricht Kunden von x-media nicht von sich aus an, um ihnen Auftritte ohne x-media anzubieten – weder selbst noch über andere (z. B. Bandmitglieder, andere Agenturen oder ein eigenes Management). Bei Auftritten über x-media gibt der Künstler dem Kunden keine eigenen Buchungskontakte (z. B. Visitenkarten oder Flyer mit Buchungsdaten) und nennt bei Buchungsfragen x-media."),
 ("2.5 Was selbstverständlich erlaubt bleibt.", "Eigene Website, Social Media, allgemeine Werbung, Tonträger, Merchandising und der persönliche Austausch mit Kunden und Gästen am Veranstaltungstag."),
 ("2.6 Kunden, die der Künstler schon kannte.", "Hatte der Künstler mit einem Kunden bereits vorher nachweislich eigenen geschäftlichen Kontakt, teilt er das x-media innerhalb von 10 Tagen mit, nachdem ihm der Kunde bekannt gemacht wurde (z. B. per E-Mail). Dieser Kunde fällt dann nicht unter diese Spielregeln."),
 ("2.7 Freigabe.", "Möchte oder kann x-media eine Anfrage nicht übernehmen, kann x-media sie dem Künstler per E-Mail freigeben. Den freigegebenen Auftritt darf der Künstler dann selbst vereinbaren."),
]
s += [P(f"<b>{a}</b> {b}") for a, b in rules]

s += [P("3. Was der Künstler von x-media erwarten kann", h2)]
items = ["x-media setzt sich aktiv dafür ein, dem Künstler weitere passende Auftritte zu vermitteln.",
         "x-media gibt private Kontaktdaten des Künstlers und seiner Musiker nicht ohne Zustimmung an Kunden weiter.",
         "x-media informiert offen und rechtzeitig über Anfragen, Angebote und Änderungen, die den Künstler betreffen.",
         "Gibt es Unklarheiten oder Konflikte, sprechen wir zuerst miteinander – offen und direkt."]
s += [ListFlowable([ListItem(P(i, ParagraphStyle("li", parent=body, spaceAfter=3)), leftIndent=12) for i in items],
                   bulletType="bullet", bulletColor=ORANGE, leftIndent=12, bulletFontSize=8), Spacer(1, 4)]
s += [P("Umgekehrt behandelt der Künstler Namen, Kontaktdaten und Konditionen der Kunden vertraulich und nutzt sie nur für die Zusammenarbeit mit x-media.")]

s += [P("4. Wenn das Vertrauen missbraucht wird", h2),
      P("Wir sagen es offen: Wer einen Kunden von x-media an x-media vorbei bucht, beendet damit die Zusammenarbeit. x-media vermittelt diesem Künstler dann keine weiteren Auftritte mehr und kann diese Vereinbarung fristlos kündigen. Zusätzlich gilt die Absicherung in Abschnitt 5.")]

s += [P("5. Rechtliche Absicherung", h2)]
legal = [
 ("5.1 Dauer des Kundenschutzes.", "Ein Kunde bleibt Kunde von x-media bis 36 Monate nach dem letzten Auftritt des Künstlers bei diesem Kunden, der über x-media vermittelt wurde. Kam es nur zu einem Angebot, endet der Schutz 12 Monate nach dem letzten Angebot. Die Frist von 36 Monaten trägt dem Umstand Rechnung, dass viele Veranstaltungen nur einmal jährlich oder im Zwei-Jahres-Rhythmus stattfinden."),
 ("5.2 Ausgleichszahlung.", "Vereinbart der Künstler schuldhaft entgegen Abschnitt 2 einen Auftritt direkt oder über Dritte mit einem Kunden von x-media, zahlt er für jeden solchen Auftritt eine Ausgleichszahlung (Vertragsstrafe im Sinne der §§ 339 ff. BGB) in Höhe von 50 % der für diesen Auftritt vereinbarten Netto-Gage, mindestens jedoch 2.000 €, höchstens die volle Netto-Gage dieses Auftritts. Weitergehende Schadensersatzansprüche, insbesondere entgangene Provisionen, bleiben unberührt; die Ausgleichszahlung wird darauf angerechnet."),
 ("5.3 Auskunft.", "Auf Verlangen gibt der Künstler x-media Auskunft über Auftritte bei Kunden von x-media, die ohne x-media vereinbart wurden (Datum, Ort, Kunde, Gage)."),
 ("5.4 Laufzeit.", "Diese Vereinbarung gilt ab Unterschrift auf unbestimmte Zeit für alle Vermittlungen zwischen den Parteien – unabhängig davon, ob x-media oder der Künstler mit dem Kunden abrechnet. Sie kann von beiden Seiten mit einer Frist von 3 Monaten zum Monatsende per E-Mail oder schriftlich gekündigt werden; das Recht zur fristlosen Kündigung nach Abschnitt 4 bleibt unberührt. Der Kundenschutz nach 5.1 gilt nach einer Kündigung fort."),
 ("5.5 Schlussbestimmungen.", "Diese Vereinbarung gilt neben den Verträgen für einzelne Auftritte; soweit diese abweichende Regelungen zum Quellen- oder Kundenschutz enthalten, geht diese Vereinbarung vor. Änderungen bedürfen der Textform. Sollte eine Bestimmung unwirksam sein, bleibt der Rest wirksam; an ihre Stelle tritt eine Regelung, die dem wirtschaftlichen Zweck am nächsten kommt. Es gilt deutsches Recht. Gerichtsstand ist Stuttgart, soweit gesetzlich zulässig."),
]
s += [P(f"<b>{a}</b> {b}") for a, b in legal]

# Signature block: two columns, generous space, kept together
lab = ParagraphStyle("lab", parent=body, fontSize=9, leading=12, textColor=GREY, spaceAfter=0)
hd = ParagraphStyle("hd", parent=body, fontName="FiraB", spaceAfter=0)
line = "_" * 38
def col(title, place):
    return [P(title, hd), Spacer(1, 10*mm),
            P(place, body), Spacer(1, 22*mm),
            P(line, body), P("Unterschrift", lab), Spacer(1, 14*mm),
            P(line, body), P("Name in Druckbuchstaben", lab)]
sig = Table([[col("Für den Künstler / die Band", "Ort, Datum: ______________________"),
              col("Für die x-media music GmbH", "Stuttgart, den ____________________")]],
            colWidths=[85*mm, 85*mm])
sig.setStyle(TableStyle([("VALIGN", (0,0), (-1,-1), "TOP"), ("LEFTPADDING", (0,0), (-1,-1), 0),
                         ("RIGHTPADDING", (0,0), (-1,-1), 8*mm)]))
s += [KeepTogether([P("Unterschriften", h2), Spacer(1, 4*mm), sig])]

def slug(x): return re.sub(r"[^A-Za-z0-9]+", "_", x.replace("ä","ae").replace("ö","oe").replace("ü","ue").replace("ß","ss")).strip("_")
out = A.out or os.path.join(HERE, "ausgefuellt", "Quellenschutz_x-media" + (f"_{slug(A.band)}" if A.band else "_Blanko") + ".pdf")
os.makedirs(os.path.dirname(out), exist_ok=True)
doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=20*mm, rightMargin=20*mm, topMargin=18*mm, bottomMargin=22*mm,
                        title="Spielregeln unserer Zusammenarbeit – x-media music GmbH", author="x-media music GmbH")
doc.build(s, onFirstPage=footer, onLaterPages=footer)
print(out)
