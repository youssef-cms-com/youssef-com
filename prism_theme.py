"""YOUSSEF.COM v10 light-first Prism UI skin, no business logic."""
PRISM_CSS = r'''
/* Prism UI — light-first, purple accents, optional dark */
:root{--nav:#29194a;--nav2:#1a1035;--blue:#7942f5;--blue-soft:#f1eaff;--green:#13b887;--green-soft:#e8fbf3;--teal:#23a9e9;--teal-soft:#e8f7ff;--violet:#8b54f9;--violet-soft:#f2eaff;--amber:#efa12d;--amber-soft:#fff7e8;--coral:#ed618a;--coral-soft:#fff0f5;--ink:#222442;--muted:#78819b;--bg:#f7f8ff;--card:#fff;--line:#e7e8f6;--shadow:0 7px 27px rgba(78,58,145,.07)}
body{font-family:Inter,"Segoe UI",Arial,sans-serif;background:radial-gradient(ellipse at 55% -10%,#f0e7ff 0%,transparent 40%),var(--bg);color:var(--ink)}
.shell{grid-template-columns:255px minmax(0,1fr);background:transparent}
.sidebar{width:255px;top:0;z-index:9;background:linear-gradient(160deg,#fff,#fcfaff);color:var(--ink);padding:22px 15px;border-right:1px solid #e9e7f4;box-shadow:5px 0 27px rgba(72,56,132,.04)}
.sidebar .logo{margin:2px 7px 30px;color:#212343}
.logo-mark{background:linear-gradient(135deg,#b06aff,#7138ed 60%,#528cfa);box-shadow:0 7px 19px rgba(119,67,248,.23);border-radius:13px}
.logo b{font-size:17px;letter-spacing:-.5px}.logo small{color:#8d91a9}
.sidebar nav{display:block}.sidebar nav a{color:#565c78;font-size:11.5px;font-weight:750;margin:3px 0;padding:10px 11px;border-radius:11px;transition:background .16s,color .16s}
.sidebar nav a span{color:#8277a7;font-size:16px;width:22px}
.sidebar nav a:hover{background:#f0eaff;color:#713cdd;transform:none}
.sidebar nav a.active{background:linear-gradient(100deg,#813af4,#6330d8);color:#fff;box-shadow:0 5px 14px rgba(113,51,226,.2)}
.sidebar nav a.active span{color:#fff}
.nav-heading{font-size:9px;letter-spacing:1px;color:#a0a0b8;font-weight:900;padding:12px 11px 7px;text-transform:uppercase}
.sidebar .nav-sep{background:#eeeaf7;margin:13px 10px}
.sidebar-foot{background:linear-gradient(135deg,#f8f3ff,#f3f7ff);border:1px solid #e6dbff;color:#46377c;border-radius:16px;margin-top:18px}
.sidebar-foot span{color:#8578a8}
.sidebar-foot .production-chip{display:inline-block;background:#dcf8e9;color:#14834c;padding:4px 8px;border-radius:20px;font-size:9px;margin-top:9px;font-weight:900}
.workspace{min-width:0}
.appbar{height:76px;background:rgba(255,255,255,.9);border-bottom:1px solid #ececf6;box-shadow:none;padding:0 28px}
.appbar .eyebrow{color:#928aaa}.appbar strong{font-size:16px;color:#222443}.appbar-actions{gap:9px}
.period-switch{background:#fff;border:1px solid #e5e1f5;border-radius:13px;box-shadow:0 3px 10px rgba(73,56,140,.035)}
.period-switch select{color:#3b2863;background:transparent}
.theme-toggle{border:1px solid #ded7f5;background:#f7f3ff;color:#6d3cca;box-shadow:0 3px 12px rgba(104,69,192,.07)}
.theme-toggle:hover{background:#ece4ff}
.live-dot{background:#e9fbf2;color:#158454}.admin-chip{background:linear-gradient(135deg,#9a55ff,#6333db);box-shadow:0 4px 14px rgba(119,67,248,.2)}
.content{max-width:1700px;padding:27px 29px 70px}
.hero{align-items:center;margin:5px 0 22px}.hero h1{font-size:clamp(26px,2.2vw,34px);color:var(--ink);letter-spacing:-1.15px}
.hero p{font-size:12px}.hero .eyebrow{color:#8555df}
.hero-badge{background:linear-gradient(125deg,#fff,#f5efff);border-color:#e8ddff}.hero-badge strong{color:#6033c5}
.kpis.six{grid-template-columns:repeat(3,minmax(0,1fr))}
.kpi,.panel,.buyer-card,.user-card{background:var(--card);border:1px solid var(--line);box-shadow:var(--shadow);border-radius:19px}
.kpi{min-height:122px;padding:18px 19px;overflow:hidden}
.kpi:before{width:4px}.kpi:after{content:"";position:absolute;right:-25px;top:-28px;width:110px;height:110px;border-radius:50%;opacity:.68;background:radial-gradient(circle,#e8d9ff 0%,transparent 72%);pointer-events:none}
.kpi.blue{background:linear-gradient(125deg,#f7f1ff,#fdfbff);border-color:#e9d9ff}.kpi.blue:before{background:#8846f4}
.kpi.green{background:linear-gradient(125deg,#effdf6,#fff);border-color:#d7f4e6}.kpi.green:before{background:#21bd8a}
.kpi.violet{background:linear-gradient(125deg,#f3f6ff,#fff);border-color:#e0e9ff}.kpi.violet:before{background:#6187f4}
.kpi.teal{background:linear-gradient(125deg,#edfaff,#fff);border-color:#d8f2ff}.kpi.teal:before{background:#27a7ed}
.kpi.amber{background:linear-gradient(125deg,#fff7e9,#fff);border-color:#ffebc8}.kpi.amber:before{background:#efa52c}
.kpi.coral{background:linear-gradient(125deg,#fff0f6,#fff);border-color:#ffdce9}.kpi.coral:before{background:#ef5c8d}
.kpi span{font-size:10px;color:#636782}.kpi strong{font-size:clamp(18px,1.6vw,25px);letter-spacing:-.5px;color:#222449;overflow-wrap:anywhere}.kpi small{font-size:10px}
.panel{padding:21px 22px}.panel h2{color:#25264b;font-size:16px}.panel-head .eyebrow{color:#9565dc}
.analytics-grid{gap:16px}.chart-track{background:#efecfa;height:10px}.chart-track i{background:linear-gradient(90deg,#7438ec,#ad6bff)}
.text-link{color:#7434e5}.avatar{background:linear-gradient(135deg,#8b4df7,#5b91fa);color:#fff}
.btn{background:linear-gradient(115deg,#843af2,#6233e3);box-shadow:0 6px 17px rgba(112,56,224,.19)}
.btn.secondary{background:#f1ecff;color:#6738cc}
.pill.good,.decision.approved{background:#e5f9ef;color:#138451}
.table-wrap{border-radius:12px}th{background:#faf9ff;color:#777b9d}td{border-bottom:1px solid #eeeff8}tbody tr:hover{background:#f7f3ff}
input:focus,select:focus,textarea:focus{border-color:#ae8cff;box-shadow:0 0 0 3px #f0e9ff}
input,select,textarea{accent-color:#7439e6}.soft-stats span{background:#f6f2ff}
.dash-markets{display:grid;gap:15px;margin-top:18px}
.dash-market-row{display:grid;grid-template-columns:minmax(95px,1.3fr) 75px minmax(100px,2fr) 50px;gap:12px;align-items:center;font-size:11px}
.dash-market-row strong{font-weight:800;color:#38315c}.dash-market-row .market-count{font-weight:800;text-align:right;color:#3c315b;font-variant-numeric:tabular-nums}
.dash-market-row .market-pct{font-size:10px;text-align:right;color:#8b7ea8;font-weight:800}
.dash-market-track{height:9px;border-radius:99px;background:#f0eafa;overflow:hidden}.dash-market-fill{height:100%;border-radius:99px;background:linear-gradient(90deg,#7437e8,#bc7bff)}
.dash-empty{color:var(--muted);font-size:12px;margin:18px 0}
.dash-actions{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:11px;margin-top:16px}
.dash-action{display:flex;min-height:92px;flex-direction:column;align-items:center;justify-content:center;gap:9px;padding:14px 9px;text-align:center;border:1px solid #e8e2fb;background:linear-gradient(145deg,#faf7ff,#fff);border-radius:15px;color:#56379d;font-size:11px;font-weight:800;transition:transform .15s,box-shadow .15s}
.dash-action:hover{transform:translateY(-3px);box-shadow:0 8px 20px rgba(94,56,185,.12)}.dash-action .dash-action-icon{font-size:24px}
.dash-action:nth-child(2){background:linear-gradient(145deg,#eef8ff,#fff);color:#177fc3;border-color:#dcefff}
.dash-action:nth-child(3){background:linear-gradient(145deg,#edfcf5,#fff);color:#148c63;border-color:#d5f5e4}
.dash-action:nth-child(4){background:linear-gradient(145deg,#fff0f5,#fff);color:#d34777;border-color:#ffe0eb}
.dash-action:nth-child(5){background:linear-gradient(145deg,#fff7e9,#fff);color:#bd8424;border-color:#ffedce}
.dash-action:nth-child(6){background:linear-gradient(145deg,#f3f6ff,#fff);color:#5d6bc3;border-color:#e0e7ff}
.dash-welcome{display:flex;align-items:center;gap:10px}.dash-welcome .welcome-emoji{font-size:29px}.dash-note{color:#7f7997;font-size:10px;margin-top:8px}
html[data-theme="dark"]{--nav:#0b1229;--nav2:#0a1025;--ink:#e9e8ff;--muted:#9da4c5;--bg:#0c1022;--card:#161c35;--line:#303651;--shadow:0 9px 30px rgba(0,0,0,.19);--blue-soft:#30234e;--green-soft:#143c31;--violet-soft:#2c2349;--teal-soft:#18394a;--amber-soft:#403321;--coral-soft:#402539}
html[data-theme="dark"] body{background:radial-gradient(ellipse at 55% -20%,#271b4d 0%,transparent 45%),var(--bg);color:var(--ink)}
html[data-theme="dark"] .shell{background:transparent}
html[data-theme="dark"] .sidebar{background:linear-gradient(165deg,#141b38,#0d142b);color:#d9dcf6;border-right:1px solid #313451;box-shadow:none}
html[data-theme="dark"] .sidebar .logo{color:#f5f3ff}html[data-theme="dark"] .logo small{color:#9ca5cb}
html[data-theme="dark"] .sidebar nav a{color:#b7bedc}html[data-theme="dark"] .sidebar nav a span{color:#aaa3d5}
html[data-theme="dark"] .sidebar nav a.active{color:#fff;background:linear-gradient(100deg,#803ef4,#6131d4)}html[data-theme="dark"] .sidebar nav a.active span{color:#fff}
html[data-theme="dark"] .sidebar nav a:hover{background:#282446;color:#fff}html[data-theme="dark"] .sidebar .nav-sep{background:#313651}
html[data-theme="dark"] .sidebar-foot{background:#201d3f;border-color:#45356b;color:#d9d2ff}html[data-theme="dark"] .sidebar-foot span{color:#b4a8d7}
html[data-theme="dark"] .appbar{background:rgba(17,23,45,.95);border-bottom-color:#303651}html[data-theme="dark"] .appbar strong{color:#f0edff}
html[data-theme="dark"] .period-switch{background:#1b2440;border-color:#394363}html[data-theme="dark"] .period-switch select{color:#f0edff}
html[data-theme="dark"] .theme-toggle{background:#2b2448;color:#e1d4ff;border-color:#54416f}html[data-theme="dark"] .theme-toggle:hover{background:#3b2c5c}
html[data-theme="dark"] .live-dot{background:#173c34;color:#86e8b8}
html[data-theme="dark"] .hero h1,html[data-theme="dark"] .panel h2,html[data-theme="dark"] .kpi strong{color:#f3f0ff}
html[data-theme="dark"] .hero-badge{background:linear-gradient(125deg,#252040,#191c35);border-color:#41375d}html[data-theme="dark"] .hero-badge strong{color:#d4baff}
html[data-theme="dark"] .kpi{background:#171e38;border-color:#353652}
html[data-theme="dark"] .kpi.blue{background:linear-gradient(125deg,#31214c,#1b1c39)}
html[data-theme="dark"] .kpi.green{background:linear-gradient(125deg,#143b32,#1a2339)}
html[data-theme="dark"] .kpi.violet{background:linear-gradient(125deg,#202e4c,#1b203b)}
html[data-theme="dark"] .kpi.teal{background:linear-gradient(125deg,#173c4d,#1a233b)}
html[data-theme="dark"] .kpi.amber{background:linear-gradient(125deg,#42331d,#211f38)}
html[data-theme="dark"] .kpi.coral{background:linear-gradient(125deg,#402337,#231d37)}
html[data-theme="dark"] .kpi:after{opacity:.11}html[data-theme="dark"] .kpi span,html[data-theme="dark"] .kpi small{color:#c1bfdb}
html[data-theme="dark"] .panel,html[data-theme="dark"] .buyer-card,html[data-theme="dark"] .user-card{background:#171e37;border-color:#353a58}
html[data-theme="dark"] th{background:#1d2542;color:#adb4d2}html[data-theme="dark"] td{border-bottom-color:#303754}html[data-theme="dark"] tbody tr:hover{background:#232044}
html[data-theme="dark"] .chart-track,html[data-theme="dark"] .dash-market-track{background:#34304e}
html[data-theme="dark"] .dash-market-row strong,html[data-theme="dark"] .dash-market-row .market-count{color:#f0eaff}html[data-theme="dark"] .dash-market-row .market-pct{color:#b5a8d2}
html[data-theme="dark"] .dash-action{background:linear-gradient(145deg,#272040,#1a213c);color:#e0cfff;border-color:#43375c}
html[data-theme="dark"] .dash-action:nth-child(2){background:linear-gradient(145deg,#183c54,#1a213c);color:#b3e3ff;border-color:#34526b}
html[data-theme="dark"] .dash-action:nth-child(3){background:linear-gradient(145deg,#1a4336,#1a213c);color:#a9f0cd;border-color:#36584c}
html[data-theme="dark"] .dash-action:nth-child(4){background:linear-gradient(145deg,#4a273b,#1a213c);color:#ffbdd5;border-color:#5c354b}
html[data-theme="dark"] .dash-action:nth-child(5){background:linear-gradient(145deg,#45351f,#1a213c);color:#ffe1a6;border-color:#5c4a31}
html[data-theme="dark"] .dash-action:nth-child(6){background:linear-gradient(145deg,#303251,#1a213c);color:#c4ceff;border-color:#464866}
html[data-theme="dark"] .soft-stats span{background:#25223f;color:#bdc0da}html[data-theme="dark"] .soft-stats b{color:#e6e3ff}
html[data-theme="dark"] .btn.secondary{background:#31254f;color:#d9c6ff}
html[data-theme="dark"] .buyer-card-main,html[data-theme="dark"] .leave-form{background:transparent}
html[data-theme="dark"] .buyer-card:hover .buyer-card-main{background:#232443}
html[data-theme="dark"] .decision.approved{background:#174333;color:#9ff0c1}
@media(max-width:1400px){.dash-actions{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(max-width:1150px){.kpis.six{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:1050px){.shell{grid-template-columns:minmax(0,1fr)}.sidebar{position:relative;top:auto;height:auto;width:auto;padding:16px}.sidebar .logo{margin-bottom:8px}.sidebar nav{display:flex;flex-wrap:wrap;gap:2px}.sidebar nav a{white-space:nowrap}.sidebar .nav-heading{display:none}.sidebar-foot{display:none}.appbar{padding:0 17px}.content{padding:23px 18px 45px}}
@media(max-width:700px){.appbar{height:auto;min-height:70px;gap:8px;flex-wrap:wrap;padding:13px 14px}.appbar-actions{flex-wrap:wrap}.live-dot,.role-chip{display:none}.kpis.six{grid-template-columns:1fr}.dash-actions{grid-template-columns:repeat(2,minmax(0,1fr))}.dash-market-row{grid-template-columns:minmax(75px,1fr) 60px minmax(65px,1.2fr) 43px;gap:6px}.hero-badge{display:none}.content{padding:18px 12px 35px}.panel{padding:17px}}
@media(prefers-reduced-motion:reduce){.dash-action{transition:none}}
.payout-pair{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:8px 0 4px}.payout-pair>div+div{border-left:1px solid #f3cfdc;padding-left:12px}
.payout-pair small{display:block;font-size:9.5px;font-weight:800;text-transform:uppercase;letter-spacing:.5px;color:#8a6a78}.payout-pair strong{display:block;margin:4px 0 0;font-size:clamp(16px,1.35vw,22px)}
.kpi .payout-pair strong.negative{color:#d2335f}.kpi .payout-pair strong.positive{color:#138a5c}
html[data-theme="dark"] .payout-pair>div+div{border-left-color:#4a3550}html[data-theme="dark"] .payout-pair small{color:#c1bfdb}
html[data-theme="dark"] .kpi .payout-pair strong.negative{color:#ff7fa3}html[data-theme="dark"] .kpi .payout-pair strong.positive{color:#6fe0ab}
'''

PRISM_JS = r'''
<script>
(function(){
  function syncUI(){
    var dark=document.documentElement.dataset.theme==='dark';
    document.querySelectorAll('.theme-label').forEach(function(el){el.textContent=dark?'Light mode':'Dark mode'});
    document.querySelectorAll('.theme-icon').forEach(function(el){el.textContent=dark?'☀':'☾'});
    document.querySelectorAll('.theme-toggle').forEach(function(el){el.setAttribute('aria-label',dark?'Switch to light mode':'Switch to dark mode')});
    var path=location.pathname;
    document.querySelectorAll('[data-nav-link]').forEach(function(a){
      var href=a.getAttribute('href');
      if(href===path || (path.startsWith('/order/')&&href.startsWith('/review/')) ||
          (path.startsWith('/orders/')&&href.startsWith('/review/'))){
        a.classList.add('active');a.setAttribute('aria-current','page');
      }
    });
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',syncUI);
  else syncUI();
})();
</script>'''
