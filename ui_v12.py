"""YOUSSEF.COM v12 skin: modern, smooth and light. Visual layer only.

Loaded after the v11 mockup CSS so it can restyle without touching content,
markup or business logic. Motion is CSS/transform based (GPU friendly) and
switched off for users who prefer reduced motion.
"""

V12_CSS = r'''
/* ===== v12: modern smooth skin (visual only) ===== */
:root{--v-1:#7c3aed;--v-2:#a855f7;--v-3:#c026d3;--v-ink:#16123a;--v-muted:#6b6890;--v-bg:#f4f3fb;--v-card:#fff;--v-line:#e9e6f6;--v-soft:#f6f2ff;
 --v-shadow:0 1px 2px rgba(22,18,58,.04),0 10px 28px rgba(76,52,170,.07);--v-shadow-hi:0 2px 4px rgba(22,18,58,.05),0 20px 44px rgba(76,52,170,.14);
 --v-ease:cubic-bezier(.2,.8,.2,1);--v-radius:18px;--bg:var(--v-bg);--card:var(--v-card);--line:var(--v-line);--ink:var(--v-ink);--muted:var(--v-muted);--shadow:var(--v-shadow)}
html{scroll-behavior:smooth}
body{background:radial-gradient(1000px 520px at 100% -12%,rgba(168,85,247,.11),transparent 62%),radial-gradient(760px 460px at 8% 112%,rgba(56,189,248,.08),transparent 60%),var(--v-bg);-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility}
.shell{background:transparent}
.content{animation:none}

/* Sidebar: deep indigo with glowing active pill */
.sidebar{background:linear-gradient(180deg,#1d1250 0%,#150e3c 52%,#0f0a2d 100%);border-right:0;color:#ece8ff;box-shadow:6px 0 34px rgba(25,14,72,.14)}
.sidebar .logo,.sidebar .logo b{color:#fff}.sidebar .logo small{color:#a9a2db}
.logo-mark{box-shadow:0 8px 24px rgba(168,85,247,.45)}
.sidebar nav{scrollbar-color:rgba(255,255,255,.16) transparent}
.sidebar nav a{color:#cbc5f2;font-weight:650;border-radius:12px;transition:background .22s var(--v-ease),color .22s,transform .22s var(--v-ease)}
.sidebar nav a .nav-icon,.sidebar nav a span{color:#9f97dd}
.sidebar nav a:hover{background:rgba(255,255,255,.075);color:#fff;transform:translateX(3px)}
.sidebar nav a:hover .nav-icon{color:#fff}
.sidebar nav a.active{background:linear-gradient(100deg,#7c3aed 0%,#a855f7 55%,#c026d3 100%);color:#fff;box-shadow:0 10px 24px -6px rgba(168,85,247,.6),inset 0 1px 0 rgba(255,255,255,.22)}
.sidebar nav a.active .nav-icon,.sidebar nav a.active span{color:#fff}
.sidebar nav a.active:hover{transform:none}
.sidebar .nav-heading{color:#837bbd;text-transform:uppercase;letter-spacing:.12em;font-size:9.5px;font-weight:800}
.sidebar nav a .nav-count{background:rgba(167,139,250,.24);color:#efe9ff}
.sidebar nav a .nav-count.red{background:#f43f5e;color:#fff;box-shadow:0 0 0 3px rgba(244,63,94,.18)}
.sidebar nav a.active .nav-count{background:#fff;color:#7c3aed}
.sidebar .nav-sep{background:rgba(255,255,255,.09)}
.sidebar-foot{background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.09);backdrop-filter:none}
.sidebar-foot b{color:#fff}.sidebar-foot span{color:#aaa3d9}
.sidebar-foot .production-chip{background:rgba(16,185,129,.16);color:#6ee7b7}

/* Top bar: light glass */
.appbar{background:rgba(255,255,255,.74);backdrop-filter:saturate(1.7) blur(14px);-webkit-backdrop-filter:saturate(1.7) blur(14px);border-bottom:1px solid rgba(233,230,246,.85)}
.period-switch,.mock-market-select,.mock-notifications{border-color:var(--v-line);border-radius:12px;box-shadow:0 1px 2px rgba(22,18,58,.04)}
.admin-chip{background:linear-gradient(135deg,#7c3aed,#c026d3);box-shadow:0 6px 16px -4px rgba(168,85,247,.55)}
.theme-toggle{transition:background .2s,transform .2s var(--v-ease)}

/* Surfaces */
.panel,.mock-panel,.user-card{background:var(--v-card);border:1px solid var(--v-line);border-radius:var(--v-radius);box-shadow:var(--v-shadow)}
.panel:hover,.mock-panel:hover{transform:none;box-shadow:var(--v-shadow)}
.kpi,.buyer-card{border-radius:var(--v-radius);box-shadow:var(--v-shadow);transition:transform .28s var(--v-ease),box-shadow .28s var(--v-ease)}
.kpi:hover,.buyer-card:hover,.user-card:hover{transform:translateY(-3px);box-shadow:var(--v-shadow-hi)}
.hero h1,.buyer-hero h1{background:linear-gradient(92deg,var(--v-ink) 30%,#7c3aed 100%);-webkit-background-clip:text;background-clip:text;color:transparent}
.eyebrow{letter-spacing:.11em}
.step{border-radius:14px;transition:transform .25s var(--v-ease)}
.step:hover{transform:translateY(-2px)}

/* Controls */
.btn,.mock-sync{background:linear-gradient(110deg,#7c3aed 0%,#a855f7 55%,#c026d3 100%);background-size:170% 100%;background-position:0 0;transition:background-position .45s var(--v-ease),transform .2s var(--v-ease),box-shadow .25s var(--v-ease),filter .2s}
.btn:hover,.mock-sync:hover{background-position:100% 0;transform:translateY(-1px);box-shadow:0 12px 24px -8px rgba(124,58,237,.6);filter:none}
.btn:active,.mock-sync:active,.mock-action:active,.theme-toggle:active,.sidebar nav a:active{transform:scale(.97)}
input,select,textarea{border-radius:11px}
input:focus,select:focus,textarea:focus{border-color:#a78bfa;box-shadow:0 0 0 4px rgba(124,58,237,.14);outline:none}

/* Tables */
table th{color:#6b6890;font-weight:750;letter-spacing:.04em}
table tbody tr{transition:background .18s}
table tbody tr:hover{background:#f7f3ff}
.mock-buyers-table th{background:#faf8ff}

/* Dashboard KPI cards: vivid gradients */
.mock-kpis .mock-kpi{border:0;color:#fff;isolation:isolate;box-shadow:0 12px 26px -12px var(--kpi-glow,rgba(124,58,237,.55));transition:transform .3s var(--v-ease),box-shadow .3s var(--v-ease)}
.mock-kpis .mock-kpi:before{content:"";position:absolute;inset:0;z-index:-1;background:radial-gradient(160px 110px at 88% -6%,rgba(255,255,255,.38),transparent 70%),radial-gradient(140px 90px at -6% 110%,rgba(0,0,0,.10),transparent 70%)}
.mock-kpis .mock-kpi:hover{transform:translateY(-4px);box-shadow:0 22px 36px -14px var(--kpi-glow,rgba(124,58,237,.6))}
.mock-kpis .mock-kpi.purple{background:linear-gradient(135deg,#6d28d9,#a855f7);--kpi-glow:rgba(124,58,237,.65)}
.mock-kpis .mock-kpi.blue{background:linear-gradient(135deg,#2563eb,#38bdf8);--kpi-glow:rgba(37,99,235,.6)}
.mock-kpis .mock-kpi.green{background:linear-gradient(135deg,#059669,#34d399);--kpi-glow:rgba(5,150,105,.55)}
.mock-kpis .mock-kpi.orange{background:linear-gradient(135deg,#ea580c,#fbbf24);--kpi-glow:rgba(234,88,12,.55)}
.mock-kpis .mock-kpi.red{background:linear-gradient(135deg,#e11d48,#f472b6);--kpi-glow:rgba(225,29,72,.55)}
.mock-kpis .mock-kpi .mock-kpi-icon{background:rgba(255,255,255,.2);color:#fff;box-shadow:inset 0 1px 0 rgba(255,255,255,.28)}
.mock-kpis .mock-kpi .mock-kpi-top span{color:rgba(255,255,255,.95)}
.mock-kpis .mock-kpi .mock-kpi-bottom strong{color:#fff;text-shadow:0 1px 10px rgba(0,0,0,.08)}
.mock-kpis .mock-kpi .mock-kpi-bottom small.note{background:rgba(255,255,255,.18);color:#fff;border-color:rgba(255,255,255,.26)}
.mock-kpis .mock-kpi .mock-kpi-deco{color:#fff;opacity:.17}

/* Markets list + globe */
.mock-market-row{position:relative;cursor:pointer;transition:background .35s var(--v-ease),transform .35s var(--v-ease)}
.mock-market-row:hover{background:#f7f3ff}
.mock-market-row.is-active{background:linear-gradient(90deg,rgba(124,58,237,.11),rgba(124,58,237,.02));transform:translateX(4px)}
.mock-market-row.is-active:before{content:"";position:absolute;left:-3px;top:5px;bottom:5px;width:3px;border-radius:3px;background:linear-gradient(#7c3aed,#c026d3)}
.mock-market-row .fill{background:linear-gradient(90deg,#7c3aed,#c084fc)}
.mock-globe-wrap{min-height:270px}
.mockup-globe{width:min(100%,330px);max-height:330px;filter:none}
.mock-globe-callout{background:rgba(255,255,255,.8);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);border:1px solid rgba(124,58,237,.18);border-radius:14px;box-shadow:0 12px 30px -10px rgba(76,52,170,.3);transition:opacity .3s var(--v-ease),transform .3s var(--v-ease);min-width:140px}
.mock-globe-callout.swap{opacity:0;transform:translateY(8px) scale(.98)}
.mock-globe-callout [data-g="count"]{font-size:12px;font-weight:800;color:#6d28d9}
.globe-dots{position:absolute;left:50%;bottom:2px;transform:translateX(-50%);display:flex;gap:6px;align-items:center}
.globe-dots button{width:7px;height:7px;padding:0;border:0;border-radius:99px;background:rgba(124,58,237,.25);cursor:pointer;transition:width .4s var(--v-ease),background .4s}
.globe-dots button:hover{background:rgba(124,58,237,.5)}
.globe-dots button.on{width:22px;background:linear-gradient(90deg,#7c3aed,#c026d3)}
.mock-globe-note{bottom:auto;top:2px}

/* Charts */
.mock-chart-bar{background:linear-gradient(180deg,#c084fc,#7c3aed)}
.mock-chart-line polyline{stroke:#0ea5e9}
.chart-track i{background:linear-gradient(90deg,#7c3aed,#c084fc)}
.mock-action{transition:transform .25s var(--v-ease),box-shadow .25s var(--v-ease)}
.mock-action:hover{transform:translateY(-3px);box-shadow:0 12px 24px -10px rgba(105,61,191,.35)}

/* Login: night visual + clean form */
.page-login .login-visual{background:radial-gradient(520px 380px at 85% 85%,rgba(192,38,211,.35),transparent 65%),radial-gradient(480px 360px at 10% 0%,rgba(56,189,248,.18),transparent 60%),linear-gradient(150deg,#1d1250,#2a1569 55%,#3a1a7e);color:#fff}
.page-login .login-visual h1,.page-login .login-visual .logo,.page-login .login-visual .logo b{color:#fff}
.page-login .login-visual p,.page-login .login-visual .logo small{color:#d4ccf7}
.page-login .login-visual .eyebrow{color:#c4b5fd}
.page-login .login-benefits span{background:rgba(255,255,255,.09);border-color:rgba(255,255,255,.16);color:#efe9ff}
.page-login .login-visual .mock-globe-callout{background:rgba(20,14,56,.6);border-color:rgba(196,181,253,.25);color:#fff}
.page-login .login-visual .mock-globe-callout small{color:#d4ccf7}
.page-login .login{box-shadow:0 30px 70px -20px rgba(76,52,170,.25)}

/* Navigation progress bar + busy states */
#v12-progress{position:fixed;left:0;top:0;z-index:9999;width:100%;height:3px;transform-origin:0 50%;transform:scaleX(0);opacity:0;pointer-events:none;background:linear-gradient(90deg,#7c3aed,#c026d3,#38bdf8);box-shadow:0 0 12px rgba(168,85,247,.65);transition:opacity .25s}
#v12-progress.run{opacity:1;animation:v12Load 9s cubic-bezier(.08,.75,.1,1) forwards}
@keyframes v12Load{0%{transform:scaleX(0)}8%{transform:scaleX(.32)}35%{transform:scaleX(.68)}100%{transform:scaleX(.95)}}
html.v12-busy,html.v12-busy *{cursor:progress}
.v12-busy-btn{opacity:.72;pointer-events:none}

/* Entrance motion (class added before first paint, or when a prerendered page is shown) */
@keyframes v12Rise{from{opacity:0;transform:translateY(12px)}}
@keyframes v12Fade{from{opacity:0}}
@keyframes v12GrowX{from{transform:scaleX(0)}}
@keyframes v12GrowY{from{transform:scaleY(0)}}
@keyframes v12Pop{from{opacity:0;transform:rotate(-110deg) scale(.82)}}
html.v12-in .mock-kpi,html.v12-in .kpis>.kpi,html.v12-in .buyer-card,html.v12-in .user-card,html.v12-in .bridge .step{animation:v12Rise .55s var(--v-ease) both}
html.v12-in .mock-kpi:nth-child(2),html.v12-in .kpis>.kpi:nth-child(2),html.v12-in .bridge .step:nth-child(2){animation-delay:.05s}
html.v12-in .mock-kpi:nth-child(3),html.v12-in .kpis>.kpi:nth-child(3),html.v12-in .bridge .step:nth-child(3){animation-delay:.1s}
html.v12-in .mock-kpi:nth-child(4),html.v12-in .kpis>.kpi:nth-child(4),html.v12-in .bridge .step:nth-child(4){animation-delay:.15s}
html.v12-in .mock-kpi:nth-child(5),html.v12-in .kpis>.kpi:nth-child(5),html.v12-in .bridge .step:nth-child(5){animation-delay:.2s}
html.v12-in .kpis>.kpi:nth-child(6),html.v12-in .bridge .step:nth-child(n+6){animation-delay:.25s}
html.v12-in .mock-panel,html.v12-in .content>.panel,html.v12-in .analytics-grid>.panel,html.v12-in .grid2>.panel,html.v12-in .grid3>.panel{animation:v12Rise .6s var(--v-ease) .1s both}
html.v12-in .chart-track i,html.v12-in .mock-market-row .fill{transform-origin:0 50%;animation:v12GrowX 1s var(--v-ease) .2s both}
html.v12-in .mock-chart-bar{transform-origin:50% 100%;animation:v12GrowY .7s var(--v-ease) both;animation-delay:calc(.15s + var(--i,0) * 14ms)}
html.v12-in .mock-chart-line{animation:v12Fade .8s ease .55s both}
html.v12-in .mock-donut,html.v12-in .donut{animation:v12Pop .9s var(--v-ease) .15s both}

/* Page-to-page transitions (Chromium View Transitions; others just navigate) */
@view-transition{navigation:auto}
.sidebar{view-transition-name:v12-sidebar}
::view-transition-group(v12-sidebar){animation:none}
::view-transition-old(root){animation:v12VtOut .16s ease both}
::view-transition-new(root){animation:v12VtIn .3s var(--v-ease) both}
html.v12-theme-vt::view-transition-old(root){animation:none}
html.v12-theme-vt::view-transition-new(root){animation:v12Fade .4s ease both}
@keyframes v12VtOut{to{opacity:0}}
@keyframes v12VtIn{from{opacity:0;transform:translateY(10px)}}

/* Dark mode */
html[data-theme="dark"]{--v-bg:#0b0a1f;--v-card:#14122e;--v-line:#262249;--v-soft:#1c1840;--v-ink:#f2efff;--v-muted:#a9a4d0;--v-shadow:0 1px 2px rgba(0,0,0,.3),0 14px 32px rgba(0,0,0,.28);--v-shadow-hi:0 2px 6px rgba(0,0,0,.35),0 22px 44px rgba(76,29,149,.35);--bg:var(--v-bg);--card:var(--v-card);--line:var(--v-line);--ink:var(--v-ink);--muted:var(--v-muted)}
html[data-theme="dark"] body{background:radial-gradient(1000px 540px at 100% -12%,rgba(147,51,234,.22),transparent 62%),radial-gradient(760px 460px at 6% 112%,rgba(56,189,248,.09),transparent 60%),#0b0a1f}
html[data-theme="dark"] .shell{background:transparent}
html[data-theme="dark"] .sidebar{background:linear-gradient(180deg,#140d3a 0%,#0e0a2b 60%,#0a0720 100%);border-right:1px solid rgba(255,255,255,.04)}
html[data-theme="dark"] .sidebar nav a{color:#cbc5f2}
html[data-theme="dark"] .sidebar nav a.active{color:#fff}
html[data-theme="dark"] .sidebar-foot{background:rgba(255,255,255,.05);border-color:rgba(255,255,255,.08)}
html[data-theme="dark"] .appbar{background:rgba(13,11,33,.72);border-bottom-color:rgba(255,255,255,.06)}
html[data-theme="dark"] .panel,html[data-theme="dark"] .mock-panel,html[data-theme="dark"] .user-card{background:var(--v-card);border-color:var(--v-line)}
html[data-theme="dark"] .hero h1,html[data-theme="dark"] .buyer-hero h1{background:linear-gradient(92deg,#fff 30%,#c4b5fd 100%);-webkit-background-clip:text;background-clip:text;color:transparent}
html[data-theme="dark"] table tbody tr:hover,html[data-theme="dark"] .mock-market-row:hover{background:rgba(167,139,250,.08)}
html[data-theme="dark"] .mock-buyers-table th{background:#181538}
html[data-theme="dark"] .mock-kpis .mock-kpi.purple{background:linear-gradient(135deg,#5b21b6,#9333ea)}
html[data-theme="dark"] .mock-kpis .mock-kpi.blue{background:linear-gradient(135deg,#1d4ed8,#0284c7)}
html[data-theme="dark"] .mock-kpis .mock-kpi.green{background:linear-gradient(135deg,#047857,#10b981)}
html[data-theme="dark"] .mock-kpis .mock-kpi.orange{background:linear-gradient(135deg,#c2410c,#d97706)}
html[data-theme="dark"] .mock-kpis .mock-kpi.red{background:linear-gradient(135deg,#be123c,#db2777)}
html[data-theme="dark"] .mock-kpis .mock-kpi .mock-kpi-top span,html[data-theme="dark"] .mock-kpis .mock-kpi .mock-kpi-bottom strong{color:#fff}
html[data-theme="dark"] .mock-market-row.is-active{background:linear-gradient(90deg,rgba(168,85,247,.2),rgba(168,85,247,.03));outline:0}
html[data-theme="dark"] .mock-globe-callout{background:rgba(20,17,48,.78);border-color:rgba(196,181,253,.22)}
html[data-theme="dark"] .mock-globe-callout [data-g="count"]{color:#d8b4fe}
html[data-theme="dark"] .globe-dots button{background:rgba(196,181,253,.25)}
html[data-theme="dark"] .page-login .login{background:#14122e;border-color:#262249}
html[data-theme="dark"] .page-login .loginwrap{background:linear-gradient(145deg,#0b0a1f,#151036)}

@media(max-width:1050px){.sidebar{box-shadow:none}.mock-market-row.is-active{transform:none}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}::view-transition-group(*),::view-transition-old(*),::view-transition-new(*){animation:none!important}#v12-progress.run{animation:none;transform:scaleX(.6)}}
'''

V12_JS = r'''
(function(){
  var d=document,h=d.documentElement;
  var reduced=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* Thin progress bar while the next page loads */
  var bar=null,timer=0;
  function startProgress(){
    if(!d.body)return;
    if(!bar){bar=d.createElement('div');bar.id='v12-progress';bar.setAttribute('aria-hidden','true');d.body.appendChild(bar)}
    bar.classList.remove('run');void bar.offsetWidth;bar.classList.add('run');h.classList.add('v12-busy');
    clearTimeout(timer);timer=setTimeout(stopProgress,15000);
  }
  function stopProgress(){if(bar)bar.classList.remove('run');h.classList.remove('v12-busy');d.querySelectorAll('.v12-busy-btn').forEach(function(b){b.classList.remove('v12-busy-btn')})}
  window.addEventListener('pageshow',stopProgress);
  d.addEventListener('click',function(e){
    if(e.defaultPrevented||e.button!==0||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
    var a=e.target.closest&&e.target.closest('a[href]');if(!a)return;
    if((a.target&&a.target!=='_self')||a.hasAttribute('download'))return;
    var u;try{u=new URL(a.href,location.href)}catch(x){return}
    if(u.origin!==location.origin||/^\/export\//.test(u.pathname))return;
    if(u.pathname===location.pathname&&u.search===location.search&&u.hash)return;
    startProgress();
  });
  d.addEventListener('submit',function(e){
    if(e.defaultPrevented)return;
    var f=e.target,action=(f.getAttribute('action')||'');
    if(/^\/export\//.test(action))return;
    startProgress();
    var btn=e.submitter;if(btn)setTimeout(function(){btn.classList.add('v12-busy-btn')},0);
  });
  d.addEventListener('change',function(e){
    var s=e.target;if(s&&s.matches&&s.matches('.period-switch select'))startProgress();
  });

  /* Smooth light/dark switch */
  var toggle=window.toggleYoussefTheme;
  if(typeof toggle==='function'&&d.startViewTransition&&!reduced){
    window.toggleYoussefTheme=function(){
      if(d.hidden){toggle();return}
      h.classList.add('v12-theme-vt');
      function done(){h.classList.remove('v12-theme-vt')}
      try{var vt=d.startViewTransition(function(){toggle()});vt.ready.catch(function(){});vt.updateCallbackDone.catch(function(){});vt.finished.then(done,done)}
      catch(e){done();toggle()}
    };
  }

  /* Count-up for headline numbers; the final text is restored exactly */
  function countUp(el){
    var txt=el.textContent;if(txt.length>34)return;
    var m=txt.match(/-?\d[\d,]*(?:\.\d+)?/);if(!m)return;
    var raw=m[0],val=parseFloat(raw.replace(/,/g,''));
    if(!isFinite(val)||Math.abs(val)<10)return;
    var dec=(raw.split('.')[1]||'').length,commas=raw.indexOf(',')>-1;
    var pre=txt.slice(0,m.index),post=txt.slice(m.index+raw.length),t0=0,dur=950;
    function fmt(v){var s=Math.abs(v).toFixed(dec);if(commas){var p=s.split('.');p[0]=p[0].replace(/\B(?=(\d{3})+(?!\d))/g,',');s=p.join('.')}return(v<0?'-':'')+s}
    function step(ts){if(!t0)t0=ts;var k=Math.min(1,(ts-t0)/dur),e=1-Math.pow(1-k,3);if(k<1){el.textContent=pre+fmt(val*e)+post;requestAnimationFrame(step)}else el.textContent=txt}
    el.textContent=pre+fmt(0)+post;requestAnimationFrame(step);
  }
  function reveal(){
    if(reduced)return;
    d.querySelectorAll('.mock-kpi-bottom strong,.kpis>.kpi>strong,.payout-pair strong,.mock-donut-center strong').forEach(function(el){if(!el.children.length)countUp(el)});
  }
  function ready(fn){if(d.prerendering){d.addEventListener('prerenderingchange',fn,{once:true})}else fn()}
  if(d.readyState==='loading')d.addEventListener('DOMContentLoaded',function(){ready(reveal)});else ready(reveal);
})();
'''

# Runs inline in <head>: tags the page for entrance motion before first paint,
# or when a prerendered page becomes visible.
V12_HEAD_JS = ("(function(){var h=document.documentElement;function go(){h.classList.add('v12-in')}"
               "if(document.prerendering){document.addEventListener('prerenderingchange',go,{once:true})}else go();"
               # A page-to-page transition the browser skips is harmless: keep it out of the console.
               "addEventListener('pagereveal',function(e){var v=e.viewTransition;if(v){v.ready.catch(function(){});"
               "v.finished.catch(function(){});v.updateCallbackDone.catch(function(){})}})})();")

# Prerender internal pages on hover (Chromium): the click then shows the page
# instantly. Logout and Excel export are never prerendered.
SPECULATION_RULES = ('<script type="speculationrules">{"prerender":[{"where":{"and":['
                     '{"href_matches":"/*"},{"not":{"href_matches":"/logout"}},'
                     '{"not":{"href_matches":"/login"}},{"not":{"href_matches":"/export/*"}}]},'
                     '"eagerness":"moderate"}]}</script>')
