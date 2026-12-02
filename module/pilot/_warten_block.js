function zeichneWarten(g){
  if (!g.warten.length) return `<div class="box gruen">Du wartest gerade auf niemanden.</div>`;
  return `<section class="sec"><div class="sechead"><h2 class="sectitle">Warten auf andere</h2><span class="secsub">${g.warten.length} Vorgänge</span></div>
    <p class="txt" style="color:var(--muted)">Hier musst Du nichts tun. Kommt eine Antwort, holt Claude den Vorgang mit „Neue Antwort“ zurück nach „Jetzt“. Willst Du nicht länger warten: „Nachhaken“ – Claude schreibt eine kurze Nachfass-Mail und legt sie Dir zur Freigabe vor.</p>` +
    g.warten.map(a => { const f = a.faellig && tage(a.faellig) <= 0;
      let h = `<div class="row"><div class="rowtop"><span class="rowt">${esc(werVon(a))}</span><span class="chip ${f ? "hart" : ""}">${a.faellig ? (f ? "Nachfass fällig " + dm(a.faellig) : "Nachfass " + dm(a.faellig)) : "ohne Datum"}</span></div>
      <span class="rows">${esc(aktionVon(a))} · #${a.id}</span>
      <div style="display:flex;gap:8px;flex-wrap:wrap">
        <button class="btn ${f ? "pri" : ""}" onclick="nachhaken(${a.id})">Nachhaken</button>
        <button class="btn" aria-expanded="${SNOOZE === a.id}" onclick="SNOOZE=SNOOZE===${a.id}?null:${a.id};AUFTRAG=null;zeichne()">Weiter warten …</button>
        <button class="btn ghost" aria-expanded="${AUFTRAG === a.id}" onclick="auftragToggle(${a.id})">✎ Auftrag</button>
      </div>`;
      if (SNOOZE === a.id) h += `<div style="display:flex;gap:8px;flex-wrap:wrap"><span class="sub" style="width:100%">Nachfass verschieben auf …</span>
        <button class="btn" onclick="nachfassAm(${a.id},'${plus(3)}')">in 3 Tagen</button>
        <button class="btn" onclick="nachfassAm(${a.id},'${plus(7)}')">in 1 Woche</button>
        <button class="btn" onclick="nachfassAm(${a.id},'${plus(14)}')">in 2 Wochen</button>
        <input type="date" aria-label="Datum wählen" min="${plus(1)}" onchange="if(this.value)nachfassAm(${a.id},this.value)" style="min-height:44px;border-radius:10px;border:1px solid var(--line2);background:var(--card);padding:0 10px"></div>`;
      if (AUFTRAG === a.id) h += `<label class="lbl" for="auf${a.id}">Auftrag an Claude zu diesem Vorgang</label>
        <textarea id="auf${a.id}" oninput="DRAFT[${a.id}]=this.value" placeholder="z. B. Ruf mich daran am Montag nochmal, oder: frag nach, ob das Deal Memo diese Woche kommt">${esc(DRAFT[a.id] || "")}</textarea>
        <div><button class="btn pri" onclick="auftragSenden(${a.id})">An Claude geben</button></div>`;
      h += `<div style="display:flex;gap:8px;flex-wrap:wrap;border-top:1px solid var(--chip);padding-top:8px">
        <button class="btn ghost" onclick="antwortDa(${a.id})">Antwort ist schon da</button>
        <button class="btn ghost" onclick="erledigt(${a.id})">${ARM[a.id] === "erl" ? "Wirklich erledigt?" : "✓ Erledigt"}</button></div></div>`;
      return h; }).join("") + `</section>`;
}
function nachhaken(id){
  const a = AUFG.find(x => x.id === id);
  tu(async () => { await verlauf(id, "AUFTRAG: Bitte bei " + werVon(a) + " nachhaken – kurze, freundliche Nachfass-Mail zum Stand als Entwurf vorlegen."); await setz(id, { ball_bei: "dirk", entwurf_status: "arbeitet" }); },
     "Claude schreibt die Nachfass-Mail – liegt unter „In Arbeit“, Push kommt, wenn sie fertig ist.");
}
function nachfassAm(id, tag){ SNOOZE = null; tu(() => setz(id, { faellig: tag }), "Nachfass auf " + dm(tag) + " verschoben. Bis dahin wartet der Vorgang still."); }
