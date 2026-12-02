/* ==========================================================================
   SEPA-PDF · Rechnungs-PDF im Browser auslesen (x-media Buchhaltung)
   --------------------------------------------------------------------------
   Gemeinsam genutzt vom Beleg-Dashboard (index.html, „Zahlung vormerken“).
   Liest den Text mit pdf.js, bei fehlendem Namen/IBAN zusätzlich das Bild der
   Rechnung per Texterkennung (tesseract.js). Alles läuft im Browser – das PDF
   wird nirgendwohin hochgeladen. Die Auswertung macht SEPA.ausRechnungLesen.
   Hinweis: sepa.html hat (noch) eine eigene Kopie dieser Funktionen.
   ========================================================================== */
(function(){
const PDFJS_VER='3.11.174';
let PDFJS=null;
function pdfjsLaden(){
  if(PDFJS)return PDFJS;
  PDFJS=new Promise((ok,err)=>{
    const s=document.createElement('script');
    s.src=`https://cdn.jsdelivr.net/npm/pdfjs-dist@${PDFJS_VER}/build/pdf.min.js`;
    s.onload=()=>{window.pdfjsLib.GlobalWorkerOptions.workerSrc=`https://cdn.jsdelivr.net/npm/pdfjs-dist@${PDFJS_VER}/build/pdf.worker.min.js`;ok(window.pdfjsLib);};
    s.onerror=()=>{PDFJS=null;err(new Error('PDF-Leser konnte nicht geladen werden – Internetverbindung prüfen.'));};
    document.head.appendChild(s);
  });
  return PDFJS;
}
// Text zeilenweise, in Lesereihenfolge (gleiche Logik wie im Test mit echten Rechnungen)
async function pdfText(lib,buf){
  const doc=await lib.getDocument({data:new Uint8Array(buf),isEvalSupported:false}).promise;
  const out=[];
  for(let p=1;p<=Math.min(doc.numPages,3);p++){
    const tc=await (await doc.getPage(p)).getTextContent();
    const zeilen=[];
    for(const it of tc.items){ if(!it.str)continue;
      const y=it.transform[5],x=it.transform[4];
      let z=zeilen.find(z=>Math.abs(z.y-y)<3); if(!z){z={y,t:[]};zeilen.push(z);}
      z.t.push({x,s:it.str,w:it.width||0}); }
    zeilen.sort((a,b)=>b.y-a.y);
    for(const z of zeilen){ z.t.sort((a,b)=>a.x-b.x); let s='',end=null;
      for(const t of z.t){ if(end!=null&&t.x-end>4)s+='  '; else if(end!=null&&t.x-end>0.8&&!s.endsWith(' '))s+=' '; s+=t.s; end=t.x+t.w; }
      out.push(s.replace(/\s+$/,'')); }
    out.push('');
  }
  return out.join('\n');
}
// Texterkennung (OCR) als Rückfall: manche Rechnungen haben Briefkopf/Bankverbindung nur als Bild
// (z. B. Robin Leutner). Läuft nur im Browser, nichts wird hochgeladen. IBAN wird über die Prüfziffer abgesichert.
const TESS_VER='5.1.1';
let TESS=null;
function tessLaden(){
  if(TESS)return TESS;
  TESS=new Promise((ok,err)=>{
    const s=document.createElement('script');
    s.src=`https://cdn.jsdelivr.net/npm/tesseract.js@${TESS_VER}/dist/tesseract.min.js`;
    s.onload=()=>ok(window.Tesseract);
    s.onerror=()=>{TESS=null;err(new Error('Texterkennung konnte nicht geladen werden – Internetverbindung prüfen.'));};
    document.head.appendChild(s);
  });
  return TESS;
}
async function pdfOcr(lib,buf,fortschritt){
  const T=await tessLaden();
  const doc=await lib.getDocument({data:new Uint8Array(buf),isEvalSupported:false}).promise;
  const worker=await T.createWorker('deu');
  let out='';
  try{
    const n=Math.min(doc.numPages,2);
    for(let p=1;p<=n;p++){
      if(fortschritt)fortschritt(p,n);
      const page=await doc.getPage(p);
      const vp=page.getViewport({scale:2.5});
      const c=document.createElement('canvas');c.width=Math.ceil(vp.width);c.height=Math.ceil(vp.height);
      await page.render({canvasContext:c.getContext('2d'),viewport:vp}).promise;
      const {data}=await worker.recognize(c);
      out+=(data&&data.text||'')+'\n';
    }
  }finally{try{await worker.terminate();}catch(e){}}
  return out;
}

// Text lesen; fehlen Name oder IBAN, das Bild lesen und NUR die fehlenden Felder ergänzen.
// Rückgabe: Ergebnis von SEPA.ausRechnungLesen + {ocrFelder:[…]}
async function rechnungAuslesen(buf,eigene,fortschritt){
  const S=window.SEPA;
  const lib=await pdfjsLaden();
  const text=await pdfText(lib,buf.slice(0));
  let r=S.ausRechnungLesen(text,eigene);
  const ocrFelder=[];
  if(r.textLeer||!r.iban||!r.name){
    try{
      const ot=await pdfOcr(lib,buf.slice(0),fortschritt);
      const o=S.ausRechnungLesen(ot,eigene);
      if(!o.textLeer){
        if(r.textLeer){ r=o; r.bic=''; ocrFelder.push(...o.gefunden.filter(k=>k!=='bic')); }
        else{
          ['name','iban','betrag','rechnungsnr','faellig','rechnungsdatum'].forEach(k=>{
            if(!r[k]&&o[k]){ r[k]=o[k]; if(k!=='rechnungsdatum')ocrFelder.push(k); }});
          if(ocrFelder.includes('iban')){ r.bic=''; r.ibanAlternativen=o.ibanAlternativen; }  // BIC nie aus dem Bild
          o.warnungen.forEach(w=>{if(!r.warnungen.includes(w))r.warnungen.push(w);});
        }
      }
    }catch(e){ r.warnungen.push('Texterkennung nicht möglich ('+(e.message||e)+').'); }
  }
  r.ocrFelder=ocrFelder;
  return r;
}
window.SEPA_PDF={rechnungAuslesen};
})();
