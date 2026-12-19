"""Faithful v11 mockup UI skin and self-contained animated globe.
Visual changes only; business logic stays in app.py.
"""
from globe_geo import WORLD_POLYGONS_JSON
MOCKUP_CSS = r'''
/* v11: faithful reconstruction of the approved 08 Dec light mockup. */
:root{--bg:#fbfaff;--card:#fff;--line:#e5e3f8;--ink:#141634;--muted:#586485;--shadow:0 4px 16px rgba(53,45,118,.065);--violet:#7027f4;--violet-soft:#f3edff}
body{background:#fbfaff;color:var(--ink);font-family:Inter,"Segoe UI",Arial,sans-serif}
.shell{grid-template-columns:272px minmax(0,1fr);background:#fff}
.sidebar{width:272px;background:linear-gradient(170deg,#fff 0%,#f8f6ff 100%);border-right:1px solid #e7e3f7;padding:22px 14px 17px;color:#151a39;box-shadow:none}
.sidebar .logo{margin:0 15px 24px;color:#12152e}.sidebar .logo b{font-size:17px;letter-spacing:-.7px}.sidebar .logo small{color:#5e6689;font-size:10px}
.logo-mark{width:44px;height:44px;background:linear-gradient(140deg,#ac55fa,#6427ea 58%,#6481ff);box-shadow:0 8px 20px rgba(114,44,233,.18);border-radius:12px}
.logo-mark svg{width:33px;height:33px}.logo-mark .logo-cut{fill:#7c36ef}
.sidebar nav{overflow-y:auto;min-height:0;flex:1;scrollbar-width:thin;scrollbar-color:#d7c7fb transparent}
.sidebar nav a{font-size:12px;font-weight:750;color:#1e274b;padding:10px 12px;margin:2px 0;border-radius:9px;gap:11px}
.sidebar nav a span{font-size:17px;color:#303d75}
.sidebar nav a:hover{color:#5f20d8;background:#f0eaff}
.sidebar nav a.active{background:linear-gradient(90deg,#7028f3,#6621df);box-shadow:0 5px 15px rgba(103,32,223,.19);color:#fff}
.sidebar nav a.active span{color:#fff}
.sidebar nav a .nav-count{margin-left:auto;border-radius:20px;padding:3px 7px;font-size:10px;line-height:1.1;color:#fff;font-weight:900;background:#7327ee}
.sidebar nav a .nav-count.red{background:#fb3868}
.sidebar nav a.active .nav-count{background:#fff;color:#6923d7}
.sidebar .nav-heading{color:#515c7c;font-size:10px;letter-spacing:.1px;padding:13px 13px 6px}
.sidebar-foot{border:1px solid #e5d9ff;background:linear-gradient(135deg,#f7f2ff,#fff);padding:13px;margin:15px 3px 0;border-radius:16px}
.sidebar-foot b{color:#202045;font-size:15px}.sidebar-foot span{color:#62648a;font-size:10px}
.sidebar-foot .production-chip{background:#d9f8e9;color:#078a47;font-size:10px}
.appbar{height:84px;background:rgba(255,255,255,.96);border-bottom:1px solid #ece9f7;box-shadow:none;padding:0 22px 0 26px;position:sticky;top:0}
.appbar .eyebrow{font-size:10px;color:#6c6b9c}
.appbar strong{color:#181934}
.appbar-actions{gap:10px}
.period-switch{border:1px solid #dedbf4;background:#fff;box-shadow:0 2px 9px rgba(68,57,124,.055);border-radius:12px;padding:5px 10px}
.period-switch select{color:#1d2045;font-weight:750}
.theme-toggle{background:#f6f1ff;border:1px solid #e6dbfa;color:#6120d9;padding:10px 12px;border-radius:12px;white-space:nowrap}
.theme-toggle:hover{background:#ede2ff}
.admin-chip{background:linear-gradient(135deg,#8a43ff,#5e26db)}
.content{max-width:none;padding:14px 22px 40px}
.page-dashboard .content{padding-top:14px}
.page-dashboard .hero{display:none}
.mock-head-greeting{display:flex;flex-direction:column;gap:4px;min-width:220px}
.mock-head-greeting strong{font-size:27px;line-height:1.08;letter-spacing:-.85px}
.mock-head-greeting span{font-size:12px;color:#546386}
.mock-head-greeting strong .wave{font-size:24px}
.mock-month{min-width:164px}.mock-month small{display:block;color:#79749a;font-size:9px;text-transform:uppercase;font-weight:800}
.mock-month select{font-size:12px;padding:3px 20px 3px 0;border:none;background:transparent;color:#1c2043}
.mock-market-select{min-width:155px;max-width:195px;display:flex;align-items:center;gap:7px;padding:7px 10px;border:1px solid #dedbf4;border-radius:12px;background:#fff}
.mock-market-select .globe-icon{font-size:19px;color:#6b27e9}
.mock-market-select select{font-size:12px;font-weight:750;padding:3px 14px 3px 0;border:0;box-shadow:none;max-width:165px;background:transparent}
.mock-sync{border:0;background:linear-gradient(120deg,#7931f4,#6221dd);color:#fff;border-radius:12px;padding:12px 15px;font-weight:800;font-size:12px;box-shadow:0 5px 14px rgba(108,35,224,.18);white-space:nowrap;cursor:pointer}
.mock-sync:hover{filter:brightness(1.08)}
.mock-notifications{position:relative;display:grid;place-items:center;width:39px;height:39px;border:1px solid #e4e0f5;border-radius:12px;background:#fff;font-size:19px;color:#333e6b}
.mock-notifications i{position:absolute;right:6px;top:5px;width:8px;height:8px;border-radius:50%;background:#ff3765;border:2px solid #fff}
.mock-dashboard{display:flex;flex-direction:column;gap:14px}
.mock-alerts{border:1px solid #f6d4db;background:#fff9fb;border-radius:12px;color:#ad425b;font-size:11px;padding:8px 14px}
.mock-alerts summary{cursor:pointer;font-weight:800}.mock-alerts .alert-lines{display:grid;gap:7px;margin-top:10px}
.mock-alerts .alert-lines>div{display:flex;justify-content:space-between;gap:12px;padding:7px;border-top:1px solid #f8e2e7}
.mock-kpis{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:14px}
.mock-kpi{position:relative;overflow:hidden;min-height:120px;border-radius:17px;border:1px solid #e4dcff;padding:16px 17px;box-shadow:0 4px 14px rgba(84,55,154,.055);display:flex;flex-direction:column;justify-content:space-between}
.mock-kpi.purple{background:linear-gradient(118deg,#f7efff,#f3e9ff)}.mock-kpi.blue{background:linear-gradient(118deg,#f1f9ff,#e8f5ff);border-color:#d7eafb}
.mock-kpi.green{background:linear-gradient(118deg,#f0fff7,#e4faee);border-color:#d4f3e1}
.mock-kpi.orange{background:linear-gradient(118deg,#fffaf1,#fff1df);border-color:#ffebd5}
.mock-kpi.red{background:linear-gradient(118deg,#fff7fa,#ffebf0);border-color:#ffd8e4}
.mock-kpi .mock-kpi-top{display:flex;align-items:center;gap:9px;z-index:1}
.mock-kpi .mock-kpi-icon{width:38px;height:38px;border-radius:50%;display:grid;place-items:center;font-size:21px;background:#e7d2ff;color:#6e21e4;flex:0 0 auto}
.mock-kpi.blue .mock-kpi-icon{background:#d4eefe;color:#1696e9}
.mock-kpi.green .mock-kpi-icon{background:#c8f5dc;color:#06a951}
.mock-kpi.orange .mock-kpi-icon{background:#ffebc9;color:#ec9513}
.mock-kpi.red .mock-kpi-icon{background:#ffdae6;color:#f02d65}
.mock-kpi .mock-kpi-top span{font-size:12px;font-weight:800;color:#202447}
.mock-kpi .mock-kpi-bottom{display:flex;align-items:baseline;gap:10px;z-index:1;flex-wrap:wrap}
.mock-kpi .mock-kpi-bottom strong{font-size:clamp(18px,1.8vw,28px);font-weight:900;letter-spacing:-.7px;color:#11152f;line-height:1.05}
.mock-kpi .mock-kpi-bottom small{font-size:9px;font-weight:800;border-radius:50px;background:#d9f9e8;color:#078c47;padding:5px 7px}
.mock-kpi .mock-kpi-bottom small.note{background:#fff;color:#7b7899;border:1px solid #eee5f6}
.mock-kpi .mock-kpi-deco{position:absolute;right:-9px;bottom:-20px;font-size:85px;opacity:.12;transform:rotate(-15deg);pointer-events:none}
.mock-grid{display:grid;grid-template-columns:minmax(0,1.28fr) minmax(0,1fr);gap:14px}
.mock-grid.secondary{grid-template-columns:minmax(0,1.33fr) minmax(0,.87fr)}
.mock-panel{background:#fff;border:1px solid #e3e2f5;border-radius:18px;box-shadow:0 3px 13px rgba(60,55,116,.05);padding:18px 19px;min-width:0;overflow:hidden}
.mock-panel h2{font-size:16px;letter-spacing:-.4px;margin:0;color:#171a36}
.mock-panel-head{display:flex;justify-content:space-between;align-items:center;gap:10px;margin-bottom:13px}
.mock-panel-head a{color:#7025e6;font-weight:800;font-size:12px}
.mock-market-layout{display:grid;grid-template-columns:minmax(210px,.9fr) minmax(245px,1.12fr);align-items:center;min-height:256px;gap:6px}
.mock-market-list{display:flex;flex-direction:column;gap:11px}
.mock-market-row{display:grid;grid-template-columns:27px minmax(0,1fr) 62px 48px;gap:7px;align-items:center;font-size:11px;padding:3px 4px;border-radius:8px;transition:background .2s}
.mock-market-row.highlight{background:#f3e9ff;outline:1px solid #d8c5ff}
.mock-market-row .flag{font-size:22px}.mock-market-row .name{font-weight:850;color:#25264b}
.mock-market-row .count{text-align:right;font-weight:850;color:#25264b}
.mock-market-row .pct{font-weight:800;background:#f4f2fb;border-radius:30px;padding:4px;text-align:center;color:#3d3e66;font-size:10px}
.mock-market-row .track{grid-column:2 / 4;height:7px;border-radius:20px;background:#e9e6f2;overflow:hidden}
.mock-market-row .fill{height:100%;border-radius:20px;background:linear-gradient(90deg,#7028f2,#ad66ff);transition:width .4s}
.mock-globe-wrap{position:relative;display:grid;place-items:center;min-width:0;min-height:252px}
.mockup-globe{display:block;width:min(100%,310px);aspect-ratio:1/1;max-height:278px;filter:drop-shadow(0 13px 18px rgba(119,61,238,.13))}
.mock-globe-callout{position:absolute;right:0;top:23%;background:rgba(255,255,255,.93);border:1px solid #d9d0f5;box-shadow:0 5px 18px rgba(93,60,154,.1);border-radius:12px;padding:10px 12px;display:flex;gap:9px;align-items:center;max-width:158px;pointer-events:none}
.mock-globe-callout .flag{font-size:24px}.mock-globe-callout strong{font-size:12px;display:block}.mock-globe-callout small{font-size:10px;display:block;color:#545a84;line-height:1.5}
.mock-globe-note{position:absolute;left:6px;bottom:5px;font-size:9px;color:#8b7ea8}
.mock-chart-legend{display:flex;gap:15px;font-size:10px;font-weight:700;color:#42496e}
.mock-chart-legend span{display:flex;align-items:center;gap:6px}
.mock-chart-legend i{width:9px;height:9px;border-radius:50%;background:#7c31f2}
.mock-chart-legend span:last-child i{background:#15a6e8}
.mock-daily-chart{position:relative;height:230px;margin-top:17px;padding:12px 0 21px 27px}
.mock-chart-grid{position:absolute;inset:12px 0 21px 27px;background:repeating-linear-gradient(to top,transparent 0,transparent calc(25% - 1px),#eeedf6 calc(25% - 1px),#eeedf6 25%);pointer-events:none}
.mock-chart-bars{position:relative;z-index:1;display:flex;align-items:flex-end;height:100%;gap:3px;border-bottom:1px solid #d7d5e8}
.mock-chart-bar{flex:1;min-width:3px;border-radius:3px 3px 0 0;background:linear-gradient(180deg,#b178ff,#7229e7);height:var(--h);opacity:.94;transition:filter .2s,transform .2s}
.mock-chart-bar:hover{filter:brightness(1.13);transform:scaleX(1.1)}
.mock-chart-line{position:absolute;z-index:2;left:27px;top:12px;width:calc(100% - 27px);height:calc(100% - 33px);overflow:visible;pointer-events:none}
.mock-chart-line polyline{fill:none;stroke:#129be5;stroke-width:2.8;stroke-linejoin:round;stroke-linecap:round}
.mock-chart-line circle{fill:#12a2e9;stroke:#fff;stroke-width:1.3}
.mock-chart-labels{position:absolute;bottom:0;left:27px;right:0;display:flex;justify-content:space-between;font-size:9px;color:#626788;font-weight:800}
.mock-chart-note{font-size:9px;color:#8b84a1;margin-top:5px}
.mock-buyers-table{width:100%;border-collapse:collapse;font-size:11px}
.mock-buyers-table th{font-size:10px;text-transform:none;letter-spacing:0;color:#667095;background:#fbfaff}
.mock-buyers-table td{padding:10px 7px;font-size:11px}
.mock-buyers-table .buyer-link{gap:8px}.mock-buyers-table .avatar{width:28px;height:28px;border-radius:50%;background:linear-gradient(135deg,#913dff,#5e3df1);color:#fff}
.mock-buyers-table .num{text-align:right;font-weight:800;color:#26274a}
.mock-buyers-table .no-data{color:#9690ac}
.mock-donut-area{display:flex;align-items:center;justify-content:center;gap:18px;min-height:177px}
.mock-donut{width:165px;height:165px;flex:0 0 165px;border-radius:50%;background:conic-gradient(#7925f0 0deg 360deg);display:grid;place-items:center}
.mock-donut-center{width:108px;height:108px;border-radius:50%;background:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;gap:3px}
.mock-donut-center strong{font-size:17px;letter-spacing:-.5px}.mock-donut-center small{font-size:10px;color:#7c7e99}
.mock-donut-legend{flex:1;min-width:125px}
.mock-donut-legend .item{display:flex;align-items:center;gap:7px;border-bottom:1px solid #efedf7;padding:7px 0;font-size:10px}
.mock-donut-legend .item i{width:9px;height:9px;border-radius:50%;flex:0 0 auto}
.mock-donut-legend .item strong{margin-left:auto;font-size:10px}
.mock-actions{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:11px}
.mock-action{position:relative;display:flex;align-items:center;justify-content:center;flex-direction:column;gap:7px;min-height:77px;text-align:center;border-radius:13px;background:linear-gradient(130deg,#f8f1ff,#fff);border:1px solid #e6dcff;font-size:10px;font-weight:800;color:#5e2cc2;padding:9px;transition:transform .18s,box-shadow .18s}
.mock-action:hover{transform:translateY(-3px);box-shadow:0 8px 17px rgba(105,61,191,.12)}
.mock-action .ico{font-size:25px;line-height:1}
.mock-action:nth-child(1){background:linear-gradient(135deg,#7e2cf0,#6121d9);color:#fff;border-color:#7e2cf0}
.mock-action:nth-child(2){background:#eef7ff;color:#1386d4;border-color:#d7eafa}
.mock-action:nth-child(3){background:#ecfbf3;color:#0b9952;border-color:#d4f3e2}
.mock-action:nth-child(5){background:#fff0f4;color:#db285b;border-color:#ffd6e1}
.mock-action:nth-child(6){background:#edf6ff;color:#1987d4;border-color:#d9eafa}
.mock-action:nth-child(7){background:#f7f8fc;color:#6973a0;border-color:#e7e8f1}
.mock-empty{padding:30px 12px;text-align:center;color:#8682a1;font-size:11px}
.page-login .loginwrap{min-height:100vh;background:radial-gradient(circle at 80% 8%,#eee2ff,#faf8ff 44%,#fff);grid-template-columns:1.05fr .95fr}
.page-login .login-visual{background:linear-gradient(145deg,#f9f5ff,#eee5ff 58%,#f7f3ff);color:#191739;padding:35px 6vw;position:relative}
.page-login .login-visual:after{background:radial-gradient(circle,rgba(142,80,255,.14),transparent 70%);width:550px;height:550px;right:-160px;bottom:-170px}
.page-login .login-visual .logo{color:#151733}
.page-login .login-visual .logo small{color:#6d6896}
.page-login .login-visual h1{font-size:clamp(35px,3.3vw,56px);max-width:650px;line-height:1.1;color:#211745}
.page-login .login-visual p{color:#615b86;font-size:14px}
.page-login .login-visual .eyebrow{color:#7e3de1}
.page-login .login{width:min(455px,86%);padding:38px;border:1px solid #e7e0f8;border-radius:22px;box-shadow:0 20px 60px rgba(95,57,159,.08);background:#fff}
.page-login .login h1{font-size:31px;color:#211a42}
.page-login .login .btn{width:100%;padding:14px 17px;border-radius:12px;font-size:13px}
.page-login .login .field label{font-size:11px;color:#5e6286}
.page-login .login input{font-size:13px;padding:13px}
.page-login .login-visual .mockup-globe{width:min(70%,350px);max-height:350px}
.page-login .login-visual .mock-globe-wrap{min-height:240px;justify-items:start}
.page-login .login-visual .mock-globe-callout{right:8%;top:30%}
.page-login .login-visual .mock-globe-note{display:none}
.page-login .login-benefits{display:flex;gap:12px;flex-wrap:wrap;margin:16px 0 0}
.page-login .login-benefits span{font-size:11px;border-radius:20px;background:#fff9;border:1px solid #e8dff9;padding:8px 11px;color:#603d9c}
.page-login .login-foot{font-size:10px;text-align:center;color:#8584a0;margin-top:18px}
html[data-theme="dark"]{--bg:#0e1127;--card:#171d39;--line:#353254;--ink:#f1edff;--muted:#b2b2d0;--shadow:0 5px 19px rgba(0,0,0,.13)}
html[data-theme="dark"] body{background:#0d1125;color:#eeeaff}
html[data-theme="dark"] .sidebar{background:linear-gradient(170deg,#171b36,#10142e);border-right-color:#323050}
html[data-theme="dark"] .sidebar .logo,html[data-theme="dark"] .sidebar nav a,html[data-theme="dark"] .sidebar-foot b{color:#f1edff}
html[data-theme="dark"] .sidebar nav a span{color:#c4b8f4}
html[data-theme="dark"] .sidebar nav a.active span{color:#fff}
html[data-theme="dark"] .sidebar .nav-heading{color:#aba6ca}
html[data-theme="dark"] .sidebar-foot{background:#22203d;border-color:#4d3c76}
html[data-theme="dark"] .appbar{background:#161b35;border-bottom-color:#323452}
html[data-theme="dark"] .mock-head-greeting strong,html[data-theme="dark"] .mock-panel h2{color:#f4f1ff}
html[data-theme="dark"] .mock-head-greeting span{color:#bab7d7}
html[data-theme="dark"] .mock-month,html[data-theme="dark"] .mock-market-select,html[data-theme="dark"] .mock-notifications{background:#20243e;border-color:#494165;color:#f4efff}
html[data-theme="dark"] .mock-month select,html[data-theme="dark"] .mock-market-select select{color:#f4efff;background:#20243e}
html[data-theme="dark"] .mock-panel{background:#191e39;border-color:#383451}
html[data-theme="dark"] .mock-kpi{border-color:#3b355d}
html[data-theme="dark"] .mock-kpi.purple{background:linear-gradient(118deg,#382459,#26223e)}
html[data-theme="dark"] .mock-kpi.blue{background:linear-gradient(118deg,#1d3c55,#1b2c44)}
html[data-theme="dark"] .mock-kpi.green{background:linear-gradient(118deg,#18473b,#19362f)}
html[data-theme="dark"] .mock-kpi.orange{background:linear-gradient(118deg,#4c3626,#30283a)}
html[data-theme="dark"] .mock-kpi.red{background:linear-gradient(118deg,#4c2b42,#302239)}
html[data-theme="dark"] .mock-kpi .mock-kpi-top span,html[data-theme="dark"] .mock-kpi .mock-kpi-bottom strong{color:#f5f1ff}
html[data-theme="dark"] .mock-market-row .name,html[data-theme="dark"] .mock-market-row .count{color:#f4f0ff}
html[data-theme="dark"] .mock-market-row .pct{background:#30294c;color:#d9caff}
html[data-theme="dark"] .mock-market-row.highlight{background:#30234c;outline-color:#5b4390}
html[data-theme="dark"] .mock-market-row .track{background:#35304e}
html[data-theme="dark"] .mock-globe-callout{background:rgba(28,28,57,.94);border-color:#5b478d}
html[data-theme="dark"] .mock-globe-callout small{color:#c2b9df}
html[data-theme="dark"] .mock-chart-grid{background:repeating-linear-gradient(to top,transparent 0,transparent calc(25% - 1px),#343350 calc(25% - 1px),#343350 25%)}
html[data-theme="dark"] .mock-buyers-table th{background:#20223d;color:#b9b3d7}
html[data-theme="dark"] .mock-buyers-table .num{color:#f1eaff}
html[data-theme="dark"] .mock-donut-center{background:#191e39}
html[data-theme="dark"] .mock-donut-legend .item{border-bottom-color:#393552}
html[data-theme="dark"] .mock-action{background:#27213f;border-color:#4a3c67;color:#e4d5ff}
html[data-theme="dark"] .mock-action:nth-child(1){background:linear-gradient(135deg,#7e2cf0,#6121d9);color:#fff}
html[data-theme="dark"] .mock-action:nth-child(2){background:#1e3449;color:#9ad7ff}
html[data-theme="dark"] .mock-action:nth-child(3){background:#1d3b32;color:#a1edc6}
html[data-theme="dark"] .mock-action:nth-child(5){background:#42283c;color:#ffb5cc}
html[data-theme="dark"] .mock-action:nth-child(6){background:#1f3348;color:#a3d9ff}
html[data-theme="dark"] .mock-action:nth-child(7){background:#272b40;color:#c3c9e9}
html[data-theme="dark"] .mock-alerts{background:#34202e;border-color:#673b50;color:#ffb5c4}
html[data-theme="dark"] .page-login .loginwrap{background:linear-gradient(145deg,#0e1126,#1a1638)}
html[data-theme="dark"] .page-login .login-visual{background:linear-gradient(145deg,#1c1638,#2b2051);color:#f6f0ff}
html[data-theme="dark"] .page-login .login-visual h1,html[data-theme="dark"] .page-login .login-visual .logo{color:#f8f4ff}
html[data-theme="dark"] .page-login .login-visual p{color:#d3c8ec}
html[data-theme="dark"] .page-login .login{background:#1c1f3c;border-color:#463b63}
html[data-theme="dark"] .page-login .login h1{color:#f5f1ff}
html[data-theme="dark"] .page-login .login-benefits span{background:#33294b;color:#e1d4ff;border-color:#4e3d6a}
@media(max-width:1450px){.mock-kpis{gap:9px}.mock-kpi{padding:12px}.mock-kpi .mock-kpi-top span{font-size:10px}.mock-market-layout{grid-template-columns:minmax(170px,.9fr) minmax(190px,1fr)}.mockup-globe{max-height:240px}.mock-action{font-size:9px}.mock-head-greeting strong{font-size:23px}}
@media(max-width:1250px){.mock-grid,.mock-grid.secondary{grid-template-columns:1fr}.mock-market-layout{grid-template-columns:1fr 1fr}.mock-kpis{grid-template-columns:repeat(3,minmax(0,1fr))}.mock-actions{grid-template-columns:repeat(4,minmax(0,1fr))}.mock-head-greeting strong{font-size:21px}}
@media(max-width:1050px){.shell{grid-template-columns:minmax(0,1fr)}.sidebar{width:auto;height:auto;position:relative;padding:13px}.sidebar nav{display:flex;flex-wrap:wrap;overflow:visible}.sidebar nav a{white-space:nowrap}.sidebar .nav-heading{display:none}.sidebar-foot{display:none}.appbar{padding:14px;min-height:70px;height:auto;flex-wrap:wrap}.appbar-actions{flex-wrap:wrap}.page-login .loginwrap{grid-template-columns:1fr}.page-login .login-visual{display:none}.page-login .mobile-logo{display:block}}
@media(max-width:680px){.mock-kpis{grid-template-columns:repeat(2,minmax(0,1fr))}.mock-market-layout{grid-template-columns:1fr}.mock-globe-wrap{min-height:230px}.mock-actions{grid-template-columns:repeat(2,minmax(0,1fr))}.mock-donut-area{flex-wrap:wrap}.mock-head-greeting{width:100%}.mock-head-greeting strong{font-size:22px}.mock-sync{padding:9px}.mock-panel{padding:13px}.mock-kpi{min-height:105px}.mock-kpi .mock-kpi-bottom strong{font-size:21px}.content{padding:12px}}
@media(prefers-reduced-motion:reduce){.mock-chart-bar,.mock-action,.mock-market-row{transition:none}}

/* v11.1 visual fidelity: crisp outline icon system, reliable flags, spacing and polish. */
.ui-icon{display:inline-block;vertical-align:middle;flex:none;stroke:currentColor;overflow:visible}
.sidebar nav a .nav-icon{width:20px;height:20px;display:inline-flex;align-items:center;justify-content:center;flex:0 0 20px}
.sidebar nav a .nav-icon svg{width:17px;height:17px;stroke-width:1.9}
.sidebar nav a{display:flex;align-items:center;letter-spacing:-.05px}
.sidebar nav a.active .nav-icon svg{stroke-width:2.1}
.sidebar nav a:hover .nav-icon{color:#6e2bdf}
.sidebar nav a.active:hover .nav-icon{color:#fff}
.mock-kpi .mock-kpi-icon{width:40px;height:40px;border-radius:14px}
.mock-kpi .mock-kpi-icon .ui-icon{stroke-width:2.1}
.mock-kpi .mock-kpi-top .mock-kpi-label{font-size:12px;line-height:1.3;letter-spacing:-.1px}
.mock-kpi .mock-kpi-deco{right:-12px;bottom:-19px;transform:rotate(-16deg);opacity:.13;line-height:1}
.mock-kpi .mock-kpi-deco .ui-icon{width:87px;height:87px;stroke-width:1.2}
.mock-kpi.purple .mock-kpi-deco{color:#7b35ed}
.mock-kpi.blue .mock-kpi-deco{color:#1395e5}
.mock-kpi.green .mock-kpi-deco{color:#00aa68}
.mock-kpi.orange .mock-kpi-deco{color:#db8615}
.mock-kpi.red .mock-kpi-deco{color:#e83b70}
.mock-market-row .flag{width:29px;height:23px;display:inline-flex;align-items:center;justify-content:center}
.country-flag-img{display:block;width:27px;height:19px;object-fit:cover;border-radius:3px;border:1px solid rgba(34,36,70,.09);box-shadow:0 2px 5px rgba(20,25,54,.12)}
.mock-globe-callout .flag{width:31px;height:25px;display:inline-flex;align-items:center;justify-content:center;flex:none}
.mock-globe-callout .country-flag-img{width:30px;height:21px;border-radius:3px}
.flag-fallback{color:#7b37e8}
.mock-panel-head h2{display:flex;align-items:center;gap:8px}
.mock-panel-head h2 .ui-icon{color:#7831e8;stroke-width:2}
.mock-market-row{grid-template-columns:30px minmax(0,1fr) 62px 48px;column-gap:8px;min-height:33px}
.mock-market-row .name{letter-spacing:-.1px}
.mock-market-row .track{height:7px}
.mock-globe-callout{gap:10px}
.mock-action .ico{display:grid;place-items:center;width:31px;height:31px;border-radius:10px;background:rgba(119,45,238,.08)}
.mock-action .ico .ui-icon{width:19px;height:19px;stroke-width:2}
.mock-action:nth-child(1) .ico{background:rgba(255,255,255,.2)}
.mock-sync{display:inline-flex;align-items:center;justify-content:center;gap:7px}
.mock-sync .ui-icon{stroke-width:2.2}
.mock-notifications .ui-icon{stroke-width:1.8}
.mock-market-select .globe-icon{display:flex;align-items:center;justify-content:center;color:#7130e8}
.mock-month small{display:flex;align-items:center;gap:5px}
.theme-toggle{display:inline-flex;align-items:center;gap:6px}
.theme-icon{display:inline-flex;align-items:center;justify-content:center}
.theme-icon .sun-svg{display:none}
html[data-theme="dark"] .theme-icon .moon-svg{display:none}
html[data-theme="dark"] .theme-icon .sun-svg{display:inline-block}
html[data-theme="dark"] .country-flag-img{border-color:rgba(255,255,255,.18);box-shadow:0 2px 6px rgba(0,0,0,.25)}
html[data-theme="dark"] .mock-kpi .mock-kpi-icon .ui-icon{color:inherit}
html[data-theme="dark"] .mock-action .ico{background:rgba(255,255,255,.08)}
html[data-theme="dark"] .mock-action:nth-child(1) .ico{background:rgba(255,255,255,.2)}
@media(max-width:1100px){.mock-kpi .mock-kpi-top .mock-kpi-label{font-size:11px}.mock-market-row{column-gap:5px}}
@media(max-width:650px){.mock-kpi .mock-kpi-icon{width:36px;height:36px}.mock-kpi .mock-kpi-deco .ui-icon{width:64px;height:64px}.mock-globe-callout .country-flag-img{width:27px;height:19px}}

'''
MOCKUP_JS = r'''
<script>
(function(){
 const WORLD=''' + WORLD_POLYGONS_JSON + r''';
 /* v12 globe: eases from market to market, lights the country and shows its
    deliveries. Projection uses precomputed sin/cos (no trig per point per frame),
    draws land as one path, caps ~45 fps and sleeps when off-screen or hidden. */
 var R=Math.PI/180,TAU=Math.PI*2;
 var reduced=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
 var HUB={code:'MAROC',lon:-7.09,lat:31.79};
 var IDLE=[[-7.09,31.79],[31.24,30.04],[15.26,-4.32],[9.47,0.39],[35.5,33.89],[7.49,9.07],[44.37,33.31],[10.75,36.8]];
 var POLYS=null,GRID=null;
 function trig(lon,lat){var a=lon*R,b=lat*R;return [Math.cos(a),Math.sin(a),Math.cos(b),Math.sin(b)]}
 function prep(){
  if(POLYS)return;
  POLYS=WORLD.map(function(poly){
   var n=poly.length,cl=new Float32Array(n),sl=new Float32Array(n),cb=new Float32Array(n),sb=new Float32Array(n),mx=0,my=0;
   for(var i=0;i<n;i++){var t=trig(poly[i][0],poly[i][1]);cl[i]=t[0];sl[i]=t[1];cb[i]=t[2];sb[i]=t[3];mx+=poly[i][0];my+=poly[i][1]}
   var span=0;for(var j=0;j<n;j++){span=Math.max(span,Math.abs(poly[j][0]-mx/n),Math.abs(poly[j][1]-my/n))}
   return {n:n,cl:cl,sl:sl,cb:cb,sb:sb,c:trig(mx/n,my/n),span:span};
  });
  GRID=[];
  for(var lat=-60;lat<=60;lat+=20){var line=[];for(var lon=-180;lon<=180;lon+=4)line.push(trig(lon,lat));GRID.push(line)}
  for(var lo=-180;lo<180;lo+=20){var l2=[];for(var la=-84;la<=84;la+=4)l2.push(trig(lo,la));GRID.push(l2)}
 }
 function inPoly(lon,lat,poly){var inside=false;for(var i=0,j=poly.length-1;i<poly.length;j=i++){var xi=poly[i][0],yi=poly[i][1],xj=poly[j][0],yj=poly[j][1];if(((yi>lat)!==(yj>lat))&&(lon<(xj-xi)*(lat-yi)/(yj-yi)+xi))inside=!inside}return inside}
 function findPoly(lon,lat){for(var i=0;i<WORLD.length;i++){if(inPoly(lon,lat,WORLD[i]))return i}return -1}
 function ease(t){return t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2}
 function wrap(d){while(d>180)d-=360;while(d<-180)d+=360;return d}
 var globes=[];

 function Globe(canvas){
  var ctx=canvas.getContext('2d');if(!ctx)return null;prep();
  var night=canvas.getAttribute('data-variant')==='night';
  var markets=[],src=canvas.getAttribute('data-markets');
  if(src){try{markets=JSON.parse((document.getElementById(src)||{}).textContent||'[]')}catch(e){markets=[]}}
  markets=markets.filter(function(m){return isFinite(m.lon)&&isFinite(m.lat)});
  markets.forEach(function(m){m.t=trig(m.lon,m.lat);m.poly=findPoly(m.lon,m.lat)});
  var hub=markets.filter(function(m){return m.code===HUB.code})[0]||{lon:HUB.lon,lat:HUB.lat,t:trig(HUB.lon,HUB.lat)};
  var idle=IDLE.map(function(p){return {t:trig(p[0],p[1])}});
  var box=canvas.closest('.mock-globe-wrap');
  var callout=box&&box.querySelector('.mock-globe-callout');
  var dots=box&&box.querySelector('.globe-dots');
  var rows=[].slice.call(document.querySelectorAll('.mock-market-row[data-market]'));
  var W=0,H=0,dpr=1,visible=true,t0=performance.now(),last=0;
  function size(){var r=canvas.getBoundingClientRect();dpr=Math.min(2,window.devicePixelRatio||1);var w=Math.max(160,Math.round(r.width*dpr)),h=Math.max(160,Math.round((r.height||r.width)*dpr));if(w!==canvas.width||h!==canvas.height){canvas.width=w;canvas.height=h}W=canvas.width;H=canvas.height}
  size();if(window.ResizeObserver)new ResizeObserver(size).observe(canvas);
  if(window.IntersectionObserver)new IntersectionObserver(function(es){visible=es[0].isIntersecting}).observe(canvas);
  var view={lon:18,lat:12},from=null,to=null,tStart=0,DUR=1500,HOLD=3300,idx=-1,nextAt=0,pausedUntil=0,arrive=0;
  function tilt(lat){return Math.max(-28,Math.min(34,lat*.82))}
  function animateNum(el,target){var s=performance.now(),dur=650;function st(now){var k=Math.min(1,(now-s)/dur),e=1-Math.pow(1-k,3);el.textContent=Math.round(target*e).toLocaleString('en-US')+' livraisons';if(k<1)requestAnimationFrame(st)}if(reduced){el.textContent=target.toLocaleString('en-US')+' livraisons'}else requestAnimationFrame(st)}
  function ui(m){
   var listed=rows.some(function(r){return r.dataset.market===m.code});
   rows.forEach(function(r){r.classList.toggle('is-active',r.dataset.market===m.code||(!listed&&r.dataset.market==='OTHER'))});
   if(dots)[].forEach.call(dots.children,function(b,k){b.classList.toggle('on',k===idx)});
   if(!callout)return;
   callout.classList.add('swap');
   setTimeout(function(){
    var f=callout.querySelector('[data-g=flag]'),n=callout.querySelector('[data-g=name]'),c=callout.querySelector('[data-g=count]'),s=callout.querySelector('[data-g=share]');
    if(f)f.innerHTML=m.flag||'';if(n)n.textContent=m.name;if(s)s.textContent=m.share+' du total';if(c)animateNum(c,m.deliveries|0);
    callout.classList.remove('swap');
   },reduced?0:200);
  }
  function focus(i,manual,instant){
   if(!markets.length)return;idx=(i+markets.length)%markets.length;var m=markets[idx];
   var target={lon:view.lon+wrap(m.lon-view.lon),lat:tilt(m.lat)};
   tStart=performance.now();
   if(instant||reduced){view=target;from=to=null;arrive=tStart}else{from={lon:view.lon,lat:view.lat};to=target;arrive=tStart+DUR}
   nextAt=arrive+HOLD;if(manual)pausedUntil=tStart+12000;ui(m);
  }
  if(dots&&markets.length>1)markets.forEach(function(m,k){var b=document.createElement('button');b.type='button';b.title=m.name;b.setAttribute('aria-label','Afficher '+m.name+' sur le globe');b.addEventListener('click',function(){focus(k,true)});dots.appendChild(b)});
  rows.forEach(function(r){r.addEventListener('click',function(){var k=-1;markets.forEach(function(m,j){if(k<0&&m.code===r.dataset.market)k=j});if(k<0&&r.dataset.market==='OTHER'){var top=rows.map(function(x){return x.dataset.market});markets.forEach(function(m,j){if(k<0&&top.indexOf(m.code)<0)k=j})}if(k>-1)focus(k,true)})});

  var o=[0,0,0];
  function render(now){
   var cx=W/2,cy=H/2,rad=Math.min(W,H)*.42,dark=night||document.documentElement.dataset.theme==='dark';
   var l0=view.lon*R,p0=view.lat*R,cl0=Math.cos(l0),sl0=Math.sin(l0),cp=Math.cos(p0),sp=Math.sin(p0);
   function P(t){var ca=t[0]*cl0+t[1]*sl0,sa=t[1]*cl0-t[0]*sl0;o[0]=cx+rad*t[2]*sa;o[1]=cy-rad*(cp*t[3]-sp*t[2]*ca);o[2]=sp*t[3]+cp*t[2]*ca;return o}
   function Pp(p,i){var ca=p.cl[i]*cl0+p.sl[i]*sl0,sa=p.sl[i]*cl0-p.cl[i]*sl0;o[0]=cx+rad*p.cb[i]*sa;o[1]=cy-rad*(cp*p.sb[i]-sp*p.cb[i]*ca);o[2]=sp*p.sb[i]+cp*p.cb[i]*ca}
   ctx.clearRect(0,0,W,H);
   var halo=ctx.createRadialGradient(cx,cy,rad*.92,cx,cy,rad*1.22);
   halo.addColorStop(0,dark?'rgba(168,85,247,.38)':'rgba(139,92,246,.24)');halo.addColorStop(1,'rgba(139,92,246,0)');
   ctx.fillStyle=halo;ctx.beginPath();ctx.arc(cx,cy,rad*1.22,0,TAU);ctx.fill();
   var oc=ctx.createRadialGradient(cx-rad*.36,cy-rad*.42,rad*.05,cx,cy,rad*1.05);
   if(dark){oc.addColorStop(0,'#41308a');oc.addColorStop(.55,'#21195a');oc.addColorStop(1,'#0e0b2c')}else{oc.addColorStop(0,'#ffffff');oc.addColorStop(.6,'#efe6ff');oc.addColorStop(1,'#d5c1ff')}
   ctx.fillStyle=oc;ctx.beginPath();ctx.arc(cx,cy,rad,0,TAU);ctx.fill();
   ctx.save();ctx.beginPath();ctx.arc(cx,cy,rad,0,TAU);ctx.clip();
   ctx.lineWidth=.7*dpr;ctx.strokeStyle=dark?'rgba(196,181,253,.13)':'rgba(124,58,237,.11)';ctx.beginPath();
   for(var g=0;g<GRID.length;g++){var run=false,line=GRID[g];for(var q=0;q<line.length;q++){P(line[q]);if(o[2]>0){if(run)ctx.lineTo(o[0],o[1]);else{ctx.moveTo(o[0],o[1]);run=true}}else run=false}}
   ctx.stroke();
   ctx.beginPath();
   for(var pi=0;pi<POLYS.length;pi++){var p=POLYS[pi];P(p.c);if(o[2]<-.25-p.span*R)continue;var started=false;
    for(var i=0;i<p.n;i++){Pp(p,i);if(o[2]>.004){if(started)ctx.lineTo(o[0],o[1]);else{ctx.moveTo(o[0],o[1]);started=true}}else if(started){ctx.closePath();started=false}}
    if(started)ctx.closePath()}
   ctx.fillStyle=dark?'#7a4fe0':'#9a63f8';ctx.fill();
   ctx.lineWidth=.6*dpr;ctx.strokeStyle=dark?'rgba(221,200,255,.32)':'rgba(255,255,255,.75)';ctx.stroke();
   var m=idx>-1?markets[idx]:null,settle=m?Math.min(1,Math.max(0,(now-arrive+400)/600)):0;
   if(m&&m.poly>-1){var hp=POLYS[m.poly],st=false;ctx.beginPath();
    for(var k=0;k<hp.n;k++){Pp(hp,k);if(o[2]>.004){if(st)ctx.lineTo(o[0],o[1]);else{ctx.moveTo(o[0],o[1]);st=true}}else if(st){ctx.closePath();st=false}}
    if(st)ctx.closePath();
    ctx.shadowColor='rgba(236,72,153,.85)';ctx.shadowBlur=16*dpr*settle;ctx.fillStyle='rgba(236,72,153,'+(.55+.4*settle)+')';ctx.fill();ctx.shadowBlur=0;
    ctx.lineWidth=1.2*dpr;ctx.strokeStyle='rgba(255,255,255,.9)';ctx.stroke()}
   var pts=markets.length?markets:idle,hb=P(hub.t).slice(),phase=(now-t0)/1000;
   pts.forEach(function(pt,j){
    if(pt===hub)return;var q=P(pt.t);if(q[2]<=0||hb[2]<=0)return;var x=q[0],y=q[1];
    var mx=(x+hb[0])/2,my=(y+hb[1])/2,dx=mx-cx,dy=my-cy,dl=Math.hypot(dx,dy)||1,lift=Math.hypot(x-hb[0],y-hb[1])*.32;
    var qx=mx+dx/dl*lift,qy=my+dy/dl*lift,on=(pt===m);
    ctx.beginPath();ctx.moveTo(hb[0],hb[1]);ctx.quadraticCurveTo(qx,qy,x,y);
    if(on){var gr=ctx.createLinearGradient(hb[0],hb[1],x,y);gr.addColorStop(0,'rgba(255,255,255,.95)');gr.addColorStop(1,'rgba(244,114,182,.95)');ctx.strokeStyle=gr;ctx.lineWidth=2.2*dpr}
    else{ctx.strokeStyle=dark?'rgba(233,213,255,.28)':'rgba(255,255,255,.75)';ctx.lineWidth=1.1*dpr}
    ctx.stroke();
    if(on||!markets.length){var u=((phase*(on?.55:.3))+j*.17)%1,v=1-u,px=v*v*hb[0]+2*v*u*qx+u*u*x,py=v*v*hb[1]+2*v*u*qy+u*u*y;
     ctx.beginPath();ctx.arc(px,py,(on?2.8:2)*dpr,0,TAU);ctx.fillStyle='#fff';ctx.shadowColor=on?'#f472b6':'#fff';ctx.shadowBlur=10*dpr;ctx.fill();ctx.shadowBlur=0}
   });
   pts.forEach(function(pt){var q=P(pt.t);if(q[2]<=0)return;var on=(pt===m);
    if(on){var pulse=(phase%1.6)/1.6;ctx.beginPath();ctx.arc(q[0],q[1],(5+15*pulse)*dpr,0,TAU);ctx.strokeStyle='rgba(244,114,182,'+(.8*(1-pulse))+')';ctx.lineWidth=2*dpr;ctx.stroke()}
    ctx.beginPath();ctx.arc(q[0],q[1],(on?4.5:2.6)*dpr,0,TAU);ctx.fillStyle=on?'#fff':(dark?'rgba(255,255,255,.85)':'#ffffff');ctx.shadowColor=on?'#ec4899':'rgba(124,58,237,.6)';ctx.shadowBlur=(on?14:6)*dpr;ctx.fill();ctx.shadowBlur=0});
   if(m&&settle>0){var q2=P(m.t);if(q2[2]>0){
    var label=(m.deliveries|0).toLocaleString('en-US')+' DLV',fs=11*dpr;ctx.font='800 '+fs+'px Inter,"Segoe UI",Arial,sans-serif';
    var tw=ctx.measureText(label).width,bw=tw+16*dpr,bh=22*dpr,bx=Math.min(W-bw-4*dpr,Math.max(4*dpr,q2[0]-bw/2)),by=q2[1]-bh-12*dpr;
    ctx.globalAlpha=settle;ctx.fillStyle=dark?'rgba(17,12,44,.88)':'rgba(255,255,255,.95)';ctx.shadowColor='rgba(76,29,149,.35)';ctx.shadowBlur=12*dpr;
    ctx.beginPath();if(ctx.roundRect)ctx.roundRect(bx,by,bw,bh,bh/2);else ctx.rect(bx,by,bw,bh);ctx.fill();ctx.shadowBlur=0;
    ctx.fillStyle=dark?'#f5d0fe':'#6d28d9';ctx.textBaseline='middle';ctx.fillText(label,bx+8*dpr,by+bh/2+.5);ctx.globalAlpha=1}}
   ctx.restore();
   var sh=ctx.createRadialGradient(cx-rad*.34,cy-rad*.36,rad*.08,cx,cy,rad);
   sh.addColorStop(0,'rgba(255,255,255,.22)');sh.addColorStop(.7,'rgba(124,58,237,0)');sh.addColorStop(1,dark?'rgba(5,3,20,.55)':'rgba(91,33,182,.16)');
   ctx.fillStyle=sh;ctx.beginPath();ctx.arc(cx,cy,rad,0,TAU);ctx.fill();
   ctx.beginPath();ctx.arc(cx,cy,rad,0,TAU);ctx.strokeStyle=dark?'rgba(216,180,254,.4)':'rgba(139,92,246,.28)';ctx.lineWidth=1.2*dpr;ctx.stroke();
  }
  function frame(now){
   if(visible&&!document.hidden&&now-last>=22){
    last=now;
    if(from&&to){var k=Math.min(1,(now-tStart)/DUR),e=ease(k);view={lon:from.lon+(to.lon-from.lon)*e,lat:from.lat+(to.lat-from.lat)*e};if(k>=1)from=to=null}
    else if(!markets.length&&!reduced){view={lon:12+Math.sin((now-t0)/16000)*22,lat:14}}
    if(markets.length>1&&!reduced&&now>nextAt&&now>pausedUntil)focus(idx+1,false);
    render(now);
   }
   if(!reduced||from)requestAnimationFrame(frame);
  }
  if(markets.length)focus(0,false,true);
  render(performance.now());requestAnimationFrame(frame);
  return {focusCode:function(code){if(!code){pausedUntil=0;nextAt=performance.now();return}var k=-1;markets.forEach(function(m,j){if(k<0&&m.code===code)k=j});if(k>-1)focus(k,true)},redraw:function(){render(performance.now())}};
 }
 function boot(){document.querySelectorAll('canvas.mockup-globe').forEach(function(c){var g=Globe(c);if(g)globes.push(g)})}
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot);else boot();
 if(reduced)new MutationObserver(function(){globes.forEach(function(g){g.redraw()})}).observe(document.documentElement,{attributes:true,attributeFilter:['data-theme']});
 window.focusMarket=function(code){
   globes.forEach(function(g){g.focusCode(code)});
   var panel=document.getElementById('mock-market-panel');
   if(panel)panel.scrollIntoView({behavior:reduced?'auto':'smooth',block:'center'});
 };
})();
</script>
'''
