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

/* ===== Dashboard deliveries chart (dchart-) ===== */
.dchart-panel .mock-panel-head{display:flex;align-items:center;justify-content:space-between;gap:10px}
.dchart-panel .mock-panel-head h2{display:flex;align-items:center;gap:8px}
.dchart-tabs{display:inline-flex;padding:3px;border-radius:11px;background:var(--v-soft);border:1px solid var(--v-line)}
.dchart-tabs button{border:0;background:transparent;padding:6px 12px;border-radius:8px;font:inherit;font-size:11.5px;font-weight:750;color:var(--v-muted);cursor:pointer;transition:background .25s var(--v-ease),color .25s,box-shadow .25s}
.dchart-tabs button:hover{color:var(--v-ink)}
.dchart-tabs button.on{background:var(--v-card);color:#6d28d9;box-shadow:0 2px 8px -2px rgba(76,29,149,.25)}
.dchart-kpis{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:8px;margin:4px 0 12px}
.dchart-kpi{display:flex;gap:8px;align-items:flex-start;padding:10px;border-radius:13px;background:var(--v-soft);min-width:0;transition:transform .25s var(--v-ease)}
.dchart-kpi:hover{transform:translateY(-2px)}
.dchart-kpi-icon{display:grid;place-items:center;flex:none;width:26px;height:26px;border-radius:8px;background:var(--v-card);color:#7c3aed;box-shadow:0 1px 3px rgba(76,29,149,.12)}
.dchart-kpi>div{min-width:0}
.dchart-kpi small{display:block;font-size:9.5px;font-weight:800;letter-spacing:.05em;text-transform:uppercase;color:var(--v-muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.dchart-kpi strong{display:block;margin:3px 0 1px;font-size:17px;font-weight:850;color:var(--v-ink);white-space:nowrap;letter-spacing:-.01em}
.dchart-kpi em{display:block;font-style:normal;font-size:10px;color:var(--v-muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.dchart-kpi.up strong{color:#059669}.dchart-kpi.down strong{color:#e11d48}
.dchart-kpi.up .dchart-kpi-icon{color:#059669}.dchart-kpi.down .dchart-kpi-icon{color:#e11d48;transform:scaleY(-1)}
.dchart-kpi.proj .dchart-kpi-icon{color:#0284c7}
.dchart{position:relative;height:230px;margin:0 -4px}
.dchart-svg{display:block;width:100%;height:100%;overflow:visible;touch-action:pan-y}
.dc-grid line{stroke:var(--v-line);stroke-width:1}.dc-grid line.base{stroke:#cbd5e1}
.dc-grid text,.dc-x text{font-size:10.5px;fill:var(--v-muted);font-weight:600;font-variant-numeric:tabular-nums}
.dc-future{fill:rgba(139,92,246,.045);stroke:none}
.dc-future-label{font-size:10px;font-weight:750;fill:var(--v-muted);letter-spacing:.06em;text-transform:uppercase}
.dc-bars path{transition:opacity .2s}
.dc-line{fill:none;stroke:#0ea5e9;stroke-width:2.25;stroke-linecap:round;stroke-linejoin:round}
.dc-line.cumul{stroke:#8b5cf6;stroke-width:2.5}
.dc-end{fill:#0ea5e9;stroke:var(--v-card);stroke-width:2}.dc-end.cumul{fill:#8b5cf6}
.dc-proj{fill:none;stroke:#8b5cf6;stroke-width:2;stroke-dasharray:5 5;opacity:.7}
.dc-proj-end{fill:var(--v-card);stroke:#8b5cf6;stroke-width:2}
.dc-label{font-size:11px;font-weight:800;fill:var(--v-ink);paint-order:stroke;stroke:var(--v-card);stroke-width:4px;stroke-linejoin:round}
.dc-cross{stroke:#8b5cf6;stroke-width:1;stroke-dasharray:3 3;opacity:0;transition:opacity .15s}.dc-cross.on{opacity:.6}
.dc-dot{fill:#0ea5e9;stroke:var(--v-card);stroke-width:2.5;opacity:0;transition:opacity .15s}.dc-dot.cumul{fill:#8b5cf6}.dc-dot.on{opacity:1}
.dc-anim .dc-bars path{transform-box:fill-box;transform-origin:50% 100%;animation:v12GrowY .6s var(--v-ease) both}
.dc-anim .dc-area{animation:v12Fade .8s ease .3s both}
.dc-anim .dc-end,.dc-anim .dc-label,.dc-anim .dc-proj,.dc-anim .dc-proj-end{animation:v12Fade .4s ease 1.05s both}
.dchart-tip{position:absolute;left:0;top:0;z-index:3;min-width:150px;padding:10px 12px;border-radius:12px;background:rgba(22,18,58,.94);color:#fff;font-size:11.5px;pointer-events:none;opacity:0;transition:opacity .15s;box-shadow:0 12px 28px -8px rgba(22,18,58,.45)}
.dchart-tip.on{opacity:1}
.dchart-tip b{display:block;margin-bottom:6px;font-size:12px}
.dchart-tip span{display:flex;align-items:center;gap:7px;margin-top:3px;color:#ddd6fe}
.dchart-tip em{margin-left:auto;padding-left:14px;font-style:normal;font-weight:800;color:#fff;font-variant-numeric:tabular-nums}
.dchart-tip i{width:8px;height:8px;border-radius:2px}.dchart-tip .k-bar{background:#8b5cf6}.dchart-tip .k-line{background:#0ea5e9;height:2px;border-radius:2px}.dchart-tip .k-cum{background:#c4b5fd}
.dchart-tip .fut{color:#c4b5fd}
.dchart-legend{display:flex;flex-wrap:wrap;gap:14px;margin:8px 0 2px;font-size:11.5px;font-weight:650;color:var(--v-muted)}
.dchart-legend span{display:inline-flex;align-items:center;gap:7px}
.dchart-legend i{display:inline-block;width:10px;height:10px;border-radius:3px;background:#8b5cf6}
.dchart-legend .lg-line i{width:16px;height:2.5px;border-radius:2px;background:#0ea5e9}
.dchart-legend .lg-cumul i{width:16px;height:2.5px;border-radius:2px;background:#8b5cf6}
.dchart-legend .lg-proj i{width:16px;height:0;border-top:2px dashed #8b5cf6;background:none;border-radius:0}
.dchart-legend .lg-cumul,.dchart-legend .lg-proj{display:none}
.dchart-panel.view-cumul .lg-bar,.dchart-panel.view-cumul .lg-line{display:none}
.dchart-panel.view-cumul .lg-cumul,.dchart-panel.view-cumul .lg-proj{display:inline-flex}
html[data-theme="dark"] .dc-grid line.base{stroke:#3b3670}
html[data-theme="dark"] .dc-future{fill:rgba(167,139,250,.06)}
html[data-theme="dark"] .dchart-tabs button.on{color:#d8b4fe}
html[data-theme="dark"] .dchart-kpi-icon{color:#c4b5fd}
html[data-theme="dark"] .dchart-kpi.up strong,html[data-theme="dark"] .dchart-kpi.up .dchart-kpi-icon{color:#34d399}
html[data-theme="dark"] .dchart-kpi.down strong,html[data-theme="dark"] .dchart-kpi.down .dchart-kpi-icon{color:#fb7185}
html[data-theme="dark"] .dchart-tip{background:rgba(9,7,28,.96);border:1px solid #2c2760}
.dchart-panel .dchart{height:270px}
.dchart-panel .dchart-kpis{gap:12px}.dchart-panel .dchart-kpi{padding:12px 14px}.dchart-panel .dchart-kpi strong{font-size:20px}
@media(max-width:1000px){.dchart-kpis{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(max-width:600px){.dchart-kpis{grid-template-columns:1fr 1fr}.dchart{height:200px}}

/* ===== Buyer analysis page (bp-) ===== */
.bp{display:flex;flex-direction:column;gap:18px}
.bp .panel{margin:0}
.bp-eyebrow{display:block;font-size:10px;font-weight:800;letter-spacing:.12em;text-transform:uppercase;color:#8b5cf6}
.bp-avatar{display:grid;place-items:center;flex:none;width:64px;height:64px;border-radius:20px;color:#fff;font-weight:850;font-size:22px;letter-spacing:.02em;box-shadow:0 12px 26px -10px rgba(76,29,149,.6),inset 0 1px 0 rgba(255,255,255,.3)}
.bp-avatar.sm{width:46px;height:46px;border-radius:15px;font-size:16px}
.tone-a{background:linear-gradient(135deg,#7c3aed,#c026d3)}.tone-b{background:linear-gradient(135deg,#2563eb,#38bdf8)}.tone-c{background:linear-gradient(135deg,#059669,#34d399)}
.tone-d{background:linear-gradient(135deg,#ea580c,#fbbf24)}.tone-e{background:linear-gradient(135deg,#e11d48,#f472b6)}.tone-f{background:linear-gradient(135deg,#4f46e5,#818cf8)}
.bp-hero{position:relative;overflow:hidden;display:flex;align-items:center;justify-content:space-between;gap:24px;flex-wrap:wrap;padding:26px 28px;border-radius:24px;color:#fff;
 background:radial-gradient(420px 220px at 100% 0%,rgba(236,72,153,.38),transparent 70%),radial-gradient(380px 260px at 0% 120%,rgba(56,189,248,.22),transparent 70%),linear-gradient(120deg,#1e1356 0%,#3b1d8f 55%,#5b21b6 100%);box-shadow:0 24px 48px -24px rgba(59,29,143,.65)}
.bp-hero .bp-avatar{width:72px;height:72px;font-size:25px;border:2px solid rgba(255,255,255,.28)}
.bp-hero .bp-eyebrow{color:#c4b5fd}
.bp-id{display:flex;align-items:center;gap:18px;min-width:0}
.bp-hero h1{margin:4px 0 10px;font-size:clamp(24px,2.4vw,34px);line-height:1.1;color:#fff;background:none;-webkit-text-fill-color:#fff}
.bp-chips{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.bp-chip{display:inline-flex;align-items:center;gap:6px;padding:6px 11px;border-radius:999px;background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.16);font-size:12px;font-weight:600;color:#ede9fe}
.bp-chip b{color:#fff}.bp-chip img{width:16px;height:12px;border-radius:2px;object-fit:cover}.bp-chip svg{opacity:.85}
.bp-status{display:inline-flex;align-items:center;gap:6px;padding:5px 10px;border-radius:999px;font-size:10.5px;font-weight:800;letter-spacing:.06em;background:rgba(16,185,129,.16);color:#059669}
.bp-status:before{content:"";width:6px;height:6px;border-radius:50%;background:currentColor}
.bp-status.former{background:rgba(148,163,184,.2);color:#64748b}
.bp-hero .bp-status{background:rgba(52,211,153,.2);color:#6ee7b7}.bp-hero .bp-status.former{background:rgba(255,255,255,.14);color:#e2e8f0}
.bp-hero .payout-pair{display:flex;gap:12px;margin:0;flex-wrap:wrap}
.bp-hero .payout-pair>div+div{padding-left:16px}
.bp-pay{min-width:210px;padding:14px 16px;border-radius:18px;background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.16);backdrop-filter:blur(6px)}
.bp-hero .bp-pay small{color:#ddd6fe;font-size:10px}
.bp-hero .bp-pay strong{font-size:clamp(20px,1.8vw,26px);margin:6px 0 4px;letter-spacing:-.01em}
.bp-hero .bp-pay strong.positive{color:#6ee7b7}.bp-hero .bp-pay strong.negative{color:#fda4af}
.bp-pay span{display:block;font-size:11px;color:#c7bff0}
.bp-pay.negative{background:linear-gradient(135deg,rgba(244,63,94,.22),rgba(255,255,255,.06));border-color:rgba(253,164,175,.32)}
.bp-pay.positive{background:linear-gradient(135deg,rgba(16,185,129,.2),rgba(255,255,255,.06));border-color:rgba(110,231,183,.3)}
.bp-alert{display:flex;align-items:center;gap:14px;padding:14px 18px;border-radius:16px;background:linear-gradient(90deg,#fff1f2,#fff);border:1px solid #fecdd3;color:#9f1239}
.bp-alert svg{flex:none;color:#e11d48}.bp-alert b{display:block;font-size:13px}.bp-alert span{font-size:12px;color:#be123c}
.bp-stats{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:14px}
.bp-stat{display:flex;gap:12px;align-items:flex-start;padding:16px;border-radius:18px;background:var(--v-card);border:1px solid var(--v-line);box-shadow:var(--v-shadow);transition:transform .28s var(--v-ease),box-shadow .28s var(--v-ease);min-width:0}
.bp-stat:hover{transform:translateY(-3px);box-shadow:var(--v-shadow-hi)}
.bp-stat-icon{display:grid;place-items:center;flex:none;width:38px;height:38px;border-radius:12px;color:#fff}
.bp-stat.tone-violet .bp-stat-icon{background:linear-gradient(135deg,#7c3aed,#a855f7)}.bp-stat.tone-green .bp-stat-icon{background:linear-gradient(135deg,#059669,#34d399)}
.bp-stat.tone-amber .bp-stat-icon{background:linear-gradient(135deg,#ea580c,#fbbf24)}.bp-stat.tone-blue .bp-stat-icon{background:linear-gradient(135deg,#2563eb,#38bdf8)}
.bp-stat.tone-teal .bp-stat-icon{background:linear-gradient(135deg,#0d9488,#2dd4bf)}
.bp-stat.tone-violet,.bp-stat.tone-green,.bp-stat.tone-amber,.bp-stat.tone-blue,.bp-stat.tone-teal{background:var(--v-card)}
.bp-stat>div{min-width:0}
.bp-stat>div>span{display:block;font-size:10.5px;font-weight:750;letter-spacing:.06em;text-transform:uppercase;color:var(--v-muted)}
.bp-stat strong{display:block;margin:5px 0 3px;font-size:clamp(17px,1.35vw,21px);font-weight:820;color:var(--v-ink);white-space:nowrap;letter-spacing:-.01em}
.bp-stat strong.positive{color:#059669}.bp-stat strong.negative{color:#e11d48}
.bp-stat small{display:block;font-size:11px;color:var(--v-muted);line-height:1.35}
.bp-grid{display:grid;gap:18px}.bp-grid.two{grid-template-columns:minmax(0,1.25fr) minmax(0,1fr)}.bp-grid.wide{grid-template-columns:minmax(0,1.6fr) minmax(0,1fr)}
.bp-head{display:flex;align-items:flex-start;justify-content:space-between;gap:12px;margin-bottom:16px}
.bp-head h2{margin:3px 0 0;font-size:17px;color:var(--v-ink)}
.bp-pill{display:inline-flex;align-items:center;padding:5px 10px;border-radius:999px;background:var(--v-soft);color:#6d28d9;font-size:11px;font-weight:700;white-space:nowrap}
.bp-pill.risk,.bp-pill.warn{background:#fff1f2;color:#e11d48}.bp-pill.good{background:#ecfdf5;color:#059669}
.bp-bridge{display:flex;flex-direction:column;gap:4px}
.bp-step{display:grid;grid-template-columns:minmax(150px,1.1fr) minmax(0,1fr) auto;align-items:center;gap:14px;padding:9px 12px;border-radius:12px;font-size:13px}
.bp-step-label{color:var(--v-ink);font-weight:600}
.bp-step strong{font-variant-numeric:tabular-nums;font-size:13.5px;text-align:right;min-width:96px;color:var(--v-ink)}
.bp-step-bar{height:8px;border-radius:99px;background:var(--v-soft);overflow:hidden}
.bp-step-bar i{display:block;height:100%;border-radius:inherit;background:linear-gradient(90deg,#a78bfa,#7c3aed)}
.bp-step.minus .bp-step-bar i{background:linear-gradient(90deg,#fda4af,#e11d48)}.bp-step.minus strong{color:#e11d48}
.bp-step.plus .bp-step-bar i{background:linear-gradient(90deg,#6ee7b7,#059669)}.bp-step.plus strong{color:#059669}
.bp-step.total{background:var(--v-soft);margin:4px 0;padding:12px}
.bp-step.total .bp-step-label{font-weight:800}.bp-step.total strong{font-size:15px;font-weight:850}
.bp-step.total.positive strong{color:#059669}.bp-step.total.negative strong{color:#e11d48}
.bp-step.total.negative .bp-step-bar i{background:linear-gradient(90deg,#fb7185,#be123c)}.bp-step.total.positive .bp-step-bar i{background:linear-gradient(90deg,#34d399,#047857)}
.bp-step.note{opacity:.8}.bp-step.note .bp-step-bar i{background:linear-gradient(90deg,#cbd5e1,#94a3b8)}
.bp-insights{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:10px}
.bp-insights li{display:flex;gap:12px;align-items:flex-start;padding:12px 14px;border-radius:14px;background:var(--v-soft);border:1px solid transparent}
.bp-insights li>span{display:grid;place-items:center;flex:none;width:28px;height:28px;border-radius:9px;background:#ede9fe;color:#7c3aed}
.bp-insights p{margin:0;font-size:12.5px;line-height:1.5;color:var(--v-ink)}
.bp-insights li.good>span{background:#d1fae5;color:#059669}.bp-insights li.bad{background:#fff1f2;border-color:#fecdd3}.bp-insights li.bad>span{background:#ffe4e6;color:#e11d48}
.bp-insights li.warn>span{background:#fef3c7;color:#d97706}
.bp-markets{display:flex;flex-direction:column}
.bp-market{display:grid;grid-template-columns:34px minmax(0,1fr) 70px 120px 120px;align-items:center;gap:14px;padding:11px 6px;border-bottom:1px solid var(--v-line);border-radius:10px;transition:background .2s}
.bp-market:last-child{border-bottom:0}.bp-market:hover{background:var(--v-soft)}
.bp-flag{display:grid;place-items:center;width:34px;height:34px;border-radius:10px;background:var(--v-soft);overflow:hidden}
.bp-flag img{width:22px;height:16px;object-fit:cover;border-radius:3px}
.bp-market-top{display:flex;align-items:baseline;gap:8px;margin-bottom:7px}.bp-market-top b{font-size:13px;color:var(--v-ink)}
.bp-market-top small{font-size:10px;font-weight:700;letter-spacing:.06em;color:var(--v-muted)}
.bp-market-bar{height:6px;border-radius:99px;background:var(--v-soft);overflow:hidden}.bp-market-bar i{display:block;height:100%;border-radius:inherit;background:linear-gradient(90deg,#7c3aed,#c084fc)}
.bp-market-num{text-align:right}.bp-market-num b{display:block;font-size:13.5px;font-variant-numeric:tabular-nums;color:var(--v-ink)}
.bp-market-num small{font-size:10px;color:var(--v-muted)}
.bp-market-num b.positive{color:#059669}.bp-market-num b.negative{color:#e11d48}
.bp-empty{color:var(--v-muted);font-size:13px}
.bp-donut-wrap{display:grid;place-items:center;padding:4px 0 16px}
.bp-donut{position:relative;width:170px;height:170px;border-radius:50%;display:grid;place-items:center;box-shadow:0 14px 30px -16px rgba(76,29,149,.5)}
.bp-donut>div{width:122px;height:122px;border-radius:50%;background:var(--v-card);display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}
.bp-donut small{font-size:10px;color:var(--v-muted);font-weight:650}.bp-donut strong{font-size:18px;color:var(--v-ink);margin:2px 0}
.bp-kvs{display:flex;flex-direction:column}
.bp-kv{display:flex;justify-content:space-between;gap:12px;padding:9px 2px;border-bottom:1px dashed var(--v-line);font-size:12.5px;color:var(--v-muted)}
.bp-kv:last-child{border-bottom:0}.bp-kv b{color:var(--v-ink);font-variant-numeric:tabular-nums;font-weight:700}
.bp-kv.strong{color:var(--v-ink);font-weight:750;background:var(--v-soft);border-radius:10px;padding:10px 10px;margin:4px 0;border-bottom:0}
.bp-kv.strong b{font-weight:850}
.bp-kv.dot-a span:before,.bp-kv.dot-b span:before,.bp-kv.dot-c span:before{content:"";display:inline-block;width:8px;height:8px;border-radius:3px;margin-right:8px;background:#7c3aed}
.bp-kv.dot-b span:before{background:#10b981}.bp-kv.dot-c span:before{background:#f59e0b}
.bp-kv .positive{color:#059669}.bp-kv .negative{color:#e11d48}
.bp-kv.gap-warn b{color:#e11d48}.bp-kv.gap-good b{color:#059669}
.bp-hist{display:flex;align-items:flex-end;gap:8px;height:120px;padding:6px 4px 0;margin-bottom:14px;overflow-x:auto}
.bp-hbar{flex:1 0 42px;max-width:72px;height:100%;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;gap:6px;text-decoration:none}
.bp-hbar i{display:block;width:100%;border-radius:9px 9px 4px 4px;background:linear-gradient(180deg,#34d399,#059669);opacity:.75;transition:opacity .2s,transform .2s var(--v-ease);transform-origin:50% 100%}
.bp-hbar.negative i{background:linear-gradient(180deg,#fb7185,#e11d48)}
.bp-hbar:hover i,.bp-hbar.on i{opacity:1}.bp-hbar.on i{box-shadow:0 0 0 3px rgba(124,58,237,.25)}
.bp-hbar small{font-size:10px;color:var(--v-muted);white-space:nowrap}.bp-hbar.on small{color:#7c3aed;font-weight:800}

/* ===== Historical credits page (oc-) ===== */
.oc-stats{grid-template-columns:repeat(3,minmax(0,1fr));margin-bottom:18px}
.oc-form-panel{margin-bottom:18px}
.oc-form{display:grid;grid-template-columns:1.3fr 1fr 1fr 1fr;gap:12px 14px;align-items:end}
.oc-form .field{margin:0}.oc-form .field.wide{grid-column:1/4}
.oc-form label{display:block;margin-bottom:6px;font-size:11px;font-weight:750;color:var(--v-muted)}
.oc-form input,.oc-form select{width:100%}
.oc-form .btn{height:42px;display:inline-flex;align-items:center;justify-content:center;gap:6px}
.oc-search{margin:0 0 12px}.oc-search input{width:100%;max-width:360px}
.oc-list{display:flex;flex-direction:column;gap:14px}
.oc-card{margin:0}
.oc-card-head{display:flex;align-items:center;gap:12px;margin-bottom:12px}
.oc-card-head>div:nth-child(2){flex:1;min-width:0}
.oc-card-head h3{margin:0;font-size:15px;color:var(--v-ink)}.oc-card-head small{font-size:11px;color:var(--v-muted)}
.oc-total{text-align:right;padding:8px 14px;border-radius:12px;background:#fff7ed;border:1px solid #fed7aa}
.oc-total small{display:block;font-size:9.5px;font-weight:800;text-transform:uppercase;letter-spacing:.05em;color:#c2410c}
.oc-total strong{font-size:17px;color:#c2410c}
.oc-card-head .mb-btn{display:inline-flex;align-items:center;text-decoration:none}
.oc-card form{margin:0}
html[data-theme="dark"] .oc-total{background:rgba(234,88,12,.12);border-color:rgba(251,146,60,.3)}
html[data-theme="dark"] .oc-total small,html[data-theme="dark"] .oc-total strong{color:#fdba74}
html.v12-in .oc-card{animation:v12Rise .55s var(--v-ease) both}
@media(max-width:1100px){.oc-form{grid-template-columns:1fr 1fr}.oc-form .field.wide{grid-column:1/-1}.oc-stats{grid-template-columns:1fr}}

/* ===== Media Buyers cards (mb-) ===== */
.mb-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:16px}
.mb-card{position:relative;display:flex;flex-direction:column;border-radius:20px;background:var(--v-card);border:1px solid var(--v-line);box-shadow:var(--v-shadow);overflow:hidden;transition:transform .3s var(--v-ease),box-shadow .3s var(--v-ease),border-color .3s}
.mb-card:before{content:"";position:absolute;left:0;right:0;top:0;height:4px;background:linear-gradient(90deg,#7c3aed,#c026d3,#38bdf8)}
.mb-card.at-risk:before{background:linear-gradient(90deg,#e11d48,#f472b6)}.mb-card.former:before{background:#cbd5e1}
.mb-card:hover{transform:translateY(-4px);box-shadow:var(--v-shadow-hi);border-color:#ddd6fe}
.mb-card.former{opacity:.82}
.mb-main{display:flex;flex-direction:column;gap:14px;padding:20px 18px 14px;color:inherit;text-decoration:none;flex:1}
.mb-top{display:flex;align-items:center;gap:12px}
.mb-name{min-width:0;flex:1}.mb-name h3{margin:0 0 5px;font-size:15px;color:var(--v-ink);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.mb-name .bp-status{font-size:9.5px;padding:3px 8px}
.mb-go{display:grid;place-items:center;width:32px;height:32px;border-radius:10px;background:var(--v-soft);color:#7c3aed;transition:transform .25s var(--v-ease),background .25s,color .25s}
.mb-card:hover .mb-go{transform:translateX(3px);background:linear-gradient(135deg,#7c3aed,#c026d3);color:#fff}
.mb-risk{display:inline-flex;align-items:center;gap:5px;align-self:flex-start;padding:4px 9px;border-radius:999px;background:#fff1f2;color:#e11d48;font-size:11px;font-weight:750}
.mb-hero{display:flex;align-items:flex-end;justify-content:space-between;gap:10px;padding:14px;border-radius:14px;background:var(--v-soft)}
.mb-hero small{display:block;font-size:10px;font-weight:750;letter-spacing:.06em;text-transform:uppercase;color:var(--v-muted)}
.mb-hero strong{display:block;margin-top:4px;font-size:20px;font-weight:850;letter-spacing:-.01em}
.mb-hero strong.positive{color:#059669}.mb-hero strong.negative{color:#e11d48}
.mb-dlv{text-align:right}.mb-dlv b{display:block;font-size:18px;color:var(--v-ink)}
.mb-pay{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.mb-pay>div{padding:10px 12px;border-radius:12px;border:1px solid var(--v-line)}
.mb-pay small{display:block;font-size:10px;font-weight:700;color:var(--v-muted);text-transform:uppercase;letter-spacing:.05em}
.mb-pay b{display:block;margin-top:3px;font-size:14px;font-variant-numeric:tabular-nums}
.mb-pay b.positive{color:#059669}.mb-pay b.negative{color:#e11d48}
.mb-foot{display:flex;justify-content:space-between;font-size:12px;color:var(--v-muted)}.mb-foot b{color:var(--v-ink)}
.mb-action{display:flex;gap:8px;padding:12px 18px 16px;border-top:1px solid var(--v-line);margin:0}
.mb-action input{flex:1;min-width:0;height:34px;padding:0 10px;font-size:12px;border-radius:10px}
.mb-btn{height:34px;padding:0 14px;border-radius:10px;border:1px solid var(--v-line);background:var(--v-card);color:var(--v-ink);font-weight:700;font-size:12px;cursor:pointer;transition:background .2s,color .2s,border-color .2s}
.mb-btn:hover{background:var(--v-soft)}
.mb-btn.danger{color:#e11d48;border-color:#fecdd3;background:#fff1f2}.mb-btn.danger:hover{background:#e11d48;color:#fff;border-color:#e11d48}

html.v12-in .bp-hero{animation:v12Rise .55s var(--v-ease) both}
html.v12-in .bp-stat,html.v12-in .mb-card{animation:v12Rise .55s var(--v-ease) both}
html.v12-in .bp-stat:nth-child(2),html.v12-in .mb-card:nth-child(2){animation-delay:.05s}
html.v12-in .bp-stat:nth-child(3),html.v12-in .mb-card:nth-child(3){animation-delay:.1s}
html.v12-in .bp-stat:nth-child(4),html.v12-in .mb-card:nth-child(4){animation-delay:.15s}
html.v12-in .bp-stat:nth-child(5),html.v12-in .mb-card:nth-child(n+5){animation-delay:.2s}
html.v12-in .bp>.panel,html.v12-in .bp-grid>.panel{animation:v12Rise .6s var(--v-ease) .12s both}
html.v12-in .bp-step-bar i,html.v12-in .bp-market-bar i{transform-origin:0 50%;animation:v12GrowX .9s var(--v-ease) .25s both}
html.v12-in .bp-hbar i{animation:v12GrowY .8s var(--v-ease) .25s both}
html.v12-in .bp-donut{animation:v12Pop .9s var(--v-ease) .15s both}

html[data-theme="dark"] .bp-hero{background:radial-gradient(420px 220px at 100% 0%,rgba(236,72,153,.28),transparent 70%),linear-gradient(120deg,#170f45 0%,#2c1670 60%,#4c1d95 100%)}
html[data-theme="dark"] .bp-alert{background:linear-gradient(90deg,rgba(225,29,72,.16),rgba(225,29,72,.04));border-color:rgba(251,113,133,.3);color:#fecdd3}
html[data-theme="dark"] .bp-alert span{color:#fda4af}
html[data-theme="dark"] .bp-pill{background:rgba(167,139,250,.14);color:#d8b4fe}
html[data-theme="dark"] .bp-pill.risk,html[data-theme="dark"] .bp-pill.warn,html[data-theme="dark"] .mb-risk{background:rgba(225,29,72,.16);color:#fda4af}
html[data-theme="dark"] .bp-pill.good{background:rgba(16,185,129,.15);color:#6ee7b7}
html[data-theme="dark"] .bp-status{background:rgba(16,185,129,.16);color:#6ee7b7}
html[data-theme="dark"] .bp-insights li.bad{background:rgba(225,29,72,.1);border-color:rgba(251,113,133,.25)}
html[data-theme="dark"] .bp-insights li>span{background:rgba(167,139,250,.18);color:#c4b5fd}
html[data-theme="dark"] .bp-insights li.good>span{background:rgba(16,185,129,.18);color:#6ee7b7}
html[data-theme="dark"] .bp-insights li.bad>span{background:rgba(225,29,72,.2);color:#fda4af}
html[data-theme="dark"] .bp-insights li.warn>span{background:rgba(245,158,11,.18);color:#fcd34d}
html[data-theme="dark"] .bp-stat strong.positive,html[data-theme="dark"] .bp-market-num b.positive,html[data-theme="dark"] .bp-kv .positive,html[data-theme="dark"] .mb-hero strong.positive,html[data-theme="dark"] .mb-pay b.positive,html[data-theme="dark"] .bp-step.plus strong,html[data-theme="dark"] .bp-step.total.positive strong{color:#34d399}
html[data-theme="dark"] .bp-stat strong.negative,html[data-theme="dark"] .bp-market-num b.negative,html[data-theme="dark"] .bp-kv .negative,html[data-theme="dark"] .mb-hero strong.negative,html[data-theme="dark"] .mb-pay b.negative,html[data-theme="dark"] .bp-step.minus strong,html[data-theme="dark"] .bp-step.total.negative strong{color:#fb7185}
html[data-theme="dark"] .mb-card:hover{border-color:#4c1d95}
html[data-theme="dark"] .mb-btn.danger{background:rgba(225,29,72,.12);border-color:rgba(251,113,133,.3);color:#fda4af}
html[data-theme="dark"] .mb-btn.danger:hover{background:#e11d48;color:#fff}

@media(max-width:1350px){.bp-stats{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(max-width:1100px){.bp-grid.two,.bp-grid.wide{grid-template-columns:1fr}.bp-market{grid-template-columns:34px minmax(0,1fr) 60px 100px}.bp-market-num:nth-of-type(2){display:none}}
@media(max-width:700px){.bp-stats{grid-template-columns:1fr 1fr}.bp-hero{padding:20px}.bp-pay{min-width:0;flex:1}.bp-step{grid-template-columns:1fr auto}.bp-step-bar{display:none}.bp-market{grid-template-columns:30px minmax(0,1fr) 90px}.bp-market-num{display:none}.bp-market-num:last-child{display:block}}

@media(max-width:1050px){.sidebar{box-shadow:none}.mock-market-row.is-active{transform:none}}

/* ---------- Phone & tablet ---------- */
.m-tabbar,.m-scrim,.m-close,.m-menu-btn{display:none}
.bp-grid>*,.mock-grid>*,.grid>*,.panel,.mock-panel{min-width:0}
@media(max-width:1100px){.bp-grid.two,.bp-grid.wide{grid-template-columns:minmax(0,1fr)}}
@media(hover:none){.kpi:hover,.buyer-card:hover,.user-card:hover,.mb-card:hover,.mock-action:hover,.sidebar nav a:hover{transform:none}}

/* Sidebar becomes a slide-in drawer */
@media(max-width:1050px){
 .shell{display:block!important;min-height:100vh}
 .sidebar{position:fixed!important;top:0!important;left:0;bottom:0;height:100%!important;width:min(86vw,320px)!important;z-index:90;padding:16px 12px calc(16px + env(safe-area-inset-bottom))!important;overflow-y:auto;overscroll-behavior:contain;border-radius:0 22px 22px 0;transform:translateX(-105%);visibility:hidden;transition:transform .32s var(--v-ease),visibility 0s linear .32s;box-shadow:none!important}
 html.m-nav-open .sidebar{transform:none;visibility:visible;transition:transform .32s var(--v-ease);box-shadow:24px 0 60px rgba(10,6,40,.45)!important}
 .sidebar .logo{padding-right:48px}
 .sidebar nav{display:block!important;overflow:visible!important}
 .sidebar nav a{white-space:normal!important;min-height:44px}
 .sidebar .nav-heading{display:block!important}
 .m-close{display:grid;place-items:center;position:absolute;top:16px;right:12px;width:40px;height:40px;border-radius:12px;border:0;background:rgba(255,255,255,.09);color:#fff;cursor:pointer;z-index:2}
 .m-scrim{display:block;position:fixed;top:0;left:0;bottom:0;width:100%;z-index:85;background:rgba(12,8,40,.5);opacity:0;pointer-events:none;transition:opacity .28s ease;-webkit-tap-highlight-color:transparent}
 html.m-nav-open .m-scrim{opacity:1;pointer-events:auto}
 html.m-nav-open,html.m-nav-open body{overflow:hidden}
 .appbar{gap:10px 12px!important}
 .appbar-title{flex:1 1 220px;min-width:0}
 .appbar-title strong{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
 .appbar-actions{margin-left:auto}
 .m-menu-btn{display:inline-grid;place-items:center;flex:0 0 auto;width:42px;height:42px;padding:0;border-radius:12px;border:1px solid var(--v-line);background:var(--v-card);color:var(--v-ink);cursor:pointer;box-shadow:0 1px 2px rgba(22,18,58,.04)}
}

/* Phones */
@media(max-width:760px){
 body{padding-bottom:calc(78px + env(safe-area-inset-bottom))}
 .content{padding:14px 12px 22px!important}
 .m-tabbar{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(0,1fr);position:fixed;left:10px;width:calc(100% - 20px);bottom:calc(8px + env(safe-area-inset-bottom));z-index:60;height:62px;padding:6px;gap:2px;border-radius:20px;background:rgba(255,255,255,.88);-webkit-backdrop-filter:saturate(1.6) blur(16px);backdrop-filter:saturate(1.6) blur(16px);border:1px solid var(--v-line);box-shadow:0 12px 32px -8px rgba(40,24,110,.3)}
 .m-tabbar a,.m-tabbar button{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;min-width:0;border:0;background:none;border-radius:14px;color:var(--v-muted);font:inherit;font-size:10.5px;font-weight:750;line-height:1;text-decoration:none;white-space:nowrap;cursor:pointer;-webkit-tap-highlight-color:transparent;transition:background .2s,color .2s}
 .m-tabbar a.active{color:#7c3aed;background:var(--v-soft)}
 .m-tabbar a:active,.m-tabbar button:active{background:var(--v-soft)}
 .m-tab-ico{position:relative;display:grid;place-items:center}
 .m-tab-ico b{position:absolute;top:-6px;left:13px;min-width:17px;height:17px;padding:0 4px;border-radius:9px;background:#f43f5e;color:#fff;font-size:9.5px;font-weight:800;line-height:17px;text-align:center;box-shadow:0 0 0 2px var(--v-card)}

 /* App bar: one compact row that scrolls away */
 .appbar{position:relative!important;top:auto!important;height:auto!important;min-height:0!important;padding:10px 12px!important;gap:10px!important;flex-wrap:nowrap!important;align-items:center!important}
 .appbar .eyebrow,.appbar .role-chip,.appbar .live-dot,.appbar .theme-label,.appbar .admin-chip,.appbar .period-switch small{display:none!important}
 .appbar-title{flex:1 1 auto;min-width:0}
 .appbar-title strong{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-size:16px}
 .appbar-actions{flex-wrap:nowrap!important;gap:8px!important;margin-left:auto;flex:0 0 auto}
 .appbar .theme-toggle{width:42px;height:42px;min-width:42px;padding:0!important;justify-content:center}
 .appbar .period-switch{height:42px;padding:0 10px}
 .appbar .period-switch select{min-width:0!important;max-width:112px}
 .page-dashboard .appbar{flex-wrap:wrap!important;padding:12px!important}
 .page-dashboard .mock-head-greeting{flex:1 1 0;min-width:0;width:auto!important}
 .page-dashboard .mock-head-greeting strong{font-size:19px!important}
 .page-dashboard .mock-head-greeting>span{display:block;font-size:11.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
 .page-dashboard .appbar-actions{width:100%;display:grid!important;grid-template-columns:minmax(0,1fr) minmax(0,1fr) 44px 44px;gap:8px!important;margin:0}
 .page-dashboard .mock-market-select{grid-column:2/5}
 .page-dashboard .mock-market-select .globe-icon{display:none}
 .page-dashboard .appbar-actions>form{grid-column:1/3}
 .page-dashboard .mock-notifications,.page-dashboard .appbar .theme-toggle{width:44px;height:44px}
 .page-dashboard .appbar-actions>*{min-width:0}
 .page-dashboard .appbar-actions .period-switch,.page-dashboard .mock-market-select{width:100%;height:42px}
 .page-dashboard .appbar-actions .period-switch select{max-width:none;width:100%}
 .page-dashboard .mock-market-select select{min-width:0;width:100%}
 .page-dashboard .mock-sync{width:100%;height:44px;justify-content:center}
 .page-dashboard .mock-notifications{display:grid;place-items:center}

 /* Buyer page: numbers fit their cards */
 .bp-hero{padding:18px!important;gap:16px!important;border-radius:20px}
 .bp-hero .payout-pair{width:100%;display:grid!important;grid-template-columns:1fr 1fr;gap:10px}
 .bp-hero .payout-pair>div+div{padding-left:14px}
 .bp-hero .bp-pay strong{font-size:18px!important;white-space:nowrap}
 .bp-stats{gap:10px!important}
 .bp-stat{flex-direction:column;gap:8px;padding:13px}
 .bp-stat strong{font-size:17px;white-space:normal;overflow-wrap:anywhere}

 /* Historical credits: one field per row, header wraps */
 .oc-form{grid-template-columns:1fr!important}
 .oc-form .field.wide{grid-column:auto!important}
 .oc-form .btn{width:100%;height:46px}
 .oc-form-panel .bp-head,.oc-form-panel .panel-head{flex-wrap:wrap;gap:8px}
 .oc-card-head{flex-wrap:wrap}
 .oc-card-head>div:nth-child(2){flex:1 1 140px}
 .oc-total{order:3;flex:1 1 auto;text-align:left;display:flex;align-items:baseline;justify-content:space-between;gap:10px}
 .oc-card-head .mb-btn{order:4;flex:0 0 auto;min-height:40px}
 .oc-search input{max-width:none}

 /* No zoom-on-focus on iPhone; comfortable tap targets */
 input:not([type=checkbox]):not([type=radio]):not([type=hidden]):not([type=range]),select,textarea{font-size:16px!important}
 .btn{min-height:40px}

 /* Read-only tables become one card per row */
 table.m-stack{min-width:0!important;width:100%!important;border-collapse:separate!important;border-spacing:0}
 table.m-stack thead{display:none}
 table.m-stack tbody,table.m-stack tfoot{display:block}
 table.m-stack tr{display:block;border:1px solid var(--v-line);border-radius:14px;padding:4px 12px;margin:0 0 10px;background:var(--v-card);box-shadow:0 1px 2px rgba(22,18,58,.04)}
 table.m-stack tbody tr:hover{background:var(--v-card)}
 table.m-stack td{display:flex;justify-content:space-between;align-items:center;gap:14px;padding:8px 0!important;border:0!important;border-bottom:1px dashed var(--v-line)!important;text-align:right!important;white-space:normal!important;min-width:0;max-width:none!important;overflow-wrap:anywhere}
 table.m-stack td:last-child{border-bottom:0!important}
 table.m-stack td::before{content:attr(data-label);flex:0 0 auto;max-width:46%;text-align:left;color:var(--v-muted);font-size:10.5px;font-weight:750;text-transform:uppercase;letter-spacing:.05em}
 table.m-stack td[data-label=""]::before{display:none}
 table.m-stack td.m-first{justify-content:flex-start;text-align:left!important;font-weight:800;font-size:14.5px;border-bottom:1px solid var(--v-line)!important;padding:10px 0!important}
 table.m-stack td.m-first::before{display:none}
 table.m-stack td[colspan]{display:block;text-align:center!important}
 table.m-stack td[colspan]::before,table.m-stack tr>td:only-child::before{display:none}
 .table-wrap:has(>table.m-stack){overflow:visible;border:0;box-shadow:none;background:none;padding:0}

 /* Wide or editable tables scroll sideways, with the first column pinned */
 .table-wrap{-webkit-overflow-scrolling:touch;overscroll-behavior-x:contain}
 .table-wrap>table:not(.m-stack) td.m-key{position:sticky;left:0;z-index:1;background:var(--v-card);box-shadow:1px 0 0 var(--v-line);max-width:42vw}
 .table-wrap>table:not(.m-stack) th.m-key{position:sticky;left:0;z-index:2;background:var(--v-card)}
 table.m-stack tr.m-head{display:none}
 table.m-stack td select,table.m-stack td input:not([type=checkbox]):not([type=radio]){max-width:62%;min-width:0}
 table.m-stack td form{display:flex;flex-wrap:wrap;gap:8px;justify-content:flex-end;max-width:100%}
}
html[data-theme="dark"] .m-tabbar{background:rgba(20,18,46,.9);border-color:rgba(255,255,255,.08);box-shadow:0 12px 32px -8px rgba(0,0,0,.6)}
html[data-theme="dark"] .m-tabbar a.active{color:#c4b5fd}
html[data-theme="dark"] .m-menu-btn{background:var(--v-card);border-color:var(--v-line);color:var(--v-ink)}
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
    d.querySelectorAll('.mock-kpi-bottom strong,.kpis>.kpi>strong,.payout-pair strong,.mock-donut-center strong,.bp-stat strong,.mb-hero strong,.bp-donut strong,.dchart-kpi strong').forEach(function(el){if(!el.children.length)countUp(el)});
  }
  function ready(fn){if(d.prerendering){d.addEventListener('prerenderingchange',fn,{once:true})}else fn()}
  if(d.readyState==='loading')d.addEventListener('DOMContentLoaded',function(){ready(reveal)});else ready(reveal);

  /* Daily deliveries chart: bars + 7-day average, or cumulative with projection.
     Drawn at real pixel size (crisp at any width); one y-axis; hover tooltip. */
  var NS='http://www.w3.org/2000/svg';
  function el(t,a,p){var e=d.createElementNS(NS,t);for(var k in a)e.setAttribute(k,a[k]);if(p)p.appendChild(e);return e}
  function niceStep(v){if(v<=0)return 1;var e=Math.pow(10,Math.floor(Math.log10(v))),f=v/e;return (f<=1?1:f<=2?2:f<=2.5?2.5:f<=5?5:10)*e}
  function fmtN(v){return Math.round(v).toLocaleString('en-US')}
  function fmtAxis(v){return v>=1000?(Math.round(v/100)/10)+'k':String(Math.round(v))}
  function barPath(x,y,w,h,r){r=Math.min(r,h,w/2);return 'M'+x+' '+(y+h)+'V'+(y+r)+'Q'+x+' '+y+' '+(x+r)+' '+y+'H'+(x+w-r)+'Q'+(x+w)+' '+y+' '+(x+w)+' '+(y+r)+'V'+(y+h)+'Z'}
  function monotone(p){
    var n=p.length;if(n<2)return n?'M'+p[0][0]+' '+p[0][1]:'';
    var dx=[],m=[],t=[];
    for(var i=0;i<n-1;i++){dx[i]=p[i+1][0]-p[i][0];m[i]=(p[i+1][1]-p[i][1])/dx[i]}
    t[0]=m[0];t[n-1]=m[n-2];
    for(i=1;i<n-1;i++)t[i]=(m[i-1]*m[i]<=0)?0:3*(dx[i-1]+dx[i])/((2*dx[i]+dx[i-1])/m[i-1]+(dx[i]+2*dx[i-1])/m[i]);
    var s='M'+p[0][0]+' '+p[0][1];
    for(i=0;i<n-1;i++){var h=dx[i]/3;s+='C'+(p[i][0]+h)+' '+(p[i][1]+t[i]*h)+' '+(p[i+1][0]-h)+' '+(p[i+1][1]-t[i+1]*h)+' '+p[i+1][0]+' '+p[i+1][1]}
    return s;
  }
  function deliveryChart(root){
    var src=d.getElementById(root.getAttribute('data-src'));if(!src)return;
    var D;try{D=JSON.parse(src.textContent)}catch(e){return}
    var svg=root.querySelector('svg'),tip=root.querySelector('.dchart-tip'),panel=root.closest('.dchart-panel')||root.parentNode;
    var n=D.days,last=D.last,c=D.counts,view='daily',first=true,geo=null;
    var avg=c.map(function(_,i){var s=0,k=0;for(var j=Math.max(0,i-6);j<=i;j++){s+=c[j];k++}return s/k});
    var cum=[],run=0;c.forEach(function(v,i){run+=v;cum[i]=run});
    var proj=last<n&&last?cum[last-1]/last*n:null;
    function draw(anim){
      var W=Math.max(280,Math.round(root.clientWidth)),H=Math.max(200,Math.round(root.clientHeight));
      svg.setAttribute('viewBox','0 0 '+W+' '+H);svg.setAttribute('width',W);svg.setAttribute('height',H);
      while(svg.firstChild)svg.removeChild(svg.firstChild);
      svg.setAttribute('class','dchart-svg'+(anim&&!reduced?' dc-anim':''));
      var L=38,R=10,T=14,B=26,iw=W-L-R,ih=H-T-B;
      var top=view==='daily'?Math.max.apply(null,c.concat(avg)):Math.max(cum[last-1]||0,proj||0);
      var step=niceStep(top*1.08/4)||1,ymax=Math.max(step,Math.ceil(top*1.08/step)*step);
      var X=function(i){return L+iw*(i+.5)/n},Y=function(v){return T+ih*(1-v/ymax)},slot=iw/n;
      geo={L:L,iw:iw,n:n,X:X,Y:Y,T:T,ih:ih};
      var defs=el('defs',{},svg);
      var gb=el('linearGradient',{id:'dcBar',x1:0,y1:0,x2:0,y2:1},defs);el('stop',{offset:0,'stop-color':'#a78bfa'},gb);el('stop',{offset:1,'stop-color':'#8b5cf6'},gb);
      var ga=el('linearGradient',{id:'dcArea',x1:0,y1:0,x2:0,y2:1},defs);el('stop',{offset:0,'stop-color':'#0ea5e9','stop-opacity':.2},ga);el('stop',{offset:1,'stop-color':'#0ea5e9','stop-opacity':0},ga);
      var gc=el('linearGradient',{id:'dcCum',x1:0,y1:0,x2:0,y2:1},defs);el('stop',{offset:0,'stop-color':'#8b5cf6','stop-opacity':.28},gc);el('stop',{offset:1,'stop-color':'#8b5cf6','stop-opacity':0},gc);
      var grid=el('g',{'class':'dc-grid'},svg);
      for(var v=0;v<=ymax+1e-9;v+=step){var yy=Math.round(Y(v))+.5;el('line',{x1:L,x2:W-R,y1:yy,y2:yy,'class':v===0?'base':''},grid);var tx=el('text',{x:L-8,y:yy+3.5,'text-anchor':'end'},grid);tx.textContent=fmtAxis(v)}
      if(last<n){var fx=L+slot*last;el('rect',{x:fx,y:T,width:W-R-fx,height:ih,'class':'dc-future'},svg);var ft=el('text',{x:fx+(W-R-fx)/2,y:T+14,'text-anchor':'middle','class':'dc-future-label'},svg);ft.textContent='À venir'}
      var xl=el('g',{'class':'dc-x'},svg),every=slot<14?5:slot<24?3:slot<44?2:1;
      for(var dd=1;dd<=n;dd++){if(dd===1||dd===n||(dd%every===0&&n-dd>=Math.max(2,every)&&dd>2)){var t=el('text',{x:X(dd-1),y:H-8,'text-anchor':dd===1?'start':dd===n?'end':'middle'},xl);t.textContent=(dd===1||dd===n)?dd+' '+D.mon:dd}}
      if(view==='daily'){
        var bw=Math.max(1.5,slot-2),bars=el('g',{'class':'dc-bars'},svg);
        for(var i=0;i<last;i++){if(!c[i])continue;var h=Math.max(1,ih*c[i]/ymax),bp=el('path',{d:barPath(X(i)-bw/2,Y(0)-h,bw,h,4),fill:'url(#dcBar)'},bars);bp.style.animationDelay=(i*14)+'ms'}
        var pts=avg.map(function(a,i){return [X(i),Y(a)]});
        el('path',{d:monotone(pts)+'L'+pts[pts.length-1][0]+' '+Y(0)+'L'+pts[0][0]+' '+Y(0)+'Z','class':'dc-area',fill:'url(#dcArea)'},svg);
        var line=el('path',{d:monotone(pts),'class':'dc-line'},svg);
        var lp=pts[pts.length-1];el('circle',{cx:lp[0],cy:lp[1],r:4,'class':'dc-end'},svg);
      }else{
        var cp=cum.map(function(a,i){return [X(i),Y(a)]});
        el('path',{d:monotone(cp)+'L'+cp[cp.length-1][0]+' '+Y(0)+'L'+cp[0][0]+' '+Y(0)+'Z','class':'dc-area',fill:'url(#dcCum)'},svg);
        var line=el('path',{d:monotone(cp),'class':'dc-line cumul'},svg);
        var lp=cp[cp.length-1];
        if(proj){el('path',{d:'M'+lp[0]+' '+lp[1]+'L'+X(n-1)+' '+Y(proj),'class':'dc-proj'},svg);el('circle',{cx:X(n-1),cy:Y(proj),r:4,'class':'dc-proj-end'},svg);
          var pt=el('text',{x:X(n-1)-8,y:Y(proj)-10,'text-anchor':'end','class':'dc-label'},svg);pt.textContent='≈ '+fmtN(proj)}
        el('circle',{cx:lp[0],cy:lp[1],r:4,'class':'dc-end cumul'},svg);
        var lt=el('text',{x:lp[0]-8,y:lp[1]-10,'text-anchor':'end','class':'dc-label'},svg);lt.textContent=fmtN(cum[last-1]);
      }
      if(anim&&!reduced&&line.getTotalLength){var len=line.getTotalLength();line.style.strokeDasharray=len;line.style.strokeDashoffset=len;line.getBoundingClientRect();line.style.transition='stroke-dashoffset 1.1s cubic-bezier(.2,.8,.2,1) .15s';line.style.strokeDashoffset=0;
        setTimeout(function(){line.style.strokeDasharray='';line.style.transition=''},1400)}
      geo.cross=el('line',{y1:T,y2:T+ih,'class':'dc-cross'},svg);
      geo.dot=el('circle',{r:5,'class':'dc-dot'+(view==='cumul'?' cumul':'')},svg);
    }
    function hide(){tip.classList.remove('on');if(geo){geo.cross.classList.remove('on');geo.dot.classList.remove('on')}}
    function show(e){
      if(!geo)return;var r=svg.getBoundingClientRect(),mx=e.clientX-r.left;
      var i=Math.floor((mx-geo.L)/geo.iw*geo.n);if(i<0||i>=n){hide();return}
      var x=geo.X(i);geo.cross.setAttribute('x1',x);geo.cross.setAttribute('x2',x);geo.cross.classList.add('on');
      var html='<b>'+(i+1)+' '+D.mon+' '+D.year+'</b>';
      if(i>=last){html+='<span class="fut">À venir</span>';geo.dot.classList.remove('on')}
      else{var val=view==='daily'?avg[i]:cum[i];geo.dot.setAttribute('cx',x);geo.dot.setAttribute('cy',geo.Y(val));geo.dot.classList.add('on');
        html+='<span><i class="k-bar"></i>Livraisons<em>'+fmtN(c[i])+'</em></span><span><i class="k-line"></i>Moy. 7 jours<em>'+avg[i].toFixed(1)+'</em></span><span><i class="k-cum"></i>Cumul<em>'+fmtN(cum[i])+'</em></span>'}
      tip.innerHTML=html;tip.classList.add('on');
      var tw=tip.offsetWidth,left=x+14;if(left+tw>r.width-4)left=x-tw-14;tip.style.transform='translate('+Math.max(0,left)+'px,'+Math.max(0,(e.clientY-r.top)-40)+'px)';
    }
    svg.addEventListener('pointermove',show);svg.addEventListener('pointerleave',hide);
    panel.querySelectorAll('.dchart-tabs button').forEach(function(b){b.addEventListener('click',function(){
      if(b.getAttribute('data-view')===view)return;view=b.getAttribute('data-view');
      panel.querySelectorAll('.dchart-tabs button').forEach(function(o){var on=o===b;o.classList.toggle('on',on);o.setAttribute('aria-selected',on)});
      panel.classList.toggle('view-cumul',view==='cumul');hide();draw(true);
    })});
    var pending=0,lastW=0;
    if(window.ResizeObserver)new ResizeObserver(function(){var w=root.clientWidth;if(Math.abs(w-lastW)<2)return;lastW=w;if(first)return;cancelAnimationFrame(pending);pending=requestAnimationFrame(function(){draw(false)})}).observe(root);
    lastW=root.clientWidth;draw(true);first=false;
  }
  function bootCharts(){d.querySelectorAll('.dchart[data-src]').forEach(deliveryChart)}
  if(d.readyState==='loading')d.addEventListener('DOMContentLoaded',function(){ready(bootCharts)});else ready(bootCharts);

  /* Phone & tablet: sidebar becomes a drawer, opened from the app bar or the tab bar */
  function setNav(open){
    h.classList.toggle('m-nav-open',open);
    var b=d.querySelectorAll('[data-m-menu]');for(var i=0;i<b.length;i++)b[i].setAttribute('aria-expanded',open?'true':'false');
    if(open){var c=d.querySelector('.sidebar .m-close');if(c)try{c.focus({preventScroll:true})}catch(e){}}
  }
  d.addEventListener('click',function(e){
    var t=e.target.closest&&e.target.closest('[data-m-menu],[data-m-close],.sidebar nav a');if(!t)return;
    if(t.hasAttribute('data-m-menu')){e.preventDefault();setNav(!h.classList.contains('m-nav-open'))}else setNav(false);
  });
  d.addEventListener('keydown',function(e){if(e.key==='Escape'&&h.classList.contains('m-nav-open'))setNav(false)});
  window.addEventListener('pageshow',function(){setNav(false)});
  var sx=null;
  d.addEventListener('touchstart',function(e){sx=h.classList.contains('m-nav-open')?e.touches[0].clientX:null},{passive:true});
  d.addEventListener('touchend',function(e){if(sx!==null&&e.changedTouches[0].clientX-sx<-60)setNav(false);sx=null},{passive:true});

  function markTabs(){
    var p=location.pathname,a=d.querySelectorAll('.m-tabbar a[data-tab]');
    for(var i=0;i<a.length;i++){
      var on=a[i].getAttribute('data-tab').split(' ').some(function(x){return x&&p.indexOf(x)===0});
      a[i].classList.toggle('active',on);if(on)a[i].setAttribute('aria-current','page');
    }
  }
  /* Small read-only tables turn into one card per row on phones (CSS decides when) */
  function headerRow(t){
    if(t.tHead)return t.tHead.rows.length===1?t.tHead.rows[0]:null;
    var fr=t.rows[0];if(!fr||!fr.cells.length)return null;
    for(var i=0;i<fr.cells.length;i++)if(fr.cells[i].tagName!=='TH')return null;
    return fr;
  }
  var KEY=/produit|product|buyer|media|nom|name|source|ville|city|tracking/i;
  function stackTables(){
    var ts=d.querySelectorAll('main table');
    for(var i=0;i<ts.length;i++){
      var t=ts[i];if(t.classList.contains('m-stack')||t.classList.contains('no-stack'))continue;
      var hr=headerRow(t);if(!hr||hr.querySelector('[colspan]'))continue;
      var ths=hr.cells,labels=[];for(var k=0;k<ths.length;k++)labels.push(ths[k].textContent.replace(/\s+/g,' ').trim());
      var trs=[].filter.call(t.querySelectorAll('tbody tr,tfoot tr'),function(tr){return tr!==hr});
      var editable=!!t.querySelector('tbody input:not([type=hidden]),tbody select,tbody textarea');
      if(ths.length>=3&&trs.length&&trs.length<=(editable?25:60)&&!(editable&&ths.length>8)){
        for(var r=0;r<trs.length;r++){
          var col=0,cells=trs[r].cells;
          for(var c=0;c<cells.length;c++){cells[c].setAttribute('data-label',labels[col]||'');col+=cells[c].colSpan||1}
          if(cells.length>1&&cells[0].colSpan===1&&!cells[0].querySelector('input,select,button'))cells[0].classList.add('m-first');
        }
        if(hr.parentNode.tagName!=='THEAD')hr.classList.add('m-head');
        t.classList.add('m-stack');
      }else{
        /* stays a scrolling table: pin the column that names the row */
        var key=0;for(var q=0;q<labels.length;q++)if(KEY.test(labels[q])){key=q;break}
        var all=t.rows;for(var w=0;w<all.length;w++){var cl=all[w].cells[key];if(cl&&all[w].cells.length===labels.length)cl.classList.add('m-key')}
      }
    }
  }
  function bootMobile(){markTabs();stackTables()}
  if(d.readyState==='loading')d.addEventListener('DOMContentLoaded',bootMobile);else bootMobile();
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
