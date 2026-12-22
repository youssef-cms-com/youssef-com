from __future__ import annotations
import os,secrets,math,hashlib,hmac,gzip,re
from contextvars import ContextVar
from email.parser import BytesParser
from email.policy import default
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from urllib.parse import urlparse,parse_qs
from http.cookies import SimpleCookie
from pathlib import Path
from app import *
from prism_theme import PRISM_CSS, PRISM_JS
from mockup_v11 import MOCKUP_CSS, MOCKUP_JS
from mockup_dashboard import render_dashboard
from ui_v12 import V12_CSS, V12_JS, V12_HEAD_JS, SPECULATION_RULES
from ui_assets import ui_icon, country_flag
from import_undo import import_delete_preview, remove_active_import
import stock
from ui_stock import STOCK_CSS, STOCK_JS, stock_body, upload_body

HOST=os.getenv('HOST','0.0.0.0'); PORT=int(os.getenv('PORT','5000'))
ADMIN_EMAIL=os.getenv('ADMIN_EMAIL','admin@youssef.com').lower(); ADMIN_PASSWORD=os.getenv('ADMIN_PASSWORD',''); SESS={}
REQUEST_USER=ContextVar('request_user',default=None)
APP_CSS = r''':root{--nav:#102e57;--nav2:#0b2447;--blue:#4c8ffb;--blue-soft:#edf5ff;--green:#2eb98f;--green-soft:#eaf9f4;--teal:#37aab8;--teal-soft:#eaf8fa;--violet:#8a76e8;--violet-soft:#f1effd;--amber:#e9a23b;--amber-soft:#fff7e8;--coral:#e77d71;--coral-soft:#fff0ee;--ink:#17304f;--muted:#6f8197;--bg:#f4f7fb;--card:#fff;--line:#e5ebf2;--shadow:0 12px 34px rgba(29,55,90,.07)}*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;font-family:Inter,Segoe UI,Arial,sans-serif;background:var(--bg);color:var(--ink)}a{color:inherit;text-decoration:none}.shell{display:grid;grid-template-columns:245px 1fr;min-height:100vh}.sidebar{background:linear-gradient(180deg,var(--nav),var(--nav2));color:#dbe8f7;padding:24px 18px;position:sticky;top:0;height:100vh;display:flex;flex-direction:column}.logo{display:flex;align-items:center;gap:10px;margin:0 8px 30px;color:#fff}.logo-mark{width:38px;height:38px;border-radius:12px;background:linear-gradient(135deg,#82a8ff,#72e2c5);display:grid;place-items:center;box-shadow:0 8px 20px rgba(47,126,220,.28)}.logo-mark svg{width:27px;height:27px;fill:#fff}.logo-mark .logo-cut{fill:#15345c}.logo b{display:block;font-size:17px;letter-spacing:.3px}.logo small{display:block;font-size:10px;color:#9eb5cf;margin-top:2px}.sidebar nav a{display:flex;align-items:center;gap:11px;padding:11px 12px;border-radius:12px;margin:4px 0;color:#bed0e5;font-size:13px;font-weight:700}.sidebar nav a span{width:24px;text-align:center;color:#8fb3db;font-size:16px}.sidebar nav a:hover{background:rgba(255,255,255,.08);color:#fff}.nav-sep{height:1px;background:rgba(255,255,255,.1);margin:15px 8px}.sidebar-foot{margin-top:auto;padding:14px 12px;border:1px solid rgba(255,255,255,.09);border-radius:14px;background:rgba(255,255,255,.04)}.sidebar-foot b,.sidebar-foot span{display:block}.sidebar-foot b{font-size:12px}.sidebar-foot span{font-size:10px;color:#9db3ce;margin-top:3px}.workspace{min-width:0}.appbar{height:68px;background:rgba(255,255,255,.92);border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:space-between;padding:0 30px;position:sticky;top:0;z-index:5;backdrop-filter:blur(8px)}.appbar strong{display:block;font-size:15px}.eyebrow{display:block;font-size:10px;letter-spacing:.9px;text-transform:uppercase;color:#8494a7;font-weight:800;margin-bottom:5px}.eyebrow.light{color:#a5bfdd}.appbar-actions{display:flex;align-items:center;gap:14px}.live-dot{font-size:11px;font-weight:700;color:#2e9c7e;background:#eaf8f3;padding:7px 10px;border-radius:999px}.admin-chip{width:34px;height:34px;border-radius:50%;background:#153967;color:#fff;display:grid;place-items:center;font-weight:800;font-size:11px}.content{padding:28px 30px 60px;max-width:1660px;width:100%;margin:auto}.hero,.buyer-hero{display:flex;align-items:flex-start;justify-content:space-between;gap:24px;margin:4px 0 24px}.hero h1,.buyer-hero h1{font-size:30px;line-height:1.15;margin:0 0 8px;letter-spacing:-.5px}.hero p,.buyer-hero p{margin:0;color:var(--muted);font-size:13px}.hero-badge{min-width:125px;background:#fff;border:1px solid var(--line);border-radius:16px;padding:13px 16px;box-shadow:var(--shadow)}.hero-badge span,.hero-badge small{display:block;color:var(--muted);font-size:10px}.hero-badge strong{display:block;font-size:18px;margin:4px 0}.kpis{display:grid;gap:14px;margin:0 0 18px}.kpis.six{grid-template-columns:repeat(6,minmax(150px,1fr))}.kpi{background:#fff;border:1px solid var(--line);border-radius:17px;padding:17px;box-shadow:var(--shadow);position:relative;overflow:hidden}.kpi:before{content:"";position:absolute;left:0;top:0;bottom:0;width:4px;background:var(--blue)}.kpi.green:before{background:var(--green)}.kpi.violet:before{background:var(--violet)}.kpi.teal:before{background:var(--teal)}.kpi.amber:before{background:var(--amber)}.kpi.coral:before{background:var(--coral)}.kpi span{font-size:10px;text-transform:uppercase;letter-spacing:.55px;color:#7f8fa1;font-weight:800}.kpi strong{display:block;font-size:20px;margin:8px 0 4px;color:#19385f}.kpi small{font-size:10.5px;color:#8695a7}.kpi.featured{background:linear-gradient(145deg,#ecfaf6,#f9fffd);border-color:#cfeee5}.kpi.featured strong{color:#188266;font-size:22px}.panel{background:var(--card);border:1px solid var(--line);border-radius:18px;box-shadow:var(--shadow);padding:19px;margin:15px 0}.panel h2{font-size:16px;margin:0;color:#1d385a}.panel-head{display:flex;align-items:center;justify-content:space-between;gap:16px;margin-bottom:16px}.panel-head .eyebrow{margin-bottom:4px}.analytics-grid{display:grid;grid-template-columns:1fr 1fr;gap:15px}.buyer-analytics{grid-template-columns:1.05fr 1.05fr .9fr .9fr}.grid2{display:grid;grid-template-columns:1fr 1fr;gap:15px}.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:15px}.bar-chart{display:flex;flex-direction:column;gap:13px}.chart-row{display:grid;gap:6px}.chart-label{display:flex;justify-content:space-between;gap:12px;font-size:11px}.chart-label span{color:#536b86;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.chart-label b{color:#28496d;font-variant-numeric:tabular-nums}.chart-track{height:9px;background:#eef3f8;border-radius:99px;overflow:hidden}.chart-track i{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,#63a3ff,#75cfbd)}.donut-wrap{display:flex;align-items:center;justify-content:center;gap:25px;min-height:210px}.donut{width:138px;height:138px;border-radius:50%;display:grid;place-items:center;position:relative}.donut:after{content:"";position:absolute;width:90px;height:90px;border-radius:50%;background:#fff}.donut>div{position:relative;z-index:1;text-align:center}.donut small{display:block;color:var(--muted);font-size:9px}.donut strong{font-size:12px}.donut-legend{min-width:120px}.donut-legend div{display:grid;grid-template-columns:10px 1fr auto;gap:7px;align-items:center;font-size:10px;padding:6px 0}.donut-legend i{width:8px;height:8px;border-radius:50%}.donut-legend span{color:var(--muted)}.donut-legend b{font-variant-numeric:tabular-nums}.insight-panel{background:linear-gradient(145deg,#f8fbff,#f5fbfa)}.insights{margin:12px 0 0;padding-left:19px;color:#506982;font-size:11.5px;line-height:1.55}.insights li{margin:8px 0}.soft-stats{display:flex;gap:9px}.soft-stats span{font-size:10px;background:#f3f6fa;padding:7px 10px;border-radius:9px;color:var(--muted)}.soft-stats b{color:#345575}.table-wrap{overflow:auto}table{width:100%;border-collapse:collapse;font-size:12px}th{font-size:9.5px;text-transform:uppercase;letter-spacing:.5px;color:#8091a4;text-align:left;padding:10px 9px;border-bottom:1px solid var(--line);white-space:nowrap}td{padding:11px 9px;border-bottom:1px solid #edf1f5;vertical-align:middle}tbody tr:hover{background:#fafcfe}td small{display:block;font-size:9px;color:var(--muted);margin-top:3px}.num{text-align:right;font-variant-numeric:tabular-nums}.positive{color:#21866d!important}.negative{color:#c75d67!important}.empty{color:var(--muted);text-align:center;padding:30px}.buyer-link{display:flex;align-items:center;gap:9px}.buyer-link strong{font-size:11.5px}.avatar{width:31px;height:31px;border-radius:10px;background:linear-gradient(135deg,#dfeaff,#dff7f1);display:grid;place-items:center;color:#315b88;font-size:10px;font-weight:800;flex:0 0 auto}.avatar.lg{width:42px;height:42px;border-radius:13px;font-size:12px}.avatar.xl{width:56px;height:56px;border-radius:16px;font-size:15px}.pill{display:inline-flex;align-items:center;border-radius:999px;background:#eaf8f3;color:#27856d;padding:6px 9px;font-size:9px;font-weight:800;white-space:nowrap}.pill.former{background:#f1effb;color:#7564b7}.pill.warn{background:#fff4df;color:#996620}.pill.good{background:#eaf8f3;color:#27856d}.text-link{font-size:11px;color:#477ec0;font-weight:800}.buyer-title{display:flex;align-items:center;gap:13px}.buyer-title h1{margin-bottom:4px}.bridge{display:grid;grid-template-columns:repeat(6,1fr);gap:10px}.step{background:#f8fafc;border:1px solid var(--line);border-radius:13px;padding:13px}.step small{font-size:9px;color:var(--muted);text-transform:uppercase;letter-spacing:.4px}.step strong{display:block;font-size:16px;margin-top:5px}.step.good{background:#effaf6}.step.danger{background:#fff3f2}.step.final-step{background:linear-gradient(145deg,#eef7ff,#edf9f5);border-color:#cfe3ee}.compact-table td{padding:10px 8px}.buyer-grid{display:grid;grid-template-columns:repeat(4,minmax(220px,1fr));gap:14px}.buyer-card{display:block;background:#fff;border:1px solid var(--line);border-radius:17px;padding:16px;box-shadow:var(--shadow);transition:.2s transform,.2s box-shadow}.buyer-card:hover{transform:translateY(-2px);box-shadow:0 16px 34px rgba(29,55,90,.11)}.buyer-card-top{display:flex;justify-content:space-between}.buyer-card h3{margin:12px 0;font-size:14px}.buyer-metrics{display:grid;grid-template-columns:1fr 1fr;gap:8px}.buyer-metrics span{background:#f8fafc;border-radius:10px;padding:9px}.buyer-metrics small{display:block;color:var(--muted);font-size:9px}.buyer-metrics b{display:block;font-size:11px;margin-top:3px}.add-panel{display:grid;grid-template-columns:.8fr 2fr;align-items:center;gap:20px;background:linear-gradient(145deg,#fff,#f8fbff)}.add-panel p{font-size:11px;margin:5px 0 0}.inline-form{display:grid;grid-template-columns:1.2fr .7fr 1.2fr auto;gap:9px}.product-form{display:grid;grid-template-columns:1.4fr .8fr .8fr .8fr .9fr auto;gap:9px}.field{margin:0 0 13px}.field label{display:block;font-size:10px;color:var(--muted);font-weight:800;margin-bottom:6px}.field input,.field select,input,select{width:100%;padding:10px 11px;border:1px solid #dbe4ed;border-radius:10px;background:#fff;color:var(--ink);outline:none;font:inherit;font-size:11px}.field input:focus,.field select:focus,input:focus,select:focus{border-color:#9ec2ef;box-shadow:0 0 0 3px #edf5ff}.formrow{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}.formrow.two{grid-template-columns:1fr 1fr}.form-actions{margin-top:14px}.btn{display:inline-flex;align-items:center;justify-content:center;border:none;border-radius:10px;background:linear-gradient(135deg,#4f8df2,#5d9cf9);color:#fff;padding:10px 14px;font-weight:800;font-size:11px;cursor:pointer;box-shadow:0 7px 16px rgba(70,130,220,.18)}.muted{color:var(--muted)}.notice{padding:11px;border-radius:10px;background:#fff4df;color:#8d651f;margin:12px 0;font-size:11px}.rule-card p,.info-card p{color:#5f7389;font-size:12px;line-height:1.6}.narrow{max-width:640px}.loginwrap{min-height:100vh;display:grid;grid-template-columns:1.1fr .9fr;background:#f5f8fc}.login-visual{padding:48px 56px;background:linear-gradient(160deg,#123968,#0d274c);color:#fff;display:flex;flex-direction:column;justify-content:space-between;position:relative;overflow:hidden}.login-visual:after{content:"";position:absolute;width:480px;height:480px;border-radius:50%;background:radial-gradient(circle,rgba(102,174,255,.28),rgba(35,91,151,0));right:-120px;bottom:-130px}.login-visual .logo{margin:0;position:relative;z-index:1}.login-visual>div:last-child{max-width:610px;position:relative;z-index:1}.login-visual h1{font-size:40px;line-height:1.1;margin:8px 0 16px;letter-spacing:-1px}.login-visual p{color:#b8c9dc;line-height:1.55}.login{align-self:center;justify-self:center;width:min(420px,84%);background:#fff;border:1px solid var(--line);border-radius:22px;padding:32px;box-shadow:var(--shadow)}.login h1{font-size:28px;margin:4px 0}.mobile-logo{display:none}.login .btn{margin-top:4px}.login .field{margin-top:14px}@media(max-width:1350px){.kpis.six{grid-template-columns:repeat(3,1fr)}.buyer-analytics{grid-template-columns:1fr 1fr}.buyer-grid{grid-template-columns:repeat(3,1fr)}.product-form{grid-template-columns:1fr 1fr 1fr}.product-form .btn{grid-column:span 3}}@media(max-width:1050px){.shell{grid-template-columns:1fr}.sidebar{position:static;height:auto}.sidebar nav{display:flex;flex-wrap:wrap}.sidebar-foot{display:none}.workspace{min-width:0}.kpis.six{grid-template-columns:repeat(2,1fr)}.analytics-grid,.grid2,.grid3,.buyer-analytics{grid-template-columns:1fr}.buyer-grid{grid-template-columns:repeat(2,1fr)}.bridge{grid-template-columns:repeat(3,1fr)}.add-panel{grid-template-columns:1fr}.inline-form{grid-template-columns:1fr 1fr}.loginwrap{grid-template-columns:1fr}.login-visual{display:none}.mobile-logo{display:block}.mobile-logo .logo{color:var(--ink);margin:0 0 20px}.mobile-logo .logo small{color:var(--muted)}}@media(max-width:680px){.content{padding:20px 15px 40px}.appbar{padding:0 15px}.kpis.six,.buyer-grid{grid-template-columns:1fr}.bridge{grid-template-columns:1fr 1fr}.inline-form,.product-form,.formrow,.formrow.two{grid-template-columns:1fr}.product-form .btn{grid-column:auto}.hero,.buyer-hero{flex-direction:column}.donut-wrap{flex-direction:column}.soft-stats{display:none}}

/* v5 effective-date commission history */
.compact-btn{padding:8px 12px;font-size:12px;white-space:nowrap}
.danger-btn{background:#fff1f2;color:#be123c;border:1px solid #fecdd3}
.error-note{border-color:#fecaca;background:#fff1f2;color:#991b1b;margin-bottom:16px}
.rules-layout{align-items:start}
.rule-example{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:18px 0}
.rule-example span,.rule-example strong{padding:12px 14px;border-radius:12px;background:#f7f9fc}
.rule-example strong{color:#1f5fca;background:#eef5ff}
.inline-map{display:flex;gap:8px;align-items:center;min-width:320px}.inline-map select{min-width:150px}.kpi-mini{margin-top:22px;padding:16px 18px;border-radius:16px;background:rgba(255,255,255,.72);display:flex;align-items:baseline;gap:10px}.kpi-mini strong{font-size:28px}.kpi-mini span{color:var(--muted)}

/* v7 controlled African upsell review */
.kpis.four{grid-template-columns:repeat(4,minmax(170px,1fr))}
.upsell-tabs{display:flex;gap:8px;flex-wrap:wrap}.upsell-tab{display:inline-flex;align-items:center;gap:8px;padding:8px 11px;border-radius:999px;background:#f3f6fa;color:#63758a;font-size:10px;font-weight:800}.upsell-tab b{display:grid;place-items:center;min-width:22px;height:22px;padding:0 6px;border-radius:999px;background:#fff;color:#365b84}.upsell-tab.active{background:#eaf2ff;color:#245fbb}.upsell-tab.active b{background:#4f8df2;color:#fff}.decision{display:inline-flex;padding:6px 9px;border-radius:999px;font-size:9px;font-weight:900}.decision.pending{background:#fff4df;color:#94651f}.decision.approved{background:#e8f8f1;color:#218065}.decision.rejected{background:#fff0ef;color:#b65d57}.approve-btn,.reject-btn,.secondary-action{border:0;border-radius:9px;padding:8px 10px;font-size:10px;font-weight:850;cursor:pointer;white-space:nowrap}.approve-btn{background:#e7f8f1;color:#1e7d63}.approve-btn:hover{background:#d6f3e8}.reject-btn{background:#fff0ef;color:#b65252}.reject-btn:hover{background:#ffe2df}.secondary-action{background:#edf2f7;color:#61758d}.actions{display:flex;gap:6px}.bulkbar{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:11px 12px;margin:0 0 12px;border-radius:12px;background:#f8fafc;border:1px solid var(--line)}.bulkbar label{display:flex;align-items:center;gap:7px;font-size:10px;font-weight:800;color:#5e7188}.bulkbar input,.upsell-check{width:auto}.bulkbar>div{display:flex;gap:7px}.upsell-policy{background:linear-gradient(145deg,#fbfdff,#f6fbf9)}.policy-flow{display:flex;align-items:center;gap:9px;flex-wrap:wrap;margin:14px 0}.policy-flow span{padding:9px 11px;border-radius:10px;background:#eef5ff;color:#315e91;font-size:10px;font-weight:800}.policy-flow b{color:#9aa9b8}.upsell-policy p{font-size:11px;color:var(--muted);margin:0;line-height:1.55}.product-cell{min-width:210px;max-width:300px}.product-cell{white-space:normal}
@media(max-width:1050px){.kpis.four{grid-template-columns:repeat(2,1fr)}}
@media(max-width:680px){.kpis.four{grid-template-columns:1fr}.bulkbar{align-items:flex-start;flex-direction:column}.bulkbar>div{flex-wrap:wrap}}

/* v8 period history, carry-forward credit and team status */
.period-switch{display:flex;align-items:center;gap:8px;background:#f6f9fc;border:1px solid var(--line);padding:5px 7px 5px 10px;border-radius:12px}.period-switch small{font-size:9px;color:var(--muted);font-weight:800;text-transform:uppercase;letter-spacing:.4px}.period-switch select{width:auto;min-width:104px;padding:6px 28px 6px 8px;border:0;background:#fff;font-size:11px;font-weight:800}.risk-alert{display:flex;align-items:center;justify-content:space-between;gap:16px;margin:0 0 14px;padding:14px 16px;border:1px solid #ffd2d0;border-radius:14px;background:linear-gradient(145deg,#fff5f4,#fffafa);color:#a84848}.risk-alert b,.risk-alert span{display:block}.risk-alert b{font-size:12px}.risk-alert span{font-size:10.5px;margin-top:4px;color:#9a5b5b}.risk-alert strong{font-size:13px}.risk-alert.critical{border-color:#ffb7b3;background:#fff0ef}.pill.risk{background:#fff0ef;color:#b34d4d}.btn.danger{background:linear-gradient(135deg,#df6a6a,#c75555)}.buyer-card{padding:0;overflow:hidden}.buyer-card-main{display:block;padding:16px}.leave-form{padding:10px 16px 14px;border-top:1px solid var(--line);display:flex;gap:8px;align-items:center;background:#fbfcfe}.leave-form input{flex:1;min-width:0;padding:8px 9px}.buyer-card:hover .buyer-card-main{background:#fcfdff}.period-history-note{font-size:11px;color:var(--muted)}
@media(max-width:680px){.period-switch small{display:none}.period-switch select{min-width:92px}.live-dot{display:none}.leave-form{flex-direction:column;align-items:stretch}}
/* v9.3 sidebar + user administration */
.shell{background:linear-gradient(90deg,var(--nav2) 0 245px,var(--bg) 245px)}
.sidebar{overflow-y:auto;scrollbar-width:thin;scrollbar-color:rgba(255,255,255,.18) transparent}
.sidebar::-webkit-scrollbar{width:5px}.sidebar::-webkit-scrollbar-thumb{background:rgba(255,255,255,.18);border-radius:99px}
.role-chip{display:inline-flex;align-items:center;padding:5px 8px;border-radius:999px;font-size:9px;font-weight:800;letter-spacing:.35px;background:#eef4fb;color:#315b88}.role-chip.admin{background:#edf3ff;color:#3e69a8}.role-chip.manager{background:#eaf9f4;color:#237b65}.role-chip.viewer{background:#f1effd;color:#6d5eb2}
.user-card-grid{display:grid;grid-template-columns:repeat(3,minmax(250px,1fr));gap:14px}.user-card{background:#fff;border:1px solid var(--line);border-radius:16px;padding:16px;box-shadow:var(--shadow)}.user-card-head{display:flex;align-items:center;justify-content:space-between;gap:10px}.user-card h3{font-size:14px;margin:12px 0 5px}.user-card p{font-size:10.5px;color:var(--muted);margin:0 0 12px}.user-meta{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:12px 0}.user-meta span{background:#f8fafc;border-radius:10px;padding:9px}.user-meta small{display:block;color:var(--muted);font-size:8.5px;text-transform:uppercase;letter-spacing:.35px}.user-meta b{display:block;font-size:10.5px;margin-top:3px}.user-actions{display:grid;grid-template-columns:1fr auto;gap:8px;margin-top:10px}.user-actions .btn{padding:9px 10px}.btn.secondary{background:#edf3fa;color:#365d86;box-shadow:none}.btn.ghost-danger{background:#fff0ef;color:#ad5353;box-shadow:none}.permission-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}.permission-card{border:1px solid var(--line);border-radius:14px;padding:14px;background:#fbfdff}.permission-card h3{margin:0 0 6px;font-size:13px}.permission-card p{margin:0;color:var(--muted);font-size:10.5px;line-height:1.55}.viewer-banner{padding:10px 14px;border-radius:12px;background:#f1effd;color:#6b5aab;font-size:10.5px;font-weight:700}
@media(max-width:1050px){.shell{background:var(--bg)}}
@media(max-width:900px){.user-card-grid,.permission-grid{grid-template-columns:1fr}.user-actions{grid-template-columns:1fr}}

/* Remise status: green approvals, red rejections, light/dark mode */
tr.remise-approved-row, tr.remise-approved-row:hover{background:#e7f8ee!important;color:#166b47}
tr.remise-approved-row td{border-bottom-color:#c7ebd6}
tr.remise-rejected-row, tr.remise-rejected-row:hover{background:#fff0f0!important;color:#9f2626}
tr.remise-rejected-row td{border-bottom-color:#f6d6d6}
html[data-theme="dark"] tr.remise-approved-row,html[data-theme="dark"] tr.remise-approved-row:hover{background:#153c30!important;color:#b7f5d0}
html[data-theme="dark"] tr.remise-rejected-row,html[data-theme="dark"] tr.remise-rejected-row:hover{background:#47272b!important;color:#ffd0d0}

/* v9.4 visual refresh: layered surfaces, motion, accessible focus and fixed sidebar */
:root{--nav:#0e315a;--nav2:#092342;--bg:#f0f5fb;--line:#dfe8f3;--shadow:0 14px 40px rgba(16,45,83,.075)}
body{background:radial-gradient(ellipse at 80% 0%,#eaf5ff 0%,transparent 45%),var(--bg)}
.shell{background:linear-gradient(90deg,#0b294d 0 245px,transparent 245px)}
.sidebar{background:linear-gradient(165deg,#163f71 0%,#0e2e55 45%,#091e38 100%);border-right:1px solid rgba(255,255,255,.12);scrollbar-color:rgba(255,255,255,.25) transparent;box-shadow:8px 0 24px rgba(8,27,52,.06)}
.sidebar nav a{transition:background .18s ease,transform .18s ease,color .18s ease}
.sidebar nav a:hover{background:rgba(255,255,255,.12);transform:translateX(3px)}
.sidebar nav a:focus-visible,.btn:focus-visible,a:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid #78c9f6;outline-offset:2px}
.appbar{background:rgba(255,255,255,.87);backdrop-filter:blur(16px);box-shadow:0 3px 20px rgba(22,51,91,.035)}
.content{animation:pageIn .45s ease both}
.hero h1,.buyer-hero h1{font-size:clamp(25px,2.5vw,36px);letter-spacing:-.9px}
.kpi,.panel,.buyer-card,.user-card,.hero-badge{border:1px solid rgba(210,225,241,.92);box-shadow:0 9px 32px rgba(24,56,97,.055);transition:transform .22s ease,box-shadow .22s ease,border-color .22s ease}
.kpi:hover,.panel:hover,.buyer-card:hover,.user-card:hover{transform:translateY(-3px);box-shadow:0 17px 40px rgba(24,56,97,.105);border-color:#c5dbf1}
.kpi{border-radius:20px;min-height:133px}.kpi:before{width:5px}.kpi strong{font-size:clamp(19px,1.65vw,26px);letter-spacing:-.4px}
.panel{border-radius:21px;padding:23px}.panel h2{font-size:17px;letter-spacing:-.25px}
.btn{border-radius:12px;padding:11px 17px;transition:transform .18s ease,filter .18s ease,box-shadow .18s ease}
.btn:hover{transform:translateY(-2px);filter:brightness(1.05);box-shadow:0 11px 23px rgba(70,130,220,.24)}
input,select{transition:border-color .18s ease,box-shadow .18s ease}table tbody tr{transition:background .15s ease}table tbody tr:hover{background:#f0f7ff}
.login-visual{background:radial-gradient(circle at 95% 85%,rgba(64,156,231,.24),transparent 40%),linear-gradient(145deg,#174c81,#092544)}
.login{box-shadow:0 25px 70px rgba(21,49,84,.12);border-radius:26px}
@keyframes pageIn{from{opacity:0;transform:translateY(9px)}to{opacity:1;transform:translateY(0)}}
@media(max-width:1050px){.shell{background:var(--bg)}.sidebar{box-shadow:none}.sidebar nav a:hover{transform:none}}
@media(prefers-reduced-motion:reduce){*,*:before,*:after{animation-duration:.01ms!important;transition-duration:.01ms!important;scroll-behavior:auto!important}}
/* User-selected light/dark appearance; never affects commission data */
html[data-theme="dark"]{color-scheme:dark;--nav:#07172c;--nav2:#061326;--ink:#e5edf9;--muted:#9cacc5;--bg:#0b1424;--card:#152338;--line:#304158;--shadow:0 16px 42px rgba(0,0,0,.24);--blue-soft:#172e4b;--green-soft:#13372f;--teal-soft:#15343d;--violet-soft:#292441;--amber-soft:#3a3020;--coral-soft:#3d252a}
html[data-theme="dark"] .appbar{background:rgba(15,27,46,.94)}
html[data-theme="dark"] .kpi,html[data-theme="dark"] .buyer-card,html[data-theme="dark"] .user-card,html[data-theme="dark"] .login,html[data-theme="dark"] .hero-badge{background:var(--card)}
html[data-theme="dark"] .kpi strong,html[data-theme="dark"] .panel h2,html[data-theme="dark"] .chart-label b,html[data-theme="dark"] .hero-badge strong{color:var(--ink)}
html[data-theme="dark"] .kpi.featured,html[data-theme="dark"] .step.final-step,html[data-theme="dark"] .insight-panel,html[data-theme="dark"] .add-panel,html[data-theme="dark"] .upsell-policy{background:#172c3c;border-color:var(--line)}
html[data-theme="dark"] .step,html[data-theme="dark"] .buyer-metrics span,html[data-theme="dark"] .user-meta span,html[data-theme="dark"] .soft-stats span,html[data-theme="dark"] .period-switch,html[data-theme="dark"] .bulkbar,html[data-theme="dark"] .permission-card,html[data-theme="dark"] .leave-form{background:#1b2d45;color:var(--ink)}
html[data-theme="dark"] input,html[data-theme="dark"] select,html[data-theme="dark"] textarea,html[data-theme="dark"] .period-switch select{background:#1a2b42;color:var(--ink);border-color:#3a4b62}
html[data-theme="dark"] td{border-color:var(--line)}html[data-theme="dark"] tbody tr:hover,html[data-theme="dark"] .buyer-card:hover .buyer-card-main{background:#1c304a}
html[data-theme="dark"] .chart-track{background:#2a405b}html[data-theme="dark"] .donut:after{background:var(--card)}html[data-theme="dark"] .loginwrap{background:var(--bg)}
html[data-theme="dark"] .shell{background:linear-gradient(90deg,var(--nav2) 0 245px,var(--bg) 245px)}
.theme-toggle{width:auto;white-space:nowrap;display:inline-flex;align-items:center;justify-content:center;gap:7px;padding:9px 12px;border-radius:12px;background:var(--card);color:var(--ink);border:1px solid var(--line);font-weight:800;font-size:11px;cursor:pointer;transition:transform .2s,background .2s}
.theme-toggle:hover{transform:translateY(-2px)}.theme-toggle:focus-visible{outline:3px solid var(--blue);outline-offset:2px}
.login .theme-toggle{margin-bottom:15px}.theme-toggle .theme-icon{font-size:15px}@media(max-width:680px){.theme-toggle .theme-label{display:none}}

'''
APP_CSS += PRISM_CSS
APP_CSS += MOCKUP_CSS
APP_CSS += V12_CSS
APP_CSS += STOCK_CSS

# CSS and JS are served as versioned files the browser caches for a year,
# instead of being inlined (~170 KB incl. world map) into every page.
def _script_body(s):
    return re.sub(r'</script>\s*$','',re.sub(r'^\s*<script[^>]*>','',s.strip())).strip()
APP_JS=';\n'.join(_script_body(x) for x in (PRISM_JS,MOCKUP_JS))+';\n'+V12_JS+';\n'+STOCK_JS
ASSET_VER=hashlib.sha1((APP_CSS+APP_JS).encode()).hexdigest()[:10]
CSS_HREF=f'/assets/app.{ASSET_VER}.css'; JS_SRC=f'/assets/app.{ASSET_VER}.js'
ASSETS={CSS_HREF:('text/css; charset=utf-8',APP_CSS.encode()),JS_SRC:('application/javascript; charset=utf-8',APP_JS.encode())}
ASSETS={k:(t,b,gzip.compress(b,9)) for k,(t,b) in ASSETS.items()}
HEAD_ASSETS=(f'<link rel="stylesheet" href="{CSS_HREF}"><script defer src="{JS_SRC}"></script>'
             f'<script>{V12_HEAD_JS}</script>{SPECULATION_RULES}')

def hp(p,s=None):
 s=s or secrets.token_hex(16);return s+'$'+hashlib.pbkdf2_hmac('sha256',p.encode(),s.encode(),200000).hex()
def vp(p,h):
 try:s,x=h.split('$');return hmac.compare_digest(hp(p,s),h)
 except:return False
def ensure_admin():
 c=db();u=c.execute('select id from users where email=?',(ADMIN_EMAIL,)).fetchone()
 if not u and ADMIN_PASSWORD:c.execute('insert into users(email,name,password_hash,role,status,created_at) values(?,?,?,?,?,?)',(ADMIN_EMAIL,'Youssef Admin',hp(ADMIN_PASSWORD),'ADMIN','ACTIVE',datetime.now().isoformat()));c.commit()
 c.close()

def request_user(): return REQUEST_USER.get() or {}
def user_role(): return request_user().get('role','')
def is_admin(): return user_role()=='ADMIN'
def is_manager(): return user_role()=='MANAGER'
def is_viewer(): return user_role()=='MEDIA_BUYER_VIEWER'
def can_operate(): return user_role() in ('ADMIN','MANAGER')

def role_label(role):
    return {'ADMIN':'Admin','MANAGER':'Manager','MEDIA_BUYER_VIEWER':'Media Buyer Viewer'}.get(role,role or 'Unknown')

def money(x): return f'{float(x or 0):,.2f}'
def period(pid):
    c=db();r=c.execute('select * from periods where id=?',(pid,)).fetchone();c.close();return dict(r) if r else None

def logo(size='normal'):
    cls='logo compact' if size=='compact' else 'logo'
    return f'''<div class="{cls}"><span class="logo-mark"><svg viewBox="0 0 44 44" aria-hidden="true"><path d="M6 8h8l8 12 8-12h8L25 29v8h-6v-8z"/><path d="M12 8h7l3 5 3-5h7l-10 16z" class="logo-cut"/></svg></span><span><b>YOUSSEF.COM</b><small>Commission Intelligence</small></span></div>'''

def nav(pid=None):
    if not pid:return ''
    u=request_user();role=u.get('role')
    if role=='MEDIA_BUYER_VIEWER':
        bid=u.get('buyer_id')
        links=[('My Dashboard',f'/buyer/{pid}/{bid}','◎'),('Months',f'/my-periods/{pid}','▦')]
        extras=''
    else:
        links=[
            ('Dashboard',f'/dashboard/{pid}','⌂'),
            ('Produits & Offres',f'/products/{pid}','⬡'),
            ('Stock',f'/stock/{pid}','▤'),
            ('Import stock',f'/stock-upload/{pid}','⇧'),
            ('Imports & Données',f'/imports/{pid}','⇧'),
            ('Review Center',f'/review/{pid}','◎'),
            ('Remises (Déductions)',f'/remises/{pid}','◇'),
            ('Upsells',f'/african-upsells/{pid}','⌁'),
            ('Commissions',f'/commission-rules/{pid}','＄'),
            ('Crédits',f'/credits/{pid}','▣'),
            ('Crédits historiques',f'/opening-credits/{pid}','▣'),
            ('Media Buyers',f'/buyers/{pid}','♙'),
            ('Marchés & Taux',f'/settings/{pid}','◎'),
            ('Rapports & Exports',f'/export/{pid}','▤'),
            ('Mois',f'/periods/{pid}','▦'),
            ('USDT & Ajustements',f'/adjustments/{pid}','₮'),
            ('Mapping villes',f'/cities/{pid}','⌖'),
        ]
        if role=='ADMIN':links.append(('Utilisateurs & Rôles',f'/users/{pid}','♧'))
        extras=f'<div class="nav-sep"></div><a href="/new"><span>{ui_icon("plus",17)}</span>Nouveau mois</a>'
    nav_icon_names={
        'My Dashboard':'home','Months':'calendar','Dashboard':'home',
        'Produits & Offres':'package','Stock':'boxes','Import stock':'upload','Imports & Données':'upload',
        'Review Center':'target','Remises (Déductions)':'receipt',
        'Upsells':'trending-up','Commissions':'coins','Crédits':'credit-card','Crédits historiques':'layers',
        'Media Buyers':'users','Marchés & Taux':'globe',
        'Rapports & Exports':'file-text','Mois':'calendar',
        'USDT & Ajustements':'wallet','Mapping villes':'map-pin',
        'Utilisateurs & Rôles':'shield'
    }
    nav_parts=[]
    counts={}
    if role!='MEDIA_BUYER_VIEWER':
        try:
            ub,uc,mp=review(pid)
            counts['Review Center']=sum(int(x['cnt']) for group in (ub,uc,mp) for x in group)
            c=db()
            try:counts['Remises (Déductions)']=c.execute("select count(*) from remise_reviews where period_id=? and decision='PENDING'",(pid,)).fetchone()[0]
            finally:c.close()
        except Exception:
            counts={}
    for i,(title,url,icon) in enumerate(links):
        if i==0:nav_parts.append('<div class="nav-heading">Menu principal</div>')
        if role!='MEDIA_BUYER_VIEWER' and title=='Utilisateurs & Rôles':nav_parts.append('<div class="nav-heading">Administration</div>')
        badge=(f'<b class="nav-count {"red" if title.startswith("Remises") else "purple"}">{counts[title]:,}</b>' if counts.get(title,0)>0 else '')
        nav_parts.append(f'<a href="{url}" data-nav-link><span class="nav-icon">{ui_icon(nav_icon_names.get(title,"package"),17)}</span>{esc(title)}{badge}</a>')
    # Phone navigation: a bottom tab bar with the most used pages; "Menu" opens the sidebar as a drawer.
    if role=='MEDIA_BUYER_VIEWER':
        tabs=[('Accueil',links[0][1],'home','/buyer/',0),('Mois',links[1][1],'calendar','/my-periods/',0)]
    else:
        tabs=[('Accueil',f'/dashboard/{pid}','home','/dashboard/',0),('Review',f'/review/{pid}','target','/review/ /order/ /orders/',counts.get('Review Center',0)),
              ('Buyers',f'/buyers/{pid}','users','/buyers/ /buyer/',0),('Crédits',f'/credits/{pid}','credit-card','/credits/ /opening-credits/',0)]
    def tab_badge(cnt):return f'<b>{cnt if cnt<100 else "99+"}</b>' if cnt else ''
    tab_html=''.join(f'<a href="{url}" data-tab="{prefix}"><span class="m-tab-ico">{ui_icon(icon,21)}{tab_badge(cnt)}</span>{label}</a>' for label,url,icon,prefix,cnt in tabs)
    tabbar=f'<nav class="m-tabbar" aria-label="Navigation rapide">{tab_html}<button type="button" data-m-menu aria-label="Ouvrir le menu"><span class="m-tab-ico">{ui_icon("grid",21)}</span>Menu</button></nav><div class="m-scrim" data-m-close></div>'
    return tabbar+f'''<aside class="sidebar" id="app-sidebar"><button type="button" class="m-close" data-m-close aria-label="Fermer le menu">{ui_icon('x',20)}</button>{logo()}<nav>{''.join(nav_parts)}{extras}<a href="/logout"><span class="nav-icon">{ui_icon('log-out',17)}</span>Logout</a></nav><div class="sidebar-foot"><b>{esc(u.get('name') or 'Private workspace')}</b><span>Media Buyer Commission Platform</span><span class="production-chip">● Production · v11</span></div></aside>'''

def page(title,body,p=None):
    pid=p['id'] if p else None;u=request_user();role=u.get('role','')
    selector=''
    if pid:
        if role=='MEDIA_BUYER_VIEWER':
            bid=u.get('buyer_id');opts=''.join(f'<option value="{x["id"]}" {"selected" if x["id"]==pid else ""}>{esc(x["label"])}</option>' for x in period_list())
            selector=f'''<label class="period-switch"><small>Period</small><select onchange="location.href='/buyer/'+this.value+'/{bid}'">{opts}</select></label>'''
        else:
            opts=''.join(f'<option value="{x["id"]}" {"selected" if x["id"]==pid else ""}>{esc(x["label"])}</option>' for x in period_list())
            selector=f'''<label class="period-switch"><small>Period</small><select onchange="location.href='/dashboard/'+this.value">{opts}</select></label>'''
    initials=''.join(x[0] for x in (u.get('name') or 'User').split()[:2]).upper() or 'U'
    role_html=f'<span class="role-chip {"admin" if role=="ADMIN" else "manager" if role=="MANAGER" else "viewer"}">{esc(role_label(role))}</span>' if role else ''
    if pid and title=='Dashboard' and role!='MEDIA_BUYER_VIEWER':
        # Header controls use existing routes and real market names; no dummy actions.
        opts=''.join(f'<option value="{x["id"]}" {"selected" if x["id"]==pid else ""}>{esc(x["label"])}</option>' for x in period_list())
        selector=f'''<label class="period-switch mock-month"><small>{ui_icon('calendar',12)} Période</small><select aria-label="Choisir le mois" onchange="location.href='/dashboard/'+this.value">{opts}</select></label>'''
        c=db()
        try:market_options=c.execute('select code,name from markets order by name').fetchall()
        finally:c.close()
        market_opts='<option value="">Tous les marchés</option>'+''.join(
            f'<option value="{esc(x["code"])}">{esc(x["name"])}</option>' for x in market_options)
        market_picker=f'''<label class="mock-market-select" title="Explorer les marchés sur le graphique. Les KPI globaux restent inchangés."><span class="globe-icon">{ui_icon('globe',18)}</span><select aria-label="Explorer les marchés" onchange="focusMarket(this.value)">{market_opts}</select></label>'''
        sync_button=f'''<form method="post" action="/review/sync/{pid}" onsubmit="return confirm('Synchroniser les commandes et recalculer les liaisons sur tous les mois ?')"><button class="mock-sync" type="submit">{ui_icon('refresh',15)} Synchroniser</button></form>'''
        greeting=(u.get('name') or 'Youssef').split()[0]
        topbar=f'''<header class="appbar"><button type="button" class="m-menu-btn" data-m-menu aria-label="Ouvrir le menu">{ui_icon('menu',20)}</button><div class="mock-head-greeting"><strong>Bonjour {esc(greeting)} <span class="wave">👋</span></strong><span>Vue globale des performances, livraisons et commissions</span></div><div class="appbar-actions">{selector}{market_picker}{sync_button}<a class="mock-notifications" href="/review/{pid}" title="Ouvrir le Review Center">{ui_icon('bell',19)}<i></i></a><button type="button" class="theme-toggle" onclick="toggleYoussefTheme()" aria-label="Toggle dark and light mode"><span class="theme-icon">{ui_icon('moon',17,'moon-svg')}{ui_icon('sun',17,'sun-svg')}</span><span class="theme-label">Dark mode</span></button><span class="admin-chip">{esc(initials)}</span></div></header>'''
    else:
        topbar=f'''<header class="appbar"><button type="button" class="m-menu-btn" data-m-menu aria-label="Ouvrir le menu">{ui_icon('menu',20)}</button><div class="appbar-title"><span class="eyebrow">YOUSSEF.COM · Commission Platform</span><strong>{esc(title)} · {esc(p['label']) if p else 'YOUSSEF.COM'}</strong></div><div class="appbar-actions">{selector}{role_html}<button type="button" class="theme-toggle" onclick="toggleYoussefTheme()" aria-label="Toggle dark and light mode"><span class="theme-icon">{ui_icon('moon',17,'moon-svg')}{ui_icon('sun',17,'sun-svg')}</span><span class="theme-label">Dark mode</span></button><span class="live-dot">● Live calculations</span><span class="admin-chip">{esc(initials)}</span></div></header>''' if pid else ''
    return f'''<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#faf8ff"><title>{esc(title)} · YOUSSEF.COM</title>{HEAD_ASSETS}<script>(function(){{const key='youssef-theme';let theme='light';try{{theme=localStorage.getItem(key)||'light'}}catch(e){{}}document.documentElement.dataset.theme=theme;window.toggleYoussefTheme=function(){{const t=document.documentElement.dataset.theme==='dark'?'light':'dark';document.documentElement.dataset.theme=t;try{{localStorage.setItem(key,t)}}catch(e){{}}document.querySelectorAll('.theme-label').forEach(x=>x.textContent=t==='dark'?'Light mode':'Dark mode');void 0}}}})();</script></head><body class="{'page-dashboard' if title=='Dashboard' else 'page-internal'}"><div class="shell">{nav(pid)}<div class="workspace">{topbar}<main class="content">{body}</main></div></div></body></html>'''.encode()

def bar_chart(items,value_key,label_key='market',currency=False):
    vals=[max(0,float(x.get(value_key,0) or 0)) for x in items]; mx=max(vals+[1])
    rows=[]
    for x,v in zip(items,vals):
        pct=max(2,min(100,v/mx*100)) if v else 0
        val=(f'MAD {money(v)}' if currency else f'{int(v):,}')
        rows.append(f'''<div class="chart-row"><div class="chart-label"><span>{esc(x.get(label_key,''))}</span><b>{val}</b></div><div class="chart-track"><i style="width:{pct:.1f}%"></i></div></div>''')
    return '<div class="bar-chart">'+''.join(rows)+'</div>'

def donut(segments,center_title,center_value):
    total=sum(max(0,float(v)) for _,v,_ in segments) or 1
    stops=[];cur=0
    for _,v,color in segments:
        nxt=cur+max(0,float(v))/total*360;stops.append(f'{color} {cur:.1f}deg {nxt:.1f}deg');cur=nxt
    legend=''.join(f'<div><i style="background:{c}"></i><span>{esc(n)}</span><b>{money(v)}</b></div>' for n,v,c in segments)
    return f'''<div class="donut-wrap"><div class="donut" style="background:conic-gradient({','.join(stops)})"><div><small>{esc(center_title)}</small><strong>{esc(center_value)}</strong></div></div><div class="donut-legend">{legend}</div></div>'''

def dashboard(pid):
    p=period(pid);xs=period_summary(pid);active=[x for x in xs if x['deliveries'] or x['spend_usd'] or x['adj']['usdt_sent'] or x['auto_credit'] or x['manual_credit']]
    td=sum(x['deliveries'] for x in active);gross=sum(x['gross'] for x in active);bonus=sum(x['bonus'] for x in active);profit=sum(x['net_profit'] for x in active);final=sum(x['final'] for x in active);month_final=sum(x['month_final'] for x in active);ups=sum(x['upsell'] for x in active);usdt=sum(float(x['adj']['usdt_sent']) for x in active);ups_orders=sum(x['upsell_orders'] for x in active)
    ub,uc,mp=review(pid);warn=len(ub)+len(uc)+len(mp);afups=african_upsell_stats(pid)
    streak_alerts=[]
    for x in active:
        streak,_=negative_streak(pid,x['buyer']['id'])
        if streak>=3 and x['buyer']['status']=='CURRENT':streak_alerts.append((x['buyer']['name'],streak,x['final']))
    alert_html=''.join(f'<div class="risk-alert"><div><b>3-month negative payout alert</b><span>{esc(n)} has {st} consecutive negative payout months and should leave the team.</span></div><strong>MAD {money(v)}</strong></div>' for n,st,v in streak_alerts)
    rows=''.join(f'''<tr><td><a class="buyer-link" href="/buyer/{pid}/{x['buyer']['id']}"><span class="avatar">{''.join(z[0] for z in x['buyer']['name'].split()[:2])}</span><span><strong>{esc(x['buyer']['name'])}</strong><small>{esc(x['buyer']['status'])}</small></span></a></td><td class="num">{x['deliveries']:,}</td><td class="num">{money(x['gross'])}</td><td class="num">{money(x['upsell'])}<small>{x['upsell_orders']} orders</small></td><td class="num">{money(x['adj']['usdt_sent'])}</td><td class="num {'positive' if x['net_profit']>=0 else 'negative'}"><strong>{money(x['net_profit'])}</strong></td><td class="num {'negative' if x['month_final']<0 else 'positive'}"><strong>{money(x['month_final'])}</strong></td><td class="num {'negative' if x['final']<0 else 'positive'}"><strong>{money(x['final'])}</strong></td></tr>''' for x in active)
    top=sorted(active,key=lambda x:x['net_profit'],reverse=True)[:6]
    top_chart=bar_chart([{'market':x['buyer']['name'],'net_profit':x['net_profit']} for x in top],'net_profit',currency=True)
    ups_rank=sorted(active,key=lambda x:x['upsell'],reverse=True)[:6]
    ups_chart=bar_chart([{'market':x['buyer']['name'],'upsell':x['upsell']} for x in ups_rank],'upsell',currency=True)
    # Display actual delivery counts from the selected period; no demo KPIs.
    c=db()
    try:
        markets=c.execute("""select m.name market,m.code code,count(*) deliveries
            from deliveries d join markets m on m.id=d.market_id
            where d.period_id=? group by m.id,m.name,m.code
            order by deliveries desc,m.name""",(pid,)).fetchall()
    finally:c.close()
    market_total=sum(int(x['deliveries']) for x in markets)
    market_max=max([int(x['deliveries']) for x in markets]+[1])
    market_icons={'MAROC':'🇲🇦','MOROCCO':'🇲🇦','LEBANON':'🇱🇧','LIBAN':'🇱🇧','RDC':'🇨🇩','UAE':'🇦🇪',
                  'GABON':'🇬🇦','CAMEROON':'🇨🇲','CONGO':'🇨🇬','MALI':'🇲🇱','BURKINA':'🇧🇫','BENIN':'🇧🇯',
                  'TOGO':'🇹🇬','TUNISIA':'🇹🇳','ITALY':'🇮🇹'}
    market_html=''.join(
        f'<div class="dash-market-row"><strong>{market_icons.get(str(m["code"]).upper(),"🌐")} {esc(m["market"])}</strong>'
        f'<span class="market-count">{int(m["deliveries"]):,}</span>'
        f'<div class="dash-market-track"><div class="dash-market-fill" style="width:{int(m["deliveries"])/market_max*100:.1f}%"></div></div>'
        f'<span class="market-pct">{(int(m["deliveries"])/market_total*100) if market_total else 0:.1f}%</span></div>'
        for m in markets[:9]) if markets else '<p class="dash-empty">No market deliveries recorded for this month yet.</p>'
    quick_actions=''.join(
        f'<a class="dash-action" href="{href}"><span class="dash-action-icon" aria-hidden="true">{icon}</span>{esc(label)}</a>'
        for label,icon,href in [
            ('Importer des données','⇧',f'/imports/{pid}'),
            ('Produits & offres','◇',f'/products/{pid}'),
            ('Review Center','◎',f'/review/{pid}'),
            ('Valider les remises','%',f'/remises/{pid}'),
            ('Media Buyers','♙',f'/buyers/{pid}'),
            ('Exporter Excel','↓',f'/export/{pid}')
        ])
    first_name=(request_user().get('name') or 'Youssef').split()[0]
    body=f'''<section class="hero"><div><span class="eyebrow">YOUSSEF.COM · Commission intelligence</span><div class="dash-welcome"><h1>Bonjour {esc(first_name)}</h1><span class="welcome-emoji" aria-hidden="true">👋</span></div><p>Vue globale des performances, livraisons et commissions · {esc(p['label'])}</p></div><div class="hero-badge"><span>Période active</span><strong>{esc(p['label'])}</strong><small>{esc(p['status'])}</small></div></section>
    {alert_html}<div class="kpis six"><div class="kpi blue"><span>Total Deliveries</span><strong>{td:,}</strong><small>All mapped markets</small></div><div class="kpi green"><span>Generated CMS</span><strong>MAD {money(gross)}</strong><small>Base commission + upsells</small></div><div class="kpi violet"><span>Total USDT Sent</span><strong>{money(usdt)} USDT</strong><small>Actual monthly transfers</small></div><div class="kpi teal"><span>Net Profit</span><strong>MAD {money(profit)}</strong><small>Commission − system spend</small></div><div class="kpi amber"><span>Paid Upsells</span><strong>MAD {money(ups)}</strong><small>{ups_orders:,} paid · {afups['pending']:,} Africa pending</small></div><div class="kpi coral"><span>Final Payout</span><div class="payout-pair"><div><small>Ce mois</small><strong class="{'negative' if month_final<0 else 'positive'}">MAD {money(month_final)}</strong></div><div><small>Cumulé</small><strong class="{'negative' if final<0 else 'positive'}">MAD {money(final)}</strong></div></div><small>Mois: sans crédit reporté · Cumulé: après crédit des mois précédents</small></div></div>
    <div class="panel"><div class="panel-head"><div><span class="eyebrow">Marchés</span><h2>Performance par marché</h2></div><span class="soft-stats"><span>Livraisons enregistrées <b>{market_total:,}</b></span></span></div><div class="dash-markets">{market_html}</div><p class="dash-note">Répartition basée sur les commandes enregistrées dans le mois sélectionné.</p></div>
    <div class="analytics-grid"><div class="panel"><div class="panel-head"><div><span class="eyebrow">Performance</span><h2>Top media buyers by net profit</h2></div><a class="text-link" href="/buyers/{pid}">View team →</a></div>{top_chart}</div><div class="panel"><div class="panel-head"><div><span class="eyebrow">Upsell intelligence</span><h2>Paid upsell commission by buyer</h2></div><a class="text-link" href="/african-upsells/{pid}">Review {afups['pending']} pending →</a></div>{ups_chart}</div></div>
    <div class="panel"><div class="panel-head"><div><span class="eyebrow">Team overview</span><h2>Media buyer profitability & payout</h2></div><div class="soft-stats"><span>Bonus <b>{money(bonus)} MAD</b></span><span>Alerts <b>{warn}</b></span></div></div><div class="table-wrap"><table><thead><tr><th>Media Buyer</th><th class="num">DLV</th><th class="num">Gross CMS MAD</th><th class="num">Upsell</th><th class="num">USDT Sent</th><th class="num">Net Profit MAD</th><th class="num">Final Payout Mois MAD</th><th class="num">Final Payout Cumulé MAD</th></tr></thead><tbody>{rows}</tbody></table></div></div>
    <div class="panel"><div class="panel-head"><div><span class="eyebrow">Accès direct</span><h2>Actions rapides</h2></div></div><div class="dash-actions">{quick_actions}</div></div>'''
    return page('Dashboard',body,p)

# v11 approved mockup dashboard, preserving the legacy view above for rollback.
def dashboard(pid):
    return render_dashboard(pid,page,request_user())

def buyers_page(pid):
    p=period(pid);xs=period_summary(pid);card_parts=[]
    for x in xs:
        b=x['buyer'];former=b['status']!='CURRENT'
        streak,_=negative_streak(pid,b['id']); risk=f'<span class="mb-risk">{ui_icon("alert",12)}{streak}× negative</span>' if streak else ''
        leave=(f'''<form method="post" action="/buyers/leave/{pid}/{b['id']}" class="mb-action" onsubmit="return confirm('Mark this media buyer as LEFT TEAM? Historical data will be kept.')"><input name="reason" placeholder="Reason (optional)"><button class="mb-btn danger">Leave team</button></form>''' if not former else f'''<form method="post" action="/buyers/reactivate/{pid}/{b['id']}" class="mb-action"><button class="mb-btn">Reactivate</button></form>''')
        card_parts.append(f'''<div class="mb-card {'former' if former else ''} {'at-risk' if streak>=3 else ''}"><a class="mb-main" href="/buyer/{pid}/{b['id']}">
          <div class="mb-top"><span class="bp-avatar sm tone-{avatar_tone(b['name'])}">{esc(initials(b['name']))}</span><div class="mb-name"><h3>{esc(b['name'])}</h3><span class="bp-status {'former' if former else ''}">{esc(b['status'])}</span></div><span class="mb-go">{ui_icon('arrow-right',16)}</span></div>
          {risk}<div class="mb-hero"><div><small>Net Profit</small><strong class="{sign_cls(x['net_profit'])}">MAD {money(x['net_profit'])}</strong></div><div class="mb-dlv"><b>{x['deliveries']:,}</b><small>Deliveries</small></div></div>
          <div class="mb-pay"><div><small>Payout mois</small><b class="{sign_cls(x['month_final'])}">{money(x['month_final'])}</b></div><div><small>Payout cumulé</small><b class="{sign_cls(x['final'])}">{money(x['final'])}</b></div></div>
          <div class="mb-foot"><span>Carry Credit</span><b>{money(x['carry_forward'])} MAD</b></div></a>{leave}</div>''')
    cards=''.join(card_parts)
    c=db();bs=c.execute('select * from buyers order by case status when "CURRENT" then 0 else 1 end,name').fetchall();c.close()
    aliases=''
    body=f'''<section class="hero"><div><span class="eyebrow">Team management</span><h1>Media Buyers</h1><p>Open any buyer for complete calculation details, charts and analysis.</p></div></section><div class="panel add-panel"><div><h2>Add new media buyer</h2><p class="muted">New buyers become available immediately in imports, calculations and adjustments.</p></div><form method="post" action="/buyers/{pid}" class="inline-form"><input name="name" placeholder="Full media buyer name" required><select name="status"><option>CURRENT</option><option>FORMER / JULY</option></select><input name="aliases" placeholder="Aliases (comma separated)"><button class="btn">+ Add buyer</button></form></div><div class="mb-grid">{cards}</div>'''
    return page('Media Buyers',body,p)

def buyer_page(pid,bid):
    p=period(pid);x=buyer_calc(pid,bid);a=x['adj']; recon='good' if abs(x['recon_gap'])<.01 else 'warn';streak,_=negative_streak(pid,bid);hist=buyer_history(pid,bid)
    country=''.join(f'''<tr><td><strong>{esc(r['market'])}</strong><small>{esc(r['grp'])}</small></td><td class="num">{r['deliveries']}</td><td class="num">{money(r['base_native'])} {r['commission_currency']}</td><td class="num">{money(r['base_mad'])}</td><td class="num">{money(r['upsell_mad'])}</td><td class="num">{money(r['gross_mad'])}</td><td class="num">${money(r['spend_usd'])}</td><td class="num">${money(r['cpd'])}</td><td class="num {'positive' if r['profit_mad']>=0 else 'negative'}"><strong>{money(r['profit_mad'])}</strong></td></tr>''' for r in x['rows']) or '<tr><td colspan="9">No activity.</td></tr>'
    def unit_commission_cell(row):
        breakdown=row.get('commission_breakdown') or []
        unit=esc(row['unit_currency'])
        if not breakdown:return '<span class="muted">No commission data</span>'
        if len(breakdown)==1:
            b=breakdown[0]
            return f"<strong>{money(b['commission'])} {unit}</strong><small>{b['deliveries']} deliveries</small>"
        lines=''.join(
            f'<tr><td class="num">{money(item["commission"])} {unit}</td><td class="num"><strong>{item["deliveries"]} DLV</strong></td></tr>'
            for item in breakdown)
        rates=' / '.join(money(item['commission']) for item in breakdown)
        return (f'<details style="min-width:165px"><summary style="cursor:pointer">'
                f'<strong>{esc(rates)} {unit}</strong><small>View breakdown ▾</small></summary>'
                f'<table class="compact-table" style="margin-top:8px"><thead><tr>'
                f'<th class="num">Commission / 1 PC</th><th class="num">Delivered</th></tr></thead>'
                f'<tbody>{lines}<tr><td><strong>Total</strong></td>'
                f'<td class="num"><strong>{row["breakdown_count"]} DLV</strong></td></tr>'
                f'</tbody></table></details>')
    products=''.join(f'''<tr><td>{esc(r['market'])}</td><td>{esc(r['product'])}</td><td class="num">{r['deliveries']}</td><td class="num">{r['upsell_orders'] or 0}</td><td>{unit_commission_cell(r)}</td><td class="num">{money(r['base_generated_mad'] or 0)}</td><td class="num">{money(r['upsell_mad'] or 0)}</td></tr>''' for r in x['products'][:150])
    analysis=[]
    if x['net_profit']>=0: analysis.append(('good',f"Net profit is positive at {money(x['net_profit'])} MAD with a {x['profit_margin']:.1f}% margin on generated commission."))
    else: analysis.append(('bad',f"Net profit is negative by {money(abs(x['net_profit']))} MAD; system spend is above generated commission."))
    analysis.append(('info',f"Generated commission is unified in MAD: Morocco stays native MAD, while non-Morocco commission is converted at {x['settings']['other_usd_mad']:.2f} MAD/USD."))
    if x['upsell_orders']: analysis.append(('good',f"{x['upsell_orders']} paid upsells contribute {money(x['upsell'])} MAD ({x['upsell_share']:.1f}% of generated commission)."))
    if x['african_upsells']['pending']: analysis.append(('warn',f"{x['african_upsells']['pending']} African upsell candidates are still pending approval and are not included in this buyer's commission."))
    if x['bonus']: analysis.append(('good',f"Delivery targets generated {money(x['bonus'])} MAD in bonuses."))
    if x['carried_credit']: analysis.append(('warn',f"Automatic carried credit of {money(x['carried_credit'])} MAD from the previous month is deducted from this payout."))
    if x['opening_credit']: analysis.append(('warn',f"Historical credit of {money(x['opening_credit'])} MAD from months before the platform is added to the cumulative payout."))
    if streak>=3: analysis.append(('bad',f"CRITICAL: this is the {streak}rd consecutive negative payout month. Team-leave review is required."))
    if abs(x['recon_gap'])>.01: analysis.append(('warn',f"Spend reconciliation has a {money(x['recon_gap'])} USDT gap that should be reviewed."))
    return _buyer_page_v12(p,x,a,bid,streak,hist,recon,country,products,analysis)

AVATAR_TONES=('a','b','c','d','e','f')
def initials(name):return ''.join(z[0] for z in (name or '?').split()[:2]).upper()
def avatar_tone(name):return AVATAR_TONES[sum(map(ord,name or ''))%len(AVATAR_TONES)]
def sign_cls(v):return 'negative' if v<0 else 'positive'

def _buyer_page_v12(p,x,a,bid,streak,hist,recon,country,products,analysis):
    """Buyer analysis page (v12 layout). Same figures as before, regrouped to read top-down:
    who / payout -> key numbers -> how the payout is built -> markets -> details."""
    b=x['buyer'];name=b['name'];former=b['status']!='CURRENT'
    hero=f'''<section class="bp-hero"><div class="bp-id"><span class="bp-avatar tone-{avatar_tone(name)}">{esc(initials(name))}</span><div>
      <span class="bp-eyebrow">Media buyer analysis</span><h1>{esc(name)}</h1>
      <div class="bp-chips"><span class="bp-status {'former' if former else ''}">{esc(b['status'])}</span><span class="bp-chip">{ui_icon('calendar',14)}{esc(p['label'])}</span>
      <span class="bp-chip">{country_flag('MAROC','Maroc')}Morocco <b>{x['morocco_del']:,}</b> DLV</span><span class="bp-chip">{ui_icon('globe',14)}Africa <b>{x['africa_del']:,}</b> DLV</span></div></div></div>
      <div class="bp-payout payout-pair"><div class="bp-pay {sign_cls(x['month_final'])}"><small>Ce mois</small><strong class="{sign_cls(x['month_final'])}">MAD {money(x['month_final'])}</strong><span>Final payout du mois</span></div>
      <div class="bp-pay {sign_cls(x['final'])}"><small>Cumulé</small><strong class="{sign_cls(x['final'])}">MAD {money(x['final'])}</strong><span>Cumulé = ce mois − crédit reporté {money(x['auto_credit'])}</span></div></div></section>'''
    alert=(f'<div class="bp-alert">{ui_icon("alert",20)}<div><b>Successive negative payout alert</b><span>This buyer has {streak} consecutive negative payout months. Recommendation: leave the team.</span></div></div>' if streak>=3 else '')
    def stat(icon,tone,label,value,sub,cls=''):
        return f'<div class="bp-stat tone-{tone}"><span class="bp-stat-icon">{ui_icon(icon,18)}</span><div><span>{label}</span><strong class="{cls}">{value}</strong><small>{sub}</small></div></div>'
    stats='<div class="bp-stats">'+''.join([
        stat('truck','violet','Deliveries',f"{x['deliveries']:,}",'Total delivered orders'),
        stat('coins','green','Generated commission',f"MAD {money(x['gross'])}",'All markets unified in MAD'),
        stat('tag','amber','Paid upsell',f"MAD {money(x['upsell'])}",f"{x['upsell_orders']} paid · {x['african_upsells']['pending']} Africa pending"),
        stat('wallet','blue','USDT deduction base',f"{money(x['deductible_usdt'])}",f"{money(a['usdt_sent'])} sent − {money(a['test_spend'])} test · MAD {money(x['deductible_mad'])}"),
        stat('trending-up','teal','Net profit',f"MAD {money(x['net_profit'])}",f"{x['profit_margin']:.1f}% margin · CMS − spend",sign_cls(x['net_profit'])),
    ])+'</div>'
    # Payout bridge as a waterfall: each line's bar is sized against the largest amount.
    steps=[('Generated CMS MAD',x['gross'],'base'),('− Net USDT after test spend (MAD)',x['deductible_mad'],'minus'),('+ Bonus MAD',x['bonus'],'plus'),
           ('− 80% Remise',x['remise_ded'],'minus'),('− Manual credit',x['manual_credit'],'minus'),('Final payout mois MAD',x['month_final'],'total'),
           ('− Auto carry credit',x['carried_credit'],'minus')]
    if x['opening_credit']:steps.append(('− Crédit historique (avant plateforme)',x['opening_credit'],'minus'))
    steps+=[('Final payout cumulé MAD',x['final'],'total'),('Next-month credit',x['carry_forward'],'note')]
    top=max([abs(float(v or 0)) for _,v,_ in steps]+[1])
    bridge=''.join(f'''<div class="bp-step {kind} {sign_cls(v) if kind=='total' else ''}"><span class="bp-step-label">{esc(label)}</span>
      <div class="bp-step-bar"><i style="width:{max(1.5,abs(float(v or 0))/top*100) if v else 0:.1f}%"></i></div><strong>{money(v)}</strong></div>''' for label,v,kind in steps)
    icons={'good':'check-circle','bad':'alert','warn':'bell','info':'sparkles'}
    insights=''.join(f'<li class="{k}"><span>{ui_icon(icons[k],15)}</span><p>{esc(t)}</p></li>' for k,t in analysis)
    # Markets: deliveries share + generated + profit, one row each.
    rows=sorted(x['rows'],key=lambda r:(-r['deliveries'],-abs(r['profit_mad'])))
    dmax=max([r['deliveries'] for r in rows]+[1])
    markets=''.join(f'''<div class="bp-market"><span class="bp-flag">{country_flag(r['code'],r['market'])}</span><div class="bp-market-main"><div class="bp-market-top"><b>{esc(r['market'])}</b><small>{esc(r['grp'])}</small></div>
      <div class="bp-market-bar"><i style="width:{r['deliveries']/dmax*100:.1f}%"></i></div></div>
      <div class="bp-market-num"><b>{r['deliveries']:,}</b><small>DLV</small></div><div class="bp-market-num"><b>{money(r['gross_mad'])}</b><small>Generated MAD</small></div>
      <div class="bp-market-num"><b class="{sign_cls(r['profit_mad'])}">{money(r['profit_mad'])}</b><small>Net profit MAD</small></div></div>''' for r in rows) or '<p class="bp-empty">No activity.</p>'
    segs=[('Base commission MAD',x['base_mad'],'#7c3aed'),('Upsells MAD',x['upsell'],'#10b981'),('Bonus MAD',x['bonus'],'#f59e0b')]
    total=sum(max(0,float(v)) for _,v,_ in segs) or 1;cur=0;stops=[]
    for _,v,c in segs:
        nxt=cur+max(0,float(v))/total*360;stops.append(f'{c} {cur:.1f}deg {nxt:.1f}deg');cur=nxt
    kv=lambda rows:''.join(f'<div class="bp-kv {cls}"><span>{label}</span><b>{val}</b></div>' for label,val,cls in rows)
    composition=kv([('Base commission MAD',money(x['base_mad']),'dot-a'),('Upsells MAD',money(x['upsell']),'dot-b'),('Generated commission MAD',money(x['gross']),'strong'),
        ('Bonus MAD',money(x['bonus']),'dot-c'),('Remise deducted MAD',money(x['remise_ded']),''),('Auto carry credit MAD',money(x['auto_credit']),''),
        ('Manual credit MAD',money(x['manual_credit']),''),('Next-month credit if negative',money(x['carry_forward']),''),('System spend MAD',money(x['spend_mad']),''),
        ('Net profit MAD',f'<span class="{sign_cls(x["net_profit"])}">{money(x["net_profit"])}</span>','strong')])
    reconcile=kv([('System spend',f"${money(x['spend_usd'])}",''),('USDT sent',money(a['usdt_sent']),''),('Charges',money(a['charges']),''),('Test spend',money(a['test_spend']),''),
        ('Net USDT deduction base',f"{money(x['deductible_usdt'])} USDT",'strong'),('Wallet rest',money(a['wallet_rest']),''),('Reconciliation gap',money(x['recon_gap']),f'strong gap-{recon}')])
    hmax=max([abs(float(h['month_final'])) for h in hist]+[1])
    hist_bars=''.join(f'''<a class="bp-hbar {sign_cls(h['month_final'])} {'on' if h['period_id']==p['id'] else ''}" href="/buyer/{h['period_id']}/{bid}" title="{esc(h['label'])}: {money(h['month_final'])} MAD"><i style="height:{max(4,abs(float(h['month_final']))/hmax*100):.0f}%"></i><small>{esc(h['label'])}</small></a>''' for h in hist)
    hist_rows=''.join(f'<tr><td><a class="text-link" href="/buyer/{h["period_id"]}/{bid}">{esc(h["label"])}</a></td><td class="num {sign_cls(h["month_final"])}">{money(h["month_final"])}</td><td class="num {sign_cls(h["final"])}">{money(h["final"])}</td><td class="num">{money(h["carry_forward"])}</td></tr>' for h in hist)
    def head(eyebrow,title,extra=''):
        return f'<div class="bp-head"><div><span class="bp-eyebrow">{eyebrow}</span><h2>{title}</h2></div>{extra}</div>'
    body=f'''<div class="bp">{hero}{alert}{stats}
    <div class="bp-grid two"><div class="panel bp-panel">{head('MAD-first payout','Final payout bridge',f'<span class="bp-pill">USD→MAD {x["settings"]["other_usd_mad"]:.2f} · USDT→MAD {x["settings"]["usdt_mad"]:.2f}</span>')}<div class="bp-bridge">{bridge}</div></div>
      <div class="panel bp-panel">{head('Automated analysis','Performance insights')}<ul class="bp-insights">{insights}</ul></div></div>
    <div class="bp-grid wide"><div class="panel bp-panel">{head('Markets','Deliveries & profit by market',f'<span class="bp-pill">{len(rows)} active</span>')}<div class="bp-markets">{markets}</div></div>
      <div class="panel bp-panel">{head('Commission','Commission composition')}<div class="bp-donut-wrap"><div class="bp-donut" style="background:conic-gradient({','.join(stops)})"><div><small>Generated + bonus</small><strong>{money(x['gross']+x['bonus'])}</strong><small>MAD</small></div></div></div><div class="bp-kvs">{composition}</div></div></div>
    <div class="bp-grid two"><div class="panel bp-panel">{head('Cross-month history','Payout & carried credit',f'<span class="bp-pill {"risk" if streak>=3 else ""}">{streak} consecutive negative</span>')}<div class="bp-hist">{hist_bars}</div>
      <div class="table-wrap"><table><thead><tr><th>Month</th><th class="num">Final payout mois MAD</th><th class="num">Final payout cumulé MAD</th><th class="num">Credit carried forward</th></tr></thead><tbody>{hist_rows}</tbody></table></div></div>
      <div class="panel bp-panel">{head('USDT','Spend reconciliation',f'<span class="bp-pill {recon}">{"Balanced" if abs(x["recon_gap"])<.01 else "Review gap"}</span>')}<div class="bp-kvs">{reconcile}</div></div></div>
    <div class="panel bp-panel">{head('Country detail','Market calculation')}<div class="table-wrap"><table><thead><tr><th>Market</th><th class="num">DLV</th><th class="num">Native CMS</th><th class="num">Base CMS MAD</th><th class="num">Upsell MAD</th><th class="num">Generated MAD</th><th class="num">System Spend $</th><th class="num">CPD $</th><th class="num">Net Profit MAD</th></tr></thead><tbody>{country}</tbody></table></div></div>
    <div class="panel bp-panel">{head('Upsell & products','Product commission details',f'<span class="bp-pill">{x["upsell_orders"]} upsell orders</span>')}<div class="table-wrap"><table><thead><tr><th>Market</th><th>Product</th><th class="num">DLV</th><th class="num">Upsell Orders</th><th class="num">Commission / 1 PC</th><th class="num">Base CMS MAD</th><th class="num">Upsell MAD</th></tr></thead><tbody>{products}</tbody></table></div></div></div>'''
    return page(name,body,p)

def african_upsells_page(pid,decision='PENDING'):
    p=period(pid);decision=(decision or 'PENDING').upper();decision=decision if decision in ('ALL','PENDING','APPROVED','REJECTED') else 'PENDING'
    stats=african_upsell_stats(pid);rs=african_upsell_rows(pid,decision)
    tabs=''.join(f'<a class="upsell-tab {"active" if decision==st else ""}" href="/african-upsells/{pid}?status={st}">{label}<b>{stats.get(st.lower(),stats["detected"]) if st!="ALL" else stats["detected"]}</b></a>' for st,label in [('PENDING','Pending'),('APPROVED','Approved'),('REJECTED','Rejected'),('ALL','All detected')])
    rows=[]
    for r in rs:
        extra=max(0,float(r['price'] or 0)-float(r['base_price_local'] or 0));product=base_product_name(r['product_raw'] or '')
        status=r['upsell_decision'];cls=status.lower()
        rows.append(f'''<tr><td><input class="upsell-check" type="checkbox" name="selected" value="{r['id']}"></td><td><strong>{esc(r['tracking_number'] or '—')}</strong><small>{esc(r['delivery_date'] or '—')}</small></td><td>{esc(r['buyer'] or 'Unmatched')}</td><td>{esc(r['market'])}<small>{esc(r['city'] or '')}</small></td><td class="product-cell">{esc(product)}</td><td class="num">{money(r['base_price_local'])}</td><td class="num">{money(r['price'])}</td><td class="num">{money(extra)}</td><td class="num"><strong>{money(r['upsell_candidate_mad'])} MAD</strong></td><td><span class="decision {cls}">{status.title()}</span></td><td class="actions"><button class="approve-btn" name="single" value="APPROVED:{r['id']}">Approve</button><button class="reject-btn" name="single" value="REJECTED:{r['id']}">Reject</button></td></tr>''')
    body=f'''<section class="hero"><div><span class="eyebrow">Controlled African upsells</span><h1>African Upsells Review</h1><p>YOUSSEF.COM detects potential African upsells automatically. Only <strong>Approved</strong> rows are added to media-buyer commission.</p></div><div class="hero-badge"><span>Approval rule</span><strong>25%</strong><small>Africa only · manual decision</small></div></section>
    <div class="kpis four"><div class="kpi amber"><span>Detected</span><strong>{stats['detected']:,}</strong><small>MAD {money(stats['potential_mad'])} potential</small></div><div class="kpi blue"><span>Pending</span><strong>{stats['pending']:,}</strong><small>Not included in commission</small></div><div class="kpi green"><span>Approved</span><strong>{stats['approved']:,}</strong><small>MAD {money(stats['approved_mad'])} included</small></div><div class="kpi coral"><span>Rejected</span><strong>{stats['rejected']:,}</strong><small>Base product only</small></div></div>
    <div class="panel"><div class="panel-head"><div><span class="eyebrow">Historical repair</span><h2>Rebuild upsells for this month</h2></div><form method="post" action="/upsells-rebuild/{pid}"><button class="approve-btn" name="action" value="preview">Preview detection</button> <button class="secondary-action" name="action" value="apply" onclick="return confirm('Recalculate existing upsells for this month? Existing African approvals and rejections will be retained.')">Apply rebuild</button></form></div><p style="font-size:11px;color:var(--muted)">Use Preview first. Morocco is automatic at 20%; African candidates require approval at 25%. No Excel re-upload is needed.</p></div>
    <div class="panel upsell-policy"><div><span class="eyebrow">Calculation policy</span><h2>African orders are paid safely</h2></div><div class="policy-flow"><span>Detected candidate</span><b>→</b><span>Pending</span><b>→</b><span>Approve / Reject</span><b>→</b><span>Commission recalculates</span></div><p>Pending and rejected candidates keep the normal first-product commission only. Approval adds the calculated 25% upsell in MAD. Morocco remains automatic at 20%; Tunisia and Lebanon have no upsell.</p></div>
    <div class="panel"><div class="panel-head"><div>{tabs}</div><span class="pill">{len(rs)} shown</span></div><form method="post" action="/african-upsells/{pid}"><div class="bulkbar"><label><input id="checkAll" type="checkbox"> Select all shown</label><div><button class="approve-btn" name="decision" value="APPROVED">Approve selected</button><button class="reject-btn" name="decision" value="REJECTED">Reject selected</button><button class="secondary-action" name="decision" value="PENDING">Reset to pending</button></div></div><div class="table-wrap"><table><thead><tr><th></th><th>Tracking</th><th>Media Buyer</th><th>Market</th><th>First Product</th><th class="num">Base Price</th><th class="num">Order Total</th><th class="num">Extra Sale</th><th class="num">Potential Upsell</th><th>Status</th><th>Decision</th></tr></thead><tbody>{''.join(rows) if rows else '<tr><td colspan="11" class="empty">No upsells in this status.</td></tr>'}</tbody></table></div></form></div>
    <script>document.getElementById('checkAll')?.addEventListener('change',function(){{document.querySelectorAll('.upsell-check').forEach(x=>x.checked=this.checked)}});</script>'''
    return page('African Upsells',body,p)

def settings_page(pid,notice=''):
    p=period(pid);c=db();s=dict(c.execute('select * from settings where period_id=?',(pid,)).fetchone());c.close()
    feedback=f'<div class="notice" role="status">{esc(notice)}</div>' if notice else ''
    body=f'''<section class="hero"><div><span class="eyebrow">Controls</span><h1>Rates & Rules</h1><p>The payout engine is MAD-first: Morocco commission is native MAD, other commission is converted from USD.</p></div></section>{feedback}<div class="panel"><p class="muted">Rates apply to the selected month ({esc(p['label'])}). Saving recalculates buyer dashboards, commission summaries, USDT deductions, bonuses, credit history and exports automatically. No re-import or separate Products Sync is needed for USD/USDT changes.</p><form method="post" action="/settings/{pid}"><div class="formrow"><div class="field"><label>Morocco system spend USD → MAD</label><input name="maroc_spend_mad" value="{s['maroc_spend_mad']}"></div><div class="field"><label>Other markets Commission USD → MAD</label><input name="other_usd_mad" value="{s['other_usd_mad']}"></div><div class="field"><label>USDT Sent → MAD</label><input name="usdt_mad" value="{s['usdt_mad']}"></div></div><div class="formrow"><div class="field"><label>Morocco Upsell %</label><input name="upsell_maroc" value="{s['upsell_maroc']*100}"></div><div class="field"><label>Africa Upsell %</label><input name="upsell_africa" value="{s['upsell_africa']*100}"></div><div class="field"><label>Remise deduction %</label><input name="remise_pct" value="{s['remise_pct']*100}"></div></div><button class="btn">Save settings</button></form></div><div class="grid3"><div class="panel rule-card"><span class="eyebrow">Morocco commission</span><h2>No conversion</h2><p>Product commission is stored and calculated directly in MAD. Upsells are also MAD.</p></div><div class="panel rule-card"><span class="eyebrow">Other markets</span><h2>USD commission → MAD</h2><p>Generated USD commission is converted at the fixed monthly rate, currently {s['other_usd_mad']:.2f} MAD/USD.</p></div><div class="panel rule-card"><span class="eyebrow">Payout deduction</span><h2>USDT → MAD</h2><p>USDT sent minus test spend (minimum zero) is converted at {s['usdt_mad']:.2f} MAD/USDT and deducted from generated commission.</p></div></div><div class="grid2"><div class="panel rule-card"><span class="eyebrow">Africa bonus</span><h2>Combined African deliveries</h2><p>500 → $150 · 600 → $250 · 700 → $500 · 1000+ → $1,000 (converted at USD→MAD rate)</p></div><div class="panel rule-card"><span class="eyebrow">Morocco bonus</span><h2>Moroccan deliveries only</h2><p>500–999 → 1,500 MAD · 1000–1499 → 3,500 MAD · 1500–1999 → 6,000 MAD · 2000+ → 10,000 MAD</p></div></div>'''
    return page('Settings',body,p)

def adjustments_page(pid):
    p=period(pid);c=db();rows=c.execute('select b.*,coalesce(a.usdt_sent,0) usdt_sent,coalesce(a.charges,0) charges,coalesce(a.test_spend,0) test_spend,coalesce(a.wallet_rest,0) wallet_rest,coalesce(a.remise_mad,0) remise_mad,coalesce(a.credit_mad,0) credit_mad,coalesce(a.note,"") note from buyers b left join adjustments a on a.buyer_id=b.id and a.period_id=? order by case b.status when "CURRENT" then 0 else 1 end,b.name',(pid,)).fetchall();c.close()
    trs=''.join(f'''<tr><td><strong>{esc(r['name'])}</strong><small>{esc(r['status'])}</small></td><td><input name="usdt_{r['id']}" value="{r['usdt_sent']}"></td><td><input name="charges_{r['id']}" value="{r['charges']}"></td><td><input name="test_{r['id']}" value="{r['test_spend']}"></td><td><input name="rest_{r['id']}" value="{r['wallet_rest']}"></td><td><input name="remise_{r['id']}" value="{r['remise_mad']}"></td><td><input name="credit_{r['id']}" value="{r['credit_mad']}"></td><td><input name="note_{r['id']}" value="{esc(r['note'])}"></td></tr>''' for r in rows)
    body=f'''<section class="hero"><div><span class="eyebrow">Payout controls</span><h1>USDT & Adjustments</h1><p>USDT sent minus test spend is the net USDT payout deduction base (minimum zero). Charges and wallet rest remain visible for reconciliation. Test spend is excluded once, not deducted a second time. Remise is deducted in MAD. Previous negative payout credit is carried automatically; the Credit field below is only for legacy or exceptional manual adjustments.</p></div></section><form method="post"><div class="panel"><div class="table-wrap"><table><thead><tr><th>Buyer</th><th>USDT Sent</th><th>Charges</th><th>Test Spend</th><th>Wallet Rest</th><th>Remise MAD</th><th>Manual / Legacy Credit MAD</th><th>Note</th></tr></thead><tbody>{trs}</tbody></table></div><div class="form-actions"><button class="btn">Save adjustments</button></div></div></form>'''
    return page('Adjustments',body,p)

def cities_page(pid,error=''):
    p=period(pid);maps=city_mappings();c=db();unknown=c.execute('select city,count(*) cnt from deliveries where period_id=? and source="GLOBAL" and market_id is null group by city order by cnt desc',(pid,)).fetchall();c.close()
    opts=''.join(f'<option value="{code}">{name}</option>' for code,name,_ in MARKETS if code!='MAROC')
    rows=''.join(f'''<tr><td><strong>{esc(r["city"])}</strong></td><td>{esc(r["market_name"])}</td><td><span class="pill">{esc(r["source"])}</span></td><td><form method="post" action="/cities/delete/{pid}/{r["id"]}"><button class="btn secondary compact-btn">Delete</button></form></td></tr>''' for r in maps)
    unk=''.join(f'''<tr><td><strong>{esc(r["city"] or "(blank)")}</strong></td><td class="num">{r["cnt"]}</td><td><form class="inline-map" method="post" action="/cities/{pid}"><input type="hidden" name="city" value="{esc(r["city"])}"><select name="market">{opts}</select><button class="btn compact-btn">Map & recalculate</button></form></td></tr>''' for r in unknown) or '<tr><td colspan="3" class="empty">All cities in this month are mapped.</td></tr>'
    err=f'<div class="notice">{esc(error)}</div>' if error else ''
    body=f'''<section class="hero"><div><span class="eyebrow">Persistent geography rules</span><h1>City Mapping</h1><p>Every saved city is remembered for future months. Unknown cities are stopped for review instead of being assigned to the wrong country.</p></div></section>{err}<div class="grid2"><div class="panel" id="new-city"><div class="panel-head"><div><span class="eyebrow">New mapping</span><h2>Add city</h2></div></div><form method="post" action="/cities/{pid}"><div class="field"><label>City name exactly as it appears in exports</label><input name="city" required placeholder="Example: Tshikapa"></div><div class="field"><label>Country</label><select name="market">{opts}</select></div><button class="btn">+ Save city mapping</button></form></div><div class="panel info-card"><span class="eyebrow">Automatic behavior</span><h2>Saved once, reused every month</h2><p>When a new city is mapped, YOUSSEF.COM immediately reclassifies already imported rows for that city and recalculates product commission, date-based rate and upsell. Future imports recognize it automatically.</p><div class="kpi-mini"><strong>{len(maps)}</strong><span>saved city mappings</span></div></div></div><div class="panel"><div class="panel-head"><div><span class="eyebrow">Needs attention</span><h2>Unknown cities in {esc(p['label'])}</h2></div><span class="pill">{len(unknown)} cities</span></div><div class="table-wrap"><table><thead><tr><th>City</th><th class="num">Deliveries</th><th>Assign country</th></tr></thead><tbody>{unk}</tbody></table></div></div><div class="panel"><div class="panel-head"><div><span class="eyebrow">Master data</span><h2>Saved City to Country mappings</h2></div><span class="pill">Persistent</span></div><div class="table-wrap"><table><thead><tr><th>City</th><th>Country</th><th>Source</th><th></th></tr></thead><tbody>{rows}</tbody></table></div></div>'''
    return page('City Mapping',body,p)


def orders_page(pid, search=''):
    p=period(pid);orders=order_records(pid,search)
    rows=''.join(f"""<tr><td><strong>{esc(o['tracking_number'] or o['order_id'] or o['id'])}</strong>
      <small>{esc(o['delivery_date'] or '')}</small></td>
      <td>{esc(o['buyer'] or o['buyer_raw'] if 'buyer_raw' in o else o['buyer'] or 'Unassigned')}</td>
      <td>{esc(o['market'] or 'Unassigned')}</td><td>{esc(o['product_raw'][:90])}</td>
      <td class="num">{money(o['price'])}</td><td class="num">{o['quantity'] or 1}</td>
      <td>{'<span class="pill good">Corrected</span>' if o['manual_corrected'] else '<span class="pill">Imported</span>'}</td>
      <td><a class="btn secondary compact-btn" href="/order/{pid}/{o['id']}">View / Edit</a></td></tr>""" for o in orders) or '<tr><td colspan="8" class="empty">No matching orders.</td></tr>'
    body=f"""<section class="hero"><div><span class="eyebrow">Delivery audit</span><h1>Order Details &amp; Corrections</h1>
    <p>Inspect imported orders and correct mistakes by tracking number. Product master prices and commissions stay unchanged.</p></div></section>
    <div class="panel"><form method="get" action="/orders/{pid}" style="display:flex;gap:10px;align-items:center">
    <input name="q" value="{esc(search)}" placeholder="Search tracking number, order ID or product">
    <button class="btn" type="submit">Search orders</button></form></div>
    <div class="panel"><div class="table-wrap"><table><thead><tr><th>Tracking</th><th>Buyer</th><th>Country</th>
    <th>Product</th><th>Order total</th><th>Qty</th><th>Source</th><th>Action</th></tr></thead>
    <tbody>{rows}</tbody></table></div><p class="muted">Showing up to 200 latest matches. Search by tracking to find older orders.</p></div>"""
    return page('Order Corrections',body,p)

def order_detail_page(pid,did,error=''):
    p=period(pid);d=order_detail_record(pid,did);fix=d['correction']
    qty=int(d['quantity'] or 1);total=float(d['price'] or 0);unit=total/qty
    opts=''.join(f'<option value="{x["id"]}" {"selected" if x["id"]==d["product_id"] else ""}>{esc(x["name"])}</option>' for x in d['products'])
    audit=''.join(f"""<tr><td>{esc(a['changed_at'])}</td><td>{esc(a['old_price'])} → {esc(a['new_price'])}</td>
      <td>{a['old_quantity']} → {a['new_quantity']}</td><td>{esc(a['note'])}</td></tr>""" for a in d['audit']) or '<tr><td colspan="4" class="empty">No manual corrections yet.</td></tr>'
    error_html=f'<div class="notice">{esc(error)}</div>' if error else ''
    if not d['tracking_number'] or not d['market_id'] or not d['products']:
        form='<div class="notice">Editing unavailable: this order needs a unique tracking number, assigned country and known product first.</div>'
    else:
        form=f"""<form method="post" action="/order/{pid}/{did}" onsubmit="return confirm('Save this order correction and recalculate commissions/remises?')">
        <div class="formrow"><div class="field"><label>Product</label><select name="product_id" required>{opts}</select></div>
        <div class="field"><label>Quantity (pieces)</label><input type="number" name="quantity" min="1" max="100" step="1" value="{qty}" required></div>
        <div class="field"><label>Delivered unit price ({esc(MARKET_CURRENCY.get(d['market_code'],'local'))})</label>
        <input type="number" name="unit_price" min="0.01" step="0.01" value="{unit:.2f}" required></div></div>
        <div class="field"><label>Reason for correction (required for audit)</label>
        <input name="note" maxlength="500" required minlength="5" placeholder="Example: original 90 USD wrong; 2 pieces at 20 USD each"></div>
        <p class="muted">Total = quantity × delivered unit price. The commission uses the official product offer × quantity.
        Any discount below the official per-piece price enters Remises Review as PENDING (80% deduction only after approval).
        Changes are saved by tracking and reapplied on reimport.</p>
        <button class="btn" type="submit">Save correction &amp; recalculate</button></form>"""
    body=f"""<section class="hero"><div><span class="eyebrow">Delivery audit · {esc(p['label'])}</span>
    <h1>Order {esc(d['tracking_number'] or d['order_id'] or str(did))}</h1>
    <p>{esc(d['market_name'] or 'Unassigned')} · {esc(d['buyer_name'] or d['buyer_raw'])} · {esc(d['delivery_date'] or '')}</p></div>
    <a class="btn secondary" href="/orders/{pid}">Back to orders</a></section>{error_html}
    <div class="grid2"><div class="panel"><h2>Recorded order</h2>
    <p>Product: <strong>{esc(d['product_raw'])}</strong></p>
    <p>Order total: <strong>{money(total)} {esc(MARKET_CURRENCY.get(d['market_code'],'local'))}</strong> · Quantity: <strong>{qty}</strong></p>
    <p>Source: {esc(d['source'])} · Import row: {esc(d['source_row'])} · Status: {esc(d['status'])}</p>
    {f'<p>Original imported total: <strong>{money(fix["original_price"])}</strong> · Original product: {esc(fix["original_product_raw"])}</p>' if fix else ''}
    </div><div class="panel"><h2>Correct this order</h2>{form}</div></div>
    <div class="panel"><h2>Correction history</h2><div class="table-wrap"><table>
    <tr><th>When</th><th>Total (before → after)</th><th>Quantity</th><th>Reason</th></tr>{audit}</table></div></div>"""
    return page('Order Details',body,p)

def review_page(pid,notice=''):
    p=period(pid);ub,uc,mp=review(pid);exp=expedition_review_rows(pid)
    c=db();buyers=c.execute('select id,name from buyers order by name').fetchall();c.close()
    buyer_opts=''.join(f'<option value="{b["id"]}">{esc(b["name"])}</option>' for b in buyers)
    market_opts=''.join(f'<option value="{code}">{esc(name)}</option>' for code,name,_ in MARKETS)
    a=''.join(f'''<tr><td>{esc(x["source"])}</td><td>{esc(x["buyer_raw"])}</td><td class="num">{x["cnt"]}</td><td><form method="post" action="/review/buyer/{pid}" style="display:flex;gap:6px"><input type="hidden" name="raw" value="{esc(x["buyer_raw"])}"><select name="buyer_id">{buyer_opts}</select><button class="btn">Assign</button></form></td></tr>''' for x in ub) or '<tr><td colspan="4" class="empty">No unmatched buyer names.</td></tr>'
    def unknown_city_action(x):
        city=str(x['city'] or '').strip()
        if not city:
            return '<span class="pill warn">Blank city — review source export</span>'
        if 'expedition' in norm(city):
            return '<a class="btn secondary compact-btn" href="#expedition-review">Assign per order ↓</a>'
        return (f'<form method="post" action="/review/city/{pid}" style="display:flex;gap:6px;flex-wrap:wrap">'
                f'<input type="hidden" name="city" value="{esc(city)}">'
                f'<select name="market" aria-label="Country for {esc(city)}">{market_opts}</select>'
                f'<button class="btn compact-btn" type="submit">Save city &amp; sync</button></form>')
    b=''.join(f'<tr><td><strong>{esc(x["city"] or "(blank)")}</strong></td><td class="num">{x["cnt"]}</td><td>{unknown_city_action(x)}</td></tr>' for x in uc) or '<tr><td colspan="3" class="empty">All cities mapped.</td></tr>'
    missing=missing_product_offer_rows(pid)
    cards=[]
    for item in missing:
        name=esc(item['name']);market=esc(item['market_code'] or '');currency=esc(item['currency'])
        cnt=item['count'];price=item['price']
        if not market:
            action='<a class="btn secondary compact-btn" href="#country-resolution">Assign country first ↓</a>'
        elif not item['single_product']:
            action=f'<a class="btn secondary compact-btn" href="/order/{pid}/{item["sample_id"]}">View / Edit order</a>'
        elif price<=0:
            action='<span class="pill warn">Invalid price — review manually</span>'
        elif item['has_offer']:
            action='<span class="pill good">Offer exists — sync required</span>'
        else:
            label='Add price offer' if item['product_id'] else 'Add product'
            action=f"""<details><summary class="btn secondary compact-btn" style="cursor:pointer">{label}</summary>
                <form method="post" action="/review/product-add/{pid}" style="display:grid;gap:8px;min-width:245px;margin-top:10px">
                  <input type="hidden" name="market_code" value="{market}">
                  <input type="hidden" name="product_name" value="{name}">
                  <input type="hidden" name="price" value="{price}">
                  <small class="muted">Market: {esc(item['market_name'])} · Observed delivered price: {money(price)} {currency}</small>
                  <label>Commission (MAD for Morocco, USD for other countries)
                    <input name="commission" type="number" step="0.01" min="0" required placeholder="Verified commission">
                  </label>
                  <label style="display:flex;align-items:flex-start;gap:7px;font-size:11px">
                    <input type="checkbox" name="approved" value="yes" required style="width:auto">
                    Confirm this is an official selling-price offer, not a remise
                  </label>
                  <button class="btn compact-btn" type="submit">Save &amp; auto-sync</button>
                </form></details>"""
        cards.append(f"""<tr><td><strong>{name}</strong></td><td>{esc(item['market_name'])}</td>
            <td class="num">{money(price)} {currency}</td><td class="num">{cnt}</td><td>{action}</td></tr>""")
    d=''.join(cards) or '<tr><td colspan="5" class="empty">All product rates found.</td></tr>'
    e=''.join(f'''<tr><td>{esc(x["tracking_number"] or x["order_id"] or str(x["id"]))}<small>{esc(x["delivery_date"] or '')}</small></td><td>{esc(x["buyer_raw"])}</td><td>{esc(x["product_raw"][:95])}</td><td>{esc(x["market_name"] or 'Unassigned')}</td><td><form method="post" action="/review/expedition/{pid}" style="display:flex;gap:6px"><input type="hidden" name="delivery_id" value="{x["id"]}"><select name="market_code">{market_opts}</select><button class="btn">Save</button></form></td></tr>''' for x in exp) or '<tr><td colspan="5" class="empty">No Expedition deliveries.</td></tr>'
    body=f'''<section class="hero"><div><span class="eyebrow">Quality control</span><h1>Review Center</h1><p>Resolve unmatched media buyers and assign Expedition countries per tracking number.</p><p style="margin-top:10px"><a class="btn secondary compact-btn" href="/orders/{pid}">View / Edit imported orders</a></p></div></section>
    <div class="panel" style="background:linear-gradient(110deg,#f2f8ff,#f2fcf9);border:1px solid #cfe3ee">
      <div class="panel-head" style="flex-wrap:wrap"><div><span class="eyebrow">Live reconciliation</span><h2>Sync Review Center</h2><p class="muted">Repair unresolved product and buyer links, then refresh imported commissions, remises and upsells across every month.</p></div>
      <form method="post" action="/review/sync/{pid}" onsubmit="return confirm('Synchronize the Review Center and recalculate linked commissions for all months?')"><button class="btn" type="submit">↻ Sync Review Center</button></form></div>
    </div>{f'<div class="notice">{esc(notice)}</div>' if notice else ''}<div class="panel"><div class="panel-head"><h2>Unmatched media buyers</h2><span class="pill">{sum(x['cnt'] for x in ub)} deliveries</span></div><p class="muted">Assign a source name once. The alias is remembered and unassigned historical deliveries and spend are linked automatically.</p><div class="table-wrap"><table><tr><th>Source</th><th>Imported name</th><th>Rows</th><th>Assign to buyer</th></tr>{a}</table></div></div><div class="panel" id="expedition-review"><div class="panel-head"><h2>Expédition — individual delivery review</h2><span class="pill warn">{sum(x['market_id'] is None for x in exp)} pending</span></div><p class="muted">Each tracking number has its own country. No blanket mapping of Expédition is created. Saved choices survive reimports.</p><div class="table-wrap"><table><tr><th>Tracking</th><th>Buyer</th><th>Product</th><th>Country</th><th>Assign country</th></tr>{e}</table></div></div><div class="grid2" id="country-resolution"><div class="panel"><h2>Other unknown cities</h2><p class="muted">Choose the correct country for a normal city and save to synchronize products. Expedition orders must be assigned individually above. City mappings are reused in future months.</p><a class="text-link" href="/cities/{pid}#new-city">+ Add new city / manage mappings</a><table><tr><th>City</th><th>Rows</th><th>Assign country</th></tr>{b}</table></div><div class="panel"><h2>Missing products / rates</h2><p class="muted" style="margin:8px 0 14px">Select an identified market and validate the observed selling price and commission. Unconfirmed prices may be remises and are never added automatically. Saving immediately links missing products and synchronizes commissions.</p><div class="table-wrap"><table><tr><th>Product</th><th>Market</th><th>Delivered price</th><th>Orders</th><th>Action</th></tr>{d}</table></div></div></div>'''
    return page('Review',body,p)

def imports_page(pid):
    p=period(pid);c=db();hist=c.execute('select * from imports where period_id=? order by id desc',(pid,)).fetchall()
    previews={r['id']:import_delete_preview(c,r) for r in hist} if can_operate() else {}
    c.close();opts=''.join(f'<option value="{code}">{name}</option>' for code,name,_ in MARKETS)
    def action(r):
        preview=previews.get(r['id'])
        if not can_operate():return '<span class="muted">Lecture seule</span>'
        if not preview:return '<span class="muted" title="Import ancien ou non compatible : aucune suppression de données possible.">Historique</span>'
        filename=esc(r['filename'])
        return (f'<details class="import-delete-action"><summary class="btn secondary compact-btn" style="cursor:pointer;color:#b63848">Supprimer / remplacer</summary>'
                f'<form method="post" action="/import-delete/{pid}/{r["id"]}" style="display:grid;gap:8px;min-width:240px;padding:12px 0">'
                f'<small>Supprime les {preview["rows"]:,} lignes actives de cette source. Sauvegarde automatique avant suppression.</small>'
                f'<small>Attention : commissions, remises et payouts peuvent changer. Réimportez ensuite le bon fichier.</small>'
                f'<label>Confirmer avec le nom exact du fichier<input name="confirm_filename" required placeholder="{filename}" autocomplete="off"></label>'
                f'<button type="submit" class="btn" style="background:#b63848;border-color:#b63848" onclick="return confirm(\'Supprimer les données actives de ce fichier et recalculer les résultats ?\')">Confirmer la suppression</button>'
                f'</form></details>')
    trs=''.join(f'<tr><td>{esc(r["created_at"])}</td><td>{esc(r["kind"])}</td><td>{esc(r["market_code"] or "—")}</td><td>{esc(r["filename"])}</td><td class="num">{r["rows_imported"]}</td><td class="num">{r["warnings"]}</td><td>{action(r)}</td></tr>' for r in hist)

    counts=month_reset_counts(pid)
    reset_panel=f"""<div class="panel" style="border:1px solid #e9b8a8;background:linear-gradient(125deg,#fffaf7,#fff)">
      <div class="panel-head" style="flex-wrap:wrap;gap:12px">
        <div><span class="eyebrow">Admin · Month maintenance</span><h2>Reset Month Data</h2>
          <p class="muted" style="margin:7px 0 0">Selected month: <strong>{esc(p['label'])}</strong>. Clear imported deliveries and spend only, then upload corrected Excel files.</p></div>
        <span class="pill warn">{counts['deliveries']:,} deliveries · {counts['spend']:,} spend rows</span>
      </div>
      <p class="muted" style="margin-bottom:12px">Also clears this month's delivery-specific upsell/remise reviews, Expedition overrides and delivery/spend import history. Product prices, commissions, offers, currencies, buyers, settings, adjustments and other months stay unchanged. An automatic SQLite backup is saved before reset. Historical payouts and carry-forward may change until re-import is complete.</p>
      <form method="post" action="/month-reset/{pid}" onsubmit="return confirm('FINAL CONFIRMATION: reset ONLY '+{p['label']!r}+' deliveries and spend? Backup will be created first.')" style="display:flex;flex-wrap:wrap;align-items:flex-end;gap:12px">
        <label style="min-width:190px">Type <strong>{esc(p['label'])}</strong> to confirm
          <input type="text" name="confirm_month" autocomplete="off" placeholder="{esc(p['label'])}" required>
        </label>
        <label style="max-width:360px;display:flex;align-items:center;gap:7px">
          <input name="acknowledge" type="checkbox" value="yes" required style="width:auto">
          I understand the selected month's imported deliveries, spend and review decisions will be removed
        </label>
        <button class="btn" type="submit" style="background:#ac3535;border-color:#ac3535">Reset selected month</button>
      </form>
    </div>""" if is_admin() else ''
    body=f'''<section class="hero"><div><span class="eyebrow">Automation</span><h1>Import Center</h1><p>Upload the monthly exports. Country filtering, buyer matching, product linking and calculations run automatically.</p></div></section><div class="grid2"><div class="panel upload-panel"><form method="post" enctype="multipart/form-data"><div class="field"><label>Import type</label><select name="kind" id="import-kind" onchange="document.getElementById('import-market').disabled=this.value==='products';document.getElementById('import-global-note').style.display=this.value==='products'?'block':'none'"><option value="deliveries_maroc">Morocco deliveries</option><option value="deliveries_global">Global deliveries</option><option value="spend">Country spend</option><option value="products">Products / commissions / prices</option></select></div><div class="field"><label>Country (spend only)</label><select name="market" id="import-market">{opts}</select><small id="import-global-note" style="display:none;color:#21866d;margin-top:8px">Global product import: market is read from each Excel row. No country selection required.</small></div><div class="field"><label>Excel file</label><input type="file" name="file" accept=".xlsx"></div><button class="btn">Import & recalculate</button></form></div><div class="panel info-card"><span class="eyebrow">Automatic workflow</span><h2>One upload → complete recalculation</h2><p>Global deliveries are filtered by city. Buyer aliases are matched. Products, commissions, original prices and upsells are linked by market. Bonuses and payout rules then recalculate automatically.</p></div></div><div class="panel"><h2>Historique des imports</h2><p class="muted">Un fichier incorrect ? Supprimez le dernier import actif du type ou du marché concerné, puis importez le bon fichier. Les imports historiques restent visibles, mais ne sont pas supprimables individuellement.</p><div class="table-wrap"><table><tr><th>Time</th><th>Type</th><th>Market</th><th>File</th><th class="num">Rows</th><th class="num">Warnings</th><th>Actions</th></tr>{trs}</table></div></div>'''
    return page('Imports',body+reset_panel,p)

def products_page(pid):
    p=period(pid);c=db();ensure_currency_rates(c)
    rs=c.execute("""select p.*,m.name market,m.code market_code,(select count(*) from product_offers po where po.product_id=p.id) offer_count from products p join markets m on m.id=p.market_id order by m.name,p.name limit 3000""").fetchall()
    rates=c.execute('select * from currency_rates order by currency').fetchall();c.close()
    opts=''.join(f'<option value="{code}">{esc(name)}</option>' for code,name,_ in MARKETS)
    currency_fields=''.join(f'<label style="display:flex;flex-direction:column;gap:5px;min-width:125px;flex:1"><strong>{esc(r["currency"])} → MAD</strong><input type="number" step="0.000001" min="0.000001" name="rate_{esc(r["currency"])}" value="{r["mad_rate"] if r["mad_rate"] is not None else ""}" placeholder="Not configured" {"readonly" if r["currency"]=="MAD" else ""}></label>' for r in rates)
    trs=''.join(f"""<tr data-search='{esc((r['name']+' '+r['market']+' '+r['market_code']).lower())}' data-market='{esc(r['market_code'])}'><td>{esc(r['market'])}</td><td><strong>{esc(r['name'])}</strong></td><td>{esc(MARKET_CURRENCY.get(r['market_code'],'USD'))}</td><td class='num'>{money(r['price_local'])}</td><td class='num'>{money(r['commission_mad'] if r['market_code']=='MAROC' else r['commission_usd'])}</td><td>{r['offer_count']} offers</td><td><details><summary class='btn secondary compact-btn' style='cursor:pointer'>Edit product</summary><form method='post' action='/product-edit/{pid}/{r['id']}' style='display:grid;gap:6px;min-width:220px;margin-top:8px'><input name='name' value='{esc(r['name'])}' required><label>Base price<input name='price' type='number' step='0.01' min='0.01' value='{r['price_local']}' required></label><label>Base commission<input name='commission' type='number' step='0.01' min='0' value='{r['commission_mad'] if r['market_code']=='MAROC' else r['commission_usd']}' required></label><button class='btn'>Save & sync deliveries</button></form></details> <a class='btn secondary compact-btn' href='/offers/{pid}/{r['id']}'>+ Add offer</a></td></tr>""" for r in rs)
    body=f"""<section class='hero'><div><span class='eyebrow'>Master data</span><h1>Products & Offers</h1><p>Search and edit products, manage selling-price offers, and configure currency rates centrally. Offer dates are informational.</p></div></section>
    <div class='panel' style='border:1px solid #cfe3ee;background:linear-gradient(120deg,#f5f9ff,#f2fcf9)'>
      <div class='panel-head' style='flex-wrap:wrap'>
        <div><span class='eyebrow'>Commission reconciliation</span><h2>Sync Calculations</h2>
          <p class='muted' style='margin:8px 0 0'>After updating product prices, commissions, offers or currency rates, refresh imported deliveries and the calculated buyer dashboards across all months.</p></div>
        <form method='post' action='/products-sync/{pid}' onsubmit="return confirm('Recalculate all product-linked deliveries across every month? Historical review changes will be audited.')">
          <button class='btn' type='submit'>↻ Sync Calculations</button>
        </form>
      </div>
    </div>
    <div class='panel'><div class='panel-head'><div><span class='eyebrow'>Global settings</span><h2>Currency conversions to MAD</h2></div></div><p class='muted'>One rate per currency, shared across products. Blank rates require configuration. Changing rates does not automatically recalculate historical deliveries.</p><form method='post' action='/currency-rates/{pid}'><div style='display:flex;flex-wrap:wrap;gap:14px;margin:15px 0'>{currency_fields}</div><button class='btn'>Save currency rates</button></form></div>
    <div class='panel add-panel'><div><h2>Add product</h2><p class='muted'>Create a product with its first price/commission offer. Currency rates are managed above.</p></div><form method='post' action='/products/{pid}' class='product-form'><input name='name' placeholder='Product name' required><select name='market'>{opts}</select><input name='commission' type='number' step='0.01' placeholder='Initial commission' required><input name='price' type='number' step='0.01' placeholder='Selling price' required><button class='btn'>+ Save product</button></form></div>
    <div class='panel'><div class='panel-head'><div><span class='eyebrow'>Commission master</span><h2>All products ({len(rs)})</h2></div></div><div style='display:flex;gap:12px;flex-wrap:wrap;margin:12px 0'><input id='product-search' placeholder='Search product or market...' oninput='filterProducts()' style='flex:1;min-width:220px'><select id='product-market' onchange='filterProducts()'><option value=''>All markets</option>{opts}</select></div><p id='product-count' class='muted'></p><div class='table-wrap'><table><thead><tr><th>Market</th><th>Product</th><th>Currency</th><th>Base price</th><th>Base commission</th><th>Offers</th><th>Actions</th></tr></thead><tbody id='product-table'>{trs}</tbody></table></div></div>
    <script>function filterProducts(){{const q=document.getElementById('product-search').value.toLowerCase().trim();const m=document.getElementById('product-market').value;let n=0;document.querySelectorAll('#product-table tr').forEach(r=>{{const ok=(!q||r.dataset.search.includes(q))&&(!m||r.dataset.market===m);r.style.display=ok?'':'none';if(ok)n++;}});document.getElementById('product-count').textContent=n+' matching products';}}filterProducts();</script>"""
    return page('Products',body,p)

def offers_page(pid,product_id,error=''):
    c=db();prod=c.execute('select p.*,m.name market,m.code code from products p join markets m on m.id=p.market_id where p.id=?',(product_id,)).fetchone()
    if not prod:c.close();return page('Offers','<div class="panel">Product not found</div>',period(pid))
    offers=offers_for(c,product_id);c.close();curr='MAD' if prod['code']=='MAROC' else 'USD'
    rows=''.join(f'<tr><td>{money(o["price"])}</td><td>{money(o["commission"])} {curr}</td><td>{esc(o["effective_date"] if "effective_date" in o.keys() else "")}</td><td>{esc(o["note"] if "note" in o.keys() else "")}</td></tr>' for o in offers)
    body=f'''<section class="hero"><div><h1>{esc(prod['name'])} — Offers</h1><p>Price matching determines commission. Dates are informational only.</p></div></section>{'<div class="notice">'+esc(error)+'</div>' if error else ''}<div class="panel"><h2>Add or update price offer</h2><form method="post" action="/offers/{pid}/{product_id}" class="product-form"><input name="price" type="number" step="0.01" min="0.01" placeholder="Selling price" required><input name="commission" type="number" step="0.01" min="0" placeholder="Commission ({curr})" required><input name="effective_date" type="date" title="Optional reference date"><input name="note" placeholder="Optional note"><button class="btn">Save offer</button></form></div><div class="panel"><h2>Price & commission offers</h2><table><tr><th>Price</th><th>Commission</th><th>Reference date</th><th>Note</th></tr>{rows}</table></div>'''
    return page('Offers',body,period(pid))

def remises_page(pid):
    rows=remise_rows(pid)
    p=period(pid)
    settings=db()
    try:
        config=settings.execute('select remise_pct from settings where period_id=?',(pid,)).fetchone()
        remise_pct=float(config['remise_pct'] if config else .8)
    finally:settings.close()
    pending_total=sum(float(r['gap_mad'] or 0) for r in rows if r['decision']=='PENDING')
    approved=sum(float(r['gap_mad'] or 0) for r in rows if r['decision']=='APPROVED')
    body=f'''<section class="hero"><div><span class="eyebrow">Controlled discounts</span><h1>Remises review</h1>
      <p>Local currency gaps convert to MAD using the rate applied to each delivery.
      Only approved remises reduce buyer payouts at {remise_pct*100:.0f}%.
      Pending and approved totals, including the approved payout deduction, update with every search or filter.
      Approved remises appear in green; rejected remises remain red and are excluded from financial totals.</p></div></section>'''
    buyers=sorted({str(r['buyer'] or '') for r in rows if r['buyer']},key=str.casefold)
    products=sorted({str(r['product'] or '') for r in rows if r['product']},key=str.casefold)
    buyers_html=''.join(f'<option value="{esc(n)}">{esc(n)}</option>' for n in buyers)
    products_html=''.join(f'<option value="{esc(n)}">{esc(n)}</option>' for n in products)
    markets={}
    for row in rows:
        markets[row['market']]=(row['market_name'],row['currency'])
    countries=''.join(f'''<tr data-country-totals="{esc(code)}"><td><strong>{esc(name)}</strong></td><td>{esc(currency)}</td>
        <td class="num" data-count>0</td><td class="num" data-local>0.00</td>
        <td class="num" data-pending>0.00 MAD</td><td class="num" data-projected>0.00 MAD</td>
        <td class="num" data-approved>0.00 MAD</td><td class="num" data-deduction>0.00 MAD</td></tr>'''
        for code,(name,currency) in sorted(markets.items(),key=lambda x:x[1][0]))
    filters=f'''<div class="panel" style="margin-bottom:16px">
      <div class="panel-head"><h2>Search &amp; filter remises</h2><span class="pill" id="remises-visible-count">{len(rows)} / {len(rows)} orders</span></div>
      <div style="display:flex;flex-wrap:wrap;gap:12px;align-items:end">
        <label style="flex:2;min-width:220px">Search tracking, buyer or product
          <input type="search" id="remises-search" placeholder="Tracking, media buyer, product..." autocomplete="off"></label>
        <label style="flex:1;min-width:175px">Media buyer
          <select id="remises-buyer"><option value="">All media buyers</option>{buyers_html}</select></label>
        <label style="flex:1;min-width:175px">Product
          <select id="remises-product"><option value="">All products</option>{products_html}</select></label>
        <label style="flex:1;min-width:140px">Status
          <select id="remises-status"><option value="">All statuses</option><option value="PENDING">Pending</option>
          <option value="APPROVED">Approved</option><option value="REJECTED">Rejected</option></select></label>
        <button type="button" class="btn secondary" id="remises-clear">Clear filters</button>
      </div></div>'''
    summary=f'''<div class="panel"><div class="panel-head"><div><span class="eyebrow">Filtered totals</span>
      <h2>Remises by country &amp; currency</h2></div><span class="pill">Deduction rate: {remise_pct*100:.0f}%</span></div>
      <div class="kpis four" style="margin-bottom:15px">
        <div class="kpi amber"><span>Pending Remises MAD</span><strong id="remises-pending-mad">{money(pending_total)}</strong>
          <small>Only pending — rejected and approved excluded</small></div>
        <div class="kpi coral"><span>{remise_pct*100:.0f}% of Pending MAD</span><strong id="remises-projected-mad">{money(pending_total*remise_pct)}</strong>
          <small>Potential deduction if pending items are approved; not yet deducted</small></div>
        <div class="kpi green"><span>Approved Remises MAD</span><strong id="remises-approved-mad">{money(approved)}</strong>
          <small>Only approved remises for the selected filters</small></div>
        <div class="kpi green"><span>Approved Deduction MAD ({remise_pct*100:.0f}%)</span><strong id="remises-approved-deduction-mad">{money(approved*remise_pct)}</strong>
          <small>Amount deducted from the filtered media buyers' commissions</small></div>
      </div>
      <div id="remises-currency-totals" class="muted" style="margin-bottom:12px" aria-live="polite"></div>
      <div class="table-wrap"><table><thead><tr><th>Country</th><th>Currency</th><th class="num">Rows</th>
      <th class="num">Pending gap (local)</th><th class="num">Pending MAD</th>
      <th class="num">{remise_pct*100:.0f}% Pending MAD</th><th class="num">Approved MAD</th>
      <th class="num">Approved deduction MAD</th></tr></thead>
      <tbody>{countries if countries else '<tr><td colspan="8" class="empty">No remise review records this month.</td></tr>'}</tbody></table></div>
      <p class="muted" style="margin-top:12px">Pending and approved amounts are calculated separately for the selected media buyer, product, status and search.
      If the configured currency rate changed later, run Sync Calculations in Products before comparing historical MAD totals.
      Pending and rejected remises do not reduce payouts. The 80% pending amount is a projection only.</p></div>'''
    entries=[]
    for row in rows:
        mismatch=(' <small class="muted">Rate changed since calculation</small>' if row['rate_changed'] else '')
        rate=(f'{money(row["applied_rate"])} MAD / {esc(row["currency"])}'+mismatch)
        decision=row['decision']
        decision_class=('remise-approved-row' if decision=='APPROVED' else
                        'remise-rejected-row' if decision=='REJECTED' else '')
        decision_label=(f'<span class="decision {esc(decision.lower())}">{esc(decision)}</span>')
        entries.append(f'''<tr data-remise-row class="{decision_class}" data-market="{esc(row['market'])}"
           data-currency="{esc(row['currency'])}" data-local-gap="{float(row['gap_local'] or 0):.6f}"
           data-mad-gap="{float(row['gap_mad'] or 0):.6f}" data-buyer="{esc(row['buyer'])}"
           data-product="{esc(row['product'])}" data-status="{esc(row['decision'])}"
           data-search="{esc(' '.join(str(row[k] or '') for k in ('tracking_number','buyer','product')))}">
           <td><input type="checkbox" class="remise-select" aria-label="Select remise {esc(row['tracking_number'])}" value="{row['id']}"></td>
           <td>{esc(row['tracking_number'])}</td><td>{esc(row['buyer'])}</td>
           <td>{esc(row['product'])}</td><td>{esc(row['market_name'])}</td>
           <td class="num">{money(row['delivered_price'])}</td>
           <td class="num">{money(row['reference_price'])}</td>
           <td class="num">{money(row['gap_local'])} {esc(row['currency'])}</td>
           <td>{rate}</td><td class="num">{money(row['gap_mad'])} MAD</td>
           <td>{decision_label}</td>
           <td><form method="post" action="/remises/{pid}"><input type="hidden" name="id" value="{row['id']}">
             <button class="btn compact-btn" name="decision" value="APPROVED">Approve</button>
             <button class="btn secondary compact-btn" name="decision" value="REJECTED">Reject</button>
           </form></td></tr>''')
    empty='''<tr id="remises-empty" style="display:none"><td colspan="12" class="empty">
      No remises match your filters.</td></tr>'''
    bulk_toolbar=f'''<div class="panel" style="margin-bottom:14px">
      <div class="panel-head" style="flex-wrap:wrap;gap:12px">
        <div><h2>Bulk Remise Review</h2><p class="muted">Select individual rows or select all currently filtered orders.</p></div>
        <span id="remises-selected-count" class="pill">0 selected</span>
      </div>
      <form id="remises-bulk-form" method="post" action="/remises/bulk/{pid}"
          style="display:flex;flex-wrap:wrap;gap:9px;align-items:center">
        <input type="hidden" name="selected_ids" id="remises-selected-ids" value="">
        <button class="btn compact-btn" type="submit" name="decision" value="APPROVED" data-remise-bulk disabled>Approve selected</button>
        <button class="btn secondary compact-btn" type="submit" name="decision" value="REJECTED" data-remise-bulk disabled>Reject selected</button>
        <button class="btn secondary compact-btn" type="submit" name="decision" value="PENDING" data-remise-bulk disabled>Reset to Pending</button>
        <button class="btn secondary compact-btn" type="button" id="remises-unselect">Clear selection</button>
      </form></div>'''
    table=f'''<div class="panel"><div class="table-wrap"><table><thead><tr><th><input id="remises-select-all" type="checkbox" aria-label="Select all currently filtered remises"></th><th>Tracking</th><th>Buyer</th>
      <th>Product</th><th>Country</th><th>Delivered</th><th>Reference</th><th>Gap (local)</th>
      <th>Applied rate</th><th>MAD gap</th><th>Status</th><th>Review</th></tr></thead>
      <tbody>{''.join(entries)}{empty}</tbody></table></div></div>'''
    script="""<script>
    (function(){
      const q=document.getElementById('remises-search'),buyer=document.getElementById('remises-buyer'),
        product=document.getElementById('remises-product'),status=document.getElementById('remises-status');
      const items=Array.from(document.querySelectorAll('[data-remise-row]'));
      const totals=Array.from(document.querySelectorAll('[data-country-totals]'));
      const pct=__PCT__;
      const number=n=>n.toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2});
      const normalized=x=>String(x||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().trim();
      function filterRows(){
        const search=normalized(q.value),b=buyer.value,p=product.value,st=status.value;
        const country=new Map(),currency=new Map();
        let shown=0,pending=0,approved=0;
        for(const tr of items){
          const show=(!search||normalized(tr.dataset.search).includes(search))&&(!b||tr.dataset.buyer===b)
            &&(!p||tr.dataset.product===p)&&(!st||tr.dataset.status===st);
          tr.style.display=show?'':'none';
          if(!show)continue;
          shown++;
          const code=tr.dataset.market,cur=tr.dataset.currency,local=Number(tr.dataset.localGap)||0,
                value=Number(tr.dataset.madGap)||0,ok=tr.dataset.status==='APPROVED',waiting=tr.dataset.status==='PENDING';
          if(!country.has(code))country.set(code,{rows:0,local:0,pending:0,approved:0});
          const cell=country.get(code);
          if(ok)cell.approved+=value;
          if(waiting){
            cell.rows++;cell.local+=local;cell.pending+=value;
            currency.set(cur,(currency.get(cur)||0)+local);
            pending+=value;
          }
          if(ok)approved+=value;
        }
         document.getElementById('remises-visible-count').textContent=shown+' / '+items.length+' orders';
        document.getElementById('remises-empty').style.display=shown?'none':'';
        document.getElementById('remises-pending-mad').textContent=number(pending);
        document.getElementById('remises-projected-mad').textContent=number(pending*pct);
        document.getElementById('remises-approved-mad').textContent=number(approved);
        document.getElementById('remises-approved-deduction-mad').textContent=number(approved*pct);
        
        document.getElementById('remises-currency-totals').textContent=currency.size?
          'Pending local totals: '+Array.from(currency.entries()).sort((a,b)=>a[0].localeCompare(b[0]))
            .map(([k,v])=>number(v)+' '+k).join(' · '):'No pending local-currency totals for this filter';
        for(const tr of totals){
          const v=country.get(tr.dataset.countryTotals);
          tr.style.display=(v&&(v.rows>0||v.approved>0))?'':'none';
          if(!v)continue;
          tr.querySelector('[data-count]').textContent=v.rows;
          tr.querySelector('[data-local]').textContent=number(v.local);
          tr.querySelector('[data-pending]').textContent=number(v.pending)+' MAD';
          tr.querySelector('[data-projected]').textContent=number(v.pending*pct)+' MAD';
          tr.querySelector('[data-approved]').textContent=number(v.approved)+' MAD';
          tr.querySelector('[data-deduction]').textContent=number(v.approved*pct)+' MAD';
        }
      }
      const bulkForm=document.getElementById('remises-bulk-form');
      const selectedIds=document.getElementById('remises-selected-ids');
      const count=document.getElementById('remises-selected-count');
      const all=document.getElementById('remises-select-all');
      const checks=items.map(row=>row.querySelector('.remise-select'));
      const bulkButtons=Array.from(document.querySelectorAll('[data-remise-bulk]'));
      function refreshSelection(){
        const chosen=checks.filter(c=>c.checked);
        selectedIds.value=chosen.map(c=>c.value).join(',');
        count.textContent=chosen.length+' selected';
        bulkButtons.forEach(btn=>btn.disabled=!chosen.length);
        const visible=items.filter(row=>row.style.display!=='none').map(row=>row.querySelector('.remise-select'));
        all.checked=visible.length>0&&visible.every(c=>c.checked);
        all.indeterminate=visible.some(c=>c.checked)&&!all.checked;
        all.disabled=!visible.length;
      }
      checks.forEach(c=>c.addEventListener('change',refreshSelection));
      all.addEventListener('change',()=>{
        items.filter(row=>row.style.display!=='none')
          .forEach(row=>row.querySelector('.remise-select').checked=all.checked);
        refreshSelection();
      });
      document.getElementById('remises-unselect').addEventListener('click',()=>{
        checks.forEach(c=>c.checked=false);
        refreshSelection();
      });
      let submittedDecision='';
      bulkButtons.forEach(btn=>btn.addEventListener('click',()=>{submittedDecision=btn.value;}));
      bulkForm.addEventListener('submit',event=>{
        refreshSelection();
        const n=checks.filter(c=>c.checked).length;
        if(!n||!['APPROVED','REJECTED','PENDING'].includes(submittedDecision)||
           !confirm('Apply '+submittedDecision+' to '+n+' selected remise orders?')){
          event.preventDefault();
        }
      });
      [q,buyer,product,status].forEach(el=>el.addEventListener(el===q?'input':'change',()=>{filterRows();refreshSelection();}));
      document.getElementById('remises-clear').addEventListener('click',()=>{
        q.value='';buyer.value='';product.value='';status.value='';filterRows();refreshSelection();q.focus();
      });
      filterRows();
      refreshSelection();
    })();
    </script>""".replace('__PCT__',str(remise_pct))
    return page('Remises',body+filters+summary+bulk_toolbar+table+script,p)


def credit_history_page(pid):
    p=period(pid)
    ledger=credit_ledger(pid)
    outstanding=sum(r['current_credit'] for r in ledger)
    created=sum(r['total_created'] for r in ledger)
    repaid=sum(r['total_repaid'] for r in ledger)
    count=sum(1 for r in ledger if r['current_credit']>0.005)
    cards=[]
    for row in sorted(ledger,key=lambda r:(-r['current_credit'],r['buyer']['name'])):
        b=row['buyer']
        periods=[]
        for d in row['history']:
            if not (d['opening']>0.005 or d['new_credit']>0.005 or d['repaid']>0.005 or d['closing']>0.005):
                continue
            periods.append(f'''<tr><td>{esc(d['month'])}</td>
             <td class="num">{money(d['opening'])}</td><td class="num">{money(d['available'])}</td>
             <td class="num">{money(d['new_credit'])}</td><td class="num">{money(d['repaid'])}</td>
             <td class="num"><strong>{money(d['closing'])}</strong></td></tr>''')
        if not periods:continue
        cards.append(f'''<details class="panel" data-credit-buyer="{esc(b['name'])}" style="margin-bottom:12px">
          <summary style="cursor:pointer;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px">
            <div><strong>{esc(b['name'])}</strong><small style="display:block;color:var(--muted)">
              Total accumulated: {money(row['total_created'])} MAD · Repaid: {money(row['total_repaid'])} MAD</small></div>
            <span class="pill">{money(row['current_credit'])} MAD outstanding</span>
          </summary>
          <div class="table-wrap" style="margin-top:14px"><table><thead><tr>
            <th>Month</th><th class="num">Opening credit MAD</th><th class="num">Before carry MAD</th>
            <th class="num">New credit MAD</th><th class="num">Credit repaid MAD</th>
            <th class="num">Closing credit MAD</th></tr></thead>
            <tbody>{''.join(periods)}</tbody></table></div>
          <p class="muted" style="margin-top:12px">Credit repaid is the portion of the month's positive amount used to reduce existing debt.
          The remaining credit is carried into the next month automatically.</p></details>''')
    list_html=''.join(cards) or '<div class="panel"><p class="muted">No accumulated credit recorded up to this month.</p></div>'
    body=f'''<section class="hero"><div><span class="eyebrow">Cross-month financial control</span>
      <h1>Credit History</h1><p>Accumulated debt by media buyer, month by month.
      This is a read-only view of existing payout and carry-forward calculations.</p></div></section>
      <div class="kpis three" style="margin-bottom:18px">
        <div class="kpi coral"><span>Total outstanding credit</span><strong>{money(outstanding)} MAD</strong>
          <small>Across all media buyers</small></div>
        <div class="kpi amber"><span>Total newly accumulated</span><strong>{money(created)} MAD</strong>
          <small>Historical shortfalls</small></div>
        <div class="kpi green"><span>Credit recovered</span><strong>{money(repaid)} MAD</strong>
          <small>Paid down through later positive commissions</small></div></div>
      <div class="panel" style="margin-bottom:16px"><div class="panel-head">
        <h2>Media buyer credit balances</h2><span class="pill">{count} with outstanding credit</span></div>
        <label>Find media buyer<input id="credit-search" type="search" placeholder="Search by name..."
          autocomplete="off"></label>
        <p class="muted">Opening credit + new credit − recovered credit = closing balance.
        The amount before carry is the month's commission/bonus result after normal deductions but before applying older credit.
        Credits are never deducted twice.</p></div>{list_html}
      <script>(function(){{
         const input=document.getElementById('credit-search');
         const cards=Array.from(document.querySelectorAll('[data-credit-buyer]'));
         input.addEventListener('input',()=>{{
           const q=input.value.toLowerCase().trim();
           cards.forEach(x=>x.style.display=x.dataset.creditBuyer.toLowerCase().includes(q)?'':'none');
         }});
      }})();</script>'''
    return page('Credit History',body,p)

def opening_credits_page(pid,error='',form=None):
    """Manual credit from months before the platform, per media buyer."""
    p=period(pid);form=form or {}
    rows=opening_credits()
    c=db();buyers=c.execute('select id,name,status from buyers order by case status when "CURRENT" then 0 else 1 end,name').fetchall()
    periods=c.execute('select id,label from periods order by year,month,id').fetchall();c.close()
    first=periods[0]['id'] if periods else None
    sel_b=str(form.get('buyer_id',''));sel_p=str(form.get('apply_period_id',first or ''))
    b_opts='<option value="">Choisir un media buyer…</option>'+''.join(f'<option value="{b["id"]}" {"selected" if str(b["id"])==sel_b else ""}>{esc(b["name"])}{"" if b["status"]=="CURRENT" else " · "+esc(b["status"])}</option>' for b in buyers)
    p_opts=''.join(f'<option value="{x["id"]}" {"selected" if str(x["id"])==sel_p else ""}>{esc(x["label"])}{" · premier mois" if x["id"]==first else ""}</option>' for x in periods)
    total=sum(r['amount_mad'] for r in rows);people=len({r['buyer_id'] for r in rows})
    groups={}
    for r in rows:groups.setdefault(r['buyer_id'],[]).append(r)
    cards=[]
    for bid_,items in sorted(groups.items(),key=lambda kv:-sum(i['amount_mad'] for i in kv[1])):
        name=items[0]['buyer'];sub=sum(i['amount_mad'] for i in items)
        trs=''.join(f'''<tr><td><strong>{esc(i['source_month'])}</strong></td><td class="num"><strong>{money(i['amount_mad'])}</strong></td>
          <td><span class="bp-pill">{esc(i['apply_label'] or '—')}</span></td><td class="muted">{esc(i['note'] or '—')}</td><td class="muted">{esc((i['created_at'] or '')[:10])}</td>
          <td class="num"><form method="post" action="/opening-credits/delete/{pid}/{i['id']}" onsubmit="return confirm('Supprimer ce crédit historique ? Le cumulé sera recalculé.')"><button class="mb-btn danger">Supprimer</button></form></td></tr>''' for i in items)
        cards.append(f'''<div class="panel oc-card" data-oc-buyer="{esc(name)}"><div class="oc-card-head"><span class="bp-avatar sm tone-{avatar_tone(name)}">{esc(initials(name))}</span>
          <div><h3>{esc(name)}</h3><small>{len(items)} mois · appliqué au cumulé</small></div><div class="oc-total"><small>Total crédit</small><strong>{money(sub)} MAD</strong></div>
          <a class="mb-btn" href="/buyer/{pid}/{bid_}">Voir le buyer</a></div>
          <div class="table-wrap"><table><thead><tr><th>Mois (avant plateforme)</th><th class="num">Montant MAD</th><th>Ajouté au cumulé de</th><th>Note</th><th>Saisi le</th><th></th></tr></thead><tbody>{trs}</tbody></table></div></div>''')
    list_html=''.join(cards) or '<div class="panel oc-empty"><p class="muted">Aucun crédit historique saisi pour le moment.</p></div>'
    err=f'<div class="bp-alert">{ui_icon("alert",20)}<div><b>Crédit non enregistré</b><span>{esc(error)}</span></div></div>' if error else ''
    body=f'''<section class="hero"><div><span class="eyebrow">Crédits avant la plateforme</span><h1>Crédits historiques</h1>
      <p>Saisissez le crédit de chaque media buyer pour les mois calculés avant YOUSSEF.COM. Le montant est ajouté au <strong>payout cumulé</strong> du mois choisi
      puis reporté automatiquement sur les mois suivants. Le payout du mois et les mois déjà calculés ne sont pas recalculés.</p></div></section>
      {err}<div class="bp-stats oc-stats">
        <div class="bp-stat tone-amber"><span class="bp-stat-icon">{ui_icon('layers',18)}</span><div><span>Total crédits historiques</span><strong>MAD {money(total)}</strong><small>Ajouté aux cumulés</small></div></div>
        <div class="bp-stat tone-violet"><span class="bp-stat-icon">{ui_icon('users',18)}</span><div><span>Media buyers concernés</span><strong>{people}</strong><small>Avec au moins un crédit</small></div></div>
        <div class="bp-stat tone-blue"><span class="bp-stat-icon">{ui_icon('calendar',18)}</span><div><span>Mois saisis</span><strong>{len(rows)}</strong><small>Une ligne par buyer et par mois</small></div></div></div>
      <div class="panel oc-form-panel"><div class="bp-head"><div><span class="bp-eyebrow">Nouveau crédit</span><h2>Ajouter un crédit historique</h2></div><span class="bp-pill">Même buyer + même mois = correction</span></div>
        <form method="post" action="/opening-credits/{pid}" class="oc-form">
          <div class="field"><label>Media buyer</label><select name="buyer_id" required>{b_opts}</select></div>
          <div class="field"><label>Mois du crédit (avant plateforme)</label><input type="month" name="source_month" value="{esc(form.get('source_month',''))}" required></div>
          <div class="field"><label>Montant du crédit MAD</label><input name="amount" inputmode="decimal" placeholder="ex. 12 500" value="{esc(form.get('amount',''))}" required></div>
          <div class="field"><label>Ajouter au cumulé de</label><select name="apply_period_id" required>{p_opts}</select></div>
          <div class="field wide"><label>Note (optionnel)</label><input name="note" maxlength="300" placeholder="ex. Solde négatif repris du fichier Excel de mai" value="{esc(form.get('note',''))}"></div>
          <button class="btn">{ui_icon('plus',16)} Enregistrer le crédit</button></form></div>
      <div class="oc-search"><input id="oc-search" type="search" placeholder="Rechercher un media buyer…" autocomplete="off"></div>
      <div class="oc-list">{list_html}</div>
      <script>(function(){{var i=document.getElementById('oc-search');if(!i)return;var cards=[].slice.call(document.querySelectorAll('[data-oc-buyer]'));
        i.addEventListener('input',function(){{var q=i.value.toLowerCase().trim();cards.forEach(function(x){{x.style.display=x.dataset.ocBuyer.toLowerCase().indexOf(q)>-1?'':'none'}})}})}})();</script>'''
    return page('Crédits historiques',body,p)

def commission_rules_page(pid,product_id=None,error=''):
    p=period(pid);c=db()
    if product_id:
        prod=c.execute('select p.*,m.name market,m.code market_code from products p join markets m on m.id=p.market_id where p.id=?',(product_id,)).fetchone()
        if not prod:c.close();return page('Commission History','<div class="panel"><h2>Product not found</h2></div>',p)
        rules=c.execute('select * from commission_rules where product_id=? order by start_date desc',(product_id,)).fetchall();c.close()
        curr='MAD' if prod['market_code']=='MAROC' else 'USD'
        rows=''.join(f'''<tr><td><strong>{esc(r['start_date'])}</strong></td><td>{esc(r['end_date'] or 'Open / current')}</td><td class="num"><strong>{money(r['amount'])} {esc(r['currency'])}</strong></td><td>{esc(r['note'] or '—')}</td><td><form method="post" action="/commission-rules/delete/{pid}/{r['id']}" onsubmit="return confirm('Delete this commission period?')"><button class="btn danger-btn compact-btn" type="submit">Delete</button></form></td></tr>''' for r in rules)
        err=f'<div class="notice error-note">{esc(error)}</div>' if error else ''
        body=f'''<section class="hero"><div><span class="eyebrow">Effective-date engine</span><h1>{esc(prod['name'])}</h1><p>{esc(prod['market'])} · Commission currency: <strong>{curr}</strong>. Legacy date-based rules are retained for reference. Price-based offers take priority in v9.4.</p></div><div class="hero-badge"><span>Current periods</span><strong>{len(rules)}</strong><small>Historical rates preserved</small></div></section>{err}<div class="grid2 rules-layout"><div class="panel"><span class="eyebrow">Add change</span><h2>New commission period</h2><p class="muted">If you add a new start date, the previous open period is automatically closed the day before. Leave End Date empty to keep the new rate active until the next change.</p><form method="post" action="/commission-rules/{pid}/{product_id}"><div class="field"><label>Commission ({curr})</label><input name="amount" type="number" step="0.01" required></div><div class="formrow two"><div class="field"><label>Start date</label><input name="start_date" type="date" required></div><div class="field"><label>End date (optional)</label><input name="end_date" type="date"></div></div><div class="field"><label>Note</label><input name="note" placeholder="Example: New commission from 15 July"></div><button class="btn">+ Add commission period</button></form></div><div class="panel info-card"><span class="eyebrow">How calculation works</span><h2>Price offers decide the rate</h2><div class="rule-example"><span>01 Jul → 14 Jul</span><strong>Old commission</strong><span>15 Jul → current</span><strong>New commission</strong></div><p>The platform recalculates already imported deliveries immediately after you save a period. July remains historically correct even if the current commission changes later.</p></div></div><div class="panel"><div class="panel-head"><div><span class="eyebrow">Audit trail</span><h2>Commission history</h2></div><a class="text-link" href="/products/{pid}">← Back to products</a></div><div class="table-wrap"><table><thead><tr><th>Start</th><th>End</th><th class="num">Commission</th><th>Note</th><th></th></tr></thead><tbody>{rows}</tbody></table></div></div>'''
        return page('Commission History',body,p)
    rs=c.execute('''select p.id,p.name,m.name market,m.code market_code,count(cr.id) periods,max(cr.start_date) latest_start from products p join markets m on m.id=p.market_id left join commission_rules cr on cr.product_id=p.id group by p.id order by m.name,p.name''').fetchall();c.close()
    rows=''.join(f'''<tr><td>{esc(r['market'])}</td><td><strong>{esc(r['name'])}</strong></td><td class="num">{r['periods']}</td><td>{esc(r['latest_start'] or '—')}</td><td><a class="btn secondary compact-btn" href="/commission-rules/{pid}/{r['id']}">Open history</a></td></tr>''' for r in rs)
    body=f'''<section class="hero"><div><span class="eyebrow">Commission control</span><h1>Commission History</h1><p>Manage mid-month commission changes without splitting files or editing old orders manually.</p></div></section><div class="panel"><div class="panel-head"><div><span class="eyebrow">All products</span><h2>Effective-date coverage</h2></div><span class="pill">{len(rs)} products</span></div><div class="table-wrap"><table><thead><tr><th>Market</th><th>Product</th><th class="num">Periods</th><th>Latest start</th><th></th></tr></thead><tbody>{rows}</tbody></table></div></div>'''
    return page('Commission History',body,p)

def periods_page(pid):
    p=period(pid);ps=period_list();rows=[]
    for pr in ps:
        xs=period_summary(pr['id']);active=[x for x in xs if x['deliveries'] or x['spend_usd'] or x['adj']['usdt_sent'] or x['auto_credit']]
        neg=sum(1 for x in active if x['final']<0);carry=sum(x['carry_forward'] for x in active);total=sum(x['final'] for x in active);month_total=sum(x['month_final'] for x in active)
        rows.append(f'<tr><td><strong>{esc(pr["label"])}</strong><small>{esc(pr["status"])}</small></td><td class="num">{len(active)}</td><td class="num {"negative" if month_total<0 else "positive"}">{money(month_total)}</td><td class="num {"negative" if total<0 else "positive"}">{money(total)}</td><td class="num">{neg}</td><td class="num">{money(carry)}</td><td><a class="btn secondary compact-btn" href="/dashboard/{pr["id"]}">Open month</a></td></tr>')
    body=f'''<section class="hero"><div><span class="eyebrow">Period history</span><h1>Months</h1><p>Every month remains available. Negative payouts automatically become credit in the next month.</p></div><a class="btn" href="/new">+ New Month</a></section><div class="panel"><div class="table-wrap"><table><thead><tr><th>Period</th><th class="num">Active Buyers</th><th class="num">Payout Mois MAD</th><th class="num">Payout Cumulé MAD</th><th class="num">Negative Buyers</th><th class="num">Credit to Next Month MAD</th><th></th></tr></thead><tbody>{''.join(rows)}</tbody></table></div></div><div class="panel info-card"><span class="eyebrow">Automatic relation between months</span><h2>Credit carry-forward</h2><p>If a buyer closes a month at <strong>-1,200 MAD</strong>, the next month automatically starts with a <strong>1,200 MAD credit deduction</strong>. If the next month remains negative, the new negative balance is carried again. After 3 consecutive negative payout months, YOUSSEF.COM raises a team-leave alert.</p></div>'''
    return page('Months',body,p)


def viewer_periods_page(pid):
    p=period(pid);u=request_user();bid=u.get('buyer_id');rows=[]
    for pr in period_list():
        x=buyer_calc(pr['id'],bid);rows.append(f'''<tr><td><strong>{esc(pr['label'])}</strong></td><td class="num">{x['deliveries']:,}</td><td class="num">{money(x['gross'])}</td><td class="num {'negative' if x['month_final']<0 else 'positive'}"><strong>{money(x['month_final'])}</strong></td><td class="num {'negative' if x['final']<0 else 'positive'}"><strong>{money(x['final'])}</strong></td><td class="num">{money(x['carry_forward'])}</td><td><a class="btn secondary" href="/buyer/{pr['id']}/{bid}">Open</a></td></tr>''')
    body=f'''<section class="hero"><div><span class="eyebrow">My history</span><h1>Months</h1><p>Read-only access to your own commission history.</p></div></section><div class="viewer-banner">Your account can only view the media buyer linked to this login. Team and administration data are hidden.</div><div class="panel"><div class="table-wrap"><table><thead><tr><th>Period</th><th class="num">Deliveries</th><th class="num">Generated CMS MAD</th><th class="num">Final Payout Mois MAD</th><th class="num">Final Payout Cumulé MAD</th><th class="num">Credit Forward MAD</th><th></th></tr></thead><tbody>{''.join(rows)}</tbody></table></div></div>'''
    return page('My Months',body,p)

def users_page(pid,error='',notice=''):
    p=period(pid);c=db();users=c.execute('''select u.*,b.name buyer_name from users u left join buyers b on b.id=u.buyer_id order by case u.role when 'ADMIN' then 0 when 'MANAGER' then 1 else 2 end,u.name''').fetchall();buyers=c.execute('select id,name,status from buyers order by name').fetchall();c.close()
    buyer_opts='<option value="">Not linked</option>'+''.join(f'<option value="{b["id"]}">{esc(b["name"])} · {esc(b["status"])}</option>' for b in buyers)
    cards=[]
    current=request_user()
    for u in users:
        cls='admin' if u['role']=='ADMIN' else 'manager' if u['role']=='MANAGER' else 'viewer';status_cls='good' if u['status']=='ACTIVE' else 'former'
        self_acct=(u['id']==current.get('id'))
        cards.append(f'''<div class="user-card"><div class="user-card-head"><span class="avatar lg">{''.join(x[0] for x in u['name'].split()[:2]).upper()}</span><span class="pill {status_cls}">{esc(u['status'])}</span></div><h3>{esc(u['name'])}</h3><p>{esc(u['email'])}</p><span class="role-chip {cls}">{esc(role_label(u['role']))}</span><div class="user-meta"><span><small>Linked buyer</small><b>{esc(u['buyer_name'] or '—')}</b></span><span><small>Created</small><b>{esc((u['created_at'] or '')[:10] or '—')}</b></span></div><form method="post" action="/users/{pid}/update/{u['id']}"><div class="field"><label>Role</label><select name="role"><option value="ADMIN" {'selected' if u['role']=='ADMIN' else ''}>Admin</option><option value="MANAGER" {'selected' if u['role']=='MANAGER' else ''}>Manager</option><option value="MEDIA_BUYER_VIEWER" {'selected' if u['role']=='MEDIA_BUYER_VIEWER' else ''}>Media Buyer Viewer</option></select></div><div class="field"><label>Linked media buyer</label><select name="buyer_id"><option value="">Not linked</option>{''.join(f'<option value="{b["id"]}" {"selected" if u["buyer_id"]==b["id"] else ""}>{esc(b["name"])}</option>' for b in buyers)}</select></div><button class="btn secondary" type="submit">Save access</button></form><form method="post" action="/users/{pid}/reset/{u['id']}" class="user-actions"><input name="password" type="password" minlength="8" placeholder="New password (8+ chars)" required><button class="btn secondary">Reset</button></form>{'' if self_acct else f'<form method="post" action="/users/{pid}/status/{u["id"]}" class="user-actions"><input type="hidden" name="status" value="{"DISABLED" if u["status"]=="ACTIVE" else "ACTIVE"}"><span></span><button class="btn {"ghost-danger" if u["status"]=="ACTIVE" else "secondary"}">{"Disable" if u["status"]=="ACTIVE" else "Reactivate"}</button></form>'}</div>''')
    msg=(f'<div class="notice">{esc(error)}</div>' if error else '')+(f'<div class="viewer-banner">{esc(notice)}</div>' if notice else '')
    body=f'''<section class="hero"><div><span class="eyebrow">Security & access</span><h1>Users & Roles</h1><p>Create accounts, assign access levels, link viewer accounts to a media buyer, and disable access without deleting history.</p></div><span class="role-chip admin">Admin only</span></section>{msg}<div class="permission-grid"><div class="permission-card"><h3>Admin</h3><p>Full platform access including Users & Roles, imports, rules, calculations and team management.</p></div><div class="permission-card"><h3>Manager</h3><p>Operational access to months, imports, buyers, products, calculations and reviews. No user/security administration.</p></div><div class="permission-card"><h3>Media Buyer Viewer</h3><p>Read-only account linked to one media buyer. Can only open that buyer's own monthly performance and history.</p></div></div><div class="panel add-panel"><div><span class="eyebrow">New account</span><h2>Add user</h2><p class="muted">Viewer accounts must be linked to a media buyer.</p></div><form method="post" action="/users/{pid}" class="product-form"><input name="name" placeholder="Full name" required><input name="email" type="email" placeholder="Email" required><input name="password" type="password" minlength="8" placeholder="Password (8+ chars)" required><select name="role" required><option value="MANAGER">Manager</option><option value="MEDIA_BUYER_VIEWER">Media Buyer Viewer</option><option value="ADMIN">Admin</option></select><select name="buyer_id">{buyer_opts}</select><button class="btn">+ Create user</button></form></div><div class="user-card-grid">{''.join(cards)}</div>'''
    return page('Users & Roles',body,p)

def login(error=''):
    # Login shares the approved purple/light visual language and animated globe.
    globe='''<div class="mock-globe-wrap">
        <canvas class="mockup-globe" width="480" height="480" role="img" data-variant="night"
            aria-label="Globe animé illustrant les marchés internationaux"></canvas>
        <div class="mock-globe-callout"><span class="flag">🌍</span><div>
            <strong>Multi-market</strong><small>Commissions & livraisons</small>
            <small>Une seule plateforme</small></div></div></div>'''
    return f'''<!doctype html><html lang="fr"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <meta name="theme-color" content="#faf8ff"><title>Connexion · YOUSSEF.COM</title>
    {HEAD_ASSETS}
    <script>(function(){{const key='youssef-theme';let theme='light';
    try{{theme=localStorage.getItem(key)||'light'}}catch(e){{}}
    document.documentElement.dataset.theme=theme;
    window.toggleYoussefTheme=function(){{const t=document.documentElement.dataset.theme==='dark'?'light':'dark';
    document.documentElement.dataset.theme=t;try{{localStorage.setItem(key,t)}}catch(e){{}}
    document.querySelectorAll('.theme-label').forEach(x=>x.textContent=t==='dark'?'Light mode':'Dark mode')}}}})();</script>
    </head><body class="page-login">
    <div class="loginwrap">
      <div class="login-visual">{logo()}
        <div><span class="eyebrow">Commission intelligence · YOUSSEF.COM</span>
          <h1>Pilotez vos commissions avec précision.</h1>
          <p>Livraisons, media buyers, produits, upsells et paiements réunis dans un espace intelligent.</p>
          {globe}
          <div class="login-benefits"><span>✓ Données centralisées</span><span>✓ Multi-marchés</span><span>✓ Calculs transparents</span></div>
        </div>
      </div>
      <div class="login">
        <div class="mobile-logo">{logo('compact')}</div>
        <button type="button" class="theme-toggle" onclick="toggleYoussefTheme()" aria-label="Toggle dark and light mode">
            <span class="theme-icon">{ui_icon('moon',17,'moon-svg')}{ui_icon('sun',17,'sun-svg')}</span><span class="theme-label">Dark mode</span></button>
        <span class="eyebrow" style="margin-top:27px">Accès sécurisé · Espace privé</span>
        <h1>Bienvenue 👋</h1>
        <p class="muted">Connectez-vous à votre espace YOUSSEF.COM.</p>
        {f'<div class="notice" role="alert">{esc(error)}</div>' if error else ''}
        <form method="post" autocomplete="on">
            <div class="field"><label for="email">Adresse e-mail</label>
                <input id="email" name="email" type="email" autocomplete="username" placeholder="vous@entreprise.com" required></div>
            <div class="field"><label for="password">Mot de passe</label>
                <input id="password" name="password" type="password" autocomplete="current-password" placeholder="Votre mot de passe" required></div>
            <button class="btn" type="submit">Se connecter →</button>
        </form>
        <p class="login-foot">🔒 Accès réservé aux utilisateurs autorisés.</p>
      </div>
    </div></body></html>'''.encode()

class H(BaseHTTPRequestHandler):
    def accepts_gzip(self):
        return 'gzip' in (self.headers.get('Accept-Encoding') or '')
    def out(self,data,status=200,ctype='text/html; charset=utf-8',headers=None):
        if ctype.startswith('text/html') and len(data)>1400 and self.accepts_gzip():
            data=gzip.compress(data,5);headers={**(headers or {}),'Content-Encoding':'gzip','Vary':'Accept-Encoding'}
        self.send_response(status);self.send_header('Content-Type',ctype);self.send_header('Content-Length',str(len(data)));[self.send_header(k,v) for k,v in (headers or {}).items()];self.end_headers();self.wfile.write(data)
    def redirect(self,loc,headers=None): self.out(b'',302,'text/plain',{'Location':loc,**(headers or {})})
    def authed(self):
        return bool(self.user())
    def user(self):
        c=SimpleCookie(self.headers.get('Cookie'));s=c.get('sid')
        if not s or s.value not in SESS:return None
        sess=SESS.get(s.value) or {}
        conn=db();row=conn.execute('select id,email,name,role,buyer_id,status from users where id=?',(sess.get('id'),)).fetchone();conn.close()
        if not row or row['status']!='ACTIVE':
            SESS.pop(s.value,None);return None
        fresh=dict(row);SESS[s.value]=fresh;return fresh
    def set_request_user(self):
        REQUEST_USER.set(self.user() or {})
    def forbidden(self,msg='Access denied'):
        return self.out(f'<h1>{esc(msg)}</h1>'.encode(),403,'text/html; charset=utf-8')
    def form(self):
        n=int(self.headers.get('Content-Length','0'));return {k:v[-1] for k,v in parse_qs(self.rfile.read(n).decode()).items()}
    def do_GET(self):
        # GET pages only read data: memoize payout calculations for this request.
        with calc_cache_scope():
            return self._do_GET()
    def _do_GET(self):
        u=urlparse(self.path);path=u.path;query=parse_qs(u.query)
        if path in ASSETS:
            ctype,raw,packed=ASSETS[path];cache={'Cache-Control':'public, max-age=31536000, immutable','Vary':'Accept-Encoding'}
            if self.accepts_gzip():return self.out(packed,200,ctype,{**cache,'Content-Encoding':'gzip'})
            return self.out(raw,200,ctype,cache)
        if path.startswith('/static/'):
            f=(BASE/path.lstrip('/')).resolve()
            static_root=(BASE/'static').resolve()
            if static_root not in f.parents and f != static_root:
                return self.out(b'Not found',404,'text/plain')
            if not f.exists() or not f.is_file():
                return self.out(b'Not found',404,'text/plain')
            ctype={'css':'text/css; charset=utf-8','svg':'image/svg+xml','png':'image/png','jpg':'image/jpeg','jpeg':'image/jpeg','webp':'image/webp'}.get(f.suffix.lower().lstrip('.'),'application/octet-stream')
            return self.out(f.read_bytes(),200,ctype,{'Cache-Control':'public, max-age=300'})
        if path=='/login':return self.out(login())
        if path=='/logout':return self.redirect('/login',{'Set-Cookie':'sid=; Max-Age=0; Path=/'})
        if not self.authed():return self.redirect('/login')
        self.set_request_user()
        if path=='/':
            c=db();p=c.execute('select id from periods order by year desc,month desc limit 1').fetchone();c.close()
            if not p:return self.redirect('/new') if can_operate() else self.forbidden('No period available')
            if is_viewer():
                bid=request_user().get('buyer_id');return self.redirect(f'/buyer/{p["id"]}/{bid}') if bid else self.forbidden('Viewer account is not linked to a media buyer')
            return self.redirect(f'/dashboard/{p["id"]}')
        if path.startswith('/dashboard/'):
            pid=int(path.split('/')[-1])
            if is_viewer():
                bid=request_user().get('buyer_id');return self.redirect(f'/buyer/{pid}/{bid}') if bid else self.forbidden('Viewer account is not linked to a media buyer')
            return self.out(dashboard(pid))
        if path.startswith('/my-periods/'):
            if not is_viewer():return self.redirect(f'/periods/{int(path.split('/')[-1])}')
            return self.out(viewer_periods_page(int(path.split('/')[-1])))
        if path.startswith('/periods/'):
            if is_viewer():return self.redirect(f'/my-periods/{int(path.split('/')[-1])}')
            return self.out(periods_page(int(path.split('/')[-1])))
        if path.startswith('/users/'):
            if not is_admin():return self.forbidden('Admin access required')
            return self.out(users_page(int(path.split('/')[-1])))
        if path.startswith('/buyers/'):
            if is_viewer():return self.forbidden('Viewer accounts cannot access the team list')
            return self.out(buyers_page(int(path.split('/')[-1])))
        if path.startswith('/buyer/'):
            _,_,pid,bid=path.split('/');pid=int(pid);bid=int(bid)
            if is_viewer() and int(request_user().get('buyer_id') or 0)!=bid:return self.forbidden('You can only view your own media-buyer dashboard')
            return self.out(buyer_page(pid,bid))
        if is_viewer() and any(path.startswith(x) for x in ('/settings/','/adjustments/','/cities/','/african-upsells/','/review/','/imports/','/commission-rules/','/products/','/export/','/credits/')):return self.forbidden('Read-only viewer account')
        if path.startswith('/settings/'):return self.out(settings_page(int(path.split('/')[-1])))
        if path.startswith('/adjustments/'):return self.out(adjustments_page(int(path.split('/')[-1])))
        if path.startswith('/cities/'):return self.out(cities_page(int(path.split('/')[-1])))
        if path.startswith('/african-upsells/'):return self.out(african_upsells_page(int(path.split('/')[-1]),query.get('status',['PENDING'])[0]))
        if path.startswith('/orders/'):
            if is_viewer():return self.forbidden('Read-only viewer account')
            return self.out(orders_page(int(path.split('/')[-1]),query.get('q',[''])[0]))
        if path.startswith('/order/'):
            if is_viewer():return self.forbidden('Read-only viewer account')
            parts=path.strip('/').split('/')
            try:return self.out(order_detail_page(int(parts[1]),int(parts[2])))
            except ValueError as e:return self.out(page('Order not found',f'<div class="panel">{esc(e)}</div>'),404)
        if path.startswith('/review/'):return self.out(review_page(int(path.split('/')[-1])))
        if path.startswith('/imports/'):return self.out(imports_page(int(path.split('/')[-1])))
        if path.startswith('/commission-rules/'):
            parts=path.strip('/').split('/');pid=int(parts[1]);product_id=int(parts[2]) if len(parts)>2 else None;return self.out(commission_rules_page(pid,product_id))
        if path.startswith('/offers/'):return self.out(offers_page(int(path.split('/')[2]),int(path.split('/')[3])))
        if path.startswith('/credits/'):
            if is_viewer():return self.forbidden('Read-only viewer account')
            return self.out(credit_history_page(int(path.split('/')[-1])))
        if path.startswith(('/stock/','/stock-upload/','/stock-image/')):
            if not can_operate():return self.forbidden('Manager or Admin access required')
            last=path.split('/')[-1]
            if path.startswith('/stock-image/'):
                img=stock.image_file(last)
                return self.out(img[0],200,img[1],{'Cache-Control':'private, max-age=31536000, immutable','X-Content-Type-Options':'nosniff'}) if img else self.out(b'Not found',404,'text/plain')
            if not last.isdigit():return self.out(b'Not found',404,'text/plain')
            pid=int(last)
            if path.startswith('/stock/'):return self.out(page('Stock',stock_body(stock.current_stock(),pid,True),period(pid)))
            ok={int(x) for x in query.get('ok',[''])[0].split(',') if x.isdigit()}
            return self.out(page('Import stock',upload_body(stock.uploads(),pid,ok),period(pid)))
        if path.startswith('/opening-credits/'):
            if not can_operate():return self.forbidden('Manager or Admin access required')
            return self.out(opening_credits_page(int(path.split('/')[-1])))
        if path.startswith('/remises/'):return self.out(remises_page(int(path.split('/')[-1])))
        if path.startswith('/products/'):return self.out(products_page(int(path.split('/')[-1])))
        if path.startswith('/export/'):
            pid=int(path.split('/')[-1]);out=BASE/f'YOUSSEF_COM_Commission_{pid}.xlsx';export_summary(pid,out);return self.out(out.read_bytes(),200,'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',{'Content-Disposition':f'attachment; filename="{out.name}"'})
        if path=='/new':
            if not can_operate():return self.forbidden('Read-only viewer account')
            return self.out(page('New Month','''<section class="hero"><div><span class="eyebrow">New workspace</span><h1>Create commission month</h1><p>Start a clean monthly calculation period.</p></div></section><div class="panel narrow"><form method="post" action="/new"><div class="formrow two"><div class="field"><label>Year</label><input name="year" value="2026"></div><div class="field"><label>Month</label><input name="month" value="8"></div></div><button class="btn">Create month</button></form></div>'''))
        self.out(b'Not found',404,'text/plain')
    def do_POST(self):
        u=urlparse(self.path);path=u.path;query=parse_qs(u.query)
        if path=='/login':
            f=self.form()
            c=db();u=c.execute('select * from users where email=? and status="ACTIVE"',(f.get('email','').lower(),)).fetchone();c.close()
            if u and vp(f.get('password',''),u['password_hash']):
                c=db();c.execute('update users set last_login_at=? where id=?',(datetime.now().isoformat(timespec='seconds'),u['id']));c.commit();c.close()
                sid=secrets.token_urlsafe(24);SESS[sid]={'id':u['id'],'role':u['role'],'buyer_id':u['buyer_id'],'name':u['name'],'email':u['email']};return self.redirect('/',{'Set-Cookie':f'sid={sid}; HttpOnly; SameSite=Lax; Path=/; Max-Age=43200'})
            return self.out(login('Invalid email or password.'),401)
        if not self.authed():return self.redirect('/login')
        self.set_request_user()
        if path.startswith('/users/'):
            if not is_admin():return self.forbidden('Admin access required')
            parts=path.strip('/').split('/');pid=int(parts[1])
            if len(parts)==2:
                f=self.form();name=f.get('name','').strip();email=f.get('email','').strip().lower();password=f.get('password','');role=f.get('role','MANAGER');buyer_id=int(f['buyer_id']) if f.get('buyer_id') else None
                if role not in ('ADMIN','MANAGER','MEDIA_BUYER_VIEWER'):return self.out(users_page(pid,'Invalid role.'),400)
                if role=='MEDIA_BUYER_VIEWER' and not buyer_id:return self.out(users_page(pid,'Media Buyer Viewer must be linked to a media buyer.'),400)
                if len(password)<8:return self.out(users_page(pid,'Password must contain at least 8 characters.'),400)
                c=db()
                try:c.execute('insert into users(email,name,password_hash,role,buyer_id,status,created_at) values(?,?,?,?,?,?,?)',(email,name,hp(password),role,buyer_id,'ACTIVE',datetime.now().isoformat(timespec='seconds')));c.commit()
                except Exception as e:c.close();return self.out(users_page(pid,'Could not create user. The email may already exist.'),400)
                c.close();return self.redirect(f'/users/{pid}')
            action=parts[2] if len(parts)>2 else '';uid=int(parts[3]) if len(parts)>3 else 0;f=self.form();c=db();target=c.execute('select * from users where id=?',(uid,)).fetchone()
            if not target:c.close();return self.out(users_page(pid,'User not found.'),404)
            if action=='status':
                if uid==request_user().get('id'):c.close();return self.out(users_page(pid,'You cannot disable your own account.'),400)
                status=f.get('status','ACTIVE');status='ACTIVE' if status=='ACTIVE' else 'DISABLED';c.execute('update users set status=? where id=?',(status,uid));c.commit();c.close();return self.redirect(f'/users/{pid}')
            if action=='reset':
                password=f.get('password','');
                if len(password)<8:c.close();return self.out(users_page(pid,'Password must contain at least 8 characters.'),400)
                c.execute('update users set password_hash=? where id=?',(hp(password),uid));c.commit();c.close();return self.redirect(f'/users/{pid}')
            if action=='update':
                role=f.get('role');buyer_id=int(f['buyer_id']) if f.get('buyer_id') else None
                if role not in ('ADMIN','MANAGER','MEDIA_BUYER_VIEWER'):c.close();return self.out(users_page(pid,'Invalid role.'),400)
                if role=='MEDIA_BUYER_VIEWER' and not buyer_id:c.close();return self.out(users_page(pid,'Media Buyer Viewer must be linked to a media buyer.'),400)
                if uid==request_user().get('id') and role!='ADMIN':c.close();return self.out(users_page(pid,'You cannot remove your own Admin role.'),400)
                c.execute('update users set role=?,buyer_id=? where id=?',(role,buyer_id,uid));c.commit();c.close();return self.redirect(f'/users/{pid}')
            c.close();return self.redirect(f'/users/{pid}')
        if path=='/new':
            if not can_operate():return self.forbidden('Read-only viewer account')
            f=self.form()
            try:
                year=int(f.get('year',''))
                month=int(f.get('month',''))
                if year<2000 or year>2100 or month<1 or month>12:
                    raise ValueError('Year or month is out of range.')
                pid=ensure_period(year,month)
            except (ValueError,TypeError,KeyError) as e:
                return self.out(page('New Month',
                    '<section class="panel narrow"><h2>Invalid month</h2><p>Please enter a valid year (2000–2100) and month (1–12).</p><a class="btn" href="/new">Try again</a></section>'),400)
            return self.redirect(f'/dashboard/{pid}')
        if path.startswith('/order/'):
            if not can_operate():return self.forbidden('Read-only viewer account')
            parts=path.strip('/').split('/');pid=int(parts[1]);did=int(parts[2]);f=self.form()
            try:
                save_order_correction(pid,did,f.get('product_id'),f.get('quantity'),f.get('unit_price'),
                                      f.get('note'),request_user().get('id'))
                return self.redirect(f'/order/{pid}/{did}')
            except (ValueError,TypeError) as e:
                return self.out(order_detail_page(pid,did,str(e)),400)
        if path.startswith('/review/city/'):
            if not can_operate():return self.forbidden('Read-only viewer account')
            pid=int(path.split('/')[-1]);f=self.form()
            try:
                city=(f.get('city') or '').strip()
                if not city:
                    raise ValueError('City is required')
                c=db()
                try:
                    unresolved=c.execute('select count(*) n from deliveries where period_id=? and market_id is null and city=?',(pid,city)).fetchone()['n']
                finally:c.close()
                if not unresolved:
                    raise ValueError('This city has no unresolved orders in the selected month. Refresh Review Center.')
                add_city_mapping(city,f.get('market'))
                return self.out(review_page(pid,f"City {city} mapped successfully. Deliveries and product commissions synchronized; add any missing product offers below."))
            except (ValueError,TypeError) as e:
                return self.out(review_page(pid,str(e)),400)
        if path.startswith('/review/product-add/'):
            if not can_operate():return self.forbidden('Read-only viewer account')
            pid=int(path.split('/')[-1]);f=self.form()
            if f.get('approved')!='yes':
                return self.out(review_page(pid,'Confirm this is an official price offer before saving.'),400)
            try:
                result=add_missing_product_offer(pid,f.get('market_code'),f.get('product_name'),f.get('price'),f.get('commission'))
                return self.out(review_page(pid,f"Product offer saved. Automatically synchronized {result['changed']} delivery calculations across all months."))
            except (ValueError,TypeError) as e:return self.out(review_page(pid,str(e)),400)
        if path.startswith('/review/buyer/'):
            if not can_operate():return self.forbidden('Read-only viewer account')
            pid=int(path.split('/')[-1]);f=self.form()
            try:
                result=assign_buyer_alias(pid,f.get('raw'),int(f.get('buyer_id') or 0))
                sync=sync_review_center()
                return self.out(review_page(pid,f"Buyer linked: {result['deliveries']} deliveries, {result['spend']} spend rows. Auto-sync: {sync['changed']} deliveries recalculated across all months."))
            except (ValueError,TypeError) as e:return self.out(review_page(pid,str(e)),400)
        if path.startswith('/review/expedition/'):
            if not can_operate():return self.forbidden('Read-only viewer account')
            pid=int(path.split('/')[-1]);f=self.form()
            try:
                assign_delivery_country(pid,int(f.get('delivery_id') or 0),f.get('market_code'))
                sync=sync_review_center()
                return self.out(review_page(pid,f"Country saved. Auto-sync complete: {sync['changed']} delivery calculations updated."))
            except (ValueError,TypeError) as e:return self.out(review_page(pid,str(e)),400)
        if path.startswith('/review/sync/'):
            if not can_operate():return self.forbidden('Read-only viewer account')
            pid=int(path.split('/')[-1])
            try:
                sync=sync_review_center()
                return self.out(review_page(pid,f"Sync complete across all months: {sync['buyers_linked']} buyers linked, {sync['spend_linked']} spend rows linked, {sync['products_linked']} product links repaired, {sync['orders']} deliveries checked, {sync['changed']} calculations updated."))
            except Exception as e:return self.out(review_page(pid,'Sync failed: '+str(e)),500)

        if not can_operate():return self.forbidden('Read-only viewer account')
        if path.startswith('/upsells-rebuild/'):
            pid=int(path.split('/')[-1]);f=self.form();apply=f.get('action')=='apply'
            try:
                r=rebuild_period_upsells(pid,apply=apply)
                content=''.join(f'<tr><td>{esc(k.replace("_"," ").title())}</td><td><strong>{v:,.2f}</strong></td></tr>' if isinstance(v,float) else f'<tr><td>{esc(k.replace("_"," ").title())}</td><td><strong>{v:,}</strong></td></tr>' for k,v in r.items())
                body=f'<section class="hero"><div><h1>{"Upsell rebuild complete" if apply else "Upsell detection preview"}</h1><p>Period {esc(period(pid)["label"])} · {"Changes saved" if apply else "No delivery records changed"}</p></div></section><div class="panel"><div class="table-wrap"><table><tbody>{content}</tbody></table></div><p style="margin-top:18px"><a class="btn" href="/african-upsells/{pid}">Return to African Upsells</a></p></div>'
                return self.out(page('Upsell Rebuild',body,period(pid)))
            except (ValueError,TypeError) as e:return self.out(page('Upsell Rebuild Error',f'<div class="panel">{esc(e)}</div>',period(pid)),400)
        if path.startswith('/african-upsells/'):
            pid=int(path.split('/')[-1]);n=int(self.headers.get('Content-Length','0'));f=parse_qs(self.rfile.read(n).decode());single=f.get('single',[None])[0]
            if single and ':' in single:
                decision,did=single.split(':',1);set_african_upsell_decision(pid,[did],decision)
            else:
                set_african_upsell_decision(pid,f.get('selected',[]),f.get('decision',['PENDING'])[0])
            return self.redirect(f'/african-upsells/{pid}')
        if path.startswith('/cities/delete/'):
            parts=path.strip('/').split('/');pid=int(parts[2]);mapping_id=int(parts[3]);delete_city_mapping(mapping_id);return self.redirect(f'/cities/{pid}')
        if path.startswith('/cities/'):
            pid=int(path.split('/')[-1]);f=self.form()
            try:add_city_mapping(f.get('city'),f.get('market'))
            except ValueError as e:return self.out(cities_page(pid,str(e)),400)
            return self.redirect(f'/cities/{pid}')
        if path.startswith('/stock-upload/delete/'):
            parts=path.strip('/').split('/');stock.delete_upload(int(parts[3]));return self.redirect(f'/stock-upload/{int(parts[2])}')
        if path.startswith('/stock-upload/'):
            pid=int(path.split('/')[-1]);n=int(self.headers.get('Content-Length','0'));errors=[];ok=[]
            if n>stock.MAX_FILE*3:
                self.close_connection=True;return self.out(page('Import stock',upload_body(stock.uploads(),pid,(),[('Envoi','Fichiers trop lourds (15 Mo maximum par fichier).')]),period(pid)),413)
            head=f"Content-Type: {self.headers.get('Content-Type','')}\r\nMIME-Version: 1.0\r\n\r\n".encode()
            for part in BytesParser(policy=default).parsebytes(head+self.rfile.read(n)).iter_parts():
                name=part.get_filename()
                if not name:continue
                try:ok.append(stock.save_upload(name,part.get_payload(decode=True) or b'',request_user().get('name','')))
                except ValueError as e:errors.append((Path(name).name,str(e)))
            if not ok and not errors:errors=[('Envoi','Choisissez au moins un fichier Excel.')]
            if errors:return self.out(page('Import stock',upload_body(stock.uploads(),pid,ok,errors),period(pid)),400)
            return self.redirect(f"/stock-upload/{pid}?ok={','.join(map(str,ok))}")
        if path.startswith('/stock-image/'):
            n=int(self.headers.get('Content-Length','0'))
            if n>stock.MAX_IMAGE:self.close_connection=True;return self.out('Photo trop lourde (2 Mo maximum).'.encode(),413,'text/plain; charset=utf-8')
            try:return self.out(stock.save_image(path.split('/')[-1],self.rfile.read(n),request_user().get('name','')).encode(),200,'text/plain; charset=utf-8')
            except ValueError as e:return self.out(str(e).encode(),400,'text/plain; charset=utf-8')
        if path.startswith('/opening-credits/delete/'):
            parts=path.strip('/').split('/');pid=int(parts[2]);delete_opening_credit(int(parts[3]));return self.redirect(f'/opening-credits/{pid}')
        if path.startswith('/opening-credits/'):
            pid=int(path.split('/')[-1]);f=self.form()
            try:save_opening_credit(f.get('buyer_id'),f.get('source_month'),f.get('amount'),f.get('apply_period_id'),f.get('note',''),request_user().get('email',''))
            except (ValueError,TypeError) as e:return self.out(opening_credits_page(pid,str(e) if isinstance(e,ValueError) else 'Champs manquants.',f),400)
            return self.redirect(f'/opening-credits/{pid}')
        if path.startswith('/buyers/leave/'):
            parts=path.strip('/').split('/');pid=int(parts[2]);bid=int(parts[3]);f=self.form();set_buyer_team_status(bid,True,f.get('reason',''));return self.redirect(f'/buyers/{pid}')
        if path.startswith('/buyers/reactivate/'):
            parts=path.strip('/').split('/');pid=int(parts[2]);bid=int(parts[3]);set_buyer_team_status(bid,False);return self.redirect(f'/buyers/{pid}')
        if path.startswith('/buyers/'):
            pid=int(path.split('/')[-1]);f=self.form();aliases=[a.strip() for a in f.get('aliases','').split(',') if a.strip()];add_buyer(f.get('name'),f.get('status','CURRENT'),aliases);return self.redirect(f'/buyers/{pid}')
        if path.startswith('/commission-rules/delete/'):
            parts=path.strip('/').split('/');pid=int(parts[2]);rule_id=int(parts[3])
            try:delete_commission_rule(rule_id)
            except ValueError as e:return self.out(page('Commission History',f'<div class="panel"><h2>Cannot delete rule</h2><p>{esc(e)}</p><a class="btn" href="/commission-rules/{pid}">Back</a></div>',period(pid)),400)
            return self.redirect(f'/commission-rules/{pid}')
        if path.startswith('/commission-rules/'):
            parts=path.strip('/').split('/');pid=int(parts[1]);product_id=int(parts[2]);f=self.form()
            try:add_commission_rule(product_id,f.get('start_date'),f.get('amount'),f.get('end_date'),f.get('note',''))
            except ValueError as e:return self.out(commission_rules_page(pid,product_id,str(e)),400)
            return self.redirect(f'/commission-rules/{pid}/{product_id}')
        if path.startswith('/product-rate/'):
            parts=path.strip('/').split('/');pid=int(parts[1]);product_id=int(parts[2]);f=self.form()
            try:update_product_conversion(product_id,f.get('rate'))
            except ValueError:return self.out(b'Invalid rate',400,'text/plain')
            return self.redirect(f'/offers/{pid}/{product_id}')
        if path.startswith('/offers/'):
            parts=path.strip('/').split('/');pid=int(parts[1]);product_id=int(parts[2]);f=self.form()
            try:add_product_offer(product_id,f.get('price'),f.get('commission'),f.get('effective_date'),f.get('note'))
            except ValueError as e:return self.out(offers_page(pid,product_id,str(e)),400)
            return self.redirect(f'/offers/{pid}/{product_id}')
        if path.startswith('/remises/bulk/'):
            if not can_operate():return self.forbidden('Read-only viewer account')
            pid=int(path.split('/')[-1]);f=self.form()
            values=[v.strip() for v in (f.get('selected_ids') or '').split(',') if v.strip()]
            try:
                decide_remise(pid,values,f.get('decision'))
            except ValueError as e:
                return self.out(page('Remises Review',f'<div class="panel"><h2>Bulk action was not applied</h2><p>{esc(str(e))}</p><a class="btn" href="/remises/{pid}">Back to Remises</a></div>',period(pid)),400)
            return self.redirect(f'/remises/{pid}')
        if path.startswith('/remises/'):
            if not can_operate():return self.forbidden('Read-only viewer account')
            pid=int(path.split('/')[-1]);f=self.form()
            try:decide_remise(pid,[f.get('id')],f.get('decision'))
            except ValueError as e:return self.out(page('Remises Review',f'<div class="panel"><p>{esc(str(e))}</p></div>',period(pid)),400)
            return self.redirect(f'/remises/{pid}')
        if path.startswith('/currency-rates/'):
            pid=int(path.split('/')[-1]);save_currency_rates(self.form());return self.redirect(f'/products/{pid}')
        if path.startswith('/products-sync/'):
            pid=int(path.split('/')[-1])
            try:
                result=sync_all_product_deliveries()
            except Exception as e:
                return self.out(page('Sync error',f'<div class="panel"><h2>Synchronization failed</h2><p>{esc(e)}</p><a class="btn" href="/products/{pid}">Back to products</a></div>',period(pid)),500)
            labels=[('Products checked','products'),('Linked deliveries checked','orders'),
                    ('Deliveries updated','changed'),('Upsells cleared','upsells_cleared'),
                    ('Remises cleared','remises_cleared'),('Upsells detected','upsells_detected'),
                    ('Remises detected','remises_detected')]
            items=''.join(f'<tr><td>{label}</td><td class="num"><strong>{result[key]:,}</strong></td></tr>' for label,key in labels)
            body=f'<section class="hero"><div><span class="eyebrow">Products &amp; Offers</span><h1>Sync complete</h1><p>Linked imported deliveries have been recalculated across all months. Buyer dashboards and exports now reflect updated values.</p></div></section><div class="panel"><h2>Synchronization report</h2><div class="table-wrap"><table>{items}</table></div><p class="muted">Existing imports are preserved. Financial review decisions are retained when still applicable; superseded decisions are audited.</p><a class="btn" href="/products/{pid}">Back to Products</a> <a class="btn secondary" href="/dashboard/{pid}">View dashboard</a></div>'
            return self.out(page('Products Sync',body,period(pid)))
        if path.startswith('/product-edit/'):
            parts=path.strip('/').split('/');pid=int(parts[1]);product_id=int(parts[2]);f=self.form();edit_product_info(product_id,f.get('name'),f.get('price'),f.get('commission'));return self.redirect(f'/products/{pid}')
        if path.startswith('/products/'):
            pid=int(path.split('/')[-1]);f=self.form();code=f.get('market');c=db();ensure_currency_rates(c);cur=MARKET_CURRENCY.get(code,'USD');row=c.execute('select mad_rate from currency_rates where currency=?',(cur,)).fetchone();c.close();rate=row['mad_rate'] if row and row['mad_rate'] is not None else 0
            add_product(f.get('name'),code,f.get('commission'),f.get('price'),rate);return self.redirect(f'/products/{pid}')
        if path.startswith('/settings/'):
            pid=int(path.split('/')[-1]);f=self.form()
            try:
                result=save_monthly_settings(pid,f)
                delta=result['after_total']-result['before_total']
                notice=(f"Settings saved and calculations synchronized for {period(pid)['label']}. "
                        f"{result['buyers_checked']} media buyers verified; "
                        f"{result['buyers_updated']} payout totals changed. "
                        f"Total payout difference: {delta:+,.2f} MAD. "
                        "Dashboards, exports and cumulative credits use the new monthly rates.")
                return self.out(settings_page(pid,notice))
            except (ValueError,KeyError) as e:
                return self.out(settings_page(pid,'Settings not saved: '+str(e)),400)
        if path.startswith('/adjustments/'):
            pid=int(path.split('/')[-1]);save_adjustments(pid,self.form());return self.redirect(f'/adjustments/{pid}')
        if path.startswith('/import-delete/'):
            if not can_operate():return self.forbidden('Manager or Admin access required')
            parts=path.strip('/').split('/')
            if len(parts)!=3:return self.out(b'Invalid import action',400,'text/plain')
            try:
                pid=int(parts[1]);import_id=int(parts[2])
                f=self.form()
                result=remove_active_import(db,DB,pid,import_id,f.get('confirm_filename',''),request_user().get('id'))
            except (ValueError,RuntimeError,OSError) as e:
                return self.out(page('Suppression annulée',f'<div class="panel"><h2>Suppression annulée</h2><p>{esc(e)}</p><a class="btn secondary" href="/imports/{pid}">Retour aux imports</a></div>',period(pid)),400)
            return self.out(page('Fichier supprimé',f'<section class="hero"><div><h1>Import supprimé</h1><p>{esc(result["filename"])} : {result["rows"]:,} lignes actives supprimées.</p></div></section><div class="panel"><p>Une sauvegarde de sécurité a été créée. Les autres mois, les produits et les commissions de référence sont conservés.</p><p>Vous pouvez maintenant importer le fichier corrigé. Les tableaux de bord seront recalculés automatiquement.</p><a class="btn" href="/imports/{pid}">Réimporter le fichier corrigé</a></div>',period(pid)))
        if path.startswith('/month-reset/'):
            if not is_admin():return self.forbidden('Admin access required')
            pid=int(path.split('/')[-1]);f=self.form()
            if f.get('acknowledge')!='yes':
                return self.out(page('Reset not confirmed','<div class="panel"><h2>Confirmation required</h2><p>No data has been changed.</p></div>',period(pid)),400)
            try:
                result=reset_month_delivery_spend_data(pid,f.get('confirm_month'),request_user().get('id'))
            except (ValueError,RuntimeError,OSError) as e:
                return self.out(page('Reset cancelled',f'<div class="panel"><h2>No data was deleted</h2><p>{esc(e)}</p><a class="btn secondary" href="/imports/{pid}">Back to Import Center</a></div>',period(pid)),400)
            body=f"""<section class="hero"><div><span class="eyebrow">Month maintenance</span><h1>Month {esc(result['month'])} reset</h1><p>A database backup was created successfully before deleting this month\'s delivery and spend data.</p></div></section>
                <div class="panel"><h2>Ready for fresh imports</h2>
                <p>Removed: <strong>{result['deliveries']:,}</strong> deliveries, <strong>{result['spend']:,}</strong> spend rows, <strong>{result['remises']:,}</strong> remise reviews and <strong>{result['overrides']:,}</strong> Expedition overrides.</p>
                <p>Product prices, commissions, offers, buyer mappings, currency rates and all other months were preserved. This month\'s dashboards will recalculate when you import new files.</p>
                <a class="btn" href="/imports/{pid}">Upload corrected files</a></div>"""
            return self.out(page('Month Reset Complete',body,period(pid)))
        if path.startswith('/imports/'):
            pid=int(path.split('/')[-1]);n=int(self.headers.get('Content-Length','0'));raw=self.rfile.read(n);ctype=self.headers.get('Content-Type','');msg=BytesParser(policy=default).parsebytes((f'Content-Type: {ctype}\r\nMIME-Version: 1.0\r\n\r\n').encode()+raw);fields={};file_name=None;file_bytes=None
            for part in msg.iter_parts():
                name=part.get_param('name',header='content-disposition');fn=part.get_filename();payload=part.get_payload(decode=True) or b''
                if fn:file_name=Path(fn).name;file_bytes=payload
                elif name:fields[name]=payload.decode(errors='replace')
            if not file_name or file_bytes is None:return self.out(b'Missing upload',400,'text/plain')
            kind=fields.get('kind');market=fields.get('market');dest=UPLOADS/file_name;dest.write_bytes(file_bytes)
            if kind=='deliveries_maroc':import_deliveries(pid,dest,False)
            elif kind=='deliveries_global':import_deliveries(pid,dest,True)
            elif kind=='spend':import_spend(pid,dest,market)
            elif kind=='products':
                result=import_global_product_offers(dest)
                return self.out(page('Global products import',f'<section class="hero"><div><h1>Global products imported</h1><p>Markets were read from the Excel file. Existing offers were preserved.</p></div></section><div class="panel"><h2>Import summary</h2><p>New products: {result["products_added"]} · New offers: {result["offers_added"]} · Rows requiring review: {len(result["skipped"])}</p><p>Existing products and offers were not overwritten. No historical commission recalculation was performed.</p><a class="btn" href="/products/{pid}">View Products &amp; Offers</a> <a class="btn" href="/imports/{pid}">Back to imports</a></div>',period(pid)))
            return self.redirect(f'/imports/{pid}')
        self.out(b'Not found',404,'text/plain')

if __name__=='__main__':
    init_db();stock.ensure_schema();ensure_admin()
    if os.getenv('LIBAN_NOV_2026_PRODUCTS_V1', '').strip() == '1':
        from import_liban_nov_2026 import apply_liban_nov_2026
        try:
            liban_result = apply_liban_nov_2026(db, norm)
            print('LIBAN_NOV_2026_IMPORT_RESULT:', liban_result, flush=True)
            if liban_result.get('status') == 'imported':
                try:
                    sync_result = sync_review_center()
                    print('LIBAN_NOV_2026_REVIEW_SYNC:', sync_result, flush=True)
                except Exception as sync_error:
                    print('LIBAN_NOV_2026_REVIEW_SYNC_ERROR:', repr(sync_error), flush=True)
        except Exception as import_error:
            print('LIBAN_NOV_2026_IMPORT_ERROR:', repr(import_error), flush=True)
    if os.getenv('AFRICAN_OFFER_BATCH_V1', '').strip():
        from private_african_offers import apply_african_batch
        try:
            offer_batch_result=apply_african_batch(db,DB,norm,recalculate_offers)
            print('African offer batch:', offer_batch_result, flush=True)
        except Exception as e:
            print('African offer batch failed:', repr(e), flush=True)
    print(f'YOUSSEF.COM v9.4 Online running at http://{HOST}:{PORT}')
    ThreadingHTTPServer((HOST,PORT),H).serve_forever()
