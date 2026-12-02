/* ==========================================================================
   SEPA-KERN  ·  x-media Buchhaltung
   --------------------------------------------------------------------------
   Reine Logik, keine Oberfläche, kein Netzwerk, keine Bankverbindung.
   Erzeugt eine pain.001-Datei (SEPA-Überweisung, EUR, Sammelauftrag), die
   anschließend MANUELL im BW-Bank Business Banking hochgeladen und dort
   freigegeben wird.

   Format anpassen?  →  nur im Objekt FORMATE unten. Alles andere bleibt.
   ========================================================================== */
(function (root) {
  'use strict';

  /* ---------- Formate ---------------------------------------------------- */
  // Jedes Format beschreibt nur die Stellen, an denen sich die Versionen
  // unterscheiden. Neue Bank-Vorgabe → hier einen Eintrag ergänzen.
  const FORMATE = {
    'pain.001.001.09': {
      label: 'pain.001.001.09 (aktueller DK-Standard, empfohlen)',
      ns: 'urn:iso:std:iso:20022:tech:xsd:pain.001.001.09',
      bicTag: 'BICFI',
      ausfuehrung: d => `<ReqdExctnDt><Dt>${d}</Dt></ReqdExctnDt>`,
    },
    'pain.001.001.03': {
      label: 'pain.001.001.03 (ältere Version, falls die Bank .09 ablehnt)',
      ns: 'urn:iso:std:iso:20022:tech:xsd:pain.001.001.03',
      bicTag: 'BIC',
      ausfuehrung: d => `<ReqdExctnDt>${d}</ReqdExctnDt>`,
    },
  };
  const STANDARD_FORMAT = 'pain.001.001.09';

  /* ---------- Grenzen laut SEPA / DK-Spezifikation ----------------------- */
  const MAX = {
    name: 70,          // Nm
    zweck: 140,        // Ustrd
    id: 35,            // MsgId, PmtInfId, EndToEndId
    betragCent: 99999999999, // 999.999.999,99 €
  };

  /* ---------- Zeichensatz ------------------------------------------------ */
  // Sicherer SEPA-Basiszeichensatz. Umlaute werden umgeschrieben (ä → ae),
  // weil nicht jede Bank-Software den erweiterten DK-Zeichensatz annimmt.
  const UMSCHRIFT = { 'ä':'ae','ö':'oe','ü':'ue','Ä':'Ae','Ö':'Oe','Ü':'Ue','ß':'ss',
    'é':'e','è':'e','ê':'e','á':'a','à':'a','â':'a','ó':'o','ò':'o','ô':'o',
    'í':'i','ì':'i','ú':'u','ù':'u','ç':'c','ñ':'n','&':'+','–':'-','—':'-',
    '„':"'",'“':"'",'”':"'",'‚':"'",'‘':"'",'’':"'",'"':"'",'_':'-','#':'Nr.',
    '€':'EUR','@':'(at)','\n':' ','\r':' ','\t':' ' };
  const ERLAUBT = /[^A-Za-z0-9\/\-?:().,'+ ]/g;

  function sepaText(s) {
    let t = String(s == null ? '' : s).normalize('NFC');
    t = t.replace(/[^\x00-\x7F]|[&"_#@\n\r\t]/g, c => UMSCHRIFT[c] != null ? UMSCHRIFT[c] : c);
    t = t.normalize('NFD').replace(/[̀-ͯ]/g, ''); // übrige Akzente weg
    t = t.replace(ERLAUBT, ' ').replace(/\s+/g, ' ').trim();
    return t;
  }

  /* ---------- IBAN ------------------------------------------------------- */
  const IBAN_LAENGE = { AD:24,AT:20,BE:16,BG:22,CH:21,CY:28,CZ:24,DE:22,DK:18,EE:20,ES:24,
    FI:18,FO:18,FR:27,GB:22,GI:23,GL:18,GR:27,HR:21,HU:28,IE:22,IS:26,IT:27,LI:21,LT:20,
    LU:20,LV:21,MC:27,MT:31,NL:18,NO:15,PL:28,PT:25,RO:24,SE:24,SI:19,SK:24,SM:27,VA:22 };

  function ibanNorm(s) { return String(s || '').replace(/[\s\-.]/g, '').toUpperCase(); }
  function ibanFormat(s) { return ibanNorm(s).replace(/(.{4})/g, '$1 ').trim(); }

  function ibanPruefen(eingabe) {
    const iban = ibanNorm(eingabe);
    if (!iban) return 'IBAN fehlt';
    if (!/^[A-Z]{2}[0-9]{2}[A-Z0-9]+$/.test(iban)) return 'IBAN enthält ungültige Zeichen';
    const land = iban.slice(0, 2);
    if (!IBAN_LAENGE[land]) return `Land ${land} ist kein SEPA-Land`;
    if (iban.length !== IBAN_LAENGE[land])
      return `IBAN für ${land} muss ${IBAN_LAENGE[land]} Stellen haben (hat ${iban.length})`;
    const umgestellt = iban.slice(4) + iban.slice(0, 4);
    let rest = 0;
    for (const ch of umgestellt) {
      const v = ch >= 'A' ? String(ch.charCodeAt(0) - 55) : ch;
      for (const z of v) rest = (rest * 10 + Number(z)) % 97;
    }
    return rest === 1 ? null : 'IBAN-Prüfziffer stimmt nicht – bitte Tippfehler prüfen';
  }

  /* ---------- BIC -------------------------------------------------------- */
  function bicNorm(s) { return String(s || '').replace(/\s/g, '').toUpperCase(); }
  function bicPruefen(eingabe) {
    const bic = bicNorm(eingabe);
    if (!bic) return null; // optional
    if (!/^[A-Z]{6}[A-Z0-9]{2}([A-Z0-9]{3})?$/.test(bic)) return 'BIC muss 8 oder 11 Zeichen haben (z. B. SOLADEST600)';
    return null;
  }

  /* ---------- Betrag ----------------------------------------------------- */
  // Nimmt "1.234,56", "1234.56", "1234,5", 1234.56 → Cent als ganze Zahl.
  function betragInCent(eingabe) {
    if (typeof eingabe === 'number') return Number.isFinite(eingabe) ? Math.round(eingabe * 100) : NaN;
    let s = String(eingabe || '').replace(/[€\s]/g, '').replace(/EUR/i, '');
    if (!s) return NaN;
    if (s.includes(',')) s = s.replace(/\./g, '').replace(',', '.');
    else if (/^\d{1,3}(\.\d{3})+$/.test(s)) s = s.replace(/\./g, '');
    if (!/^-?\d+(\.\d{1,2})?$/.test(s)) return NaN;
    const [e, n = ''] = s.split('.');
    const neg = e.startsWith('-');
    const cent = Math.abs(parseInt(e, 10)) * 100 + parseInt((n + '00').slice(0, 2), 10);
    return neg ? -cent : cent;
  }
  function centAlsXml(c) { return (Math.floor(c / 100)) + '.' + String(c % 100).padStart(2, '0'); }
  function centAlsEuro(c) {
    return (c / 100).toLocaleString('de-DE', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + ' €';
  }

  /* ---------- Datum ------------------------------------------------------ */
  function heuteISO(jetzt) {
    const d = jetzt || new Date();
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  }
  function istGueltigesDatum(iso) {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(iso || '')) return false;
    const [y, m, d] = iso.split('-').map(Number);
    const dt = new Date(Date.UTC(y, m - 1, d));
    return dt.getUTCFullYear() === y && dt.getUTCMonth() === m - 1 && dt.getUTCDate() === d;
  }
  function tageZwischen(isoA, isoB) {
    const a = Date.UTC(...isoA.split('-').map((v, i) => i === 1 ? v - 1 : +v));
    const b = Date.UTC(...isoB.split('-').map((v, i) => i === 1 ? v - 1 : +v));
    return Math.round((b - a) / 86400000);
  }
  function naechsterBankarbeitstag(jetzt) {
    const d = new Date(jetzt || new Date());
    d.setDate(d.getDate() + 1);
    while (d.getDay() === 0 || d.getDay() === 6) d.setDate(d.getDate() + 1);
    return heuteISO(d);
  }
  function istWochenende(iso) {
    const [y, m, d] = iso.split('-').map(Number);
    const w = new Date(Date.UTC(y, m - 1, d)).getUTCDay();
    return w === 0 || w === 6;
  }

  /* ---------- Verwendungszweck ------------------------------------------ */
  // Rechnungsnummer wird vorangestellt, wenn sie nicht schon im Text steht.
  function verwendungszweck(z) {
    const zweck = sepaText(z.zweck);
    const rg = sepaText(z.rechnungsnr);
    if (rg && !zweck.toLowerCase().includes(rg.toLowerCase())) return sepaText(`Rg. ${rg} ${zweck}`);
    return zweck;
  }

  /* ---------- Prüfung ---------------------------------------------------- */
  // Gibt {fehler:[], hinweise:[]} zurück. Fehler blockieren den Export.
  function zahlungPruefen(z, heute) {
    const fehler = [], hinweise = [];
    heute = heute || heuteISO();
    const name = sepaText(z.name);
    if (!name) fehler.push('Empfängername fehlt');
    else if (name.length > MAX.name) fehler.push(`Empfängername zu lang (${name.length}/${MAX.name} Zeichen)`);
    if (z.name && name !== String(z.name).trim()) hinweise.push(`Name wird übertragen als: „${name}"`);

    const ib = ibanPruefen(z.iban); if (ib) fehler.push(ib);
    const bc = bicPruefen(z.bic); if (bc) fehler.push(bc);

    const cent = betragInCent(z.betrag);
    if (Number.isNaN(cent)) fehler.push('Betrag ist keine gültige Zahl (z. B. 1.234,56)');
    else if (cent <= 0) fehler.push('Betrag muss größer als 0 sein');
    else if (cent > MAX.betragCent) fehler.push('Betrag ist zu hoch');

    const vz = verwendungszweck(z);
    if (!vz) fehler.push('Verwendungszweck fehlt');
    else if (vz.length > MAX.zweck) fehler.push(`Verwendungszweck zu lang (${vz.length}/${MAX.zweck} Zeichen)`);

    if (z.faellig) {
      if (!istGueltigesDatum(z.faellig)) fehler.push('Fälligkeitsdatum ist ungültig');
      else if (z.faellig < heute) hinweise.push('Fälligkeit liegt in der Vergangenheit – schon überfällig?');
    }
    return { fehler, hinweise };
  }

  function auftraggeberPruefen(a, heute) {
    const fehler = [], hinweise = [];
    heute = heute || heuteISO();
    const name = sepaText(a.name);
    if (!name) fehler.push('Name des Kontoinhabers fehlt');
    else if (name.length > MAX.name) fehler.push('Name des Kontoinhabers zu lang');
    const ib = ibanPruefen(a.iban); if (ib) fehler.push('Auftraggeber-' + ib);
    const bc = bicPruefen(a.bic); if (bc) fehler.push('Auftraggeber-' + bc);
    if (!a.datum) fehler.push('Ausführungsdatum fehlt');
    else if (!istGueltigesDatum(a.datum)) fehler.push('Ausführungsdatum ist ungültig');
    else {
      if (a.datum < heute) fehler.push('Ausführungsdatum liegt in der Vergangenheit');
      else if (tageZwischen(heute, a.datum) > 365) fehler.push('Ausführungsdatum liegt mehr als ein Jahr in der Zukunft');
      if (istWochenende(a.datum)) hinweise.push('Ausführungsdatum ist ein Wochenende – die Bank führt am nächsten Bankarbeitstag aus');
    }
    return { fehler, hinweise };
  }

  /* ---------- Doppelte erkennen ------------------------------------------ */
  function doppelte(zahlungen) {
    const seen = {}, out = new Set();
    zahlungen.forEach((z, i) => {
      const k = ibanNorm(z.iban) + '|' + betragInCent(z.betrag) + '|' + sepaText(z.rechnungsnr);
      if (seen[k] != null) { out.add(i); out.add(seen[k]); } else seen[k] = i;
    });
    return out;
  }

  /* ---------- IDs -------------------------------------------------------- */
  function zufall(n) {
    const abc = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
    let s = '';
    const c = (root.crypto && root.crypto.getRandomValues) ? root.crypto.getRandomValues(new Uint8Array(n)) : null;
    for (let i = 0; i < n; i++) s += abc[(c ? c[i] : Math.floor(Math.random() * 256)) % abc.length];
    return s;
  }
  function ids(kuerzel, jetzt, anzahl) {
    const d = jetzt || new Date();
    const stamp = heuteISO(d).replace(/-/g, '') + String(d.getHours()).padStart(2, '0')
      + String(d.getMinutes()).padStart(2, '0') + String(d.getSeconds()).padStart(2, '0');
    const r = zufall(6);
    const basis = `${kuerzel}-${stamp}-${r}`;              // z. B. XE-20260928134501-K7QM2P
    return {
      msgId: ('MSG-' + basis).slice(0, MAX.id),
      pmtInfId: ('PMT-' + basis).slice(0, MAX.id),
      e2e: i => (`${kuerzel}-${stamp.slice(2, 8)}-${r}-${String(i + 1).padStart(3, '0')}`).slice(0, MAX.id),
    };
  }

  /* ---------- XML -------------------------------------------------------- */
  function x(s) {
    return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;').replace(/'/g, '&apos;');
  }
  function lokaleZeit(d) {
    return heuteISO(d) + 'T' + [d.getHours(), d.getMinutes(), d.getSeconds()]
      .map(v => String(v).padStart(2, '0')).join(':');
  }

  /**
   * Erzeugt die pain.001-XML.
   * @param {object} auftraggeber {name, iban, bic?, datum, kuerzel?}
   * @param {Array}  zahlungen    [{name, iban, bic?, betrag, zweck, rechnungsnr?, faellig?}]
   * @param {object} optionen     {format?, jetzt?, sammelbuchung?}
   *        sammelbuchung: true = eine Sammelzeile auf dem Kontoauszug (BtchBookg=true),
   *                       false/fehlt = jede Zahlung einzeln (Standard seit 03.10.2026)
   * @returns {{xml, dateiname, anzahl, summeCent, msgId, e2eIds}}
   */
  function erzeugeXml(auftraggeber, zahlungen, optionen) {
    const opt = optionen || {};
    const fmtKey = opt.format || STANDARD_FORMAT;
    const F = FORMATE[fmtKey];
    if (!F) throw new Error('Unbekanntes Format: ' + fmtKey);
    const jetzt = opt.jetzt || new Date();
    const heute = heuteISO(jetzt);

    const a = auftraggeberPruefen(auftraggeber, heute);
    if (a.fehler.length) throw new Error('Auftraggeber: ' + a.fehler.join('; '));
    if (!zahlungen || !zahlungen.length) throw new Error('Keine Zahlungen erfasst');
    zahlungen.forEach((z, i) => {
      const p = zahlungPruefen(z, heute);
      if (p.fehler.length) throw new Error(`Zahlung ${i + 1} (${z.name || '?'}): ${p.fehler.join('; ')}`);
    });

    const id = ids(sepaText(auftraggeber.kuerzel || 'XM').replace(/[^A-Za-z0-9]/g, '').slice(0, 4) || 'XM', jetzt);
    const summe = zahlungen.reduce((s, z) => s + betragInCent(z.betrag), 0);
    const agent = bic => bicNorm(bic)
      ? `<FinInstnId><${F.bicTag}>${x(bicNorm(bic))}</${F.bicTag}></FinInstnId>`
      : `<FinInstnId><Othr><Id>NOTPROVIDED</Id></Othr></FinInstnId>`;
    const e2eIds = [];

    const tx = zahlungen.map((z, i) => {
      const e2e = id.e2e(i); e2eIds.push(e2e);
      return `
      <CdtTrfTxInf>
        <PmtId><EndToEndId>${x(e2e)}</EndToEndId></PmtId>
        <Amt><InstdAmt Ccy="EUR">${centAlsXml(betragInCent(z.betrag))}</InstdAmt></Amt>${
        bicNorm(z.bic) ? `
        <CdtrAgt>${agent(z.bic)}</CdtrAgt>` : ''}
        <Cdtr><Nm>${x(sepaText(z.name))}</Nm></Cdtr>
        <CdtrAcct><Id><IBAN>${x(ibanNorm(z.iban))}</IBAN></Id></CdtrAcct>
        <RmtInf><Ustrd>${x(verwendungszweck(z))}</Ustrd></RmtInf>
      </CdtTrfTxInf>`;
    }).join('');

    const xml = `<?xml version="1.0" encoding="UTF-8"?>
<Document xmlns="${F.ns}" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
  <CstmrCdtTrfInitn>
    <GrpHdr>
      <MsgId>${x(id.msgId)}</MsgId>
      <CreDtTm>${lokaleZeit(jetzt)}</CreDtTm>
      <NbOfTxs>${zahlungen.length}</NbOfTxs>
      <CtrlSum>${centAlsXml(summe)}</CtrlSum>
      <InitgPty><Nm>${x(sepaText(auftraggeber.name))}</Nm></InitgPty>
    </GrpHdr>
    <PmtInf>
      <PmtInfId>${x(id.pmtInfId)}</PmtInfId>
      <PmtMtd>TRF</PmtMtd>
      <BtchBookg>${opt.sammelbuchung ? 'true' : 'false'}</BtchBookg>
      <NbOfTxs>${zahlungen.length}</NbOfTxs>
      <CtrlSum>${centAlsXml(summe)}</CtrlSum>
      <PmtTpInf><SvcLvl><Cd>SEPA</Cd></SvcLvl></PmtTpInf>
      ${F.ausfuehrung(auftraggeber.datum)}
      <Dbtr><Nm>${x(sepaText(auftraggeber.name))}</Nm></Dbtr>
      <DbtrAcct><Id><IBAN>${x(ibanNorm(auftraggeber.iban))}</IBAN></Id></DbtrAcct>
      <DbtrAgt>${agent(auftraggeber.bic)}</DbtrAgt>
      <ChrgBr>SLEV</ChrgBr>${tx}
    </PmtInf>
  </CstmrCdtTrfInitn>
</Document>
`;
    return {
      xml,
      dateiname: `sepa-sammelueberweisung-${auftraggeber.datum}.xml`,
      anzahl: zahlungen.length,
      summeCent: summe,
      msgId: id.msgId,
      e2eIds,
      format: fmtKey,
    };
  }

  /* ---------- aus Beleg-Notiz lesen (Import aus bh_belege) --------------- */
  // Sucht in einem Freitext die erste IBAN mit gültiger Prüfziffer und ggf. BIC.
  function ausNotizLesen(text) {
    const t = String(text || '');
    let iban = '', bic = '';
    const re = /\b([A-Z]{2}\d{2}(?:[ ]?[A-Z0-9]{2,4}){3,8})\b/g;
    let m;
    while ((m = re.exec(t.toUpperCase()))) {
      // Ab der Länge laut Land abschneiden (Text dahinter gehört nicht dazu)
      const roh = ibanNorm(m[1]); const len = IBAN_LAENGE[roh.slice(0, 2)];
      if (len && roh.length >= len && !ibanPruefen(roh.slice(0, len))) { iban = roh.slice(0, len); break; }
    }
    const b = t.match(/\bBIC[:\s]*([A-Z]{6}[A-Z0-9]{2}(?:[A-Z0-9]{3})?)\b/i);
    if (b && !bicPruefen(b[1])) bic = b[1].toUpperCase();
    const f = t.match(/F(?:ä|ae)llig:\s*~?(\d{1,2})\.(\d{1,2})\.(\d{4})/i);
    const faellig = f ? `${f[3]}-${f[2].padStart(2, '0')}-${f[1].padStart(2, '0')}` : '';
    return { iban, bic, faellig: istGueltigesDatum(faellig) ? faellig : '' };
  }

  /* ---------- aus Rechnungs-PDF lesen (Text kommt aus pdf.js) ------------- */
  // Liefert Vorschläge, nie Gewissheiten: jedes Feld muss Dirk prüfen.
  // text: Zeilen des PDFs (\n-getrennt) · eigene: Liste eigener IBANs (werden nie Empfänger)
  const EIGEN_RE = /x[\s-]?m[ei]+dia|xmedia24|dirk\s+w(?:ö|oe)hrle|obere\s+str/i;
  const BANK_RE = /\b(bank|sparkasse|volksbank|finanzamt|amtsgericht|registergericht|iban|bic|swift|ust|steuer|hrb|geschäftsführ|telefon|tel\.|fax|e-?mail|www\.|http)/i;
  const SUFFIX_RE = /([A-ZÄÖÜ0-9][\wÄÖÜäöüß&.'+\- ]{1,60}?\s(?:GmbH(?:\s*&\s*Co\.?\s*KG)?|UG(?:\s*\(haftungsbeschränkt\))?|AG|KG|OHG|GbR|e\.\s?K\.?|e\.\s?V\.?|mbH|Ltd\.?|SE|S\.?r\.?l\.?|S\.?p\.?A\.?))(?![\wÄÖÜäöü])/;

  function zahlAusText(s) {
    // 1.234,56 · 1234,56 · 3000 € · 1,234.56 (engl.)
    const t = String(s).replace(/(\d)\s(?=\d{3}[,.]\d{2}\b)/g, '$1');
    const re = /(\d{1,3}(?:\.\d{3})+,\d{2}|\d+,\d{2}|\d{1,3}(?:,\d{3})+\.\d{2}|\d+(?=\s*(?:€|EUR\b)))(?!\s*%)(?![\d.,]*\s*%)/g;
    const out = []; let m;
    while ((m = re.exec(t))) {
      const roh = m[1];
      if (/^\d{1,3}(?:,\d{3})+\.\d{2}$/.test(roh)) out.push(Math.round(parseFloat(roh.replace(/,/g, '')) * 100));
      else out.push(betragInCent(roh));
    }
    return out.filter(c => c > 0);
  }
  function datumAusText(s) {
    const out = []; const re = /\b(\d{1,2})\.(\d{1,2})\.(\d{4}|\d{2})\b/g; let m;
    while ((m = re.exec(s))) {
      const y = m[3].length === 2 ? '20' + m[3] : m[3];
      const iso = `${y}-${m[2].padStart(2, '0')}-${m[1].padStart(2, '0')}`;
      if (istGueltigesDatum(iso)) out.push(iso);
    }
    return out;
  }
  function plusTage(iso, n) {
    const d = new Date(iso + 'T12:00:00'); d.setDate(d.getDate() + n);
    return heuteISO(d);
  }
  function nameBereinigen(n) {
    let s = String(n || '').replace(/\s+/g, ' ').trim();
    s = s.split(/\s+[|·•]\s+/)[0];
    const suf = s.match(SUFFIX_RE); if (suf) s = suf[1];
    // „Alex Doczi Falkenweg 16“ → „Alex Doczi“
    s = s.replace(/\s+(?:(?:In|Im|An|Am|Auf|Bei|Zum|Zur|Unter|Obere?|Untere?)\s+(?:der|dem|den)?\s*)?[\wÄÖÜäöüß.\-]*(?:str\.?|straße|strasse|weg|platz|gasse|allee|ring|damm|feld|steige|hof|berg|park|markt|ufer|pfad|kelter|waage)\s*\d+\s*[a-z]?$/i, '');
    s = s.replace(/\s+(?:In|Im|An|Am|Auf|Bei)\s+(?:der|dem|den)\s+\S+\s+\d+\s*[a-z]?$/i, '');
    // „Jonas Hafner, Bassist“ → „Jonas Hafner“ (Person + Berufs-/Rollenangabe; Firmen mit Rechtsform bleiben)
    { const p = s.match(/^([A-ZÄÖÜ][a-zäöüß]+(?:[- ][A-ZÄÖÜ][a-zäöüß]+){1,2})\s*,\s*([A-Za-zÄÖÜäöüß\- ]{3,40})$/);
      if (p && !SUFFIX_RE.test(s)) s = p[1]; }
    return s.replace(/[\s,;:·|–-]+$/, '').trim();
  }

  // Gesperrter Text „G e s a m t b e t r a g“ / „R E 6 2 9 7“ → „Gesamtbetrag“ / „RE6297“
  // (ab 3 einzelnen Zeichen mit je einem Leerzeichen; Wortgrenzen sind 2+ Leerzeichen)
  function entsperren(z) {
    return String(z).replace(/(^|\s)((?:\S ){2,}\S)(?=\s|$)/g, (m, a, b) => a + b.replace(/ /g, ''));
  }
  const spalten = z => String(z).trim().split(/\s{2,}/).filter(Boolean);
  // Tabellenkopf „… Rechnungsnummer … Datum“ mit den Werten in der Zeile darunter
  function ausKopfzeile(roh, kopfRe, wertOk) {
    for (let i = 0; i < roh.length - 1; i++) {
      if (/\d/.test(roh[i])) continue;
      const k = spalten(roh[i]); if (k.length < 2) continue;
      const j = k.findIndex(t => kopfRe.test(t.trim())); if (j < 0) continue;
      const w = spalten(roh[i + 1]);
      if (w.length === k.length && wertOk(w[j])) return w[j];
    }
    return '';
  }

  function ausRechnungLesen(text, eigene) {
    const roh = String(text || '').split(/\r?\n/).map(entsperren);
    const zeilen = roh.map(z => z.replace(/\s+/g, ' ').trim());
    const voll = zeilen.join('\n');
    const eigenSet = new Set((eigene || []).map(ibanNorm).filter(Boolean));
    const r = { name: '', iban: '', bic: '', betrag: '', rechnungsnr: '', faellig: '', rechnungsdatum: '',
                gefunden: [], warnungen: [], ibanAlternativen: 0, textLeer: false };
    if (voll.replace(/\s/g, '').length < 30) { r.textLeer = true; return r; }

    /* IBAN: alle gültigen, eigene raus */
    const ibans = []; const reI = /\b([A-Z]{2}\d{2}(?:\s?[A-Z0-9]{2,4}){3,8})/g;
    zeilen.forEach((z, i) => {
      let m; const up = z.toUpperCase();
      while ((m = reI.exec(up))) {
        const roh = ibanNorm(m[1]); const len = IBAN_LAENGE[roh.slice(0, 2)];
        if (len && roh.length >= len && !ibanPruefen(roh.slice(0, len))) {
          const ib = roh.slice(0, len);
          if (!ibans.some(x => x.iban === ib)) ibans.push({ iban: ib, zeile: i, eigen: eigenSet.has(ib) });
        }
      }
    });
    // IBAN am Zeilenende umgebrochen („IBAN: DE07 1234 … 5678“ + „19“ in der nächsten Zeile).
    // Nur übernehmen, wenn die Prüfziffer mit dem Rest stimmt – dann ist die Zusammensetzung sicher.
    roh.forEach((z, i) => {
      const m = z.match(/\bIBAN\s*:?\s*([A-Z]{2}\d{2}(?:\s?[A-Z0-9]{1,4})+)\s*$/i); if (!m) return;
      const teil = ibanNorm(m[1]); const len = IBAN_LAENGE[teil.slice(0, 2).toUpperCase()];
      if (!len || teil.length >= len) return;
      for (const st of spalten(roh[i + 1] || '')) {
        const kand = (teil + ibanNorm(st)).toUpperCase();
        if (/^[A-Z0-9]+$/.test(ibanNorm(st)) && kand.length === len && !ibanPruefen(kand)) {
          if (!ibans.some(x => x.iban === kand)) ibans.push({ iban: kand, zeile: i, eigen: eigenSet.has(kand) });
          break;
        }
      }
    });
    const fremde = ibans.filter(x => !x.eigen);
    if (fremde.length) {
      const w = fremde[0]; r.iban = w.iban; r.ibanAlternativen = fremde.length - 1;
      // BIC nur aus derselben oder der nächsten Zeile — ein falscher BIC ist schlimmer als keiner
      for (const i of [w.zeile, w.zeile + 1, w.zeile - 1]) {
        const z = zeilen[i] || '';
        const b = z.match(/\b(?:SWIFT[-\s]?)?BIC\s*[:.]?\s*([A-Z]{6}[A-Z0-9]{2}(?:[A-Z0-9]{3})?)\b/i);
        if (b && !bicPruefen(b[1])) { r.bic = b[1].toUpperCase(); break; }
      }
      // Fußzeilen setzen BIC oft 2–3 Zeilen tiefer. Nur übernehmen, wenn auf der ganzen Rechnung
      // genau EINE BIC steht und ihr Land zur IBAN passt – sonst lieber keine (BIC ist optional).
      if (!r.bic && fremde.length === 1) {
        const alle = new Set();
        zeilen.forEach(z => { const re = /\b(?:SWIFT[-\s]?)?BIC\s*[:.]?\s*([A-Z]{6}[A-Z0-9]{2}(?:[A-Z0-9]{3})?)\b/gi; let m;
          while ((m = re.exec(z))) if (!bicPruefen(m[1])) alle.add(m[1].toUpperCase()); });
        if (alle.size === 1) { const b = [...alle][0]; if (b.slice(4, 6) === w.iban.slice(0, 2)) r.bic = b; }
      }
    } else if (ibans.length) r.warnungen.push('Auf der Rechnung steht nur eure eigene IBAN – vermutlich Lastschrift, nicht überweisen.');

    /* Betrag: Rangfolge der Beschriftungen */
    const RANG = [
      [/zu\s*zahlen|zahlbetrag|offener\s*betrag|amount\s*due/i, 1],
      [/rechnungsbetrag|rechnungssumme|endbetrag/i, 2],
      [/brutto/i, 3],
      [/gesamtbetrag|gesamtsumme|gesamtpreis|summe|total/i, 4],
      [/^gesamt\b|\bgesamt\s*:?$/i, 5],
    ];
    let best = null;
    zeilen.forEach((z, i) => {
      const eigene_ = zahlAusText(z).length > 0;
      if (/einzelpreis|\bpos\.?\s.*\b(?:menge|anzahl)\b|\bmenge\b.*\beinheit\b/i.test(z)) return;   // Tabellenkopf der Positionen
      if (eigene_ && /netto|zzgl|zwischensumme|skonto|mwst\s+von|ust\.?\s*\d/i.test(z) && !/brutto|zu\s*zahlen/i.test(z)) return;
      for (const [re, rang] of RANG) {
        if (!re.test(z)) continue;
        let c = zahlAusText(z.replace(re, '|').split('|').slice(1).join(' '));
        let r2 = rang;
        // Überschriftenzeile („Netto  MwSt  Gesamtbetrag“) → Beträge stehen darunter, der letzte zählt
        if (!c.length && !eigene_ && zeilen[i + 1]) { c = zahlAusText(zeilen[i + 1]); r2 = rang + 0.5; }
        // Gleichstand: die spätere Zeile gewinnt (die Endsumme steht unten)
        if (c.length && (!best || r2 <= best.rang)) best = { rang: r2, cent: c[c.length - 1] };
        break;
      }
    });
    if (best) r.betrag = centAlsEuro(best.cent).replace(/\s*€$/, '');

    /* Rechnungsnummer */
    r.rechnungsnr = ausKopfzeile(roh, /^(?:rechnungs?[-\s]?(?:nummer|nr\.?|no\.?)|rg\.?[-\s]?nr\.?|invoice\s*(?:no\.?|number|#))$/i,
      w => /\d/.test(w) && /^[A-Z0-9][A-Z0-9\-\/._]*$/i.test(w) && !/^\d{1,2}\.\d{1,2}\.\d{2,4}$/.test(w));
    const reNr = /(?:rechnungs?[-\s]?(?:nummer|nr\.?|no\.?)|rechnung\s*(?:nr\.?|no\.?|:)|^nummer\s*:|rg\.?[-\s]?nr\.?|invoice\s*(?:no\.?|nr\.?|number|#)|beleg[-\s]?nr\.?)\s*[:.\/#;]*\s*([A-Z0-9][A-Z0-9\-\/._|]*(?:\s(?!\d{1,2}\.\d{1,2}\.\d{2,4})[A-Z0-9\-\/._|]*\d[A-Z0-9\-\/._|]*){0,3})/i;
    for (const z of (r.rechnungsnr ? [] : zeilen)) {
      if (/vorschuss|teilrechnung|abschlag/i.test(z)) continue;
      const m = z.match(reNr);
      if (m && /\d/.test(m[1]) && !/^\d{1,2}\.\d{1,2}\.\d{2,4}$/.test(m[1])) { r.rechnungsnr = m[1].replace(/[.,:]$/, ''); break; }
    }
    if (!r.rechnungsnr) {
      const m = voll.match(/\bRECHNUNG\s+([A-Z0-9][A-Z0-9\-\/]*\d{3,}[A-Z0-9\-\/]*)/i);
      if (m) r.rechnungsnr = m[1];
    }

    /* Rechnungsdatum */
    { const d = ausKopfzeile(roh, /^(?:rechnungs|beleg)?datum$|^invoice\s*date$/i, w => datumAusText(w).length > 0);
      if (d) r.rechnungsdatum = datumAusText(d)[0]; }
    for (const z of (r.rechnungsdatum ? [] : zeilen)) {
      if (/rechnungsdatum|^datum\b|\bdatum\s*:|invoice date|belegdatum|,\s*den\s+\d/i.test(z)) {
        const d = datumAusText(z); if (d.length) { r.rechnungsdatum = d[0]; break; }
      }
    }

    if (!r.rechnungsdatum) { for (const z of zeilen.slice(0, 30)) { const d = datumAusText(z); if (d.length) { r.rechnungsdatum = d[0]; break; } } }

    /* Fälligkeit */
    const fdat = [];
    zeilen.forEach((z, i) => {
      if (/zahlungsziel|zahlbar|fällig|faellig|bis\s+(?:zum|spätestens)|due date|spätestens/i.test(z) && !/ab\s+sofort/i.test(z)) {
        let d = datumAusText(z);
        if (!d.length && /\b(?:bis|zum|oder)\s*$/i.test(z) && zeilen[i + 1]) d = datumAusText(zeilen[i + 1]);
        fdat.push(...d);
      }
      if (/\bbis\s+zum\s+\d/i.test(z)) fdat.push(...datumAusText(z));
    });
    const fset = [...new Set(fdat)].filter(d => !r.rechnungsdatum || d >= r.rechnungsdatum).sort();
    if (fset.length) r.faellig = /\bskonto/i.test(voll) ? fset[fset.length - 1] : fset[0];
    else {
      const t = voll.match(/(?:innerhalb\s+(?:von\s+|der\s+n(?:ä|ae)chsten\s+)?|binnen\s+)(\d{1,3})\s*tag|(\d{1,3})\s*tage\s*netto|zahlungsziel\s*:?\s*(\d{1,3})\s*tag/i);
      const n = t && +(t[1] || t[2] || t[3]);
      if (n && r.rechnungsdatum) r.faellig = plusTage(r.rechnungsdatum, n);
      else if (!n && /(?:zahlbar|fällig)\s+(?:sofort|(?:mit|nach|bei)\s+(?:erhalt|zugang))|(?:mit|nach|bei)\s+(?:erhalt|zugang)\s+der\s+rechnung\s+fällig|sofort\s+(?:fällig|zahlbar|nach\s+(?:erhalt|zugang|rechnungs))/i.test(voll))
        r.faellig = r.rechnungsdatum || heuteISO();
      else if (n) r.warnungen.push(`Zahlungsziel ${n} Tage – Rechnungsdatum nicht gefunden, Fälligkeit bitte selbst eintragen.`);
    }

    /* Empfängername */
    const kandidaten = [];
    zeilen.forEach(z => {
      const m = z.match(/\b(?:konto)?inhaber(?:in)?\s*:\s*(.+)$|\b(?:zahlungs)?empfänger\s*:\s*(.+)$|account\s*holder\s*:\s*(.+)$/i);
      if (m) kandidaten.push({ q: /konto|account/i.test(z) ? 1 : 3, n: m[1] || m[2] || m[3] });
    });
    // „Inhaber/-in Marc Lamerz“, „Kontoinhaber Max Muster“ – oft ohne Doppelpunkt in der Fußzeile.
    // Spaltenweise lesen, sonst hängt „BIC …“ aus der Nachbarspalte am Namen.
    roh.forEach(z => spalten(z).forEach(sp => {
      const m = sp.match(/^(konto)?inhaber(?:\s*\/\s*-?\s*in|in)?\s*:?\s+(.{3,60})$/i);
      if (m && !/^(?:in|der|des|die)\b/i.test(m[2])) kandidaten.push({ q: m[1] ? 0 : 0.5, n: m[2] });
    }));
    // Absenderzeile über dem Adressfeld: „Firma, Straße 1, 12345 Ort“
    zeilen.slice(0, 30).forEach(z => {
      if (EIGEN_RE.test(z) || z.length > 110 || /:/.test(z)) return;
      // Positions-/Preiszeilen sind nie die Absenderzeile („grandMA3 light, 16384 Parameter, 6 1,0 450,00 €“)
      if (/€|%|\d,\d{2}\b|^\d/.test(z)) return;
      const teile = z.split(/\s*(?:,|·|•|\|)\s*|\s+[-–]\s+/).filter(Boolean);
      if (teile.length >= 2 && teile.some(t => /(?:^|\s)(?:D-)?\d{5}(?:\s|$)/.test(t)) && teile.some(t => /\D\s*\d+\s*[a-z]?(?:\s*\/\s*\d+)?$/i.test(t) || /\s\d+\s*[a-z]?\s+(?:D-)?\d{5}/.test(t))) {
        // „DJ Robin - Robin Leutner - Straße 1 - PLZ Ort“: vorne Künstler-/Markenname ohne Rechtsform,
        // dahinter ein Personenname → der Person gehört das Konto
        const person = /^[A-ZÄÖÜ][a-zäöüß]+(?:-[A-ZÄÖÜ][a-zäöüß]+)?\s+[A-ZÄÖÜ][a-zäöüß]+(?:-[A-ZÄÖÜ][a-zäöüß]+)?$/;
        const istPerson = t => person.test(t) && t.split(/\s+/).every(w => w.length <= 15)
          && !/^(?:abteilung|bereich|team|service|kundenservice|zentrale|referat|büro|buero|geschäftsstelle|niederlassung|filiale|vertrieb|buchhaltung)\b/i.test(t);
        if (teile.length >= 3 && !SUFFIX_RE.test(teile[0]) && istPerson(teile[1])) kandidaten.push({ q: 2, n: teile[1] });
        else kandidaten.push({ q: 2, n: teile[0] });
      }
    });
    zeilen.forEach(z => {
      if (EIGEN_RE.test(z)) return;
      const m = z.match(SUFFIX_RE);
      if (m && z.indexOf(m[1]) < 3 && !BANK_RE.test(m[1])) kandidaten.push({ q: 4, n: m[1] });
    });
    const gi = zeilen.findIndex(z => /mit\s+(?:freundlichen|besten|vielen)\s+grü(?:ß|ss)en|^viele\s+grü|kind regards|best regards/i.test(z));
    if (gi >= 0) { const n = zeilen.slice(gi + 1).find(z => z && !EIGEN_RE.test(z)); if (n && n.length < 50 && !/\d{3}/.test(n)) kandidaten.push({ q: /\S\s+\S/.test(n) ? 5 : 7, n }); }
    const erste = zeilen.find(z => z && !EIGEN_RE.test(z) && !/^\d{5}\s|str(?:\.|aße|asse)\s*\d|^(?:tel|fax|e-?mail|www)/i.test(z) && !/rechnung|invoice/i.test(z));
    if (erste) kandidaten.push({ q: 6, n: erste });
    kandidaten.sort((a, b) => a.q - b.q);
    for (const k of kandidaten) {
      const n = nameBereinigen(k.n);
      if (n.length >= 3 && !EIGEN_RE.test(n) && /[A-Za-zÄÖÜäöü]{2}/.test(n) && !/[:@]|\d\s*[a-z]?$|^(?:deutschland|germany|österreich|schweiz|seite|rechnung|invoice)\b/i.test(n)
          && !/^[\wÄÖÜäöüß.\-]*(?:str\.?|straße|strasse|weg|platz|gasse|allee|ring|damm)\b/i.test(n) && /^[A-ZÄÖÜ0-9]/.test(n)) { r.name = n.slice(0, MAX.name); break; }
    }

    /* Warnungen */
    if (/lastschrift|wird\s.{0,60}(?:abgebucht|eingezogen)|werden\s.{0,60}(?:abbuchen|einziehen)|mandatsreferenz|gläubiger-?id/i.test(voll))
      r.warnungen.push('Laut Rechnung wird per LASTSCHRIFT eingezogen – nicht zusätzlich überweisen!');
    if (/bereits\s+(?:bezahlt|beglichen|erhalten)|dankend\s+erhalten|betrag\s+erhalten|paid\s+in\s+full|bezahlt\s+per\s+(?:paypal|kreditkarte)/i.test(voll))
      r.warnungen.push('Laut Rechnung ist schon bezahlt – bitte prüfen.');
    if (/\bcard\s+single\s+payment|payment\s+method\s*:?\s*(?:credit\s*)?card|(?:bezahlt|beglichen|gezahlt)\s+(?:per|mit|über|via)\s+(?:kredit|ec-?)?karte|zahlungsart\s*:?\s*(?:kreditkarte|paypal)|\bper\s+paypal\s+(?:bezahlt|beglichen)/i.test(voll))
      r.warnungen.push('Laut Rechnung schon bezahlt (per Karte/PayPal) – nicht überweisen!');
    if (/gutschrift|credit\s+note/i.test(voll) && !/rechnung/i.test(voll.slice(0, 400)))
      r.warnungen.push('Sieht nach einer Gutschrift aus, nicht nach einer Rechnung.');
    if (r.ibanAlternativen > 0) r.warnungen.push(`Auf der Rechnung stehen ${r.ibanAlternativen + 1} Konten – das erste wurde genommen.`);
    if (/\bskonto/i.test(voll)) r.warnungen.push('Skonto möglich – eingetragen ist der volle Betrag und das späteste Zahlungsdatum.');

    ['name', 'iban', 'bic', 'betrag', 'rechnungsnr', 'faellig'].forEach(k => { if (r[k]) r.gefunden.push(k); });
    return r;
  }

  const SEPA = {
    FORMATE, STANDARD_FORMAT, MAX,
    sepaText, ibanNorm, ibanFormat, ibanPruefen, bicNorm, bicPruefen,
    betragInCent, centAlsEuro, centAlsXml, heuteISO, istGueltigesDatum,
    naechsterBankarbeitstag, istWochenende, verwendungszweck,
    zahlungPruefen, auftraggeberPruefen, doppelte, erzeugeXml, ausNotizLesen, ausRechnungLesen,
  };
  if (typeof module !== 'undefined' && module.exports) module.exports = SEPA;
  else root.SEPA = SEPA;
})(typeof window !== 'undefined' ? window : globalThis);
/* ========================= SEPA-KERN ENDE ================================ */
