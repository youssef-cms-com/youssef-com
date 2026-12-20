from __future__ import annotations
import os,re,sqlite3,unicodedata,difflib,secrets,html,io
from contextlib import contextmanager
from contextvars import ContextVar
from pathlib import Path
from datetime import datetime, timedelta
from openpyxl import load_workbook, Workbook

BASE=Path(__file__).resolve().parent
DATA_DIR=Path(os.getenv('DATA_DIR', str(BASE))).resolve(); DATA_DIR.mkdir(parents=True,exist_ok=True)
DB=Path(os.getenv('DB_PATH', str(DATA_DIR/'youssef.db'))); UPLOADS=Path(os.getenv('UPLOAD_DIR', str(DATA_DIR/'uploads'))); UPLOADS.mkdir(parents=True,exist_ok=True)
CURRENT_BUYERS=['Abdessamad Ech-chkaf','Abdeilah Afferyad','Mohamed Boussous','Mohamed Amine Kihi','Ali El ouahidi','Hairoure Hatim','Mohammed Oujghi','Lahcen El Ouarrad','Bilal Asbaghi','Achraf Largo','Saad Azmi']
FORMER_BUYERS=['Amine Hammouga','Abdelkoddos Samih','Nacreddine Bahaoui','Wissal Fekhar','Ayoub Ait Salah']
BUYERS=CURRENT_BUYERS+FORMER_BUYERS
MARKETS=[('MAROC','Morocco','MOROCCO'),('RDC','RDC','AFRICA'),('MALI','Mali','AFRICA'),('GUINEE','Guinée','AFRICA'),('CONGO','Congo','AFRICA'),('CAMEROUN','Cameroon','AFRICA'),('TOGO','Togo','AFRICA'),('BENIN','Benin','AFRICA'),('GABON','Gabon','AFRICA'),('TCHAD','Tchad','AFRICA'),('BURKINA_FASO','Burkina Faso','AFRICA'),('LEBANON','Lebanon','ARABIC'),('TUNISIA','Tunisia','ARABIC')]
AFRICA_CODES={'RDC','MALI','GUINEE','CONGO','CAMEROUN','TOGO','BENIN','GABON','TCHAD','BURKINA_FASO'}
CITY_MAP={'kinshasa':'RDC','lubumbashi':'RDC','kolwezi':'RDC','bukavu':'RDC','goma':'RDC','bamako':'MALI','conakry':'GUINEE','coyah':'GUINEE','kankan':'GUINEE','brazzaville':'CONGO','pointe noire':'CONGO','pointe-noire':'CONGO','yaounde':'CAMEROUN','douala':'CAMEROUN','lome':'TOGO','cotonou':'BENIN','libreville':'GABON','n djamena':'TCHAD','ndjamena':'TCHAD','ouagadougou':'BURKINA_FASO','beirut':'LEBANON','tripoli':'LEBANON','tunis':'TUNISIA','ben arous':'TUNISIA','mahdia':'TUNISIA','nabeul':'TUNISIA','ariana':'TUNISIA'}
COUNTRY_TEXT={'morocco':'MAROC','maroc':'MAROC','rdc':'RDC','mali':'MALI','guinee':'GUINEE','guinea':'GUINEE','congo':'CONGO','cameroun':'CAMEROUN','cameroon':'CAMEROUN','togo':'TOGO','benin':'BENIN','gabon':'GABON','tchad':'TCHAD','burkina':'BURKINA_FASO','lebanon':'LEBANON','liban':'LEBANON','tunisie':'TUNISIA','tunisia':'TUNISIA'}

def norm(s):
    s=unicodedata.normalize('NFKD',str(s or '')).encode('ascii','ignore').decode().lower().strip()
    s=re.sub(r'codglobal|cod global','',s); s=re.sub(r'\b\d+\b$','',s); s=re.sub(r'[^a-z0-9]+',' ',s)
    return re.sub(r'\s+',' ',s).strip()

def esc(s): return html.escape(str(s if s is not None else ''))
def db():
    c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; c.execute('pragma foreign_keys=on'); return c

def init_db(reset=False):
    if reset and DB.exists(): DB.unlink()
    c=db(); c.executescript('''
    create table if not exists buyers(id integer primary key,name text unique,name_norm text unique,status text);
    create table if not exists aliases(id integer primary key,buyer_id integer,alias text,alias_norm text unique);
    create table if not exists markets(id integer primary key,code text unique,name text,grp text);
    create table if not exists city_mappings(id integer primary key,city text not null,city_norm text unique not null,market_id integer not null,created_at text,source text default 'MANUAL');
    create table if not exists products(id integer primary key,name text,name_norm text,market_id integer,commission_usd real default 0,commission_mad real default 0,price_local real,local_mad real,unique(name_norm,market_id));
    create table if not exists commission_rules(id integer primary key,product_id integer,start_date text not null,end_date text,amount real not null,currency text not null,note text,created_at text,unique(product_id,start_date));
    create table if not exists periods(id integer primary key,label text unique,year int,month int,status text default 'OPEN',created_at text);
    create table if not exists settings(period_id integer primary key,maroc_spend_mad real default 9.77,other_usd_mad real default 9.40,usdt_mad real default 9.77,upsell_maroc real default .20,upsell_africa real default .25,remise_pct real default .80);
    create table if not exists deliveries(id integer primary key,period_id int,source text,source_row int,order_id text,tracking_number text,delivery_date text,buyer_id int,buyer_raw text,market_id int,city text,product_id int,commission_rule_id int,product_raw text,product_norm text,price real,base_commission_usd real default 0,base_commission_mad real default 0,base_price_local real,local_mad real,upsell_candidate_mad real default 0,upsell_mad real default 0,upsell_decision text default 'NONE',upsell_decided_at text,status text);
    create table if not exists spend(id integer primary key,period_id int,market_id int,buyer_id int,buyer_raw text,spend_usd real,leads real,deliveries_source real,filename text,source_row int);
    create table if not exists adjustments(id integer primary key,period_id int,buyer_id int,usdt_sent real default 0,charges real default 0,test_spend real default 0,wallet_rest real default 0,remise_mad real default 0,credit_mad real default 0,note text,unique(period_id,buyer_id));
    create table if not exists imports(id integer primary key,period_id int,kind text,market_code text,filename text,rows_imported int,warnings int,created_at text);
    create table if not exists users(id integer primary key,email text unique not null,name text not null,password_hash text not null,role text not null default 'MEDIA_BUYER_VIEWER',buyer_id integer,status text not null default 'ACTIVE',created_at text,last_login_at text);
    ''')
    c.executescript("""create table if not exists product_offers(id integer primary key,product_id integer not null,price real not null,commission real not null,effective_date text,note text,created_at text,unique(product_id,price));
    create table if not exists remise_reviews(id integer primary key,delivery_id integer not null unique,period_id integer not null,buyer_id integer,product_id integer,reference_price real,delivered_price real,gap_local real,rate_mad real,gap_mad real,decision text default 'PENDING',decided_at text);""")
    c.execute('''create table if not exists delivery_market_overrides (
        id integer primary key, period_id integer not null, source text not null,
        tracking_key text not null, market_id integer not null, decided_at text,
        unique(period_id,source,tracking_key))''')
    c.executescript("""create table if not exists delivery_corrections(
        id integer primary key, period_id integer not null, source text not null,
        tracking_key text not null, product_id integer not null,
        quantity integer not null, unit_price real not null, total_price real not null,
        original_price real, original_product_raw text, note text not null,
        edited_by integer, updated_at text not null,
        unique(period_id,source,tracking_key));
    create table if not exists delivery_correction_audit(
        id integer primary key, period_id integer, source text, tracking_key text,
        delivery_id integer, old_product_id integer, new_product_id integer,
        old_quantity integer, new_quantity integer, old_price real, new_price real,
        note text, edited_by integer, changed_at text);""")
    # Lightweight migrations for users upgrading an existing YOUSSEF.COM database.
    cols={r['name'] for r in c.execute('pragma table_info(deliveries)')}
    for col,ctype in [('delivery_date','text'),('product_id','integer'),('commission_rule_id','integer'),('tracking_number','text'),('upsell_candidate_mad','real default 0'),('upsell_decision',"text default 'NONE'"),('upsell_decided_at','text'),('quantity','integer default 1'),('manual_corrected','integer default 0'),('manual_note','text')]:
        if col not in cols:c.execute(f'alter table deliveries add column {col} {ctype}')
    bcols={r['name'] for r in c.execute('pragma table_info(buyers)')}
    for col,ctype in [('left_at','text'),('leave_reason','text')]:
        if col not in bcols:c.execute(f'alter table buyers add column {col} {ctype}')
    for n in BUYERS:c.execute('insert or ignore into buyers(name,name_norm,status) values(?,?,?)',(n,norm(n),'CURRENT' if n in CURRENT_BUYERS else 'FORMER / JULY'))
    aliases={
    'Oujghi Mohamed 3':'Mohammed Oujghi','Oujghi Mohamed':'Mohammed Oujghi','Mohamed Oujghi 3':'Mohammed Oujghi','Mohammed oujghi':'Mohammed Oujghi',
    'Hatim Hairoure':'Hairoure Hatim','Hatim Hairour':'Hairoure Hatim','Hatim Hairour 2':'Hairoure Hatim','Hatim Hairour 3':'Hairoure Hatim','Hairour Hatim':'Hairoure Hatim','Hatim hairour':'Hairoure Hatim',
    'Abdeilah aferyad 2':'Abdeilah Afferyad','Abdeilah aferyad 3':'Abdeilah Afferyad','Abdeilah Aferyad 3':'Abdeilah Afferyad','Abdeilah Aferyad 4':'Abdeilah Afferyad','Abdeilah Aferyad 5':'Abdeilah Afferyad','Abdeilah Aferyad':'Abdeilah Afferyad','ABDEILAH AFERYAD':'Abdeilah Afferyad',
    'Mohamed boussous':'Mohamed Boussous','Mohamed Amine Kihi 2':'Mohamed Amine Kihi','Mohamed Amine kihi 2':'Mohamed Amine Kihi','Mohamed Amine kihi':'Mohamed Amine Kihi','Mohamed amine Kihi':'Mohamed Amine Kihi',
    'Ali el ouahidi':'Ali El ouahidi','Ali El ouahidi':'Ali El ouahidi','Ali el Ouahidi':'Ali El ouahidi','Lahcen el ouarrad 3':'Lahcen El Ouarrad','Lahcen el ouarrad':'Lahcen El Ouarrad',
    'Bilal asbaghi 2':'Bilal Asbaghi','Bilal Asbaghi':'Bilal Asbaghi','Achraf largo':'Achraf Largo','Saad azmi':'Saad Azmi',
    'Abdessamad Ech':'Abdessamad Ech-chkaf','Abdessamad Echchkaf':'Abdessamad Ech-chkaf','Abdessamad ech':'Abdessamad Ech-chkaf','Abdessamad Echchkaf 2':'Abdessamad Ech-chkaf','Abdessamad ech chkaf':'Abdessamad Ech-chkaf','Abdessamad ech-chkaf':'Abdessamad Ech-chkaf','Abdessamad Ech Chkaf':'Abdessamad Ech-chkaf','ABDESSAMAD ECH CHKAF':'Abdessamad Ech-chkaf',
    'Amine hammouga':'Amine Hammouga','Abdelkodoss samih':'Abdelkoddos Samih','Abdelkodoss Samih':'Abdelkoddos Samih','Nacreddine Bahaoui':'Nacreddine Bahaoui','Wissal Fekhar':'Wissal Fekhar','Ayoub ait salah':'Ayoub Ait Salah'}
    for a,n in aliases.items():
        b=c.execute('select id from buyers where name=?',(n,)).fetchone();
        if b:c.execute('insert or ignore into aliases(buyer_id,alias,alias_norm) values(?,?,?)',(b['id'],a,norm(a)))
    for code,name,g in MARKETS:c.execute('insert or ignore into markets(code,name,grp) values(?,?,?)',(code,name,g))
    for city,code in CITY_MAP.items():
        mid=market_id(c,code)
        if mid:c.execute('insert or ignore into city_mappings(city,city_norm,market_id,created_at,source) values(?,?,?,?,?)',(city,norm(city),mid,datetime.now().isoformat(timespec='seconds'),'BUILT-IN'))
    # Read-speed indexes only (no data change). Every payout calculation filters
    # deliveries/spend by period + buyer + market; without these each query
    # scans the whole table.
    c.executescript('''
    create index if not exists idx_deliveries_period_buyer_market on deliveries(period_id,buyer_id,market_id);
    create index if not exists idx_deliveries_period_market on deliveries(period_id,market_id);
    create index if not exists idx_spend_period_buyer_market on spend(period_id,buyer_id,market_id);
    create index if not exists idx_remise_reviews_period_buyer on remise_reviews(period_id,buyer_id,decision);
    create table if not exists opening_credits(id integer primary key,buyer_id int not null,source_month text not null,
        amount_mad real not null,apply_period_id int not null,note text default '',created_at text,created_by text,
        unique(buyer_id,source_month));
    create index if not exists idx_opening_credits_apply on opening_credits(apply_period_id,buyer_id);
    ''')
    c.commit(); c.close()

def market_id(c,code):
    r=c.execute('select id from markets where code=?',(code,)).fetchone(); return r['id'] if r else None

def market_from_country_text(s):
    n=norm(s)
    for k,v in COUNTRY_TEXT.items():
        if k in n:return v
    return None

def market_from_city(city,delivery_man='',c=None):
    n=norm(city); dm=norm(delivery_man); own=False
    if c is None:c=db();own=True
    r=c.execute('select m.code from city_mappings cm join markets m on m.id=cm.market_id where cm.city_norm=?',(n,)).fetchone() if n else None
    if own:c.close()
    if r:return r['code']
    if 'expedition' in n:
        return None  # Expedition must be classified per delivery, never by carrier
    return None

def add_city_mapping(city,code):
    city=str(city or '').strip();code=str(code or '').strip().upper()
    if not city:raise ValueError('City is required')
    c=db();mid=market_id(c,code)
    if not mid:c.close();raise ValueError('Country is not valid')
    c.execute('insert into city_mappings(city,city_norm,market_id,created_at,source) values(?,?,?,?,?) on conflict(city_norm) do update set city=excluded.city,market_id=excluded.market_id,source="MANUAL"',(city,norm(city),mid,datetime.now().isoformat(timespec='seconds'),'MANUAL'))
    c.commit();c.close();recalculate_city_deliveries(city);sync_review_center()

def delete_city_mapping(mapping_id):
    c=db();r=c.execute('select * from city_mappings where id=?',(mapping_id,)).fetchone()
    if not r:c.close();return
    city=r['city'];c.execute('delete from city_mappings where id=?',(mapping_id,));c.commit();c.close();recalculate_city_deliveries(city);sync_review_center()

def recalculate_city_deliveries(city):
    c=db();ncity=norm(city);rows=c.execute('select * from deliveries where source="GLOBAL"').fetchall();changed=0
    for d in rows:
        if norm(d['city'])!=ncity:continue
        code=market_from_city(d['city'],'',c);mid=market_id(c,code) if code else None
        bp=base_product_name(d['product_raw'] or '');prod=lookup_product(c,mid,bp) if mid else None
        product_id=rule_id=None;base_usd=base_mad=baseprice=localmad=candidate=paid=0.0;decision='NONE'
        parts=[x.strip() for x in str(d['status'] or '').split(',') if x.strip() and x.strip() not in ('OK','UNMAPPED COUNTRY','MISSING PRODUCT/RATE','MISSING COMMISSION PERIOD')]
        if not mid:parts.append('UNMAPPED COUNTRY')
        if prod:
            product_id=prod['id'];localmad=float(prod['local_mad'] or 0)
            offer,is_remise,multi,classification=classify_sale(c,product_id,d['product_raw'] or '',float(d['price'] or 0))
            baseprice=float(offer['price']) if offer else float(prod['price_local'] or 0)
            if offer:base_usd,base_mad=(0,float(offer['commission'])) if code=='MAROC' else (float(offer['commission']),0)
            else:parts.append('UNMATCHED OFFER PRICE')
            st=c.execute('select * from settings where period_id=?',(d['period_id'],)).fetchone()
            candidate=upsell_values(code,st,baseprice,float(d['price'] or 0),effective_price_rate(c,code,localmad),multi)
            if candidate>0 and code in AFRICA_CODES:
                old=(d['upsell_decision'] or '').upper();decision=old if old in ('APPROVED','REJECTED') else 'PENDING';paid=candidate if decision=='APPROVED' else 0.0
            elif candidate>0 and code=='MAROC':decision='AUTO';paid=candidate
        elif mid:parts.append('MISSING PRODUCT/RATE')
        status='OK' if not parts else ', '.join(dict.fromkeys(parts))
        c.execute('update deliveries set market_id=?,product_id=?,commission_rule_id=?,base_commission_usd=?,base_commission_mad=?,base_price_local=?,local_mad=?,upsell_candidate_mad=?,upsell_mad=?,upsell_decision=?,status=? where id=?',(mid,product_id,rule_id,base_usd,base_mad,baseprice,localmad,candidate,paid,decision,status,d['id']));changed+=1
    c.commit();c.close();return changed

def african_upsell_stats(period_id,buyer_id=None):
    c=db();params=[period_id];where='d.period_id=? and m.grp="AFRICA" and d.upsell_candidate_mad>0'
    if buyer_id is not None:where+=' and d.buyer_id=?';params.append(buyer_id)
    r=c.execute(f'''select count(*) detected,
        sum(case when d.upsell_decision='PENDING' then 1 else 0 end) pending,
        sum(case when d.upsell_decision='APPROVED' then 1 else 0 end) approved,
        sum(case when d.upsell_decision='REJECTED' then 1 else 0 end) rejected,
        coalesce(sum(d.upsell_candidate_mad),0) potential_mad,
        coalesce(sum(case when d.upsell_decision='APPROVED' then d.upsell_candidate_mad else 0 end),0) approved_mad
        from deliveries d join markets m on m.id=d.market_id where {where}''',params).fetchone();c.close()
    return {k:(float(r[k] or 0) if k in ('potential_mad','approved_mad') else int(r[k] or 0)) for k in r.keys()}

def african_upsell_rows(period_id,decision='ALL',buyer_id=None):
    c=db();params=[period_id];where='d.period_id=? and m.grp="AFRICA" and d.upsell_candidate_mad>0'
    if decision and decision!='ALL':where+=' and d.upsell_decision=?';params.append(decision)
    if buyer_id is not None:where+=' and d.buyer_id=?';params.append(buyer_id)
    rs=c.execute(f'''select d.id,d.tracking_number,d.delivery_date,d.city,d.product_raw,d.price,d.base_price_local,d.local_mad,d.upsell_candidate_mad,d.upsell_mad,d.upsell_decision,b.name buyer,m.name market,m.code market_code
        from deliveries d join markets m on m.id=d.market_id left join buyers b on b.id=d.buyer_id where {where}
        order by case d.upsell_decision when 'PENDING' then 0 when 'APPROVED' then 1 else 2 end,d.delivery_date desc,d.id desc''',params).fetchall();c.close();return [dict(r) for r in rs]

def set_african_upsell_decision(period_id,delivery_ids,decision):
    decision=str(decision or '').upper()
    if decision not in ('APPROVED','REJECTED','PENDING'):raise ValueError('Invalid upsell decision')
    ids=[]
    for x in delivery_ids:
        try:ids.append(int(x))
        except:pass
    if not ids:return 0
    c=db();n=0;now=datetime.now().isoformat(timespec='seconds')
    for did in ids:
        d=c.execute('''select d.*,m.grp from deliveries d join markets m on m.id=d.market_id where d.id=? and d.period_id=?''',(did,period_id)).fetchone()
        if not d or d['grp']!='AFRICA' or float(d['upsell_candidate_mad'] or 0)<=0:continue
        paid=float(d['upsell_candidate_mad'] or 0) if decision=='APPROVED' else 0.0
        c.execute('update deliveries set upsell_decision=?,upsell_mad=?,upsell_decided_at=? where id=?',(decision,paid,now if decision!='PENDING' else None,did));n+=1
    c.commit();c.close();return n

def city_mappings():
    c=db();rs=c.execute('select cm.*,m.code market_code,m.name market_name from city_mappings cm join markets m on m.id=cm.market_id order by m.name,cm.city').fetchall();c.close();return [dict(r) for r in rs]

def find_buyer(c,raw):
    n=norm(raw)
    if not n or n=='manual':return None
    r=c.execute('select buyer_id from aliases where alias_norm=?',(n,)).fetchone()
    if r:return r['buyer_id']
    r=c.execute('select id from buyers where name_norm=?',(n,)).fetchone()
    if r:return r['id']
    best=None; score=0
    for b in c.execute('select id,name_norm from buyers'):
        s=difflib.SequenceMatcher(None,n,b['name_norm']).ratio()
        if s>score:best,score=b['id'],s
    if score>=.76:
        c.execute('insert or ignore into aliases(buyer_id,alias,alias_norm) values(?,?,?)',(best,str(raw).strip(),n)); return best
    return None

def ensure_period(year,month):
    label=f'{year}-{month:02d}'; c=db()
    existing=c.execute('select id from periods where label=?',(label,)).fetchone()
    if existing:
        c.execute('insert or ignore into settings(period_id) values(?)',(existing['id'],));c.commit();c.close();return existing['id']
    c.execute('insert into periods(label,year,month,created_at) values(?,?,?,?)',(label,year,month,datetime.now().isoformat(timespec='seconds')))
    pid=c.execute('select id from periods where label=?',(label,)).fetchone()['id']
    prev=c.execute('select s.* from periods p join settings s on s.period_id=p.id where (p.year<? or (p.year=? and p.month<?)) order by p.year desc,p.month desc limit 1',(year,year,month)).fetchone()
    if prev:
        c.execute('insert into settings(period_id,maroc_spend_mad,other_usd_mad,usdt_mad,upsell_maroc,upsell_africa,remise_pct) values(?,?,?,?,?,?,?)',(pid,prev['maroc_spend_mad'],prev['other_usd_mad'],prev['usdt_mad'],prev['upsell_maroc'],prev['upsell_africa'],prev['remise_pct']))
    else:c.execute('insert into settings(period_id) values(?)',(pid,))
    c.commit();c.close();return pid




def save_monthly_settings(period_id, form):
    """Save period-specific conversion rules and verify live payout recalculation.

    USD commissions, spend, bonuses and USDT deductions are computed from
    settings by buyer_calc on each request, not persisted as MAD snapshots.
    Consequently no destructive re-import or product-offer sync is necessary.
    """
    import math
    fields=('maroc_spend_mad','other_usd_mad','usdt_mad',
            'upsell_maroc','upsell_africa','remise_pct')
    values={}
    for key in fields:
        try:
            value=float(str(form[key]).strip().replace(',', '.'))
        except (KeyError,ValueError,TypeError):
            raise ValueError('Invalid numeric value for '+key)
        if not math.isfinite(value):
            raise ValueError('Rates must be finite numbers')
        if key in ('maroc_spend_mad','other_usd_mad','usdt_mad'):
            if value<=0:raise ValueError('Exchange rates must be greater than zero')
        else:
            if not 0<=value<=100:raise ValueError('Percentages must be between 0 and 100')
            value/=100
        values[key]=value
    c=db()
    try:
        old=c.execute('select * from settings where period_id=?',(period_id,)).fetchone()
        if old is None:raise ValueError('Month not found')
        old=dict(old)
        buyers=[row['id'] for row in c.execute(
            """select buyer_id id from deliveries where period_id=? and buyer_id is not null
               union select buyer_id from spend where period_id=? and buyer_id is not null
               union select buyer_id from adjustments where period_id=? and buyer_id is not null""",
            (period_id,period_id,period_id)).fetchall()]
    finally:c.close()
    before={bid:buyer_calc(period_id,bid)['final'] for bid in buyers}
    c=db()
    try:
        c.execute('begin immediate')
        c.execute("""update settings set maroc_spend_mad=?,other_usd_mad=?,usdt_mad=?,
            upsell_maroc=?,upsell_africa=?,remise_pct=? where period_id=?""",
            tuple(values[k] for k in fields)+(period_id,))
        if c.execute('select changes()').fetchone()[0]!=1:
            raise ValueError('Month settings were not saved')
        c.commit()
    except Exception:
        c.rollback()
        raise
    finally:c.close()
    after={bid:buyer_calc(period_id,bid)['final'] for bid in buyers}
    return {'changed_fields':[key for key in fields if abs(old[key]-values[key])>0.00000001],
            'buyers_checked':len(buyers),
            'before_total':sum(before.values()),'after_total':sum(after.values()),
            'buyers_updated':sum(abs(after[bid]-before[bid])>.00001 for bid in buyers),
            'rates':values}


def month_reset_counts(period_id):
    """Preview scope of a month-only deliveries/spend reset."""
    c=db()
    try:
        if not c.execute('select 1 from periods where id=?',(period_id,)).fetchone():
            raise ValueError('Month not found')
        return {
            'deliveries':c.execute('select count(*) n from deliveries where period_id=?',(period_id,)).fetchone()['n'],
            'spend':c.execute('select count(*) n from spend where period_id=?',(period_id,)).fetchone()['n'],
            'remises':c.execute('select count(*) n from remise_reviews where period_id=?',(period_id,)).fetchone()['n'],
            'overrides':c.execute('select count(*) n from delivery_market_overrides where period_id=?',(period_id,)).fetchone()['n'],
            'imports':c.execute("""select count(*) n from imports where period_id=? and
                (kind like 'DELIVERIES%' or kind='SPEND')""",(period_id,)).fetchone()['n'],
        }
    finally:
        c.close()


def reset_month_delivery_spend_data(period_id,confirm_label,actor_id=None):
    """Back up SQLite and atomically clear only one month's import-derived records.

    Products, price offers, commission rules, currencies, buyer mappings,
    financial adjustments, rules, other periods and uploaded files are preserved.
    """
    import sqlite3
    p=Path(DB)
    c=db()
    backup=None
    try:
        row=c.execute('select label from periods where id=?',(period_id,)).fetchone()
        if not row:
            raise ValueError('Month not found')
        label=row['label']
        if str(confirm_label or '').strip()!=label:
            raise ValueError('Type the selected month exactly to confirm: '+label)
        counts=month_reset_counts(period_id)
        root=p.parent/'month_reset_backups'
        root.mkdir(parents=True,exist_ok=True)
        backup=root/('before_reset_'+label.replace('-','_')+'_'+
                     datetime.now().strftime('%Y%m%d_%H%M%S')+'_'+secrets.token_hex(4)+'.sqlite3')
        temporary=backup.with_suffix('.sqlite3.tmp')
        try:
            with sqlite3.connect(str(temporary)) as destination:
                c.backup(destination)
                check=destination.execute('pragma integrity_check').fetchone()[0]
                if check!='ok':
                    raise RuntimeError('Database backup integrity check failed: '+str(check))
            if not temporary.exists() or temporary.stat().st_size==0:
                raise RuntimeError('Database backup is empty')
            temporary.replace(backup)
        except Exception:
            temporary.unlink(missing_ok=True)
            raise
        c.execute('begin immediate')
        try:
            c.execute("""create table if not exists month_reset_audit(
                id integer primary key,period_id integer not null,period_label text not null,
                actor_id integer,backup_path text not null,deliveries_deleted integer,
                spend_deleted integer,remise_reviews_deleted integer,overrides_deleted integer,
                import_records_deleted integer,created_at text not null)""")
            # Delete children first; all changes roll back on any failure.
            c.execute('delete from remise_reviews where period_id=?',(period_id,))
            c.execute("""delete from offer_recalc_audit where period_id=?""",(period_id,)) if c.execute(
                "select 1 from sqlite_master where type='table' and name='offer_recalc_audit'").fetchone() else None
            c.execute('delete from delivery_market_overrides where period_id=?',(period_id,))
            c.execute('delete from delivery_corrections where period_id=?',(period_id,))
            c.execute('delete from deliveries where period_id=?',(period_id,))
            c.execute('delete from spend where period_id=?',(period_id,))
            c.execute("""delete from imports where period_id=? and
                       (kind like 'DELIVERIES%' or kind='SPEND')""",(period_id,))
            c.execute("""insert into month_reset_audit(
                period_id,period_label,actor_id,backup_path,deliveries_deleted,
                spend_deleted,remise_reviews_deleted,overrides_deleted,
                import_records_deleted,created_at) values(?,?,?,?,?,?,?,?,?,?)""",
                (period_id,label,actor_id,str(backup),counts['deliveries'],
                 counts['spend'],counts['remises'],counts['overrides'],counts['imports'],
                 datetime.now().isoformat(timespec='seconds')))
            c.commit()
        except Exception:
            c.rollback()
            raise
        return {'month':label,'backup_created':True,**counts}
    finally:
        c.close()


def previous_period_id(period_id):
    c=db();p=c.execute('select year,month from periods where id=?',(period_id,)).fetchone()
    if not p:c.close();return None
    r=c.execute('select id from periods where (year<? or (year=? and month<?)) order by year desc,month desc limit 1',(p['year'],p['year'],p['month'])).fetchone();c.close()
    return r['id'] if r else None


def period_list():
    c=db();rs=c.execute('select * from periods order by year desc,month desc').fetchall();c.close();return [dict(r) for r in rs]


def import_global_product_offers(path):
    """Non-destructive all-market workbook import; never overwrite existing offers or history."""
    wb=load_workbook(path,read_only=True,data_only=True); ws=wb.active
    c=db(); added=0; offers_added=0; skipped=[]; touched=set()
    try:
        for line,row in enumerate(ws.iter_rows(min_row=2,values_only=True),2):
            if not row or not any(x is not None for x in row):continue
            if len(row)<4:skipped.append((line,'Missing columns'));continue
            name,country,comm,price=row[:4]
            rate=row[4] if len(row)>4 else None
            if not name or not country:skipped.append((line,'Missing product/market'));continue
            code=market_from_country_text(str(country))
            if not code:skipped.append((line,'Unknown market: '+str(country)));continue
            try:
                comm=float(comm);price=float(price);rate=float(rate or 0)
                if comm<0 or price<=0 or rate<0:raise ValueError()
            except (TypeError,ValueError):skipped.append((line,'Invalid price, commission or rate'));continue
            mid=market_id(c,code); n=norm(str(name).strip())
            existing=c.execute('select id from products where name_norm=? and market_id=?',(n,mid)).fetchone()
            if existing: product_id=existing['id']
            else:
                cu,cm=(0,comm) if code=='MAROC' else (comm,0)
                c.execute('insert into products(name,name_norm,market_id,commission_usd,commission_mad,price_local,local_mad) values(?,?,?,?,?,?,?)',(str(name).strip(),n,mid,cu,cm,price,rate))
                product_id=c.execute('select last_insert_rowid() id').fetchone()['id'];added+=1
                currency='MAD' if code=='MAROC' else 'USD'
                c.execute('insert into commission_rules(product_id,start_date,end_date,amount,currency,note,created_at) values(?,?,?,?,?,?,?)',(product_id,'1900-01-01',None,comm,currency,'Initial global workbook import',datetime.now().isoformat(timespec='seconds')))
            before=c.total_changes
            c.execute('insert or ignore into product_offers(product_id,price,commission,created_at) values(?,?,?,?)',(product_id,price,comm,datetime.now().isoformat(timespec='seconds')))
            if c.total_changes>before:offers_added+=1;touched.add(product_id)
        c.commit()
    except Exception:
        c.rollback();raise
    finally:c.close()
    return {'products_added':added,'offers_added':offers_added,'skipped':skipped,'affected_products':len(touched)}

def seed_products(path):
    """Import product master. Morocco commission values are native MAD; all other markets remain USD."""
    wb=load_workbook(path,read_only=True,data_only=True); ws=wb.active; c=db(); n=0
    for r in ws.iter_rows(min_row=2,values_only=True):
        prod,country,comm,price,rate=r[:5]
        if not prod or not country:continue
        code=market_from_country_text(country)
        if not code:continue
        mid=market_id(c,code); pn=norm(str(prod).strip())
        try:comm=float(comm or 0); price=float(price or 0); rate=float(rate or 0)
        except:continue
        comm_usd=0.0 if code=='MAROC' else comm; comm_mad=comm if code=='MAROC' else 0.0
        c.execute('insert into products(name,name_norm,market_id,commission_usd,commission_mad,price_local,local_mad) values(?,?,?,?,?,?,?) on conflict(name_norm,market_id) do update set commission_usd=excluded.commission_usd,commission_mad=excluded.commission_mad,price_local=excluded.price_local,local_mad=excluded.local_mad,name=excluded.name',(str(prod).strip(),pn,mid,comm_usd,comm_mad,price,rate))
        product_id=c.execute('select id from products where name_norm=? and market_id=?',(pn,mid)).fetchone()['id']
        rules=c.execute('select * from commission_rules where product_id=? order by start_date',(product_id,)).fetchall()
        currency='MAD' if code=='MAROC' else 'USD'
        if not rules:
            c.execute('insert into commission_rules(product_id,start_date,end_date,amount,currency,note,created_at) values(?,?,?,?,?,?,?)',(product_id,'1900-01-01',None,comm,currency,'Initial product master rate',datetime.now().isoformat(timespec='seconds')))
        elif len(rules)==1 and rules[0]['start_date']=='1900-01-01' and rules[0]['end_date'] is None:
            c.execute('update commission_rules set amount=?,currency=? where id=?',(comm,currency,rules[0]['id']))
        c.execute('insert or ignore into product_offers(product_id,price,commission,created_at) values(?,?,?,?)',(product_id,price,comm,datetime.now().isoformat(timespec='seconds')))
        n+=1
    c.commit();c.close();return n

def parse_product_lines(raw):
    lines=[x.strip() for x in str(raw or '').splitlines() if x.strip()]
    return [x for x in lines if not x.lower().startswith('-default at')]

def base_product_name(raw):
    ps=parse_product_lines(raw); return ps[0] if ps else ''

def lookup_product(c,mid,raw_name):
    n=norm(raw_name); r=c.execute('select * from products where market_id=? and name_norm=?',(mid,n)).fetchone()
    if r:return r
    # For single-line pack/x2 orders, use the single product as the base item if available.
    stripped=re.sub(r'\s+x\s*\d+\s*$','',str(raw_name),flags=re.I); sn=norm(stripped)
    if sn!=n:
        r=c.execute('select * from products where market_id=? and name_norm=?',(mid,sn)).fetchone()
        if r:return r
    return None

def parse_delivery_date(value):
    if isinstance(value,datetime):return value.date().isoformat()
    txt=str(value or '').strip()
    if not txt:return None
    try:return datetime.fromisoformat(txt.replace('Z','+00:00')).date().isoformat()
    except:pass
    for fmt in ('%Y-%m-%d','%d/%m/%Y','%m/%d/%Y'):
        try:return datetime.strptime(txt[:10],fmt).date().isoformat()
        except:pass
    return None

def commission_rule_for(c,product_id,delivery_date):
    if not product_id or not delivery_date:return None
    return c.execute('''select * from commission_rules where product_id=? and start_date<=? and (end_date is null or end_date>=?) order by start_date desc limit 1''',(product_id,delivery_date,delivery_date)).fetchone()

def apply_rule_amount(code,rule):
    if not rule:return 0.0,0.0
    amount=float(rule['amount'] or 0)
    return (0.0,amount) if code=='MAROC' else (amount,0.0)

def recalculate_product_deliveries(product_id):
    c0=db();has_offers=c0.execute('select count(*) n from product_offers where product_id=?',(product_id,)).fetchone()['n'];c0.close()
    if has_offers:return recalculate_offers(product_id)
    c=db(); prod=c.execute('select p.*,m.code market_code from products p join markets m on m.id=p.market_id where p.id=?',(product_id,)).fetchone()
    if not prod:c.close();return 0
    changed=0
    for d in c.execute('select id,delivery_date,status from deliveries where product_id=?',(product_id,)).fetchall():
        rule=commission_rule_for(c,product_id,d['delivery_date']); usd,mad=apply_rule_amount(prod['market_code'],rule)
        parts=[x.strip() for x in str(d['status'] or '').split(',') if x.strip() and x.strip() not in ('OK','MISSING COMMISSION PERIOD')]
        if not rule:parts.append('MISSING COMMISSION PERIOD')
        status='OK' if not parts else ', '.join(parts)
        c.execute('update deliveries set base_commission_usd=?,base_commission_mad=?,commission_rule_id=?,status=? where id=?',(usd,mad,rule['id'] if rule else None,status,d['id']));changed+=1
    c.commit();c.close();return changed

def add_commission_rule(product_id,start_date,amount,end_date=None,note=''):
    start=parse_delivery_date(start_date); end=parse_delivery_date(end_date) if end_date else None
    if not start:raise ValueError('A valid start date is required')
    if end and end<start:raise ValueError('End date cannot be before start date')
    c=db(); prod=c.execute('select p.*,m.code market_code from products p join markets m on m.id=p.market_id where p.id=?',(product_id,)).fetchone()
    if not prod:c.close();raise ValueError('Product not found')
    currency='MAD' if prod['market_code']=='MAROC' else 'USD'; amount=float(amount or 0)
    next_rule=c.execute('select * from commission_rules where product_id=? and start_date>? order by start_date limit 1',(product_id,start)).fetchone()
    if next_rule:
        max_end=(datetime.fromisoformat(next_rule['start_date']).date()-timedelta(days=1)).isoformat()
        if end is None:end=max_end
        elif end>max_end:c.close();raise ValueError(f'End date overlaps the next commission period starting {next_rule["start_date"]}')
    existing=c.execute('select * from commission_rules where product_id=? and start_date=?',(product_id,start)).fetchone()
    if existing:
        c.execute('update commission_rules set end_date=?,amount=?,currency=?,note=? where id=?',(end,amount,currency,note,existing['id']))
    else:
        prev=c.execute('select * from commission_rules where product_id=? and start_date<? order by start_date desc limit 1',(product_id,start)).fetchone()
        if prev and (prev['end_date'] is None or prev['end_date']>=start):
            prev_end=(datetime.fromisoformat(start).date()-timedelta(days=1)).isoformat()
            c.execute('update commission_rules set end_date=? where id=?',(prev_end,prev['id']))
        c.execute('insert into commission_rules(product_id,start_date,end_date,amount,currency,note,created_at) values(?,?,?,?,?,?,?)',(product_id,start,end,amount,currency,note,datetime.now().isoformat(timespec='seconds')))
    # Keep the product master showing the latest effective commission for convenience.
    latest=c.execute('select amount,currency from commission_rules where product_id=? order by start_date desc limit 1',(product_id,)).fetchone()
    if latest:
        if latest['currency']=='MAD':c.execute('update products set commission_mad=?,commission_usd=0 where id=?',(latest['amount'],product_id))
        else:c.execute('update products set commission_usd=?,commission_mad=0 where id=?',(latest['amount'],product_id))
    c.commit();c.close();recalculate_product_deliveries(product_id)

def delete_commission_rule(rule_id):
    c=db(); r=c.execute('select * from commission_rules where id=?',(rule_id,)).fetchone()
    if not r:c.close();return
    pid=r['product_id']; count=c.execute('select count(*) cnt from commission_rules where product_id=?',(pid,)).fetchone()['cnt']
    if count<=1:c.close();raise ValueError('A product must keep at least one commission rule')
    prev=c.execute('select * from commission_rules where product_id=? and start_date<? order by start_date desc limit 1',(pid,r['start_date'])).fetchone()
    nxt=c.execute('select * from commission_rules where product_id=? and start_date>? order by start_date limit 1',(pid,r['start_date'])).fetchone()
    c.execute('delete from commission_rules where id=?',(rule_id,))
    if prev:
        repaired_end=(datetime.fromisoformat(nxt['start_date']).date()-timedelta(days=1)).isoformat() if nxt else None
        c.execute('update commission_rules set end_date=? where id=?',(repaired_end,prev['id']))
    c.commit();c.close();recalculate_product_deliveries(pid)

def offers_for(c,product_id):
    offers=c.execute('select * from product_offers where product_id=? order by price',(product_id,)).fetchall()
    if offers:return offers
    p=c.execute('select * from products where id=?',(product_id,)).fetchone()
    if not p:return []
    m=c.execute('select code from markets where id=?',(p['market_id'],)).fetchone()
    return [dict(id=None,price=p['price_local'],commission=p['commission_mad'] if m['code']=='MAROC' else p['commission_usd'])]

def match_offer(c,product_id,delivered_price,allow_remise=True):
    offers=offers_for(c,product_id)
    exact=[o for o in offers if abs(float(o['price'] or 0)-delivered_price)<0.005]
    if exact:return exact[0],False
    higher=[o for o in offers if float(o['price'] or 0)>delivered_price+0.005]
    if allow_remise and higher:return min(higher,key=lambda o:float(o['price'])),True
    return None,False

def order_is_multi(raw):
    """Only separate product lines imply multiple items; Pack de N is a product name."""
    return len(parse_product_lines(raw)) > 1

def classify_sale(c, product_id, raw, delivered_price):
    """Return base offer, remise flag, upsell flag, and reason.

    Exact single-unit offers always take priority over inferred bundles.
    A high-price single-line order is a review candidate, not proof of quantity.
    """
    offers=offers_for(c,product_id)
    if not offers:return None,False,False,'NO_OFFERS'
    multi=order_is_multi(raw)
    if multi:
        base=min(offers,key=lambda o:float(o['price']))
        return base,False,True,'MULTIPLE_PRODUCT_LINES'
    exact=next((o for o in offers if abs(float(o['price'])-delivered_price)<0.005),None)
    if exact:return exact,False,False,'EXACT_SINGLE_OFFER'
    higher=[o for o in offers if float(o['price'])>delivered_price+0.005]
    if higher:return min(higher,key=lambda o:float(o['price'])),True,False,'SINGLE_UNIT_REMISE'
    base=max(offers,key=lambda o:float(o['price']))
    base_price=float(base['price'] or 0)
    if base_price>0 and delivered_price>=base_price*1.5:
        return base,False,True,'HIGH_PRICE_REVIEW'
    return base,False,False,'UNMATCHED_HIGH_PRICE'

def effective_price_rate(c, code, product_rate):
    """Convert local selling-price difference to MAD, without changing base commission currency."""
    if code=='MAROC':return 1.0
    rate=float(product_rate or 0)
    if rate>0:return rate
    ensure_currency_rates(c)
    cur=MARKET_CURRENCY.get(code)
    row=c.execute('select mad_rate from currency_rates where currency=?',(cur,)).fetchone()
    return float(row['mad_rate'] or 0) if row else 0.0

def upsell_values(code,settings,baseprice,price,rate,multi):
    pct=float(settings['upsell_maroc'] if code=='MAROC' else settings['upsell_africa']) if code=='MAROC' or code in AFRICA_CODES else 0
    candidate=round(max(0.0,price-baseprice)*pct*rate,4) if multi and baseprice>0 and pct>0 else 0.0
    return candidate

def add_product_offer(product_id,price,commission,effective_date='',note=''):
    price=float(price);commission=float(commission)
    if price<=0 or commission<0:raise ValueError('Invalid price or commission')
    date=(effective_date or '').strip() or None
    if date:datetime.strptime(date,'%Y-%m-%d')
    c=db();c.execute('insert into product_offers(product_id,price,commission,effective_date,note,created_at) values(?,?,?,?,?,?) on conflict(product_id,price) do update set commission=excluded.commission,effective_date=excluded.effective_date,note=excluded.note',(product_id,price,commission,date,note,datetime.now().isoformat(timespec='seconds')));c.commit();c.close()
    recalculate_offers(product_id)

def recalculate_offers(product_id, preview=False):
    """Synchronize all imported deliveries for a product, preserving financial review history.

    A newly exact-matching offer removes a false upsell/remise; approved decisions
    are archived before being superseded. All changes commit atomically.
    """
    c=db()
    report={'orders':0,'changed':0,'upsells_cleared':0,'remises_cleared':0,'upsells_detected':0,'remises_detected':0}
    try:
        c.execute("""create table if not exists offer_recalc_audit(
            id integer primary key,delivery_id integer,product_id integer,period_id integer,
            tracking_number text,old_base_usd real,old_base_mad real,new_base_usd real,new_base_mad real,
            old_upsell_mad real,new_upsell_mad real,old_upsell_decision text,new_upsell_decision text,
            old_remise_decision text,new_remise_decision text,created_at text)""")
        if not preview:c.execute('begin immediate')
        ds=c.execute("""select d.*,m.code market_code,p.local_mad product_rate
            from deliveries d join markets m on m.id=d.market_id
            join products p on p.id=d.product_id where d.product_id=?""",(product_id,)).fetchall()
        for d in ds:
            report['orders']+=1
            code=d['market_code'];price=float(d['price'] or 0)
            qty=max(1,int(d['quantity'] or 1))
            manual=bool(d['manual_corrected'])
            unit_price=price/qty
            if manual:
                # A corrected multi-piece order is not an upsell merely because
                # its total is greater than the normal one-piece selling price.
                offers=offers_for(c,product_id)
                if not offers:continue
                exact=[o for o in offers if abs(float(o['price'])-unit_price)<.005]
                higher=[o for o in offers if float(o['price'])>unit_price+.005]
                offer=exact[0] if exact else (min(higher,key=lambda o:float(o['price'])) if higher else max(offers,key=lambda o:float(o['price'])))
                is_remise=bool(higher and not exact)
                multi=False
                classification='MANUAL_CORRECTION'
            else:
                offer,is_remise,multi,classification=classify_sale(c,product_id,d['product_raw'],price)
            if not offer:continue
            base=float(offer['price'])
            commission=float(offer['commission'])*qty
            usd,mad=(0.0,commission) if code=='MAROC' else (commission,0.0)
            st=c.execute('select * from settings where period_id=?',(d['period_id'],)).fetchone()
            rate=effective_price_rate(c,code,d['product_rate'])
            candidate=0.0 if manual else (upsell_values(code,st,base,price,rate,multi) if st and rate>0 else 0.0)
            old_dec=(d['upsell_decision'] or 'NONE').upper()
            if candidate>0 and code=='MAROC':decision='AUTO';paid=candidate
            elif candidate>0 and code in AFRICA_CODES:
                decision=old_dec if old_dec in ('APPROVED','REJECTED') else 'PENDING'
                paid=candidate if decision=='APPROVED' else 0.0
            else:decision='NONE';paid=0.0
            old_r=c.execute('select * from remise_reviews where delivery_id=?',(d['id'],)).fetchone()
            reference_total=base*qty
            new_remise=bool(is_remise and not multi and d['buyer_id'] and reference_total>price)
            old_remise_dec=old_r['decision'] if old_r else None
            new_remise_dec=(old_remise_dec if old_r and new_remise and abs(float(old_r['reference_price'])-reference_total)<.005 and abs(float(old_r['delivered_price'])-price)<.005 and abs(float(old_r['rate_mad'])-rate)<.00001 else 'PENDING') if new_remise else None
            changed=(abs(float(d['base_commission_usd'] or 0)-usd)>.0001 or abs(float(d['base_commission_mad'] or 0)-mad)>.0001 or abs(float(d['upsell_candidate_mad'] or 0)-candidate)>.0001 or abs(float(d['upsell_mad'] or 0)-paid)>.0001 or old_dec!=decision or abs(float(d['base_price_local'] or 0)-base)>.0001 or bool(old_r)!=new_remise or (old_r and new_remise and (abs(float(old_r['reference_price'])-reference_total)>.005 or abs(float(old_r['gap_mad'])-(reference_total-price)*rate)>.0001)))
            # A rate-only edit must also refresh stored conversions and remise values.
            changed = changed or abs(float(d['local_mad'] or 0)-rate)>.00001 or bool(old_r and new_remise and abs(float(old_r['rate_mad'] or 0)-rate)>.00001)
            if not changed:continue
            report['changed']+=1
            if float(d['upsell_candidate_mad'] or 0)>0 and candidate==0:report['upsells_cleared']+=1
            if old_r and not new_remise:report['remises_cleared']+=1
            if candidate>0 and not float(d['upsell_candidate_mad'] or 0):report['upsells_detected']+=1
            if new_remise and not old_r:report['remises_detected']+=1
            if preview:continue
            c.execute("""insert into offer_recalc_audit(delivery_id,product_id,period_id,tracking_number,old_base_usd,old_base_mad,new_base_usd,new_base_mad,old_upsell_mad,new_upsell_mad,old_upsell_decision,new_upsell_decision,old_remise_decision,new_remise_decision,created_at) values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",(d['id'],product_id,d['period_id'],d['tracking_number'],d['base_commission_usd'],d['base_commission_mad'],usd,mad,d['upsell_mad'],paid,old_dec,decision,old_remise_dec,new_remise_dec,datetime.now().isoformat(timespec='seconds')))
            status=[x.strip() for x in str(d['status'] or '').split(',') if x.strip() and x.strip() not in ('INFERRED UPSELL - VERIFY QUANTITY','UNMATCHED OFFER PRICE','OK')]
            if classification=='HIGH_PRICE_REVIEW':status.append('INFERRED UPSELL - VERIFY QUANTITY')
            c.execute("""update deliveries set base_commission_usd=?,base_commission_mad=?,base_price_local=?,local_mad=?,upsell_candidate_mad=?,upsell_mad=?,upsell_decision=?,commission_rule_id=NULL,status=? where id=?""",(usd,mad,base,rate,candidate,paid,decision,', '.join(dict.fromkeys(status)) or 'OK',d['id']))
            if new_remise:
                gap=round(reference_total-price,4)
                c.execute("""insert into remise_reviews(delivery_id,period_id,buyer_id,product_id,reference_price,delivered_price,gap_local,rate_mad,gap_mad,decision) values(?,?,?,?,?,?,?,?,?,?) on conflict(delivery_id) do update set buyer_id=excluded.buyer_id,product_id=excluded.product_id,reference_price=excluded.reference_price,delivered_price=excluded.delivered_price,gap_local=excluded.gap_local,rate_mad=excluded.rate_mad,gap_mad=excluded.gap_mad,decision=excluded.decision""",(d['id'],d['period_id'],d['buyer_id'],product_id,reference_total,price,gap,rate,round(gap*rate,4),new_remise_dec))
            else:c.execute('delete from remise_reviews where delivery_id=?',(d['id'],))
        if not preview:c.commit()
        return report
    except Exception:
        c.rollback();raise
    finally:c.close()

def sync_all_product_deliveries():
    """Recalculate linked imported deliveries across every product and period.

    This uses the existing price-offer classifier, preserves manually reviewed
    decisions when still valid, and archives changes in offer_recalc_audit.
    Returns an aggregate report for the user interface. No source uploads are
    deleted; the dashboards read updated delivery commissions dynamically.
    """
    c=db()
    try:
        ids=[r['id'] for r in c.execute('select id from products order by id').fetchall()]
    finally:
        c.close()
    report={'products':len(ids),'orders':0,'changed':0,'upsells_cleared':0,
            'remises_cleared':0,'upsells_detected':0,'remises_detected':0}
    for product_id in ids:
        part=recalculate_offers(product_id)
        for k in ('orders','changed','upsells_cleared','remises_cleared',
                  'upsells_detected','remises_detected'):
            report[k]+=part[k]
    return report

def remise_rows(period_id):
    """Read saved remise decisions with native-price currency and applied conversion.

    The stored rate and MAD gap are financial snapshots used by buyer_calc.
    Current configured rates are also returned for visibility; new rates only
    enter historical payouts when the existing product sync recalculates them.
    """
    c=db()
    try:
        ensure_currency_rates(c)
        rows=c.execute("""select r.*,d.tracking_number,d.delivery_date,d.product_raw,
            b.name buyer,p.name product,m.code market,m.name market_name,
            cr.mad_rate configured_rate
            from remise_reviews r join deliveries d on d.id=r.delivery_id
            join buyers b on b.id=r.buyer_id
            join products p on p.id=r.product_id
            join markets m on m.id=d.market_id
            left join currency_rates cr on cr.currency=case m.code
              when 'MAROC' then 'MAD' when 'RDC' then 'USD' when 'MALI' then 'XOF'
              when 'GUINEE' then 'GNF' when 'CONGO' then 'XAF'
              when 'CAMEROUN' then 'XAF' when 'TOGO' then 'XOF'
              when 'BENIN' then 'XOF' when 'GABON' then 'XAF'
              when 'TCHAD' then 'XAF' when 'BURKINA_FASO' then 'XOF'
              when 'LEBANON' then 'USD' when 'TUNISIA' then 'TND' else 'MAD' end
            where r.period_id=? order by r.decision desc,r.id desc""",
            (period_id,)).fetchall()
        out=[]
        for row in rows:
            d=dict(row)
            d['currency']=MARKET_CURRENCY.get(d['market'],'MAD')
            d['applied_rate']=float(d['rate_mad'] or 0)
            d['configured_rate']=float(d['configured_rate']) if d['configured_rate'] is not None else None
            d['rate_changed']=(d['configured_rate'] is not None
                and abs(d['configured_rate']-d['applied_rate'])>0.0000005)
            out.append(d)
        return out
    finally:c.close()

def decide_remise(period_id,ids,decision):
    """Approve, reject or reset selected remises for one month, atomically."""
    if decision not in ('APPROVED','REJECTED','PENDING'):
        raise ValueError('Invalid decision')
    if not ids or len(ids)>10000:
        raise ValueError('Select at least one remise (maximum 10000)')
    try:
        unique=list(dict.fromkeys(int(rid) for rid in ids))
    except (TypeError,ValueError):
        raise ValueError('Invalid remise selection')
    if any(rid<=0 for rid in unique):
        raise ValueError('Invalid remise selection')
    c=db()
    try:
        c.execute('begin immediate')
        found=c.execute('select count(*) n from remise_reviews where period_id=? and id in ('+
                        ','.join('?' for _ in unique)+')',(period_id,*unique)).fetchone()['n']
        if found!=len(unique):
            raise ValueError('One or more remises do not belong to the selected month')
        stamp=datetime.now().isoformat(timespec='seconds') if decision!='PENDING' else None
        c.executemany('update remise_reviews set decision=?,decided_at=? where id=? and period_id=?',
                      [(decision,stamp,rid,period_id) for rid in unique])
        c.commit()
        return len(unique)
    except Exception:
        c.rollback()
        raise
    finally:
        c.close()

def import_deliveries(period_id,path,global_file=False):
    wb=load_workbook(path,read_only=True,data_only=True);ws=wb.active;it=ws.iter_rows(values_only=True); hdr=[str(x or '').strip() for x in next(it)];ix={h:i for i,h in enumerate(hdr)};c=db();src='GLOBAL' if global_file else 'MAROC'
    previous={}
    if global_file:
        for old in c.execute("select tracking_number,upsell_decision from deliveries where period_id=? and source='GLOBAL' and upsell_decision in ('APPROVED','REJECTED')",(period_id,)):
            if old['tracking_number']:previous[norm(old['tracking_number'])]=old['upsell_decision']
    old_remises={norm(r['tracking_number']):r['decision'] for r in c.execute('select d.tracking_number,r.decision from remise_reviews r join deliveries d on d.id=r.delivery_id where r.period_id=?',(period_id,)) if r['tracking_number']}
    c.execute('delete from remise_reviews where period_id=?',(period_id,));c.execute('delete from deliveries where period_id=? and source=?',(period_id,src)); settings=c.execute('select * from settings where period_id=?',(period_id,)).fetchone();n=w=0
    for rn,r in enumerate(it,2):
        if str(r[ix.get('Delivery',-1)] or '').strip().lower()!='delivered':continue
        delivery_date=parse_delivery_date(r[ix.get('Date',2)] if 'Date' in ix else None)
        rawbuyer=r[ix.get('Sales Channel',3)];tracking=str(r[ix.get('Tracking Number',4)] or '') if 'Tracking Number' in ix else '';bid=find_buyer(c,rawbuyer);city=r[ix.get('City',13)] if 'City' in ix else '';dm=r[ix.get('Delivery Man',17)] if 'Delivery Man' in ix else '';code=market_from_city(city,dm,c) if global_file else 'MAROC';
        override=c.execute('select m.code from delivery_market_overrides o join markets m on m.id=o.market_id where o.period_id=? and o.source=? and o.tracking_key=?',(period_id,src,norm(tracking))).fetchone() if tracking else None
        if override:code=override['code']
        mid=market_id(c,code) if code else None; rawprod=str(r[ix.get('Products',6)] or '');bp=base_product_name(rawprod); prod=lookup_product(c,mid,bp) if mid else None
        is_remise=False;price=float(r[ix.get('Price',7)] or 0); paid=0.0;candidate=0.0;decision='NONE'; base_usd=base_mad=baseprice=localmad=0.0; rule_id=None; product_id=None; status=[]
        if not delivery_date:status.append('MISSING DELIVERY DATE')
        if not bid:status.append('UNMATCHED BUYER')
        if not mid:status.append('UNMAPPED COUNTRY')
        if prod:
            product_id=prod['id'];baseprice=float(prod['price_local'] or 0);localmad=float(prod['local_mad'] or 0)
            offer,is_remise,multi,classification=classify_sale(c,product_id,rawprod,price)
            if classification=='HIGH_PRICE_REVIEW':status.append('INFERRED UPSELL - VERIFY QUANTITY')
            if offer:baseprice=float(offer['price']);base_usd,base_mad=(0,float(offer['commission'])) if code=='MAROC' else (float(offer['commission']),0)
            else:status.append('UNMATCHED OFFER PRICE')
            if code=='MAROC':
                pct=float(settings['upsell_maroc'])
                if multi and pct>0 and baseprice>0 and price>baseprice:candidate=upsell_values(code,settings,baseprice,price,effective_price_rate(c,code,localmad),multi)
                paid=candidate;decision='AUTO' if candidate>0 else 'NONE'
            elif code in AFRICA_CODES:
                pct=float(settings['upsell_africa'])
                if multi and pct>0 and baseprice>0 and price>baseprice:candidate=upsell_values(code,settings,baseprice,price,effective_price_rate(c,code,localmad),multi)
                if candidate>0:
                    decision=previous.get(norm(tracking),'PENDING');paid=candidate if decision=='APPROVED' else 0.0
            else:
                candidate=paid=0.0;decision='NONE'
        else:status.append('MISSING PRODUCT/RATE')
        c.execute('insert into deliveries(period_id,source,source_row,order_id,tracking_number,delivery_date,buyer_id,buyer_raw,market_id,city,product_id,commission_rule_id,product_raw,product_norm,price,base_commission_usd,base_commission_mad,base_price_local,local_mad,upsell_candidate_mad,upsell_mad,upsell_decision,status) values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(period_id,src,rn,str(r[ix.get('Id',0)] or ''),tracking,delivery_date,bid,str(rawbuyer or ''),mid,str(city or ''),product_id,rule_id,rawprod,norm(bp),price,base_usd,base_mad,baseprice,localmad,candidate,paid,decision,'OK' if not status else ', '.join(status)));
        if prod and not order_is_multi(rawprod) and is_remise and bid:
            gap=round(baseprice-price,4);gap_mad=round(gap*localmad,4);rid=c.execute('select last_insert_rowid() id').fetchone()['id'];c.execute('insert into remise_reviews(delivery_id,period_id,buyer_id,product_id,reference_price,delivered_price,gap_local,rate_mad,gap_mad,decision) values(?,?,?,?,?,?,?,?,?,?)',(rid,period_id,bid,product_id,baseprice,price,gap,localmad,gap_mad,old_remises.get(norm(tracking),'PENDING')))
        n+=1;w+=1 if status else 0
    # Reapply approved manual corrections after an Excel re-import, by tracking key.
    # Never apply a correction to an ambiguous/duplicated tracking number.
    corrected=0
    corrections=c.execute('select * from delivery_corrections where period_id=? and source=?',(period_id,src)).fetchall()
    for fix in corrections:
        matches=[r for r in c.execute('select id,tracking_number from deliveries where period_id=? and source=?',(period_id,src)).fetchall() if norm(r['tracking_number'])==fix['tracking_key']]
        if len(matches)!=1:continue
        c.execute("""update deliveries set product_id=?,product_raw=(select name from products where id=?),
            product_norm=(select name_norm from products where id=?),quantity=?,price=?,
            manual_corrected=1,manual_note=?,status='OK' where id=?""",
            (fix['product_id'],fix['product_id'],fix['product_id'],fix['quantity'],fix['total_price'],fix['note'],matches[0]['id']))
        corrected+=1
    c.execute('insert into imports(period_id,kind,filename,rows_imported,warnings,created_at) values(?,?,?,?,?,?)',(period_id,'DELIVERIES_'+src,Path(path).name,n,w,datetime.now().isoformat(timespec='seconds')))
    c.commit();c.close()
    if corrected:sync_all_product_deliveries()
    return n,w

def import_spend(period_id,path,code):
    wb=load_workbook(path,read_only=True,data_only=True);ws=wb.active;it=ws.iter_rows(values_only=True);hdr=[str(x or '').strip() for x in next(it)];ix={h:i for i,h in enumerate(hdr)};c=db();mid=market_id(c,code);c.execute('delete from spend where period_id=? and market_id=?',(period_id,mid));n=w=0
    def num(r,k):
        try:return float(r[ix[k]] or 0) if k in ix else 0
        except:return 0
    for rn,r in enumerate(it,2):
        raw=r[ix.get('Affiliate',0)]
        if not raw:continue
        bid=find_buyer(c,raw); c.execute('insert into spend(period_id,market_id,buyer_id,buyer_raw,spend_usd,leads,deliveries_source,filename,source_row) values(?,?,?,?,?,?,?,?,?)',(period_id,mid,bid,str(raw),num(r,'Spend'),num(r,'Leads'),num(r,'Deliveries'),Path(path).name,rn));n+=1;w+=0 if bid else 1
    c.execute('insert into imports(period_id,kind,market_code,filename,rows_imported,warnings,created_at) values(?,?,?,?,?,?,?)',(period_id,'SPEND',code,Path(path).name,n,w,datetime.now().isoformat(timespec='seconds')));c.commit();c.close();return n,w

def bonus_for(delivs,grp,settings):
    if grp=='AFRICA':
        usd=1000 if delivs>=1000 else 500 if delivs>=700 else 250 if delivs>=600 else 150 if delivs>=500 else 0
        return usd*float(settings['other_usd_mad']), f'${usd:,.0f}' if usd else '—'
    if grp=='MOROCCO':
        mad=10000 if delivs>=2000 else 6000 if delivs>=1500 else 3500 if delivs>=1000 else 1500 if delivs>=500 else 0
        return mad, f'{mad:,.0f} MAD' if mad else '—'
    return 0,'—'

# Read-only memo for buyer_calc, active only inside calc_cache_scope() (each GET
# request). buyer_calc recurses through every earlier month and pages call it
# for every buyer x month, so without the memo a page repeats the same work
# hundreds of times. Nothing is cached across requests or during writes.
_CALC_CACHE=ContextVar('buyer_calc_cache',default=None)

@contextmanager
def calc_cache_scope():
    token=_CALC_CACHE.set({})
    try:yield
    finally:_CALC_CACHE.reset(token)

def buyer_calc(period_id,buyer_id,include_history=True):
    cache=_CALC_CACHE.get()
    if cache is None:return _buyer_calc(period_id,buyer_id,include_history)
    key=(period_id,buyer_id,bool(include_history))
    if key not in cache:cache[key]=_buyer_calc(period_id,buyer_id,include_history)
    return cache[key]

def _buyer_calc(period_id,buyer_id,include_history=True):
    c=db();s=c.execute('select * from settings where period_id=?',(period_id,)).fetchone();b=c.execute('select * from buyers where id=?',(buyer_id,)).fetchone(); rows=[]; total_base_usd=total_base_mad=total_upsell=total_spend=total_spend_mad=0; total_del=0; africa_del=morocco_del=0
    for m in c.execute('select * from markets order by case code when "MAROC" then 0 else 1 end,name'):
        d=c.execute('select count(*) cnt,coalesce(sum(base_commission_usd),0) base_usd,coalesce(sum(base_commission_mad),0) base_native_mad,coalesce(sum(upsell_mad),0) ups from deliveries where period_id=? and buyer_id=? and market_id=?',(period_id,buyer_id,m['id'])).fetchone();sp=c.execute('select coalesce(sum(spend_usd),0) spend from spend where period_id=? and buyer_id=? and market_id=?',(period_id,buyer_id,m['id'])).fetchone()['spend']; cnt=d['cnt']; base_usd=float(d['base_usd']); native_mad=float(d['base_native_mad']); ups=float(d['ups'])
        if m['code']=='MAROC':
            base_mad=native_mad; spend_rate=float(s['maroc_spend_mad']); commission_currency='MAD'; native_commission=native_mad
        else:
            base_mad=base_usd*float(s['other_usd_mad']); spend_rate=float(s['other_usd_mad']); commission_currency='USD'; native_commission=base_usd
        spend_mad=float(sp)*spend_rate; gross=base_mad+ups; profit=gross-spend_mad
        if cnt or sp: rows.append(dict(market=m['name'],code=m['code'],grp=m['grp'],deliveries=cnt,base_usd=base_usd,base_native_mad=native_mad,base_native=native_commission,commission_currency=commission_currency,base_mad=base_mad,upsell_mad=ups,gross_mad=gross,spend_usd=float(sp),spend_mad=spend_mad,profit_mad=profit,cpd=float(sp)/cnt if cnt else 0))
        total_del+=cnt;total_base_usd+=base_usd;total_base_mad+=base_mad;total_upsell+=ups;total_spend+=float(sp);total_spend_mad+=spend_mad
        if m['grp']=='AFRICA':africa_del+=cnt
        if m['code']=='MAROC':morocco_del+=cnt
    mba,lab_a=bonus_for(africa_del,'AFRICA',s); mbm,lab_m=bonus_for(morocco_del,'MOROCCO',s);bonus=mba+mbm
    a=c.execute('select * from adjustments where period_id=? and buyer_id=?',(period_id,buyer_id)).fetchone(); a=dict(a) if a else dict(usdt_sent=0,charges=0,test_spend=0,wallet_rest=0,remise_mad=0,credit_mad=0,note='')
    net_usdt_sent=max(0.0,float(a['usdt_sent'] or 0)-float(a['test_spend'] or 0)); usdt_ded_mad=net_usdt_sent*float(s['usdt_mad']); approved_remise=float(c.execute("select coalesce(sum(gap_mad),0) val from remise_reviews where period_id=? and buyer_id=? and decision='APPROVED'",(period_id,buyer_id)).fetchone()['val']);remise_ded=(float(a['remise_mad'])+approved_remise)*float(s['remise_pct']);a['approved_remise_mad']=approved_remise
    manual_credit=float(a.get('credit_mad',0) or 0)
    carried_credit=opening_credit=0.0
    if include_history:
        prev_id=previous_period_id(period_id)
        if prev_id:
            prev_calc=buyer_calc(prev_id,buyer_id,True)
            carried_credit=max(0.0,-float(prev_calc['final']))
        # Credit owed from months before the platform, entered manually. It joins
        # the carried credit, so it hits the cumulative payout (not "ce mois") and
        # rolls forward through later months like any other carried credit.
        opening_credit=float(c.execute('select coalesce(sum(amount_mad),0) v from opening_credits where apply_period_id=? and buyer_id=?',(period_id,buyer_id)).fetchone()['v'])
    auto_credit=carried_credit+opening_credit
    credit_ded=manual_credit+auto_credit
    gross=total_base_mad+total_upsell; final=gross-usdt_ded_mad+bonus-remise_ded-credit_ded; diff=float(a['usdt_sent'])-total_spend; recon_target=float(a['charges'])+float(a['test_spend'])+float(a['wallet_rest']); recon_gap=diff-recon_target
    prodrows=c.execute("""select d.market_id,d.product_norm,m.name market,m.code market_code,substr(d.product_raw,1,instr(d.product_raw||char(10),char(10))-1) product,count(*) deliveries,sum(case when d.upsell_mad>0 then 1 else 0 end) upsell_orders,sum(d.base_commission_usd) base_usd,sum(d.base_commission_mad) base_native_mad,sum(d.upsell_mad) upsell_mad,group_concat(distinct case when m.code='MAROC' then round(coalesce(d.base_commission_mad,0)/max(1,coalesce(d.quantity,1)),2) else round(coalesce(d.base_commission_usd,0)/max(1,coalesce(d.quantity,1)),2) end) unit_commissions from deliveries d join markets m on m.id=d.market_id where d.period_id=? and d.buyer_id=? group by d.market_id,d.product_norm order by m.name,deliveries desc""",(period_id,buyer_id)).fetchall()
    # Group the same recorded deliveries used in the product totals by their
    # actual per-delivery base commission (not today's offer or product master).
    # Group on market_id + product_norm to prevent collisions across markets.
    breakdown_rows=c.execute("""select d.market_id,d.product_norm,
        round(case when m.code='MAROC' then coalesce(d.base_commission_mad,0)/max(1,coalesce(d.quantity,1))
                   else coalesce(d.base_commission_usd,0)/max(1,coalesce(d.quantity,1)) end,2) unit_commission,
        sum(max(1,coalesce(d.quantity,1))) deliveries
        from deliveries d join markets m on m.id=d.market_id
        where d.period_id=? and d.buyer_id=?
        group by d.market_id,d.product_norm,unit_commission
        order by unit_commission""",(period_id,buyer_id)).fetchall()
    breakdowns={}
    for row in breakdown_rows:
        key=(row['market_id'],row['product_norm'])
        breakdowns.setdefault(key,[]).append(
            {'commission':float(row['unit_commission'] or 0),
             'deliveries':int(row['deliveries'])})
    products=[]
    for pr in prodrows:
        q=dict(pr)
        q['base_generated_mad']=float(q['base_native_mad'] or 0) if q['market_code']=='MAROC' else float(q['base_usd'] or 0)*float(s['other_usd_mad'])
        q['unit_currency']='MAD' if q['market_code']=='MAROC' else 'USD'
        # Exactly the same grouping keys as the main product summary.
        key=(q['market_id'],q['product_norm'])
        q['commission_breakdown']=breakdowns.get(key,[])
        q['unit_commissions']=[entry['commission'] for entry in q['commission_breakdown']]
        q['breakdown_count']=sum(entry['deliveries'] for entry in q['commission_breakdown'])
        products.append(q)
    upsell_orders=c.execute('select count(*) cnt from deliveries where period_id=? and buyer_id=? and upsell_mad>0',(period_id,buyer_id)).fetchone()['cnt'];c.close();af_ups=african_upsell_stats(period_id,buyer_id)
    operating_profit=gross-total_spend_mad
    # month_final: this month's own payout, before the automatic credit carried
    # from earlier months. `final` stays the cumulative figure (it subtracts it).
    month_final=final+auto_credit
    return dict(buyer=dict(b),rows=rows,products=products,deliveries=total_del,morocco_del=morocco_del,africa_del=africa_del,base_usd=total_base_usd,base_mad=total_base_mad,upsell=total_upsell,upsell_orders=upsell_orders,upsell_share=(total_upsell/gross*100 if gross else 0),gross=gross,spend_usd=total_spend,spend_mad=total_spend_mad,operating_profit=operating_profit,net_profit=operating_profit,profit_margin=(operating_profit/gross*100 if gross else 0),bonus=bonus,bonus_africa=mba,bonus_maroc=mbm,bonus_africa_label=lab_a,bonus_maroc_label=lab_m,adj=a,deductible_usdt=net_usdt_sent,deductible_mad=usdt_ded_mad,remise_ded=remise_ded,manual_credit=manual_credit,auto_credit=auto_credit,carried_credit=carried_credit,opening_credit=opening_credit,credit_ded=credit_ded,final=final,month_final=month_final,carry_forward=max(0.0,-final),recon_gap=recon_gap,settings=dict(s),african_upsells=af_ups)

def negative_streak(period_id,buyer_id):
    c=db();p=c.execute('select year,month from periods where id=?',(period_id,)).fetchone()
    if not p:c.close();return 0,[]
    periods=c.execute('select id,label from periods where (year<? or (year=? and month<=?)) order by year desc,month desc',(p['year'],p['year'],p['month'])).fetchall();c.close()
    streak=0;history=[]
    for pr in periods:
        x=buyer_calc(pr['id'],buyer_id,True);neg=float(x['final'])<0
        history.append({'period_id':pr['id'],'label':pr['label'],'final':float(x['final']),'negative':neg})
        if neg:streak+=1
        else:break
    return streak,history


def credit_ledger(period_id):
    """Read-only chronological ledger derived from the current payout engine.

    Existing buyer_calc carries forward negative payouts. This view separates
    fresh monthly shortfalls from repayment of older credit, without posting
    any new adjustment or changing commissions.
    """
    c=db()
    try:
        selected=c.execute('select year,month,label from periods where id=?',(period_id,)).fetchone()
        if not selected:raise ValueError('Month not found')
        periods=[dict(r) for r in c.execute(
            'select id,label from periods where (year<? or (year=? and month<=?)) '
            'order by year,month,id',(selected['year'],selected['year'],selected['month'])).fetchall()]
        buyers=[dict(r) for r in c.execute('select id,name,status from buyers order by name').fetchall()]
    finally:c.close()
    output=[]
    for buyer in buyers:
        history=[];total_created=total_paid_down=0.0
        for p in periods:
            calc=buyer_calc(p['id'],buyer['id'])
            opening=max(0.0,float(calc['auto_credit']))
            before_credit=float(calc['final'])+opening
            new_credit=max(0.0,-before_credit)
            paid_down=min(opening,max(0.0,before_credit))
            closing=max(0.0,opening+new_credit-paid_down)
            history.append(dict(period_id=p['id'],month=p['label'],opening=opening,
                available=before_credit,new_credit=new_credit,repaid=paid_down,
                closing=closing,final=float(calc['final']),
                gross=float(calc['gross']),bonuses=float(calc['bonus'])))
            total_created+=new_credit
            total_paid_down+=paid_down
        current=history[-1] if history else None
        if history and (total_created>0.005 or total_paid_down>0.005
                        or (current and current['closing']>0.005)):
            output.append(dict(buyer=buyer,history=history,
                total_created=total_created,total_repaid=total_paid_down,
                current_credit=current['closing'],period_count=len(history)))
    return output


def first_period_id():
    c=db();r=c.execute('select id from periods order by year,month,id limit 1').fetchone();c.close()
    return r['id'] if r else None

def save_opening_credit(buyer_id,source_month,amount,apply_period_id,note='',created_by=''):
    """Record (or replace) credit a buyer owes from a month before the platform.

    source_month is YYYY-MM and must be earlier than the platform month it is
    applied to. One row per buyer and source month: saving again corrects it.
    """
    m=re.fullmatch(r'(\d{4})-(\d{2})',str(source_month or '').strip())
    if not m or not 1<=int(m.group(2))<=12:raise ValueError('Choose the old month (YYYY-MM).')
    try:amount=round(float(str(amount).replace(',','').replace(' ','')),2)
    except ValueError:raise ValueError('Amount must be a number.')
    if amount<=0:raise ValueError('Amount must be greater than 0.')
    if not str(buyer_id or '').isdigit():raise ValueError('Choose a media buyer.')
    if not str(apply_period_id or '').isdigit():raise ValueError('Choose the platform month.')
    c=db()
    try:
        b=c.execute('select id from buyers where id=?',(int(buyer_id),)).fetchone()
        p=c.execute('select id,year,month from periods where id=?',(int(apply_period_id),)).fetchone()
        if not b:raise ValueError('Media buyer not found.')
        if not p:raise ValueError('Platform month not found.')
        if (int(m.group(1)),int(m.group(2)))>=(int(p['year']),int(p['month'])):
            raise ValueError('The old month must be before the platform month it is added to.')
        c.execute('''insert into opening_credits(buyer_id,source_month,amount_mad,apply_period_id,note,created_at,created_by)
            values(?,?,?,?,?,?,?) on conflict(buyer_id,source_month) do update set amount_mad=excluded.amount_mad,
            apply_period_id=excluded.apply_period_id,note=excluded.note,created_at=excluded.created_at,created_by=excluded.created_by''',
            (int(buyer_id),m.group(0),amount,int(apply_period_id),(note or '').strip()[:300],datetime.now().isoformat(timespec='seconds'),created_by or ''))
        c.commit()
    finally:c.close()

def delete_opening_credit(credit_id):
    c=db();c.execute('delete from opening_credits where id=?',(int(credit_id),));c.commit();c.close()

def opening_credits():
    c=db()
    try:return [dict(r) for r in c.execute('''select o.*,b.name buyer,b.status buyer_status,p.label apply_label
        from opening_credits o join buyers b on b.id=o.buyer_id left join periods p on p.id=o.apply_period_id
        order by b.name,o.source_month''').fetchall()]
    finally:c.close()

def buyer_history(period_id,buyer_id):
    c=db();p=c.execute('select year,month from periods where id=?',(period_id,)).fetchone()
    if not p:c.close();return []
    periods=c.execute('select id,label from periods where (year<? or (year=? and month<=?)) order by year,month',(p['year'],p['year'],p['month'])).fetchall();c.close()
    out=[]
    for pr in periods:
        x=buyer_calc(pr['id'],buyer_id,True);out.append({'period_id':pr['id'],'label':pr['label'],'final':float(x['final']),'month_final':float(x['month_final']),'carry_forward':max(0.0,-float(x['final']))})
    return out


def set_buyer_team_status(buyer_id,leave=True,reason=''):
    c=db()
    if leave:
        c.execute('update buyers set status=?,left_at=?,leave_reason=? where id=?',('LEFT TEAM',datetime.now().isoformat(timespec='seconds'),str(reason or '').strip(),buyer_id))
    else:
        c.execute('update buyers set status=?,left_at=null,leave_reason=null where id=?',('CURRENT',buyer_id))
    c.commit();c.close()



def order_records(period_id, search='', limit=200):
    """Read-only order list. Tracking searches can locate corrected orders."""
    c=db()
    try:
        search=str(search or '').strip()
        q="""select d.id,d.tracking_number,d.order_id,d.delivery_date,d.product_raw,
            d.price,d.quantity,d.manual_corrected,d.status,d.source,
            b.name buyer,m.name market
            from deliveries d left join buyers b on b.id=d.buyer_id
            left join markets m on m.id=d.market_id
            where d.period_id=?"""
        args=[period_id]
        if search:
            q+=" and (d.tracking_number like ? or d.order_id like ? or d.product_raw like ?)"
            args.extend(['%'+search+'%']*3)
        q+=" order by d.id desc limit ?"
        args.append(int(limit))
        return [dict(r) for r in c.execute(q,args).fetchall()]
    finally:c.close()

def order_detail_record(period_id,delivery_id):
    c=db()
    try:
        row=c.execute("""select d.*,m.name market_name,m.code market_code,b.name buyer_name
            from deliveries d left join markets m on m.id=d.market_id
            left join buyers b on b.id=d.buyer_id where d.period_id=? and d.id=?""",
            (period_id,delivery_id)).fetchone()
        if not row:raise ValueError('Order not found in this month')
        d=dict(row)
        d['products']=[dict(x) for x in c.execute('select id,name,price_local from products where market_id=? order by name',(d['market_id'],)).fetchall()] if d['market_id'] else []
        key=norm(d['tracking_number'])
        correction=c.execute('select * from delivery_corrections where period_id=? and source=? and tracking_key=?',(period_id,d['source'],key)).fetchone() if key else None
        d['correction']=dict(correction) if correction else None
        d['audit']=[dict(x) for x in c.execute('select * from delivery_correction_audit where period_id=? and source=? and tracking_key=? order by id desc limit 20',(period_id,d['source'],key)).fetchall()] if key else []
        return d
    finally:c.close()

def save_order_correction(period_id,delivery_id,product_id,quantity,unit_price,note,editor_id=None):
    """Save an audited, tracking-persistent correction without changing product offers."""
    import math
    try:
        if str(quantity).strip()!=str(int(quantity)):
            raise ValueError('Quantity must be a whole number')
        quantity=int(quantity);unit_price=float(unit_price);product_id=int(product_id)
    except (TypeError,ValueError):raise ValueError('Valid product, quantity and unit price are required')
    note=str(note or '').strip()
    if not 1<=quantity<=100 or not math.isfinite(unit_price) or unit_price<=0 or unit_price>100000000:
        raise ValueError('Invalid quantity or unit price')
    if len(note)<5 or len(note)>500:raise ValueError('A correction reason of 5 to 500 characters is required')
    total=round(quantity*unit_price,4)
    c=db()
    try:
        c.execute('begin immediate')
        d=c.execute('select * from deliveries where period_id=? and id=?',(period_id,delivery_id)).fetchone()
        if not d:raise ValueError('Order not found')
        key=norm(d['tracking_number'])
        if not key:raise ValueError('Tracking number is required for persistent corrections')
        duplicates=[r for r in c.execute('select tracking_number from deliveries where period_id=? and source=?',(period_id,d['source'])).fetchall() if norm(r['tracking_number'])==key]
        if len(duplicates)!=1:raise ValueError('Tracking is not unique; correction blocked')
        product=c.execute('select * from products where id=? and market_id=?',(product_id,d['market_id'])).fetchone()
        if not product:raise ValueError('Select an existing product from the order country')
        if not offers_for(c,product_id):raise ValueError('This product has no configured commission offer')
        prev=c.execute('select * from delivery_corrections where period_id=? and source=? and tracking_key=?',(period_id,d['source'],key)).fetchone()
        stamp=datetime.now().isoformat(timespec='seconds')
        c.execute("""insert into delivery_corrections(period_id,source,tracking_key,product_id,quantity,unit_price,total_price,
            original_price,original_product_raw,note,edited_by,updated_at) values(?,?,?,?,?,?,?,?,?,?,?,?)
            on conflict(period_id,source,tracking_key) do update set
            product_id=excluded.product_id,quantity=excluded.quantity,unit_price=excluded.unit_price,
            total_price=excluded.total_price,note=excluded.note,edited_by=excluded.edited_by,updated_at=excluded.updated_at""",
            (period_id,d['source'],key,product_id,quantity,unit_price,total,
             prev['original_price'] if prev else d['price'],
             prev['original_product_raw'] if prev else d['product_raw'],note,editor_id,stamp))
        c.execute("""insert into delivery_correction_audit(period_id,source,tracking_key,delivery_id,
            old_product_id,new_product_id,old_quantity,new_quantity,old_price,new_price,note,edited_by,changed_at)
            values(?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (period_id,d['source'],key,delivery_id,d['product_id'],product_id,
             d['quantity'] or 1,quantity,d['price'],total,note,editor_id,stamp))
        c.execute("""update deliveries set product_id=?,product_raw=?,product_norm=?,price=?,quantity=?,
            manual_corrected=1,manual_note=?,status='OK' where id=?""",
            (product_id,product['name'],norm(product['name']),total,quantity,note,delivery_id))
        c.commit()
    except Exception:
        c.rollback();raise
    finally:c.close()
    return recalculate_offers(product_id)

def period_summary(period_id):
    c=db(); buyers=c.execute('select id from buyers order by case status when "CURRENT" then 0 else 1 end,name').fetchall(); c.close(); return [buyer_calc(period_id,b['id']) for b in buyers]

def review(period_id):
    c=db(); ub=c.execute('select source,buyer_raw,count(*) cnt from deliveries where period_id=? and buyer_id is null group by source,buyer_raw order by cnt desc',(period_id,)).fetchall(); uc=c.execute('select city,count(*) cnt from deliveries where period_id=? and market_id is null group by city order by cnt desc',(period_id,)).fetchall(); mp=c.execute('select product_raw,count(*) cnt from deliveries where period_id=? and (status like "%MISSING PRODUCT%" or status like "%MISSING COMMISSION PERIOD%") group by product_norm order by cnt desc',(period_id,)).fetchall(); c.close(); return [dict(x) for x in ub],[dict(x) for x in uc],[dict(x) for x in mp]


def missing_product_offer_rows(period_id):
    """One review action per known market, product and observed delivered price."""
    c=db()
    try:
        rows=c.execute("""select d.market_id,m.code market_code,m.name market_name,
            d.product_raw,d.price,count(*) cnt,min(d.id) sample_id
            from deliveries d left join markets m on m.id=d.market_id
            where d.period_id=? and
              (d.product_id is null or d.status like '%MISSING PRODUCT%'
               or d.status like '%MISSING COMMISSION PERIOD%')
            group by d.market_id,m.code,m.name,d.product_norm,d.price
            order by cnt desc,m.name,d.product_norm,d.price""",(period_id,)).fetchall()
        result=[]
        for d in rows:
            name=base_product_name(d['product_raw'] or '')
            market=d['market_code']
            existing=lookup_product(c,d['market_id'],name) if market else None
            price=float(d['price'] or 0)
            offer=c.execute('select id from product_offers where product_id=? and abs(price-?)<0.005',
                            (existing['id'],price)).fetchone() if existing else None
            result.append(dict(name=name,market_code=market,market_name=d['market_name'] or 'Unassigned',
                               price=price,count=int(d['cnt']),sample_id=int(d['sample_id']),product_id=existing['id'] if existing else None,
                               has_offer=bool(offer),
                               currency=MARKET_CURRENCY.get(market,'') if market else '',
                               single_product=not order_is_multi(d['product_raw'] or '')))
        return result
    finally:c.close()

def add_missing_product_offer(period_id,market_code,name,price,commission):
    """Create a missing product or price offer after explicit human rate approval."""
    name=str(name or '').strip()
    market_code=str(market_code or '').strip().upper()
    price=float(price);commission=float(commission)
    if not name or not (price>0 and 0<=commission<100000):
        raise ValueError('A valid product, selling price and commission are required')
    if market_code not in {code for code,_,_ in MARKETS}:
        raise ValueError('Assign a valid country first')
    c=db()
    try:
        market=market_id(c,market_code)
        matching=c.execute("""select product_raw from deliveries
            where period_id=? and market_id=? and abs(coalesce(price,0)-?)<0.005
            and (product_id is null or status like '%MISSING PRODUCT%'
                 or status like '%MISSING COMMISSION PERIOD%')""",
            (period_id,market,price)).fetchall()
        if not any(norm(base_product_name(d['product_raw']))==norm(name)
                   and not order_is_multi(d['product_raw']) for d in matching):
            raise ValueError('This single-product price is no longer pending. Refresh Review Center.')
        existing=lookup_product(c,market,name)
        ensure_currency_rates(c)
        rate_row=c.execute('select mad_rate from currency_rates where currency=?',
                           (MARKET_CURRENCY[market_code],)).fetchone()
        rate=float(rate_row['mad_rate'] or 0) if rate_row else 0.0
        product_id=existing['id'] if existing else None
    finally:c.close()
    if product_id is None:
        add_product(name,market_code,commission,price,rate)
        c=db()
        try:
            product_id=lookup_product(c,market,name)['id']
        finally:c.close()
    add_product_offer(product_id,price,commission,note='Confirmed from Review Center')
    result=sync_review_center()
    return dict(result,product_id=product_id)


def seed_all():
    init_db(True); seed_products(BASE/'seed'/'products.xlsx'); pid=ensure_period(2026,7);import_deliveries(pid,BASE/'seed'/'deliveries_maroc.xlsx',False);import_deliveries(pid,BASE/'seed'/'deliveries_global.xlsx',True)
    for code,_,_ in MARKETS:
        p=BASE/'seed'/f'spend_{code}.xlsx'
        if p.exists():import_spend(pid,p,code)
    return pid

def save_adjustments(pid,form):
    c=db()
    for b in c.execute('select id from buyers'):
        def f(k):
            try:return float(form.get(f'{k}_{b["id"]}','0') or 0)
            except:return 0
        c.execute('insert into adjustments(period_id,buyer_id,usdt_sent,charges,test_spend,wallet_rest,remise_mad,credit_mad,note) values(?,?,?,?,?,?,?,?,?) on conflict(period_id,buyer_id) do update set usdt_sent=excluded.usdt_sent,charges=excluded.charges,test_spend=excluded.test_spend,wallet_rest=excluded.wallet_rest,remise_mad=excluded.remise_mad,credit_mad=excluded.credit_mad,note=excluded.note',(pid,b['id'],f('usdt'),f('charges'),f('test'),f('rest'),f('remise'),f('credit'),form.get(f'note_{b["id"]}','')))
    c.commit();c.close()

def export_summary(pid,path):
    data=period_summary(pid);wb=Workbook();ws=wb.active;ws.title='Commission Summary';headers=['Media Buyer','Status','Deliveries','Morocco DLV','Africa DLV','Generated Commission MAD','Upsell MAD','Bonus MAD','System Spend USD','Operating Net Profit MAD','USDT Sent','Test Spend USD','Net USDT Deduction Base','USDT Deduction MAD','Remise Input MAD','80% Remise Deduction MAD','Manual Credit MAD','Auto Credit from Previous Month MAD','Total Credit Deduction MAD','Final Payout MAD','Carry Forward Credit MAD'];ws.append(headers)
    for x in data:ws.append([x['buyer']['name'],x['buyer']['status'],x['deliveries'],x['morocco_del'],x['africa_del'],x['gross'],x['upsell'],x['bonus'],x['spend_usd'],x['operating_profit'],x['adj']['usdt_sent'],x['adj']['test_spend'],x['deductible_usdt'],x['deductible_mad'],x['adj']['remise_mad'],x['remise_ded'],x['manual_credit'],x['auto_credit'],x['credit_ded'],x['final'],x['carry_forward']])
    ws.freeze_panes='A2';ws.auto_filter.ref=ws.dimensions
    for col in ws.columns:ws.column_dimensions[col[0].column_letter].width=min(30,max(12,max(len(str(c.value or '')) for c in col)+2))
    up=wb.create_sheet('African Upsells Review');up.append(['Tracking Number','Delivery Date','Media Buyer','Market','City','First Product','Order Total','Base Price','Potential Upsell MAD','Decision','Paid Upsell MAD'])
    for r in african_upsell_rows(pid,'ALL'):
        up.append([r['tracking_number'],r['delivery_date'],r['buyer'],r['market'],r['city'],base_product_name(r['product_raw'] or ''),r['price'],r['base_price_local'],r['upsell_candidate_mad'],r['upsell_decision'],r['upsell_mad']])
    up.freeze_panes='A2';up.auto_filter.ref=up.dimensions
    for col in up.columns:up.column_dimensions[col[0].column_letter].width=min(34,max(12,max(len(str(c.value or '')) for c in col)+2))
    wb.save(path)


def reconcile_unmatched_buyers(buyer_id=None):
    """Link already imported delivery/spend rows to newly registered buyer names/aliases.

    Only NULL buyer IDs are updated. Existing assignments, prices, decisions,
    imports, and adjustments remain untouched.
    """
    c=db()
    try:
        buyers=c.execute('select id,name_norm from buyers where id=?',(buyer_id,)).fetchall() if buyer_id is not None else c.execute('select id,name_norm from buyers').fetchall()
        mapping={}
        for b in buyers:
            mapping[b['name_norm']]=b['id']
            for a in c.execute('select alias_norm from aliases where buyer_id=?',(b['id'],)):
                mapping[a['alias_norm']]=b['id']
        result={'deliveries':0,'spend':0}
        for table in ('deliveries','spend'):
            for r in c.execute(f'select id,buyer_raw from {table} where buyer_id is null').fetchall():
                key=norm(r['buyer_raw'])
                if key and key!='manual' and key in mapping:
                    c.execute(f'update {table} set buyer_id=? where id=? and buyer_id is null',(mapping[key],r['id']))
                    result[table]+=1
        for d in c.execute('select d.id,d.period_id,d.buyer_id,d.product_id,d.product_raw,d.price,d.base_price_local,d.local_mad from deliveries d where d.buyer_id is not null and d.product_id is not null and not exists(select 1 from remise_reviews r where r.delivery_id=d.id)').fetchall():
            offer,is_remise,multi,_=classify_sale(c,d['product_id'],d['product_raw'],float(d['price'] or 0))
            if is_remise and not multi and offer:
                gap=float(offer['price'])-float(d['price'] or 0)
                c.execute('insert or ignore into remise_reviews(delivery_id,period_id,buyer_id,product_id,reference_price,delivered_price,gap_local,rate_mad,gap_mad,decision) values(?,?,?,?,?,?,?,?,?,?)',(d['id'],d['period_id'],d['buyer_id'],d['product_id'],float(offer['price']),float(d['price'] or 0),gap,float(d['local_mad'] or 0),gap*float(d['local_mad'] or 0),'PENDING'))
        c.execute('update remise_reviews set buyer_id=(select d.buyer_id from deliveries d where d.id=delivery_id) where buyer_id is null')
        c.execute("update deliveries set status=replace(replace(status, 'UNMATCHED BUYER, ', ''), 'UNMATCHED BUYER', 'OK') where buyer_id is not null and status like '%UNMATCHED BUYER%'")
        c.commit()
        return result
    except Exception:
        c.rollback()
        raise
    finally:
        c.close()


def add_buyer(name,status="CURRENT",aliases=None):
    name=str(name or '').strip()
    if not name: raise ValueError('Media buyer name is required')
    c=db(); nn=norm(name)
    c.execute('insert into buyers(name,name_norm,status) values(?,?,?) on conflict(name_norm) do update set name=excluded.name,status=excluded.status',(name,nn,status))
    bid=c.execute('select id from buyers where name_norm=?',(nn,)).fetchone()['id']
    for alias in aliases or []:
        alias=str(alias or '').strip()
        if alias:c.execute('insert or ignore into aliases(buyer_id,alias,alias_norm) values(?,?,?)',(bid,alias,norm(alias)))
    c.commit();c.close()
    reconcile_unmatched_buyers(bid)
    return bid

def add_product(name,market_code,commission_value,price_local,local_mad):
    name=str(name or '').strip()
    if not name: raise ValueError('Product name is required')
    c=db();mid=market_id(c,market_code)
    if not mid:
        c.close();raise ValueError('Unknown market')
    commission=float(commission_value or 0);comm_usd=0 if market_code=='MAROC' else commission;comm_mad=commission if market_code=='MAROC' else 0
    c.execute('insert into products(name,name_norm,market_id,commission_usd,commission_mad,price_local,local_mad) values(?,?,?,?,?,?,?) on conflict(name_norm,market_id) do update set name=excluded.name,commission_usd=excluded.commission_usd,commission_mad=excluded.commission_mad,price_local=excluded.price_local,local_mad=excluded.local_mad',(name,norm(name),mid,comm_usd,comm_mad,float(price_local or 0),float(local_mad or 0)))
    product_id=c.execute('select id from products where name_norm=? and market_id=?',(norm(name),mid)).fetchone()['id']
    rules=c.execute('select * from commission_rules where product_id=? order by start_date',(product_id,)).fetchall();currency='MAD' if market_code=='MAROC' else 'USD'
    if not rules:
        c.execute('insert into commission_rules(product_id,start_date,end_date,amount,currency,note,created_at) values(?,?,?,?,?,?,?)',(product_id,'1900-01-01',None,commission,currency,'Initial product rate',datetime.now().isoformat(timespec='seconds')))
    elif len(rules)==1 and rules[0]['start_date']=='1900-01-01' and rules[0]['end_date'] is None:
        c.execute('update commission_rules set amount=?,currency=? where id=?',(commission,currency,rules[0]['id']))
    c.commit();c.close();recalculate_product_deliveries(product_id)


# Centralized conversion rates (local selling-price currency to MAD).
MARKET_CURRENCY={'MAROC':'MAD','RDC':'USD','MALI':'XOF','GUINEE':'GNF','CONGO':'XAF','CAMEROUN':'XAF','TOGO':'XOF','BENIN':'XOF','GABON':'XAF','TCHAD':'XAF','BURKINA_FASO':'XOF','LEBANON':'USD','TUNISIA':'TND'}
DEFAULT_CURRENCY_RATES={'MAD':1.0,'USD':9.4,'XOF':0.015,'XAF':0.015,'GNF':0.0011}

def ensure_currency_rates(c):
    c.execute('create table if not exists currency_rates(currency text primary key,mad_rate real,updated_at text)')
    for cur,rate in DEFAULT_CURRENCY_RATES.items():
        c.execute('insert or ignore into currency_rates(currency,mad_rate,updated_at) values(?,?,?)',(cur,rate,datetime.now().isoformat(timespec='seconds')))
    for cur in set(MARKET_CURRENCY.values()):
        c.execute('insert or ignore into currency_rates(currency,mad_rate,updated_at) values(?,?,?)',(cur,None,datetime.now().isoformat(timespec='seconds')))
    c.commit()

def list_currency_rates():
    c=db();ensure_currency_rates(c);rows=c.execute('select * from currency_rates order by currency').fetchall();c.close();return rows

def save_currency_rates(form):
    c=db();ensure_currency_rates(c)
    updates=[]
    for cur in set(MARKET_CURRENCY.values()):
        raw=str(form.get('rate_'+cur,'')).strip()
        if not raw:
            if cur=='MAD':raise ValueError('MAD must remain 1.0')
            val=None
        else:
            val=float(raw)
            if val<=0:raise ValueError('Currency rates must be positive')
        if cur=='MAD' and val!=1.0:raise ValueError('MAD must remain 1.0')
        updates.append((val,datetime.now().isoformat(timespec='seconds'),cur))
    for val,stamp,cur in updates:c.execute('update currency_rates set mad_rate=?,updated_at=? where currency=?',(val,stamp,cur))
    # Keep product conversion values in sync with the centralized currency setting.
    for code,cur in MARKET_CURRENCY.items():
        val=next(v for v,_,cc in updates if cc==cur)
        if val is not None:c.execute('update products set local_mad=? where market_id=(select id from markets where code=?)',(val,code))
    c.commit();c.close()

def edit_product_info(product_id,name,price,commission):
    name=str(name or '').strip();price=float(price);commission=float(commission)
    if not name or price<=0 or commission<0:raise ValueError('Invalid product name, price or commission')
    c=db();p=c.execute('select p.*,m.code market_code from products p join markets m on m.id=p.market_id where p.id=?',(product_id,)).fetchone()
    if not p:c.close();raise ValueError('Product not found')
    try:
        c.execute('update products set name=?,name_norm=?,price_local=?,commission_mad=?,commission_usd=? where id=?',(name,norm(name),price,commission if p['market_code']=='MAROC' else 0,0 if p['market_code']=='MAROC' else commission,product_id))
        c.execute('insert into product_offers(product_id,price,commission,created_at) values(?,?,?,?) on conflict(product_id,price) do update set commission=excluded.commission',(product_id,price,commission,datetime.now().isoformat(timespec='seconds')))
        c.commit()
    except Exception:c.rollback();raise
    finally:c.close()
    recalculate_offers(product_id)  # Synchronize affected imported orders and reviews.

def update_product_conversion(product_id,rate):
    rate=float(rate)
    if rate<=0:raise ValueError('Conversion must be positive')
    c=db();c.execute('update products set local_mad=? where id=?',(rate,product_id));c.commit();c.close();recalculate_offers(product_id)


def assign_buyer_alias(period_id,raw_name,buyer_id):
    """Manual review mapping; updates only unassigned records, across all periods."""
    raw_name=str(raw_name or '').strip(); key=norm(raw_name)
    if not key or key=='manual':raise ValueError('A valid source name is required')
    c=db()
    try:
        if not c.execute('select 1 from buyers where id=?',(buyer_id,)).fetchone():raise ValueError('Buyer not found')
        old=c.execute('select buyer_id from aliases where alias_norm=?',(key,)).fetchone()
        if old and old['buyer_id']!=buyer_id:raise ValueError('Alias already belongs to another buyer')
        named=c.execute('select id from buyers where name_norm=?',(key,)).fetchone()
        if named and named['id']!=buyer_id:raise ValueError('This is the official name of another buyer')
        c.execute('insert or ignore into aliases(buyer_id,alias,alias_norm) values(?,?,?)',(buyer_id,raw_name,key))
        c.commit()
    finally:c.close()
    return reconcile_unmatched_buyers(buyer_id)



def sync_review_center():
    """Repair unresolved buyer/product links and refresh commissions in all months.

    Never changes an existing manual country override or buyer assignment.
    Price-offer decisions are recalculated by the existing audited engine.
    """
    buyers=reconcile_unmatched_buyers()
    c=db()
    linked=0
    try:
        # A country can be assigned before the relevant product is created.
        # Link those older imported rows now that the product exists.
        rows=c.execute("""select d.id,d.market_id,d.product_raw,d.status
            from deliveries d where d.market_id is not null and d.product_id is null""").fetchall()
        for d in rows:
            product=lookup_product(c,d['market_id'],base_product_name(d['product_raw'] or ''))
            if not product:continue
            flags=[x.strip() for x in str(d['status'] or '').split(',')
                   if x.strip() and x.strip() not in
                   ('OK','MISSING PRODUCT/RATE','UNMATCHED OFFER PRICE','MISSING COMMISSION PERIOD')]
            c.execute('update deliveries set product_id=?,status=? where id=?',
                      (product['id'],', '.join(dict.fromkeys(flags)) or 'OK',d['id']))
            linked+=1
        c.commit()
    except Exception:
        c.rollback()
        raise
    finally:
        c.close()
    totals=sync_all_product_deliveries()
    totals['buyers_linked']=buyers['deliveries']
    totals['spend_linked']=buyers['spend']
    totals['products_linked']=linked
    return totals


def expedition_review_rows(period_id):
    c=db()
    rows=c.execute("""select d.id,d.source,d.source_row,d.tracking_number,d.order_id,d.buyer_raw,
        d.city,d.product_raw,d.price,d.delivery_date,d.market_id,m.name market_name
        from deliveries d left join markets m on m.id=d.market_id
        where d.period_id=? and d.source='GLOBAL' and d.market_id is null
          and lower(d.city) like '%exp%dition%'
        order by d.id""",(period_id,)).fetchall()
    c.close();return [dict(r) for r in rows]


def assign_delivery_country(period_id,delivery_id,market_code):
    """One tracking-specific override; never creates a global city mapping."""
    c=db()
    try:
        d=c.execute('select * from deliveries where id=? and period_id=? and source="GLOBAL"',(delivery_id,period_id)).fetchone()
        if not d:raise ValueError('Delivery not found in this period')
        if 'expedition' not in norm(d['city']):raise ValueError('Only Expedition rows can be assigned here')
        mid=market_id(c,market_code)
        if not mid:raise ValueError('Invalid country')
        key=norm(d['tracking_number'])
        if not key:raise ValueError('Tracking number required for persistent override')
        collision=c.execute('select count(*) n from deliveries where period_id=? and source="GLOBAL" and tracking_number=?',(period_id,d['tracking_number'])).fetchone()['n']
        if collision!=1:raise ValueError('Tracking number is not unique; cannot safely save override')
        c.execute('insert into delivery_market_overrides(period_id,source,tracking_key,market_id,decided_at) values(?,?,?,?,?) on conflict(period_id,source,tracking_key) do update set market_id=excluded.market_id,decided_at=excluded.decided_at',(period_id,'GLOBAL',key,mid,datetime.now().isoformat(timespec='seconds')))
        prod=lookup_product(c,mid,base_product_name(d['product_raw'] or ''))
        resolved_buyer=d['buyer_id'] or find_buyer(c,d['buyer_raw'])
        code=market_code; usd=mad=baseprice=rate=candidate=paid=0.0;decision='NONE';pid=None
        status=[v.strip() for v in str(d['status'] or '').split(',') if v.strip() not in ('OK','UNMAPPED COUNTRY','MISSING PRODUCT/RATE','UNMATCHED OFFER PRICE','INFERRED UPSELL - VERIFY QUANTITY','MISSING COMMISSION PERIOD') and (v.strip()!='UNMATCHED BUYER' or not resolved_buyer)]
        if not resolved_buyer and 'UNMATCHED BUYER' not in status:status.append('UNMATCHED BUYER')
        if prod:
            pid=prod['id'];rate=float(prod['local_mad'] or 0)
            offer,remise,multi,classification=classify_sale(c,pid,d['product_raw'] or '',float(d['price'] or 0))
            if offer:
                baseprice=float(offer['price']);usd,mad=(0,float(offer['commission'])) if code=='MAROC' else (float(offer['commission']),0)
            else:status.append('UNMATCHED OFFER PRICE')
            if classification=='HIGH_PRICE_REVIEW':status.append('INFERRED UPSELL - VERIFY QUANTITY')
            settings=c.execute('select * from settings where period_id=?',(period_id,)).fetchone()
            candidate=upsell_values(code,settings,baseprice,float(d['price'] or 0),rate,multi)
            if candidate and code in AFRICA_CODES:
                decision=d['upsell_decision'] if d['upsell_decision'] in ('APPROVED','REJECTED') else 'PENDING'
                paid=candidate if decision=='APPROVED' else 0
            elif candidate and code=='MAROC':decision='AUTO';paid=candidate
            if remise and not multi and offer and resolved_buyer:
                gap=baseprice-float(d['price'] or 0)
                c.execute("""insert into remise_reviews(delivery_id,period_id,buyer_id,product_id,reference_price,delivered_price,gap_local,rate_mad,gap_mad,decision)
                    values(?,?,?,?,?,?,?,?,?,'PENDING') on conflict(delivery_id) do update set buyer_id=excluded.buyer_id,product_id=excluded.product_id,reference_price=excluded.reference_price,delivered_price=excluded.delivered_price,gap_local=excluded.gap_local,rate_mad=excluded.rate_mad,gap_mad=excluded.gap_mad,decision=case when remise_reviews.reference_price=excluded.reference_price and remise_reviews.delivered_price=excluded.delivered_price then remise_reviews.decision else 'PENDING' end""",(delivery_id,period_id,resolved_buyer,pid,baseprice,float(d['price'] or 0),gap,rate,round(gap*rate,4)))
            else:c.execute('delete from remise_reviews where delivery_id=?',(delivery_id,))
        else:
            status.append('MISSING PRODUCT/RATE');c.execute('delete from remise_reviews where delivery_id=?',(delivery_id,))
        c.execute("""update deliveries set market_id=?,buyer_id=?,product_id=?,commission_rule_id=NULL,base_commission_usd=?,base_commission_mad=?,base_price_local=?,local_mad=?,upsell_candidate_mad=?,upsell_mad=?,upsell_decision=?,status=? where id=?""",(mid,resolved_buyer,pid,usd,mad,baseprice,rate,candidate,paid,decision,', '.join(dict.fromkeys(status)) or 'OK',delivery_id))
        c.commit()
    except Exception:
        c.rollback();raise
    finally:c.close()
    # Refresh linked delivery financial fields with the shared price-offer engine.
    if pid:recalculate_offers(pid)


def rebuild_period_upsells(period_id, apply=False):
    # Recalculate existing upsells while preserving African decisions and base commissions.
    c=db()
    try:
        st=c.execute('select * from settings where period_id=?',(period_id,)).fetchone()
        if st is None:raise ValueError('Period settings missing')
        rows=c.execute('''select d.*,m.code market_code,p.local_mad product_rate
            from deliveries d left join markets m on m.id=d.market_id
            left join products p on p.id=d.product_id where d.period_id=?''',(period_id,)).fetchall()
        report={'total':len(rows),'candidates':0,'africa':0,'morocco':0,'missing_product':0,'missing_rate':0,'changed':0,'africa_pending':0,'morocco_auto_mad':0.0,'africa_potential_mad':0.0}
        if apply:c.execute('begin immediate')
        for d in rows:
            code=d['market_code']
            if code not in AFRICA_CODES and code!='MAROC':continue
            if not d['product_id']:
                report['missing_product']+=1;continue
            rate=effective_price_rate(c,code,d['product_rate'])
            if rate<=0:
                report['missing_rate']+=1;continue
            offer,is_remise,multi,reason=classify_sale(c,d['product_id'],d['product_raw'],float(d['price'] or 0))
            if not offer:continue
            base=float(offer['price'] or 0)
            candidate=upsell_values(code,st,base,float(d['price'] or 0),rate,multi)
            old_dec=(d['upsell_decision'] or 'NONE').upper()
            if candidate>0:
                report['candidates']+=1
                if code=='MAROC':report['morocco']+=1;report['morocco_auto_mad']+=candidate
                else:report['africa']+=1;report['africa_potential_mad']+=candidate
            if code=='MAROC':decision='AUTO' if candidate>0 else 'NONE';paid=candidate
            elif candidate>0:
                decision=old_dec if old_dec in ('APPROVED','REJECTED') else 'PENDING'
                paid=candidate if decision=='APPROVED' else 0.0
                if decision=='PENDING':report['africa_pending']+=1
            else:decision='NONE';paid=0.0
            if abs(float(d['upsell_candidate_mad'] or 0)-candidate)>.0001 or abs(float(d['upsell_mad'] or 0)-paid)>.0001 or old_dec!=decision:
                report['changed']+=1
                if apply:
                    c.execute('''update deliveries set upsell_candidate_mad=?,upsell_mad=?,upsell_decision=?,base_price_local=? where id=?''',(candidate,paid,decision,base,d['id']))
        if apply:c.commit()
        return report
    except Exception:
        if apply:c.rollback()
        raise
    finally:c.close()
