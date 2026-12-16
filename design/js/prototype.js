(() => {
const S = window.SAMPLE, $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const store = { get(k){ try { return localStorage.getItem(k) } catch { return null } }, set(k,v){ try { localStorage.setItem(k,v) } catch {} } };
const params = new URLSearchParams(location.search);
const state = params.get('state') || store.get('dc-state') || 'sample';
const page = document.body.dataset.page, color = k => `var(--c${k+1})`;
let docs = state === 'empty' ? [] : [...S.docs];

function toast(msg){ const t = document.createElement('div'); t.className='toast'; t.setAttribute('role','status'); t.textContent=msg; document.body.append(t); setTimeout(()=>t.remove(),2800); }
function refresh(){
  $$('[data-count]').forEach(e => e.textContent = docs.length);
  $$('[data-show]').forEach(e => e.hidden = (e.dataset.show === 'empty') !== (docs.length === 0));
}
// shell
$('#state').value = state;
$('#state').onchange = e => { store.set('dc-state', e.target.value); location.href = location.pathname + '?state=' + e.target.value; };
document.body.classList.toggle('collapsed', store.get('dc-side') === '1');
$('#collapse').onclick = () => store.set('dc-side', document.body.classList.toggle('collapsed') ? '1' : '0');
$('#menu').onclick = () => document.body.classList.add('nav-open');
$('#scrim').onclick = () => document.body.classList.remove('nav-open');
addEventListener('keydown', e => { if (e.key === 'Escape') document.body.classList.remove('nav-open'); });
refresh();
$$('[data-purity]').forEach(e => e.textContent = S.purity.toFixed(2));
$$('[data-rand]').forEach(e => e.textContent = S.rand.toFixed(2));

// charts
const NS = 'http://www.w3.org/2000/svg';
function el(parent, tag, a, text){ const n = document.createElementNS(NS,tag); for (const k in a) n.setAttribute(k,a[k]); if (text != null) n.textContent = text; parent.append(n); return n; }
function scatter(svg, step, hidden = new Set(), onPick){
  const [, , W, H] = svg.getAttribute('viewBox').split(' ').map(Number), t = S.trace[step];
  const xs = S.docs.map(d=>d.x), ys = S.docs.map(d=>d.y);
  const sx = v => 30 + (v - Math.min(...xs)) / (Math.max(...xs)-Math.min(...xs)) * (W-60);
  const sy = v => H-30 - (v - Math.min(...ys)) / (Math.max(...ys)-Math.min(...ys)) * (H-60);
  svg.textContent = '';
  for (let i=1;i<6;i++){ el(svg,'line',{class:'grid',x1:W*i/6,x2:W*i/6,y1:0,y2:H}); el(svg,'line',{class:'grid',y1:H*i/6,y2:H*i/6,x1:0,x2:W}); }
  S.docs.forEach((d,i) => { const k = t.labels[i]; if (hidden.has(k)) return;
    const c = el(svg,'circle',{class:'pt',cx:sx(d.x),cy:sy(d.y),r:6,style:`fill:${color(k)}`,'fill-opacity':.85});
    el(c,'title',{},`${d.title} (cluster ${k+1})`);
    if (onPick){ c.setAttribute('tabindex','0'); c.setAttribute('role','button'); c.onclick = () => onPick(d,k); c.onkeydown = e => { if (e.key==='Enter') onPick(d,k); }; }
  });
  t.centroids.forEach(([x,y],k) => { if (hidden.has(k)) return; const g = el(svg,'g',{transform:`translate(${sx(x)} ${sy(y)})`});
    el(g,'circle',{r:13,fill:'var(--bg)',style:`stroke:${color(k)}`,'stroke-width':3});
    el(g,'path',{d:'M-6 0H6M0-6V6',stroke:'#fff','stroke-width':2}); el(g,'title',{},`Centroid ${k+1}`); });
}
function distribution(){ const d = $('#dist'); if (!d) return; const max = Math.max(...S.clusters.map(c=>c.size));
  d.innerHTML = S.clusters.map((c,k) => `<div><div class="head"><span>${k+1}. ${c.name}</span><b>${c.size}</b></div><div class="bar" style="--c:${color(k)}"><i style="width:${c.size/max*100}%"></i></div></div>`).join(''); }
distribution();
const last = S.trace.length-1;
if (page === 'overview'){
  scatter($('#mini'), last);
  $('#history').innerHTML = [[3,4,'Furthest-Document',S.trace.length,S.trace[last].sse],[2,4,'Random',9,(S.trace[last].sse*1.18).toFixed(1)],[1,3,'Random',7,(S.trace[last].sse*1.71).toFixed(1)]]
    .map(r => `<tr><td>Run ${r[0]}</td><td>${r[1]}</td><td>${r[2]}</td><td>${r[3]}</td><td>${r[4]}</td><td><a href="visualization.html">View</a></td></tr>`).join('');
  $('#srcline').textContent = 'from 2 source files';
}
if (page === 'documents'){
  let pageNo = 0, pending;
  const uniq = k => [...new Set(docs.map(d=>d[k]).filter(Boolean))];
  const options = () => { for (const [id,k,all] of [['#src','source','All sources'],['#cat','category','All categories']]) { const s=$(id), v=s.value; s.innerHTML = `<option value="">${all}</option>` + uniq(k).map(x=>`<option>${esc(x)}</option>`).join(''); s.value = uniq(k).includes(v) ? v : ''; } };
  const draw = () => {
    const q = $('#f').value.toLowerCase(), per = +$('#per').value;
    const hit = docs.filter(d => (d.title+' '+d.text).toLowerCase().includes(q) && (!$('#src').value || d.source===$('#src').value) && (!$('#cat').value || d.category===$('#cat').value));
    pageNo = Math.max(0, Math.min(pageNo, Math.ceil(hit.length/per)-1));
    $('#rows').innerHTML = hit.slice(pageNo*per, (pageNo+1)*per).map(d => `<tr><td class="muted">${d.id}</td><td class="clip"><button class="link" data-open="${d.id}">${esc(d.title)}</button></td><td>${esc(d.source)}</td><td>${d.category?`<span class="tag">${d.category}</span>`:'<span class="muted">None</span>'}</td><td class="clip muted">${esc(d.text)}</td><td><button class="btn icon" data-del="${d.id}" aria-label="Remove ${d.id}">${trash}</button></td></tr>`).join('') || '<tr><td colspan="6" class="muted">No documents match. Clear the search or filters.</td></tr>';
    $('#range').textContent = hit.length ? `Showing ${pageNo*per+1}–${Math.min(hit.length,(pageNo+1)*per)} of ${hit.length} matching documents` : '0 matching documents';
    $('#prev').disabled = pageNo===0; $('#next').disabled = (pageNo+1)*per >= hit.length;
  };
  const trash = $('#clear svg').outerHTML;
  const changed = () => { refresh(); options(); draw(); $('#clear').disabled = !docs.length; };
  const ask = (title, body, label, fn) => { $('#ct').textContent=title; $('#cp').textContent=body; $('#yes').textContent=label; pending=fn; $('#confirm').showModal(); };
  $('#no').onclick = () => $('#confirm').close();
  $('#yes').onclick = () => { $('#confirm').close(); if ($('#detail').open) $('#detail').close(); pending(); changed(); };
  const remove = id => ask(`Remove ${id}?`, 'It leaves this workspace. Your source file is not changed.', 'Remove document', () => { docs = docs.filter(d=>d.id!==id); toast('Document removed'); });
  $('#clear').onclick = () => ask('Clear the collection?', `All ${docs.length} documents will be removed from this session.`, 'Clear collection', () => { docs = []; toast('Collection cleared'); });
  $('#rows').onclick = e => { const b = e.target.closest('button'); if (!b) return;
    if (b.dataset.del) return remove(b.dataset.del);
    const d = docs.find(x=>x.id===b.dataset.open);
    $('#detail').innerHTML = `<p class="muted small">${d.id}</p><h2 id="dt" style="margin:4px 0 12px">${esc(d.title)}</h2><dl class="summary"><dt>Source</dt><dd>${esc(d.source)}</dd><dt>Category</dt><dd>${d.category||'None'}</dd></dl><p style="white-space:pre-wrap">${esc(d.text)}</p><div class="actions"><button class="btn danger" id="dd">Remove</button><button class="btn" id="dc">Close</button></div>`;
    $('#detail').showModal(); $('#dc').onclick = () => $('#detail').close(); $('#dd').onclick = () => remove(d.id); };
  ['#f','#src','#cat','#per'].forEach(s => $(s).oninput = () => { pageNo=0; draw(); });
  $('#prev').onclick = () => { pageNo--; draw(); }; $('#next').onclick = () => { pageNo++; draw(); };
  $$('[data-tab]').forEach(b => b.onclick = () => { $$('[data-tab]').forEach(x => x.setAttribute('aria-selected', x===b)); $$('[data-pane]').forEach(p => p.hidden = p.dataset.pane !== b.dataset.tab); });
  const files = list => toast(`${[...list].map(f=>f.name).join(', ')} selected. The prototype does not read files.`);
  $$('input[type=file]').forEach(i => i.onchange = () => i.files.length && files(i.files));
  $$('.drop').forEach(z => { z.ondragover = e => { e.preventDefault(); z.classList.add('over'); }; z.ondragleave = () => z.classList.remove('over'); z.ondrop = e => { e.preventDefault(); z.classList.remove('over'); files(e.dataTransfer.files); }; });
  $('#manual').onsubmit = e => { e.preventDefault(); const lines = $('#m').value.split('\n').map(s=>s.trim()).filter(Boolean); if (!lines.length) return;
    let n = Math.max(0, ...docs.map(d=>+d.id.slice(4)));
    docs.push(...lines.map(t => ({id:'DOC-'+String(++n).padStart(4,'0'), title:t.slice(0,80), text:t, source:'manual entry', category:''})));
    $('#m').value=''; changed(); toast(`${lines.length} document${lines.length>1?'s':''} added`); };
  $('#f').value = params.get('q') || ''; changed();
}
if (page === 'clustering'){
  const help = {'Furthest-Document':'Starts with one document, then picks each next centroid far from those already chosen. Starting points are spread out.', Random:'Picks K documents at random as starting centroids. Results can differ between runs.'};
  const sync = () => { const k=$('#k').value; $('#kv').textContent=k; $('#sk').textContent=k; $('#si').textContent=$('#init').value; $('#sm').textContent=$('#iter').value; $('#inithelp').textContent=help[$('#init').value]; $('#kdown').disabled=k==='2'; $('#kup').disabled=k==='8'; };
  ['#k','#init','#iter'].forEach(s => $(s).oninput = sync);
  $('#kdown').onclick = () => { $('#k').stepDown(); sync(); }; $('#kup').onclick = () => { $('#k').stepUp(); sync(); };
  $('#exp').onsubmit = e => { e.preventDefault(); const btn=$('[form=exp]'); btn.disabled=true; $('#progress').hidden=false; $('#seeit').hidden=true;
    const msgs=['Cleaning text','Building TF-IDF weights','Placing centroids','Assigning documents','Simulation complete. The sample result uses K = 4, whatever you chose.']; let i=0;
    const tick = () => { $('#pbar').style.width=(i+1)*20+'%'; $('#pmsg').textContent=msgs[i]; if (++i<msgs.length) setTimeout(tick,600); else { btn.disabled=false; $('#seeit').hidden=false; } }; tick(); };
  sync();
}
if (page === 'visualization'){
  const hidden = new Set(); let timer;
  const it = $('#it'); it.max = last; it.value = last;
  const pick = (d,k) => $('#picked').innerHTML = `<p class="small muted"><span class="tag"><i class="dot" style="--c:${color(k)}"></i>Cluster ${k+1}</span> ${d.id}</p><h3 style="margin:8px 0">${d.title}</h3><p class="small muted">${d.text}</p>`;
  const sse = step => { const s=$('#sse'), v=S.trace.map(t=>t.sse), max=Math.max(...v), x=i=>50+i*(490/last), y=n=>220-n/max*190; s.textContent='';
    for (let i=0;i<=2;i++){ const n=max*i/2; el(s,'line',{class:'grid',x1:50,x2:540,y1:y(n),y2:y(n)}); el(s,'text',{x:44,y:y(n)+4,'text-anchor':'end'},Math.round(n)); }
    el(s,'polyline',{points:v.map((n,i)=>x(i)+','+y(n)).join(' '),fill:'none',style:'stroke:var(--accent-text)','stroke-width':2.5});
    v.forEach((n,i)=>{ const c=el(s,'circle',{cx:x(i),cy:y(n),r:i===step?7:4,style:'fill:var(--accent-text)'}); el(c,'title',{},`Iteration ${i+1}: SSE ${n}`); el(s,'text',{x:x(i),y:245,'text-anchor':'middle'},i+1); }); };
  const draw = () => { const step=+it.value; scatter($('#scatter'),step,hidden,pick); sse(step); $('#itl').textContent=`Iteration ${step+1} of ${last+1}, SSE ${S.trace[step].sse}`; };
  it.oninput = () => { clearInterval(timer); draw(); };
  $('#playit').onclick = () => { clearInterval(timer); it.value=0; draw(); timer=setInterval(()=>{ if (+it.value>=last) return clearInterval(timer); it.value=+it.value+1; draw(); },700); };
  $('#legend').innerHTML = S.clusters.map((c,k)=>`<button aria-pressed="true" data-k="${k}"><i class="dot" style="--c:${color(k)}"></i><span>${k+1}. ${c.name}</span><span>${c.size}</span></button>`).join('');
  $$('#legend button').forEach(b => b.onclick = () => { const k=+b.dataset.k; hidden.has(k)?hidden.delete(k):hidden.add(k); b.setAttribute('aria-pressed',!hidden.has(k)); draw(); });
  draw();
}
if (page === 'explore'){
  let cur = 0, sel;
  const read = d => { sel=d.id; $('#reader').innerHTML = `<p class="small muted">${d.id}, ${d.source}</p><h2 style="margin:6px 0 10px">${d.title}</h2><p><span class="tag"><i class="dot" style="--c:${color(d.cluster)}"></i>Cluster ${d.cluster+1}</span></p><p style="margin:12px 0">${d.text}</p><p class="small muted">Distance to centroid in the 2D sample: ${d.dist}</p>`; $$('.doc-row').forEach(r=>r.setAttribute('aria-current',r.dataset.id===sel)); };
  const draw = () => {
    const words = $('#query').value.toLowerCase().split(/\s+/).filter(Boolean);
    let list;
    if (words.length) list = docs.map(d=>({d,s:words.filter(w=>(d.title+' '+d.text).toLowerCase().includes(w)).length/words.length})).filter(r=>r.s).sort((a,b)=>b.s-a.s);
    else list = docs.filter(d=>d.cluster===cur).sort((a,b)=>a.dist-b.dist).map(d=>({d}));
    $('#kwp').hidden = !!words.length;
    $('#found').textContent = words.length ? `${list.length} matches across all clusters. Sample word matching, not TF-IDF similarity.` : 'Closest to the centroid first';
    const c=S.clusters[cur]; $('#cname').textContent=`Cluster ${cur+1}: ${c.name}`; $('#csize').textContent=`${c.size} documents`;
    $('#kws').innerHTML = c.keywords.map(([w,v])=>`<div class="kw"><span>${w}</span><div class="bar" style="--c:${color(cur)}"><i style="width:${v*200}%"></i></div><span class="muted">${v}</span></div>`).join('');
    $('#arts').innerHTML = list.map(({d,s})=>`<button class="doc-row" data-id="${d.id}"><b>${d.title}</b><br><span class="small muted">${d.id}${s?`, matches ${Math.round(s*100)}% of query words`:''}</span></button>`).join('') || '<p class="muted" style="padding:12px">No matches. Try a different word.</p>';
    $$('.doc-row').forEach(b=>b.onclick=()=>read(docs.find(d=>d.id===b.dataset.id)));
    if (list.length) read((list.find(r=>r.d.id===sel)||list[0]).d); else $('#reader').innerHTML='<p class="muted">No document selected.</p>';
    $$('#clist button').forEach((b,k)=>b.setAttribute('aria-current',k===cur && !words.length));
  };
  if (docs.length){
    $('#clist').innerHTML = S.clusters.map((c,k)=>`<button data-k="${k}"><i class="dot" style="--c:${color(k)}"></i><span>${c.name}</span><span>${c.size}</span></button>`).join('');
    $$('#clist button').forEach(b=>b.onclick=()=>{ cur=+b.dataset.k; $('#query').value=''; draw(); });
    $('#query').oninput = draw; draw();
  }
}
if (page === 'evaluation'){
  const show = () => { $('#scores').hidden=false; $('#locked').hidden=true; $('#gtag').textContent='Using sample labels'; };
  $('#usegt').onclick = show;
  $('#gt').onchange = e => e.target.files.length && toast('The prototype does not read files. Use "Preview with sample labels".');
  $('#matrix').innerHTML = `<thead><tr><th>Cluster</th>${S.categories.map(c=>`<th>${c}</th>`).join('')}</tr></thead><tbody>` + S.matrix.map((r,k)=>`<tr><th><span class="tag"><i class="dot" style="--c:${color(k)}"></i>${k+1}</span></th>${r.map(n=>`<td style="background:rgba(37,99,235,${(n/Math.max(...r)*.6).toFixed(2)})">${n}</td>`).join('')}</tr>`).join('') + '</tbody>';
  $('#dl').onclick = () => { const csv = 'id,title,source,cluster,distance\n' + S.docs.map(d=>[d.id,`"${d.title}"`,d.source,d.cluster+1,d.dist].join(',')).join('\n');
    const a=document.createElement('a'); a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv'})); a.download='doccluster_sample.csv'; a.click(); toast('Sample CSV downloaded'); };
}
})();
