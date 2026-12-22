"""Stock pages: browsing (country > city, photos) and the daily upload.
Presentation only; the data comes from stock.py.
"""
import json
from html import escape as esc
from stock import KINDS, LOW_STOCK, MARKET_NAMES
from ui_assets import country_flag, ui_icon

def _day(iso):return f'{iso[8:10]}/{iso[5:7]}/{iso[:4]}' if iso else ''
def _stamp(utc):return f'<time datetime="{esc(utc)}" data-local>{_day(utc)} {esc(utc[11:16])} UTC</time>'
def _n(x):return f'{int(x):,}'.replace(',',' ')

def stock_body(data,pid,staff):
    upload=f'<a class="btn sk-cta" href="/stock-upload/{pid}">{ui_icon("upload",16)} Mettre à jour le stock</a>' if staff else ''
    hero=f'''<section class="hero sk-hero"><div><span class="eyebrow">Stock · mise à jour quotidienne</span><h1>Stock par pays</h1>
      <p>Quantité de chaque produit par pays, puis par ville. Cliquez sur un produit pour voir tout le détail.</p></div>{upload}</section>'''
    if not data['markets']:
        return hero+f'''<div class="panel sk-empty">{ui_icon('boxes',40)}<h2>Aucun stock importé</h2>
          <p class="muted">Envoyez le fichier Afrique et le fichier Maroc : le stock s'affiche ici tout de suite.</p>{upload}</div>'''
    markets=[{**m,'flag':country_flag(m['code'],m['name'])} for m in data['markets']]
    blob=json.dumps({'markets':markets,'products':data['products'],'low':LOW_STOCK,'staff':bool(staff)},ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    return hero+f'''<div id="sk-app"><div class="sk-countries" id="sk-countries" role="group" aria-label="Pays"></div>
      <div class="sk-bar"><label class="sk-search">{ui_icon('search',17)}<input id="sk-q" type="search" placeholder="Nom du produit ou réf…" autocomplete="off" aria-label="Rechercher un produit"></label>
        <div class="sk-seg" id="sk-state" role="group" aria-label="État du stock"></div>
        <select id="sk-city" aria-label="Ville" hidden></select>
        <select id="sk-sort" aria-label="Trier"><option value="qty">Plus grand stock</option><option value="low">Plus petit stock</option><option value="name">Nom A–Z</option></select></div>
      <p class="sk-upd" id="sk-upd"></p>
      <p class="sk-info" id="sk-info" aria-live="polite"></p>
      <div class="sk-grid" id="sk-grid"></div>
      <dialog class="sk-dialog" id="sk-dialog" aria-labelledby="sk-d-name"></dialog>
      <template id="sk-noimg">{ui_icon('package',34)}</template><template id="sk-x">{ui_icon('x',19)}</template><template id="sk-cam">{ui_icon('camera',16)}</template>
      <script type="application/json" id="sk-data">{blob}</script></div>'''

def _delta(m):
    if m['prev_units'] is None:return '<span class="bp-pill">Nouveau</span>'
    d=m['units']-m['prev_units']
    return f'<span class="bp-pill {"good" if d>0 else "warn" if d<0 else ""}">{"+" if d>0 else "−" if d<0 else "="}{_n(abs(d)) if d else ""}</span>'

def _result(u):
    rows=''.join(f'''<tr><td><span class="sk-flagname">{country_flag(m['market_code'],m['name'])}<strong>{esc(m['name'])}</strong></span></td><td>{_day(m['stock_date']) or 'Pas de date dans le fichier'}</td>
      <td class="num">{_n(m['products'])}</td><td class="num"><strong>{_n(m['units'])}</strong></td><td class="num">{_delta(m)}</td></tr>''' for m in u['markets'])
    older=[m['name'] for m in u['markets'] if m['stock_date'] and m['prev_date'] and m['stock_date']<m['prev_date']]
    warn=u['warnings']+([f"Date plus ancienne que le stock précédent : {', '.join(older)}. Si c'est le mauvais fichier, supprimez cet envoi."] if older else [])
    notes=f'<ul class="sk-warn">{"".join(f"<li>{esc(w)}</li>" for w in warn)}</ul>' if warn else ''
    return f'''<div class="panel sk-result"><div class="bp-head"><div><span class="bp-eyebrow">{esc(KINDS[u['kind']])} · stock mis à jour</span><h2>{esc(u['filename'])}</h2></div><span class="bp-pill good">{_n(u['units'])} unités</span></div>
      {notes}<div class="table-wrap"><table><thead><tr><th>Pays</th><th>Date du stock</th><th class="num">Produits</th><th class="num">Unités</th><th class="num">Écart</th></tr></thead><tbody>{rows}</tbody></table></div></div>'''

def upload_body(ups,pid,ok=(),errors=()):
    err=''.join(f'<div class="bp-alert">{ui_icon("alert",20)}<div><b>{esc(name)} : non importé</b><span>{esc(msg)}</span></div></div>' for name,msg in errors)
    done=''.join(_result(u) for u in ups if u['id'] in ok)
    cards=[]
    for kind,label in KINDS.items():
        last=next((u for u in ups if u['kind']==kind),None)
        kept=[m['name'] for u in ups if u['kind']==kind and u is not last for m in u['markets'] if m['current']]
        what='Une feuille par pays : Ref, PRODUITS, puis une colonne par ville.' if kind=='AFRICA' else 'Deux colonnes : REFERENCE et QUANTITE.'
        state=(f'<strong>{_stamp(last["uploaded_at"])}</strong><small>{esc(last["filename"])} · {_n(last["units"])} unités</small>' if last else '<strong>Jamais importé</strong><small>En attente du premier fichier</small>')
        if kept:state+=f'<small class="sk-kept">Absent du dernier fichier, ancien stock gardé : {esc(", ".join(kept))}</small>'
        cards.append(f'<div class="panel sk-kind"><span class="sk-kind-ico">{ui_icon("globe" if kind=="AFRICA" else "map-pin",20)}</span><div><span class="bp-eyebrow">Fichier {label}</span>{state}<p class="muted">{what}</p></div></div>')
    trs=''.join(f'''<tr><td><strong>{esc(u['filename'])}</strong></td><td>{esc(KINDS[u['kind']])}</td><td>{_stamp(u['uploaded_at'])}</td><td>{esc(u['uploaded_by'] or '—')}</td><td class="num">{_n(u['units'])}</td>
      <td>{'<span class="bp-pill good">Stock actuel</span>' if any(m['current'] for m in u['markets']) else '<span class="bp-pill">Remplacé</span>'}</td>
      <td class="num"><form method="post" action="/stock-upload/delete/{pid}/{u['id']}" onsubmit="return confirm('Supprimer cet envoi ? Le stock précédent redevient le stock actuel.')"><button class="mb-btn danger">Supprimer</button></form></td></tr>''' for u in ups)
    hist=f'<div class="table-wrap"><table><thead><tr><th>Fichier</th><th>Type</th><th>Importé le</th><th>Par</th><th class="num">Unités</th><th>État</th><th></th></tr></thead><tbody>{trs}</tbody></table></div>' if ups else '<p class="muted">Aucun fichier envoyé pour le moment.</p>'
    return f'''<section class="hero sk-hero"><div><span class="eyebrow">Stock · mise à jour quotidienne</span><h1>Importer le stock</h1>
      <p>Envoyez le fichier Afrique, le fichier Maroc, ou les deux ensemble. Le type est reconnu automatiquement.</p></div><a class="btn secondary sk-cta" href="/stock/{pid}">{ui_icon('boxes',16)} Voir le stock</a></section>
      {err}{done}
      <form class="panel sk-upload" method="post" enctype="multipart/form-data" action="/stock-upload/{pid}">
        <div class="sk-drop"><input type="file" name="files" id="sk-files" accept=".xlsx" multiple required aria-describedby="sk-files-list">
          {ui_icon('upload',30)}<b>Déposez les fichiers Excel ici</b><span id="sk-files-list">ou cliquez pour les choisir (.xlsx)</span></div>
        <button class="btn">Mettre à jour le stock</button></form>
      <div class="sk-kinds">{''.join(cards)}</div>
      <div class="panel"><div class="bp-head"><div><h2>Historique des envois</h2><p class="muted">Mauvais fichier ? Supprimez l'envoi : le stock précédent revient.</p></div></div>{hist}</div>'''

STOCK_CSS=r'''
/* ---------- Stock ---------- */
.sk-hero{display:flex;align-items:flex-end;justify-content:space-between;gap:20px;flex-wrap:wrap}
.sk-cta{display:inline-flex;align-items:center;gap:8px;text-decoration:none;white-space:nowrap}
.sk-empty{display:grid;justify-items:center;gap:8px;padding:56px 20px;text-align:center;color:var(--v-muted)}.sk-empty h2{margin:6px 0 0;color:var(--v-ink)}.sk-empty .btn{margin-top:10px}
.sk-countries{display:grid;grid-template-columns:repeat(auto-fill,minmax(158px,1fr));gap:10px;margin-bottom:16px}
.sk-country{display:grid;gap:3px;padding:12px 14px;border:1px solid var(--v-line);border-radius:14px;background:var(--v-card);color:var(--v-ink);font:inherit;text-align:left;cursor:pointer;transition:border-color .2s,box-shadow .2s}
.sk-country:hover{border-color:#c4b5fd}
.sk-country[aria-pressed="true"]{border-color:#7c3aed;box-shadow:0 0 0 1px #7c3aed}
.sk-country-top{display:flex;align-items:center;gap:8px;font-size:13px;font-weight:750}
.sk-country img,.sk-chip img,.sk-block img,.sk-flagname img{width:22px;height:16px;border-radius:3px;object-fit:cover;flex:none;box-shadow:0 0 0 1px rgba(22,18,58,.08)}
.sk-country strong{font-size:20px;font-weight:820;letter-spacing:-.01em;font-variant-numeric:tabular-nums}
.sk-country small{font-size:11.5px;color:var(--v-muted)}
.sk-country small.old{color:#c2410c;font-weight:700}
.sk-bar{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.sk-search{position:relative;flex:1 1 240px;margin:0}.sk-search svg{position:absolute;left:13px;top:50%;transform:translateY(-50%);color:var(--v-muted);pointer-events:none}
.sk-search input{width:100%;height:42px;padding-left:38px}
.sk-bar select{width:auto;height:42px;flex:0 1 auto}
.sk-seg{display:inline-flex;padding:3px;border-radius:12px;background:var(--v-soft);border:1px solid var(--v-line)}
.sk-seg button{border:0;background:transparent;height:34px;padding:0 12px;border-radius:9px;font:inherit;font-size:12.5px;font-weight:700;color:var(--v-muted);cursor:pointer;white-space:nowrap}
.sk-seg button[aria-pressed="true"]{background:var(--v-card);color:#6d28d9;box-shadow:0 1px 4px rgba(76,29,149,.18)}
.sk-seg span{font-variant-numeric:tabular-nums;opacity:.75;margin-left:4px}
.sk-upd{margin:14px 2px 0;font-size:12.5px;font-weight:700;color:var(--v-ink)}
.sk-info{margin:3px 2px 10px;font-size:12.5px;color:var(--v-muted)}
.sk-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(222px,1fr));gap:14px}
.sk-card{display:flex;flex-direction:column;padding:0;overflow:hidden;border:1px solid var(--v-line);border-radius:16px;background:var(--v-card);color:var(--v-ink);font:inherit;text-align:left;cursor:pointer;transition:border-color .2s,box-shadow .2s;content-visibility:auto;contain-intrinsic-size:auto 330px}
.sk-card:hover{border-color:#c4b5fd;box-shadow:var(--v-shadow)}
.sk-country:focus-visible,.sk-card:focus-visible,.sk-seg button:focus-visible,.sk-x:focus-visible{outline:3px solid #a78bfa;outline-offset:2px}
.sk-img{display:grid;place-items:center;width:100%;aspect-ratio:4/3;background:#fff;color:#b9b3d9;border-bottom:1px solid var(--v-line);overflow:hidden}
.sk-img img{width:100%;height:100%;object-fit:contain;padding:8px;min-height:0}
.sk-img.none{background:var(--v-soft)}
.sk-body{display:flex;flex-direction:column;gap:9px;padding:12px 14px 14px;flex:1;width:100%}
.sk-name{font-size:13.5px;font-weight:750;line-height:1.3;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;overflow-wrap:anywhere}
.sk-meta{display:flex;align-items:baseline;justify-content:space-between;gap:8px;margin-top:auto}
.sk-meta small{font-size:11.5px;color:var(--v-muted)}
.sk-qty{font-size:21px;font-weight:820;letter-spacing:-.01em;font-variant-numeric:tabular-nums;white-space:nowrap}
.sk-qty small{font-size:11.5px;font-weight:650;letter-spacing:0;margin-left:4px}
.sk-qty.low,.sk-qty.low small{color:#c2410c}.sk-qty.out,.sk-qty.out small{color:#e11d48}
.sk-chips{display:flex;flex-wrap:wrap;gap:5px}
.sk-chip{display:inline-flex;align-items:center;gap:5px;padding:3px 7px 3px 4px;border-radius:8px;background:var(--v-soft);font-size:11.5px;font-weight:700;font-variant-numeric:tabular-nums}
.sk-chip img{width:18px;height:13px}
.sk-city{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:3px 10px;font-size:12px}
.sk-city b{font-weight:750;font-variant-numeric:tabular-nums}
.sk-city i{grid-column:1/-1;height:4px;border-radius:4px;background:var(--v-soft);overflow:hidden}
.sk-city i:before{content:"";display:block;height:100%;width:calc(var(--w)*1%);border-radius:4px;background:#8b5cf6}
.sk-city.zero{color:var(--v-muted)}
.sk-cities{display:grid;gap:7px}
.sk-none{grid-column:1/-1;padding:44px 20px;text-align:center;color:var(--v-muted)}
.sk-dialog{width:min(760px,calc(100vw - 24px));max-height:min(86vh,820px);padding:0;border:1px solid var(--v-line);border-radius:20px;background:var(--v-card);color:var(--v-ink);box-shadow:0 30px 80px rgba(15,10,45,.35);overflow:auto;overscroll-behavior:contain}
.sk-dialog::backdrop{background:rgba(12,8,40,.5)}
.sk-d{display:grid;grid-template-columns:250px minmax(0,1fr)}
.sk-d-side{padding:20px;border-right:1px solid var(--v-line)}
.sk-d-side .sk-img{border:1px solid var(--v-line);border-radius:14px;aspect-ratio:1}
.sk-photo{display:flex;align-items:center;justify-content:center;gap:7px;margin-top:10px;height:40px;border:1px solid var(--v-line);border-radius:11px;font-size:12.5px;font-weight:700;cursor:pointer;position:relative}
.sk-photo:hover{background:var(--v-soft)}.sk-photo input{position:absolute;inset:0;opacity:0;cursor:pointer;width:100%;height:100%}.sk-photo:focus-within{outline:3px solid #a78bfa}
.sk-photo-msg{margin:8px 0 0;font-size:12px;color:#e11d48}
.sk-d-main{padding:20px 22px 24px;min-width:0}
.sk-d-head{display:flex;gap:12px;align-items:flex-start;justify-content:space-between}
.sk-d-head h2{margin:0 0 4px;font-size:19px;line-height:1.25;overflow-wrap:anywhere}.sk-d-head small{color:var(--v-muted)}
.sk-x{flex:none;display:grid;place-items:center;width:40px;height:40px;border:0;border-radius:11px;background:var(--v-soft);color:var(--v-ink);cursor:pointer}
.sk-d-total{margin:12px 0 4px;font-size:30px}
.sk-block{padding:13px 0;border-top:1px solid var(--v-line)}
.sk-block-head{display:flex;align-items:center;gap:9px;font-size:13.5px;font-weight:750}
.sk-block-head .sk-qty{margin-left:auto;font-size:16px}
.sk-block .sk-cities{margin:10px 0 0 31px}
.sk-flagname{display:inline-flex;align-items:center;gap:9px}
.sk-upload{display:grid;gap:14px}.sk-upload .btn{justify-self:start}
.sk-drop{position:relative;display:grid;justify-items:center;gap:5px;padding:34px 18px;border:2px dashed #c4b5fd;border-radius:16px;background:var(--v-soft);text-align:center;color:#6d28d9;transition:border-color .2s}
.sk-drop:hover,.sk-drop.over{border-color:#7c3aed}.sk-drop b{color:var(--v-ink);font-size:15px}.sk-drop span{font-size:12.5px;color:var(--v-muted);overflow-wrap:anywhere}
.sk-drop input{position:absolute;inset:0;width:100%;height:100%;opacity:0;cursor:pointer}.sk-drop:focus-within{outline:3px solid #a78bfa}
.sk-kinds{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:16px 0}
.sk-kind{display:flex;gap:14px;margin:0}.sk-kind-ico{flex:none;display:grid;place-items:center;width:42px;height:42px;border-radius:12px;background:var(--v-soft);color:#6d28d9}
.sk-kind strong{display:block;margin:3px 0;font-size:16px}.sk-kind small{display:block;font-size:12px;color:var(--v-muted);overflow-wrap:anywhere}.sk-kind p{margin:8px 0 0;font-size:12px}.sk-kind .sk-kept{color:#c2410c;margin-top:4px}
.sk-warn{margin:0 0 12px;padding:10px 14px 10px 30px;border-radius:12px;background:#fff7ed;color:#9a3412;font-size:12.5px}
.sk-result{margin-bottom:16px}.sk-upload+.sk-kinds{margin-top:16px}
html[data-theme="dark"] .sk-img:not(.none){background:#f7f6fc}
html[data-theme="dark"] .sk-seg button[aria-pressed="true"],html[data-theme="dark"] .sk-kind-ico,html[data-theme="dark"] .sk-drop{color:#d8b4fe}
html[data-theme="dark"] .sk-qty.low,html[data-theme="dark"] .sk-qty.low small,html[data-theme="dark"] .sk-country small.old,html[data-theme="dark"] .sk-kind .sk-kept{color:#fdba74}
html[data-theme="dark"] .sk-qty.out,html[data-theme="dark"] .sk-qty.out small,html[data-theme="dark"] .sk-photo-msg{color:#fb7185}
html[data-theme="dark"] .sk-warn{background:rgba(234,88,12,.13);color:#fdba74}
@media(max-width:760px){
 .sk-countries{display:flex;overflow-x:auto;margin:0 -12px 14px;padding:2px 12px 6px;scroll-snap-type:x proximity;scrollbar-width:none}.sk-countries::-webkit-scrollbar{display:none}
 .sk-country{flex:0 0 146px;scroll-snap-align:start;scroll-margin-left:12px}
 .sk-search{flex-basis:100%}.sk-seg{width:100%}.sk-seg button{flex:1;height:40px;padding:0 4px;font-size:12px}
 .sk-bar select{flex:1 1 130px;min-width:0;height:44px}.sk-search input{height:46px}
 .sk-grid{grid-template-columns:1fr 1fr;gap:10px}.sk-body{padding:10px 11px 12px}.sk-qty{font-size:18px}.sk-name{font-size:12.5px}
 .sk-card{contain-intrinsic-size:auto 270px}
 .sk-d{grid-template-columns:1fr}.sk-d-side{display:grid;grid-template-columns:110px 1fr;gap:12px;align-items:center;border-right:0;border-bottom:1px solid var(--v-line);padding:16px}.sk-photo{margin:0;height:44px}.sk-photo-msg{grid-column:1/-1;margin:0}
 .sk-d-main{padding:16px 16px 22px}.sk-block .sk-cities{margin-left:0}
 .sk-kinds{grid-template-columns:1fr}.sk-hero .sk-cta,.sk-upload .btn{width:100%;justify-content:center;min-height:46px}
}
'''

STOCK_JS=r'''
(function(){
  var d=document;
  function boot(){
    [].forEach.call(d.querySelectorAll('time[data-local]'),function(t){var x=new Date(t.getAttribute('datetime'));
      if(!isNaN(x))t.textContent=x.toLocaleDateString('fr-FR')+' à '+x.toLocaleTimeString('fr-FR',{hour:'2-digit',minute:'2-digit'})});
    var files=d.getElementById('sk-files');
    if(files){var out=d.getElementById('sk-files-list'),zone=files.parentNode,hint=out.textContent;
      files.addEventListener('change',function(){out.textContent=[].map.call(files.files,function(f){return f.name}).join(' + ')||hint});
      ['dragenter','dragover'].forEach(function(e){zone.addEventListener(e,function(){zone.classList.add('over')})});
      ['dragleave','drop'].forEach(function(e){zone.addEventListener(e,function(){zone.classList.remove('over')})});}
    var src=d.getElementById('sk-data');if(!src)return;
    var data=JSON.parse(src.textContent),M={},$=function(id){return d.getElementById('sk-'+id)};
    data.markets.forEach(function(m){M[m.code]=m});
    var start=new URLSearchParams(location.search).get('pays')||'';
    var st={m:M[start]?start:'',q:'',s:'in',c:'',sort:'qty'};
    function el(tag,cls,text){var e=d.createElement(tag);if(cls)e.className=cls;if(text!=null)e.textContent=text;return e}
    function icon(id){return $(id).content.cloneNode(true)}
    function flag(code){var s=el('span');s.innerHTML=M[code].flag;return s.firstChild}
    function num(n){return n.toLocaleString('fr-FR')}
    function plain(s){return s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()}
    function sum(list){return list.reduce(function(a,x){return a+x[1]},0)}
    function cityLabel(c){return c||'Dépôt'}
    data.products.forEach(function(p){p.find=plain(p.aka+' '+p.ref)});
    function has(p){return !st.m||(p.stock[st.m]&&(!st.c||p.stock[st.m].some(function(x){return x[0]===st.c})))}
    function qty(p){if(!st.m)return p.total;var l=p.stock[st.m];return sum(st.c?l.filter(function(x){return x[0]===st.c}):l)}
    function state(n){return n<=0?'out':n<data.low?'low':'ok'}
    function age(m){
      var iso=m.date||m.uploaded.slice(0,10),a=iso.split('-'),now=new Date();
      var days=Math.round((new Date(now.getFullYear(),now.getMonth(),now.getDate())-new Date(+a[0],a[1]-1,+a[2]))/864e5);
      return {old:days>=3,text:(days>=3?'':m.date?'Stock du ':'Importé le ')+a[2]+'/'+a[1]+(days>=3?' · il y a '+days+' j':'')};
    }
    function amount(n,cls){var q=el('span','sk-qty '+state(n)+(cls?' '+cls:''),num(n));q.appendChild(el('small','',n>0&&n<data.low?'faible':n<=0?'rupture':'u.'));return q}
    function image(p){var b=el('span','sk-img');
      function none(){b.className='sk-img none';b.textContent='';b.appendChild(icon('noimg'))}
      if(p.img){var i=el('img');i.src=p.img;i.alt='';i.loading='lazy';i.decoding='async';i.onerror=none;b.appendChild(i)}else none();return b}
    function cities(list){var w=el('span','sk-cities'),top=Math.max.apply(null,list.map(function(x){return x[1]}).concat(1));
      list.forEach(function(x){var r=el('span','sk-city'+(x[1]?'':' zero'));r.appendChild(el('span','',cityLabel(x[0])));r.appendChild(el('b','',num(x[1])));
        var i=el('i');i.style.setProperty('--w',x[1]/top*100);r.appendChild(i);w.appendChild(r)});return w}
    function card(p){
      var n=qty(p),b=el('button','sk-card');b.type='button';b.appendChild(image(p));
      var t=el('span','sk-body');t.appendChild(el('span','sk-name',p.name));
      if(st.m){var l=p.stock[st.m];if(st.c)l=l.filter(function(x){return x[0]===st.c});if(l.length>1)t.appendChild(cities(l))}
      else{var c=el('span','sk-chips');data.markets.forEach(function(m){var v=p.stock[m.code]?sum(p.stock[m.code]):0;if(v>0){var h=el('span','sk-chip');h.title=m.name;h.appendChild(flag(m.code));h.appendChild(d.createTextNode(num(v)));c.appendChild(h)}});if(c.firstChild)t.appendChild(c)}
      var f=el('span','sk-meta');f.appendChild(el('small','',p.ref?'Réf '+p.ref:'Sans réf'));f.appendChild(amount(n));t.appendChild(f);b.appendChild(t);
      b.addEventListener('click',function(){detail(p)});return b;
    }
    function drawCountries(){
      var box=$('countries');box.textContent='';
      function add(code,name,units,note,old){var b=el('button','sk-country');b.type='button';b.setAttribute('aria-pressed',st.m===code);
        var t=el('span','sk-country-top');if(code)t.appendChild(flag(code));t.appendChild(el('span','',name));b.appendChild(t);b.appendChild(el('strong','',num(units)));
        b.appendChild(el('small',old?'old':'',note));
        b.addEventListener('click',function(){st.m=code;st.c='';history.replaceState(null,'',location.pathname+(code?'?pays='+code:''));drawCountries();draw();
          var on=box.querySelector('[aria-pressed="true"]');on.focus({preventScroll:true})});box.appendChild(b)}
      add('','Tous les pays',data.markets.reduce(function(a,m){return a+m.units},0),data.products.filter(function(p){return p.total>0}).length+' produits en stock');
      data.markets.forEach(function(m){var a=age(m);add(m.code,m.name,m.units,a.text,a.old)});
      var on=box.querySelector('[aria-pressed="true"]');if(box.scrollWidth>box.clientWidth)box.scrollTo({left:on.offsetLeft-box.offsetLeft-12,behavior:'smooth'});
      var sel=$('city'),cs=st.m?M[st.m].cities:[];sel.hidden=cs.length<2;sel.textContent='';
      sel.appendChild(new Option('Toutes les villes',''));cs.forEach(function(c){sel.appendChild(new Option(cityLabel(c),c))});
    }
    function draw(){
      var words=plain(st.q).split(/\s+/).filter(Boolean),base=data.products.filter(function(p){return has(p)&&words.every(function(w){return p.find.indexOf(w)>-1})});
      var n={all:base.length,in:0,low:0,out:0};base.forEach(function(p){var s=state(qty(p));if(s==='out')n.out++;else{n.in++;if(s==='low')n.low++}});
      var seg=$('state');seg.textContent='';
      [['in','En stock'],['low','Faible'],['out','Rupture'],['all','Tous']].forEach(function(x){var b=el('button','',x[1]);b.type='button';b.setAttribute('aria-pressed',st.s===x[0]);b.appendChild(el('span','',n[x[0]]));
        b.addEventListener('click',function(){st.s=x[0];draw();seg.querySelector('[aria-pressed="true"]').focus()});seg.appendChild(b)});
      var list=base.filter(function(p){var s=state(qty(p));return st.s==='all'||(st.s==='in'?s!=='out':s===st.s)});
      list.sort(function(a,b){return st.sort==='name'?a.name.localeCompare(b.name,'fr'):(st.sort==='low'?qty(a)-qty(b):qty(b)-qty(a))||a.name.localeCompare(b.name,'fr')});
      var units=list.reduce(function(a,p){return a+qty(p)},0),where=st.m?M[st.m].name+(st.c?' · '+st.c:''):'tous les pays';
      $('info').textContent=num(list.length)+(list.length>1?' produits':' produit')+' · '+num(units)+' unités · '+where+(st.m&&M[st.m].cities.length<2?' (le fichier ne donne pas de détail par ville)':'');
      $('upd').textContent='Dernière mise à jour : '+(st.m?[M[st.m]]:data.markets.filter(function(m,i,l){return l.findIndex(function(x){return x.kind===m.kind&&x.uploaded>=m.uploaded})===i&&!l.some(function(x){return x.kind===m.kind&&x.uploaded>m.uploaded})})).map(function(m){
        var x=new Date(m.uploaded);return (st.m?'':(m.kind==='MAROC'?'Maroc ':'Afrique '))+x.toLocaleDateString('fr-FR')+' à '+x.toLocaleTimeString('fr-FR',{hour:'2-digit',minute:'2-digit'})}).join(' · ');
      var g=$('grid'),f=d.createDocumentFragment();list.forEach(function(p){f.appendChild(card(p))});
      if(!list.length)f.appendChild(el('p','sk-none',st.q?'Aucun produit ne correspond à « '+st.q+' ».':'Aucun produit dans cette liste.'));
      g.textContent='';g.appendChild(f);
    }
    var dlg=$('dialog');
    dlg.addEventListener('click',function(e){if(e.target===dlg)dlg.close()});
    function detail(p){
      dlg.textContent='';var w=el('div','sk-d'),side=el('div','sk-d-side'),main=el('div','sk-d-main');side.appendChild(image(p));
      if(data.staff){var l=el('label','sk-photo');l.appendChild(icon('cam'));l.appendChild(el('span','',p.img?'Changer la photo':'Ajouter une photo'));
        var f=el('input');f.type='file';f.accept='image/jpeg,image/png,image/webp';l.appendChild(f);side.appendChild(l);
        f.addEventListener('change',function(){if(f.files[0])photo(p,f.files[0],side,l)})}
      var h=el('div','sk-d-head'),t=el('div'),n=el('h2','',p.name);n.id='sk-d-name';t.appendChild(n);t.appendChild(el('small','',p.ref?'Réf '+p.ref:'Sans réf dans le fichier'));h.appendChild(t);
      var x=el('button','sk-x');x.type='button';x.setAttribute('aria-label','Fermer');x.appendChild(icon('x'));x.addEventListener('click',function(){dlg.close()});h.appendChild(x);main.appendChild(h);
      main.appendChild(amount(p.total,'sk-d-total'));
      data.markets.filter(function(m){return p.stock[m.code]}).sort(function(a,b){return (b.code===st.m)-(a.code===st.m)||sum(p.stock[b.code])-sum(p.stock[a.code])}).forEach(function(m){
        var b=el('div','sk-block'),r=el('div','sk-block-head'),list=p.stock[m.code];r.appendChild(flag(m.code));r.appendChild(el('span','',m.name));r.appendChild(amount(sum(list)));b.appendChild(r);
        if(list.length>1)b.appendChild(cities(list));main.appendChild(b)});
      w.appendChild(side);w.appendChild(main);dlg.appendChild(w);if(!dlg.open)dlg.showModal();dlg.scrollTop=0;
    }
    /* Photos are shrunk in the browser before sending */
    function photo(p,file,side,label){
      var old=side.querySelector('.sk-photo-msg');if(old)old.remove();
      function fail(m){label.style.opacity='';side.appendChild(el('p','sk-photo-msg',m))}
      label.style.opacity='.5';
      createImageBitmap(file).then(function(b){var k=Math.min(1,700/Math.max(b.width,b.height)),c=el('canvas');c.width=Math.round(b.width*k);c.height=Math.round(b.height*k);
        var x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,c.width,c.height);x.drawImage(b,0,0,c.width,c.height);
        return new Promise(function(ok){c.toBlob(ok,'image/jpeg',.86)})})
      .then(function(blob){return fetch('/stock-image/'+encodeURIComponent(p.key),{method:'POST',body:blob,headers:{'Content-Type':'image/jpeg'}})})
      .then(function(r){return r.text().then(function(t){if(!r.ok||t.indexOf('/stock-image/')!==0)throw new Error(r.ok?'Session expirée, reconnectez-vous.':t);p.img=t;draw();detail(p)})})
      .catch(function(e){fail(e.name==='InvalidStateError'||e.name==='EncodingError'?'Photo illisible.':e.message||'Envoi impossible.')});
    }
    $('q').addEventListener('input',function(){st.q=this.value;draw()});
    $('sort').addEventListener('change',function(){st.sort=this.value;draw()});
    $('city').addEventListener('change',function(){st.c=this.value;draw()});
    drawCountries();draw();
  }
  if(d.readyState==='loading')d.addEventListener('DOMContentLoaded',boot);else boot();
})();
'''
