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
   * @param {object} optionen     {format?, jetzt?}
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
      <BtchBookg>true</BtchBookg>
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

  const SEPA = {
    FORMATE, STANDARD_FORMAT, MAX,
    sepaText, ibanNorm, ibanFormat, ibanPruefen, bicNorm, bicPruefen,
    betragInCent, centAlsEuro, centAlsXml, heuteISO, istGueltigesDatum,
    naechsterBankarbeitstag, istWochenende, verwendungszweck,
    zahlungPruefen, auftraggeberPruefen, doppelte, erzeugeXml, ausNotizLesen,
  };
  if (typeof module !== 'undefined' && module.exports) module.exports = SEPA;
  else root.SEPA = SEPA;
})(typeof window !== 'undefined' ? window : globalThis);
/* ========================= SEPA-KERN ENDE ================================ */
