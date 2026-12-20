"""Read-only dashboard layout matching the approved YOUSSEF.COM mockup.

All amounts and counts come from the existing production commission engine and
the selected period. Confirmation and growth rates are deliberately not
invented because the delivered-order database does not contain their source.
"""
from __future__ import annotations
import calendar
import json
from collections import defaultdict
from datetime import datetime
from app import *
from ui_assets import ui_icon, country_flag

def period(pid):
    """Read the requested period without importing server (avoids circular import)."""
    c=db()
    try:
        row=c.execute('select * from periods where id=?',(pid,)).fetchone()
        return dict(row) if row else None
    finally:
        c.close()


FLAGS={'MAROC':'🇲🇦','RDC':'🇨🇩','LEBANON':'🇱🇧','CAMEROUN':'🇨🇲','GABON':'🇬🇦','CONGO':'🇨🇬','MALI':'🇲🇱',
       'GUINEE':'🇬🇳','TOGO':'🇹🇬','BENIN':'🇧🇯','TCHAD':'🇹🇩','BURKINA_FASO':'🇧🇫','TUNISIA':'🇹🇳','UAE':'🇦🇪','ITALY':'🇮🇹'}
# Country centres (lon, lat) used to point the dashboard globe at each market.
COORDS={'MAROC':(-7.09,31.79),'RDC':(23.65,-2.88),'MALI':(-3.99,17.57),'GUINEE':(-10.94,10.44),
        'CONGO':(15.83,-0.23),'CAMEROUN':(12.35,7.37),'TOGO':(0.82,8.62),'BENIN':(2.32,9.31),
        'GABON':(11.61,-0.80),'TCHAD':(18.73,15.45),'BURKINA_FASO':(-1.56,12.24),'LEBANON':(35.86,33.85),
        'TUNISIA':(9.54,33.89),'UAE':(54.0,23.4),'ITALY':(12.57,41.87)}
COLORS=['#7a2bf4','#16a5ec','#10c77c','#ffb42a','#a8b0d7','#f46d99','#7053d4']
FR_NAMES={'MAROC':'Maroc','LEBANON':'Liban','CAMEROUN':'Cameroun','GUINEE':'Guinée','TUNISIA':'Tunisie','UAE':'Émirats arabes unis'}
FR_MONTHS=['janv.','févr.','mars','avr.','mai','juin','juil.','août','sept.','oct.','nov.','déc.']

def delivery_chart(counts,year,month,days,today=None):
    """Daily deliveries chart + headline KPIs for the month.

    Only days that can have data are plotted as values: in the running month
    the series stops at the last day with deliveries, so days still to come
    are drawn as empty slots instead of zeros (which would drag the 7-day
    average down). Returns (chart_html, kpis_html, note).
    """
    today=today or datetime.now().date()
    running=(year,month)>=(today.year,today.month)
    last=max(d for d in counts if counts[d]>0) if running else days
    series=[int(counts.get(d,0)) for d in range(1,last+1)]
    total=sum(series)
    avg=total/last if last else 0
    best_day=max(range(1,last+1),key=lambda d:(series[d-1],-d))
    best=series[best_day-1]
    # Trend: last 7 days with data vs the 7 days before.
    cur7=sum(series[-7:]);prev7=sum(series[-14:-7]) if last>=14 else 0
    trend=((cur7-prev7)/prev7*100) if prev7 else None
    projection=round(avg*days) if running and last<days else None
    mon=FR_MONTHS[month-1]
    def kpi(icon,label,value,sub,cls=''):
        return f'<div class="dchart-kpi {cls}"><span class="dchart-kpi-icon">{ui_icon(icon,15)}</span><div><small>{label}</small><strong>{value}</strong><em>{sub}</em></div></div>'
    if trend is None:trend_html=kpi('trending-up','Tendance 7 jours','—','Pas assez de jours','')
    else:
        arrow='▲' if trend>=0 else '▼'
        trend_html=kpi('trending-up','Tendance 7 jours',f'{arrow} {abs(trend):.1f}%',f'{cur7:,} vs {prev7:,} les 7 jours avant','up' if trend>=0 else 'down')
    last_kpi=(kpi('target','Projection fin de mois',f'{projection:,}',f'Au rythme actuel · {days-last} jours restants','proj') if projection is not None
              else kpi('calendar','Jours actifs',f'{sum(1 for v in series if v):,}',f'sur {days} jours du mois'))
    kpis=('<div class="dchart-kpis">'
          +kpi('truck','Total livré',f'{total:,}',f'Du 1 au {last} {mon}')
          +kpi('activity','Moyenne / jour',f'{avg:,.1f}',f'Sur {last} jours')
          +kpi('sparkles','Meilleur jour',f'{best:,}',f'{best_day} {mon}')
          +trend_html+last_kpi+'</div>')
    data=json.dumps({'year':year,'month':month,'days':days,'last':last,'counts':series,'mon':mon},separators=(',',':'))
    chart=(f'<div class="dchart" data-src="dchart-data"><svg class="dchart-svg" role="img" aria-label="Livraisons par jour, {total:,} au total"></svg>'
           f'<div class="dchart-tip" aria-hidden="true"></div></div>'
           f'<script type="application/json" id="dchart-data">{data}</script>'
           f'<div class="dchart-legend"><span class="lg-bar"><i></i>Livraisons / jour</span><span class="lg-line"><i></i>Moyenne mobile 7 jours</span>'
           f'<span class="lg-cumul"><i></i>Cumul</span>{"<span class=lg-proj><i></i>Projection</span>" if projection is not None else ""}</div>')
    note=f'{total:,} livraisons avec date renseignée · Moyenne mobile 7 jours'
    return chart,kpis,note

def market_name(m):return FR_NAMES.get(m.get('code'),m['market'])

def fmt(v):
    return f'{float(v or 0):,.2f}'

def parse_day(value, year, month):
    value=str(value or '').strip()
    if not value:return None
    for pattern in ('%Y-%m-%d','%Y-%m-%d %H:%M:%S','%Y-%m-%dT%H:%M:%S','%d/%m/%Y','%d-%m-%Y','%m/%d/%Y','%d.%m.%Y'):
        try:
            d=datetime.strptime(value[:19] if 'H' in pattern else value[:10],pattern)
            return d.day if (d.year==year and d.month==month) else None
        except (ValueError,TypeError):pass
    return None

def render_dashboard(pid,page_fn,user):
    p=period(pid)
    if not p:raise ValueError('Invalid period')
    buyers=period_summary(pid)
    active=[x for x in buyers if x['deliveries'] or x['spend_usd'] or x['adj']['usdt_sent'] or x['auto_credit'] or x['manual_credit']]
    gross=sum(float(x['gross']) for x in active)
    paid_upsells=sum(int(x['upsell_orders']) for x in active)
    afups=african_upsell_stats(pid)
    alerts=[]
    for x in active:
        streak,_=negative_streak(pid,x['buyer']['id'])
        if streak>=3 and x['buyer']['status']=='CURRENT':
            alerts.append((x['buyer']['name'],streak,x['final']))
    c=db()
    try:
        total_orders=c.execute('select count(*) from deliveries where period_id=?',(pid,)).fetchone()[0]
        active_products=c.execute('select count(distinct p.id) from products p join product_offers o on o.product_id=p.id').fetchone()[0]
        pending_remises=c.execute("select count(*) from remise_reviews where period_id=? and decision='PENDING'",(pid,)).fetchone()[0]
        markets=[dict(x) for x in c.execute('''select m.name market,m.code code,count(*) deliveries,
            coalesce(sum(d.base_commission_mad),0) native_mad,
            coalesce(sum(d.base_commission_usd),0) base_usd,
            coalesce(sum(d.upsell_mad),0) upsell_mad
            from deliveries d join markets m on m.id=d.market_id
            where d.period_id=? group by m.id,m.name,m.code
            order by deliveries desc,m.name''',(pid,)).fetchall()]
        date_rows=[dict(x) for x in c.execute('''select delivery_date,count(*) cnt
            from deliveries where period_id=? and delivery_date is not null
            and trim(delivery_date)!='' group by delivery_date''',(pid,)).fetchall()]
        settings=c.execute('select other_usd_mad from settings where period_id=?',(pid,)).fetchone()
    finally:c.close()
    rate=float(settings['other_usd_mad']) if settings else 9.40
    market_total=sum(int(m['deliveries']) for m in markets)
    market_max=max([int(m['deliveries']) for m in markets]+[1])
    for m in markets:
        m['gross_mad']=(float(m['native_mad']) if m['code']=='MAROC' else float(m['base_usd'])*rate)+float(m['upsell_mad'])
    market_display=markets[:4]
    if len(markets)>4:
        market_display=markets[:4]+[dict(code='OTHER',market='Autres marchés',deliveries=sum(m['deliveries'] for m in markets[4:]),
                                      gross_mad=sum(m['gross_mad'] for m in markets[4:]))]
    market_rows=''.join(
        f'<div class="mock-market-row" data-market="{esc(m["code"])}" id="market-{esc(m["code"])}" title="Voir sur le globe">'
        f'<span class="flag">{country_flag(m["code"],market_name(m))}</span><span class="name">{esc(market_name(m))}</span>'
        f'<span class="count">{m["deliveries"]:,}</span><span class="pct">{(m["deliveries"]/market_total*100) if market_total else 0:.1f}%</span>'
        f'<div class="track"><div class="fill" style="width:{m["deliveries"]/market_max*100:.1f}%"></div></div></div>'
        for m in market_display) if market_display else '<p class="mock-empty">Aucune livraison enregistrée pour ce mois.</p>'
    # The globe tours every market with deliveries (largest first), so the
    # callout starts on the same market the globe shows first.
    globe_markets=[dict(code=m['code'],name=market_name(m),deliveries=int(m['deliveries']),
                        share=f'{m["deliveries"]/market_total*100:.1f}%' if market_total else '0%',
                        lon=COORDS[m['code']][0],lat=COORDS[m['code']][1],
                        flag=country_flag(m['code'],market_name(m)))
                   for m in markets if m['code'] in COORDS and int(m['deliveries'])>0]
    globe_json=json.dumps(globe_markets,ensure_ascii=False).replace('</','<\\/')
    focus=next((m for m in markets if globe_markets and m['code']==globe_markets[0]['code']),
               next((m for m in markets if m['code']=='LEBANON'),markets[0] if markets else None))
    focus_flag=country_flag(focus['code'],market_name(focus)) if focus else ui_icon('globe',23)
    focus_name=esc(market_name(focus)) if focus else 'Marchés'
    focus_count=f'{focus["deliveries"]:,}' if focus else '0'
    focus_share=f'{focus["deliveries"]/market_total*100:.1f}%' if focus and market_total else '0%'
    globe=f'''<div class="mock-globe-wrap">
        <canvas class="mockup-globe" width="440" height="440" role="img" data-markets="globe-markets"
            aria-label="Globe animé avec l'Afrique, l'Europe et le Moyen-Orient et les connexions entre marchés"></canvas>
        <script type="application/json" id="globe-markets">{globe_json}</script>
        <div class="mock-globe-callout" aria-live="polite"><span class="flag" data-g="flag">{focus_flag}</span><div><strong data-g="name">{focus_name}</strong>
            <small data-g="count">{focus_count} livraisons</small><small data-g="share">{focus_share} du total</small></div></div>
        <div class="globe-dots"></div>
        <small class="mock-globe-note">Globe interactif animé · Données réelles</small></div>'''
    days=calendar.monthrange(int(p['year']),int(p['month']))[1]
    counts=defaultdict(int)
    for r in date_rows:
        d=parse_day(r['delivery_date'],int(p['year']),int(p['month']))
        if d:counts[d]+=int(r['cnt'])
    chart_kpis=''
    if counts:
        chart,chart_kpis,chart_note=delivery_chart(counts,int(p['year']),int(p['month']),days)
    else:
        chart='<div class="mock-empty">Dates de livraison non disponibles dans les fichiers importés.</div>'
        chart_note='Aucune série temporelle inventée.'
    ranked=sorted(active,key=lambda x:x['deliveries'],reverse=True)[:4]
    buyer_rows=''.join(f'''<tr>
        <td><a class="buyer-link" href="/buyer/{pid}/{x["buyer"]["id"]}"><span class="avatar">{esc("".join(w[0] for w in x["buyer"]["name"].split()[:2]).upper())}</span><strong>{esc(x["buyer"]["name"])}</strong></a></td>
        <td class="num">{x["deliveries"]:,}</td><td class="num">{fmt(x["gross"])}</td>
        <td class="num {"positive" if x["net_profit"]>=0 else "negative"}">{fmt(x["net_profit"])}</td>
        <td class="num {"positive" if x["month_final"]>=0 else "negative"}">{fmt(x["month_final"])}</td>
        <td class="num {"positive" if x["final"]>=0 else "negative"}">{fmt(x["final"])}</td></tr>''' for x in ranked)
    if not buyer_rows:buyer_rows='<tr><td colspan="6" class="mock-empty">Aucun media buyer actif pour ce mois.</td></tr>'
    market_comm=sorted([m for m in markets if m['gross_mad']>0],key=lambda x:x['gross_mad'],reverse=True)
    grand=sum(m['gross_mad'] for m in market_comm)
    comm_top=market_comm[:4]
    if len(market_comm)>4:comm_top=comm_top+[dict(market='Autres marchés',gross_mad=sum(m['gross_mad'] for m in market_comm[4:]))]
    current=0
    stops=[]
    legend=[]
    for i,m in enumerate(comm_top):
        share=m['gross_mad']/grand*100 if grand else 0
        color=COLORS[i%len(COLORS)]
        stops.append(f'{color} {current:.2f}% {current+share:.2f}%')
        current+=share
        legend.append(f'<div class="item"><i style="background:{color}"></i><span>{esc(m["market"])}</span><strong>{share:.1f}%</strong></div>')
    gradient='conic-gradient('+','.join(stops)+')' if stops else 'conic-gradient(#e6e2f3 0 100%)'
    alerts_html=('')
    if alerts:
        items=''.join(f'<div><span>{esc(n)} · {st} mois consécutifs négatifs</span><strong>MAD {fmt(v)}</strong></div>' for n,st,v in alerts)
        alerts_html=f'<details class="mock-alerts"><summary>⚠ {len(alerts)} alertes de payout négatif · Cliquez pour afficher les détails</summary><div class="alert-lines">{items}</div></details>'
    kpis=[
        ('purple','package','Produits actifs',f'{active_products:,}','Offres configurées','layers'),
        ('blue','truck','Livraisons total',f'{total_orders:,}','Toutes les commandes','truck'),
        ('green','check-circle','Commissions générées',f'{gross:,.0f} MAD','Base + upsells','trending-up'),
        ('orange','trending-up','Upsells payés',f'{paid_upsells:,}',f'{afups["pending"]:,} Afrique en attente','trending-up'),
        ('red','receipt','Remises à valider',f'{pending_remises:,}','Décisions en attente','receipt'),
    ]
    kpi_html=''.join(f'''<div class="mock-kpi {kind}"><div class="mock-kpi-top"><span class="mock-kpi-icon">{ui_icon(icon,21)}</span>
        <span class="mock-kpi-label">{esc(label)}</span></div><div class="mock-kpi-bottom"><strong>{esc(value)}</strong>
        <small class="note">{esc(note)}</small></div><div class="mock-kpi-deco">{ui_icon(deco,76)}</div></div>'''
        for kind,icon,label,value,note,deco in kpis)
    actions=[
        ('upload','Importer des données',f'/imports/{pid}'),
        ('refresh','Synchroniser les prix',f'/products/{pid}'),
        ('package','Gérer les produits',f'/products/{pid}'),
        ('target','Review Center',f'/review/{pid}'),
        ('receipt','Valider les remises',f'/remises/{pid}'),
        ('users','Gérer les media buyers',f'/buyers/{pid}'),
        ('file-text','Rapports & Export',f'/export/{pid}')
    ]
    action_html=''.join(f'<a class="mock-action" href="{href}"><span class="ico">{ui_icon(icon,18)}</span>{esc(label)}</a>' for icon,label,href in actions)
    body=f'''<div class="mock-dashboard">
      {alerts_html}
      <div class="mock-kpis">{kpi_html}</div>
      <div class="mock-grid">
        <section class="mock-panel" id="mock-market-panel"><div class="mock-panel-head"><h2>Performance par marché</h2></div>
            <div class="mock-market-layout"><div class="mock-market-list">{market_rows}</div>{globe}</div></section>
        <section class="mock-panel"><div class="mock-panel-head"><h2>{ui_icon('chart',17)} Répartition des commissions</h2></div>
            <div class="mock-donut-area"><div class="mock-donut" style="background:{gradient}">
              <div class="mock-donut-center"><strong>{grand:,.0f} MAD</strong><small>Total généré</small></div></div>
              <div class="mock-donut-legend">{''.join(legend) if legend else '<p class="mock-empty">Aucune commission</p>'}</div></div></section>
      </div>
      <section class="mock-panel dchart-panel"><div class="mock-panel-head"><h2>{ui_icon('activity',17)} Évolution des livraisons</h2>
            {'<div class="dchart-tabs" role="tablist" aria-label="Vue du graphique"><button type="button" role="tab" aria-selected="true" data-view="daily" class="on">Par jour</button><button type="button" role="tab" aria-selected="false" data-view="cumul">Cumul</button></div>' if counts else ''}</div>
            {chart_kpis}{chart}<p class="mock-chart-note">{esc(chart_note)} · Taux de confirmation non disponible.</p></section>
      <section class="mock-panel"><div class="mock-panel-head"><h2>{ui_icon('users',17)} Media Buyers – Top Performance</h2>
            <a href="/buyers/{pid}">Voir tout →</a></div>
            <div class="table-wrap"><table class="mock-buyers-table"><thead><tr><th>Media Buyer</th>
            <th class="num">Livraisons</th><th class="num">Commission MAD</th><th class="num">Net profit MAD</th>
            <th class="num">Payout mois MAD</th><th class="num">Payout cumulé MAD</th></tr></thead><tbody>{buyer_rows}</tbody></table></div></section>
      <section class="mock-panel"><div class="mock-panel-head"><h2>{ui_icon('sparkles',17)} Actions rapides</h2></div>
          <div class="mock-actions">{action_html}</div></section>
    </div>'''
    return page_fn('Dashboard',body,p)
