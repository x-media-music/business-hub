const {Document,Packer,Paragraph,TextRun,Table,TableRow,TableCell,WidthType,ShadingType,AlignmentType,HeadingLevel,BorderStyle,PageBreak} = require('docx');
const fs=require('fs');

const W=9360; // Textbreite DXA
const C1=3100, C2=6260;

function h(t){return new Paragraph({heading:HeadingLevel.HEADING_2,spacing:{before:260,after:120},children:[new TextRun({text:t,bold:true,color:"1F3864",size:24})]});}
function p(t,o={}){return new Paragraph({spacing:{after:o.after??80},children:[new TextRun({text:t,size:o.size??20,bold:o.bold??false,italics:o.it??false,color:o.color??"222222"})]});}

function cell(txt,{bold=false,shade=null,w=C2,align=null,color="222222",size=20}={}){
  return new TableCell({
    width:{size:w,type:WidthType.DXA},
    shading:shade?{type:ShadingType.CLEAR,fill:shade,color:"auto"}:undefined,
    margins:{top:60,bottom:60,left:110,right:110},
    children:[new Paragraph({alignment:align??AlignmentType.LEFT,children:[new TextRun({text:txt,bold,size,color})]})]
  });
}
// Zeile: Label | Wert (Wert leer = auszufüllen)
function row(label,val,fill){
  return new TableRow({children:[
    cell(label,{bold:true,shade:"EDF0F7",w:C1}),
    cell(val??"",{w:C2,color:fill===false?"222222":"222222"})
  ]});
}
function tbl(rows){
  return new Table({columnWidths:[C1,C2],width:{size:W,type:WidthType.DXA},rows});
}
function spacer(){return new Paragraph({spacing:{after:140},children:[]});}

const doc=new Document({
 styles:{default:{document:{run:{font:"Arial",size:20}}}},
 sections:[{
  properties:{page:{margin:{top:900,bottom:900,left:1000,right:1000}}},
  children:[
   new Paragraph({spacing:{after:40},children:[new TextRun({text:"INFO SHEET / FRAGEBOGEN ZUR VERANSTALTUNG",bold:true,size:30,color:"1F3864"})]}),
   new Paragraph({spacing:{after:60},border:{bottom:{style:BorderStyle.SINGLE,size:8,color:"1F3864",space:6}},children:[new TextRun({text:"V.I.P.S. Partyband  ·  Oktoberfest Boxberg  ·  Samstag, 17. Oktober 2026",size:22,color:"444444"})]}),
   p("Vertrag XE-2026-023 · x-media event GmbH · Stand 22.09.2026",{size:17,color:"777777",after:200}),

   p("Wo rechts bereits etwas eingetragen ist, steht es so im Vertrag — bitte nur kurz gegenlesen. Alle leeren Felder bitte ergänzen und das Blatt an info@xmedia24.com zurücksenden.",{it:true,size:19,color:"555555",after:200}),

   h("1 · Veranstaltung"),
   tbl([
     row("Veranstaltung","Oktoberfest Boxberg"),
     row("Datum","Samstag, 17.10.2026"),
     row("Veranstalter","Müller Live-Kommunikation GmbH"),
     row("Auftraggeber / Endkunde","LTI-Metalltechnik, Boxberg-Windischbuch"),
     row("Veranstaltungsstätte (genaue Anschrift)",""),
     row("Art der Location (Halle / Zelt / Freifläche)",""),
     row("Erwartete Gästezahl",""),
   ]),
   spacer(),

   h("2 · Ansprechpartner vor Ort"),
   tbl([
     row("Name",""),
     row("Funktion",""),
     row("Mobil (am Veranstaltungstag erreichbar)",""),
     row("E-Mail",""),
     row("Ansprechpartner Technik vor Ort",""),
   ]),
   spacer(),

   h("3 · Zeitplan"),
   tbl([
     row("Aufbau / Load In ab","Da Licht- und Tonanlage vom Veranstalter gestellt werden, benötigen wir ca. 2,5 Stunden Aufbauzeit — bitte Load-In-Uhrzeit angeben"),
     row("Soundcheck",""),
     row("Einlass","17:00 Uhr (lt. Vertrag) — bitte bestätigen"),
     row("Spielbeginn","lt. Vertrag 19:30 Uhr — bitte die konkrete Spielzeit bestätigen bzw. korrigieren"),
     row("Spielende","lt. Vertrag 00:00 Uhr — bitte die konkrete Spielzeit bestätigen bzw. korrigieren"),
     row("Pausen (Anzahl / Länge / gewünschte Lage)",""),
     row("Abbau / Load Out","bitte Zeitfenster angeben"),
     row("Sperrstunde / Konzession bis",""),
   ]),
   spacer(),

   new Paragraph({children:[new PageBreak()]}),
   h("4 · Bühne, Technik, Strom"),
   tbl([
     row("Bühne","wird vom Veranstalter gestellt (lt. Vertrag)"),
     row("Bühnenmaße (Breite × Tiefe × Höhe)",""),
     row("Überdachung / Witterungsschutz vorhanden?",""),
     row("Licht- und Tonanlage","wird vom Veranstalter gestellt (lt. Vertrag)"),
     row("Technikfirma / FoH-Verantwortlicher",""),
     row("Stromanschluss (Anzahl / Absicherung / Entfernung zur Bühne)",""),
     row("Helfer für Auf- und Abbau","2 Helfer à 150 Minuten (lt. Vertrag) — bitte bestätigen"),
   ]),
   spacer(),

   h("5 · Anfahrt, Parken, Anlieferung"),
   tbl([
     row("Adresse für die Anlieferung (falls abweichend)",""),
     row("Zufahrt für Tour-/Technikfahrzeug (Höhe/Breite/Gewicht beachten?)",""),
     row("Parkplätze für Band und Technik (Anzahl, reserviert?)",""),
     row("Entfernung Abladepunkt bis Bühne",""),
     row("Besonderheiten (Sperrzeiten, Einfahrtgenehmigung, Schranke)",""),
   ]),
   spacer(),

   h("6 · Backstage, Catering, Übernachtung"),
   tbl([
     row("Backstage-/Umkleideraum (abschließbar?)",""),
     row("Catering für die Band (Zeit und Ort)",""),
     row("Getränke auf und hinter der Bühne",""),
     row("Übernachtung","2 EZ + 3 DZ inkl. Frühstück (lt. Vertrag)"),
     row("Hotel — Name und Anschrift",""),
     row("Entfernung Hotel bis Veranstaltungsort",""),
     row("Buchung erfolgt durch",""),
   ]),
   spacer(),

   h("7 · Organisatorisches"),
   tbl([
     row("GEMA-Anmeldung erfolgt durch",""),
     row("Foto-/Videoaufnahmen geplant?",""),
     row("Moderation / Ansage gewünscht?",""),
     row("Besondere Wünsche (Titel, Anlässe, Ehrungen)",""),
     row("Sonstiges",""),
   ]),
   spacer(),
   spacer(),

   p("Bitte senden Sie das ausgefüllte Blatt an info@xmedia24.com zurück. Wir prüfen die Angaben auf Plausibilität und geben sie anschließend an Band und Technik weiter.",{size:19,color:"555555",after:160}),
   p("x-media event GmbH · Obere Str. 13 · 70190 Stuttgart · Tel. 0711 50435306 · info@xmedia-event.de",{size:17,color:"888888"})
  ]
 }]
});
Packer.toBuffer(doc).then(b=>{fs.writeFileSync('infosheet.docx',b);console.log('OK',b.length);});
