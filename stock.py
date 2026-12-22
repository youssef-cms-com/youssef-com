"""Daily stock: reads the Africa and Morocco stock workbooks and serves the
current stock per product, country and city.

* Africa file: one sheet per country, title like "RDC 21-12-26", then a header
  row "Ref | PRODUITS | <city> | <city> ...".
* Morocco file: a "REFERENCE | QUANTITE" list (no ref number, city or date).

Each upload is kept separately. The current stock of a country is the one from
its most recent upload, so a file without a country never wipes that country,
and deleting a wrong upload brings the previous stock back.
"""
from __future__ import annotations
import io, json, re, unicodedata
from datetime import date, datetime, timezone
from pathlib import Path
from openpyxl import load_workbook
from app import COUNTRY_TEXT, DATA_DIR, MARKETS, db

KINDS={'AFRICA':'Afrique','MAROC':'Maroc'}
LOW_STOCK=5            # fewer units than this is shown as low stock
KEEP_UPLOADS=30        # per file type
MAX_FILE=15*1024*1024
MAX_IMAGE=2*1024*1024
MARKET_NAMES={'MAROC':'Maroc','RDC':'RDC','MALI':'Mali','GUINEE':'Guinée','CONGO':'Congo','CAMEROUN':'Cameroun','TOGO':'Togo','BENIN':'Bénin','GABON':'Gabon','TCHAD':'Tchad','BURKINA_FASO':'Burkina Faso','LEBANON':'Liban','TUNISIA':'Tunisie'}
CITY_NAMES={'pn':'Pointe-Noire','pointe-noire':'Pointe-Noire','yaounde':'Yaoundé','nzerekore':'Nzérékoré'}
IMAGE_DIR=Path(DATA_DIR)/'stock_images'
BUNDLED_DIR=Path(__file__).resolve().parent/'static'/'products'

SCHEMA='''
create table if not exists stock_uploads(id integer primary key,kind text not null,filename text,uploaded_at text not null,
    uploaded_by text,warnings text default '[]');
create table if not exists stock_markets(upload_id int not null,market_code text not null,stock_date text,products int,units int,
    primary key(upload_id,market_code));
create table if not exists stock_rows(id integer primary key,upload_id int not null,market_code text not null,city text not null default '',
    ref text not null default '',name text not null,qty int not null);
create index if not exists idx_stock_rows_market on stock_rows(market_code,upload_id);
create table if not exists stock_images(product_key text primary key,filename text not null,updated_at text,updated_by text);
'''

def ensure_schema():
    c=db()
    try:c.executescript(SCHEMA);c.commit()
    finally:c.close()

def slug(s):
    s=unicodedata.normalize('NFKD',str(s or '')).encode('ascii','ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+','-',s).strip('-')

def _text(v):return re.sub(r'\s+',' ',str(v if v is not None else '')).strip()

def _ref(v):
    if isinstance(v,float) and v.is_integer():v=int(v)
    return _text(v)

def _qty(v):
    """Whole units, or None when the cell is not a number."""
    if v is None or _text(v)=='':return 0
    if isinstance(v,bool):return None
    try:return int(round(float(v if isinstance(v,(int,float)) else _text(v).replace(' ','').replace(',','.'))))
    except (ValueError,OverflowError):return None

def _date(text):
    """Day-first date found in a title such as 'Mali 22-12-26'."""
    m=re.search(r'(?<!\d)(\d{1,2})[-/. ](\d{1,2})[-/. ](\d{4}|\d{2})(?!\d)',_text(text))
    if not m:return None
    d,mo,y=(int(x) for x in m.groups())
    try:return date(y+2000 if y<100 else y,mo,d).isoformat()
    except ValueError:return None

def _market(text):
    words=slug(text).split('-')
    for key,code in COUNTRY_TEXT.items():
        if key in words:return code
    return None

def _city(header,market):
    h=_text(header);s=slug(h)
    # Single-warehouse sheets repeat the country name as the column title.
    if _market(h)==market or s==slug(MARKET_NAMES.get(market)):return ''
    return CITY_NAMES.get(s,h.title())

def parse_workbook(data):
    """bytes -> {'kind','markets':{code:date},'rows':[(market,city,ref,name,qty)],'warnings':[...]}"""
    try:wb=load_workbook(io.BytesIO(data),read_only=False,data_only=True)
    except Exception:raise ValueError('Fichier illisible : envoyez un fichier Excel .xlsx.')
    kinds=set();markets={};rows={};warnings=[];numbers=0
    for ws in wb.worksheets:
        grid=[list(r) for r in ws.iter_rows(values_only=True)]
        head=kind=None
        for i,r in enumerate(grid[:30]):
            cells=[slug(v) for v in r]
            if len(cells)<2:continue
            if cells[0]=='ref' and cells[1].startswith('produit'):head,kind=i,'AFRICA';break
            if cells[0].startswith('reference') and cells[1].startswith('quantite'):head,kind=i,'MAROC';break
        if head is None:
            if any(_text(v) for r in grid for v in r):warnings.append(f'Feuille « {ws.title} » ignorée : colonnes non reconnues.')
            continue
        kinds.add(kind)
        title=' '.join(_text(v) for r in grid[:head] for v in r if v is not None)
        if kind=='MAROC':
            code='MAROC';cols=[(1,'')];name_col=0
        else:
            code=_market(ws.title) or _market(title)
            if not code:warnings.append(f'Feuille « {ws.title} » ignorée : pays inconnu.');continue
            cols=[(j,_city(v,code)) for j,v in enumerate(grid[head]) if j>1 and _text(v)];name_col=1
            if not cols:warnings.append(f'Feuille « {ws.title} » ignorée : aucune colonne de quantité.');continue
        if code in markets:warnings.append(f'{MARKET_NAMES.get(code,code)} apparaît dans plusieurs feuilles : quantités additionnées.')
        markets[code]=_date(title) or _date(ws.title) or markets.get(code)
        for i,r in enumerate(grid[head+1:],head+2):
            name=_text(r[name_col]) if len(r)>name_col else ''
            if not name:
                if any(_text(v) for v in r):warnings.append(f'{ws.title}, ligne {i} : produit sans nom, ignoré.')
                continue
            ref=_ref(r[0]) if kind=='AFRICA' else ''
            for j,city in cols:
                raw=r[j] if j<len(r) else None;q=_qty(raw)
                if q is None:warnings.append(f'{ws.title}, ligne {i} ({name}) : quantité « {_text(raw)} » non numérique, comptée 0.');q=0
                elif q<0:warnings.append(f'{ws.title}, ligne {i} ({name}) : quantité négative ({q}), comptée 0.');q=0
                elif raw is not None:numbers+=1
                k=(code,city,ref,name);rows[k]=rows.get(k,0)+q
    if not rows:raise ValueError('Aucun stock trouvé : le fichier doit contenir « Ref / PRODUITS / villes » (Afrique) ou « REFERENCE / QUANTITE » (Maroc).')
    if len(kinds)>1:raise ValueError('Ce fichier mélange les formats Afrique et Maroc : envoyez-les séparément.')
    if not numbers:raise ValueError('Aucune quantité lisible dans ce fichier : ouvrez-le dans Excel, enregistrez-le, puis renvoyez-le.')
    return {'kind':kinds.pop(),'markets':markets,'rows':[(*k,q) for k,q in rows.items()],'warnings':warnings}

def save_upload(filename,data,user=''):
    if len(data)>MAX_FILE:raise ValueError('Fichier trop lourd (15 Mo maximum).')
    x=parse_workbook(data);c=db()
    try:
        cur=c.execute('insert into stock_uploads(kind,filename,uploaded_at,uploaded_by,warnings) values(?,?,?,?,?)',
            (x['kind'],Path(filename or 'stock.xlsx').name[:200],datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),user,json.dumps(x['warnings'][:50],ensure_ascii=False)))
        uid=cur.lastrowid
        c.executemany('insert into stock_rows(upload_id,market_code,city,ref,name,qty) values(?,?,?,?,?,?)',[(uid,*r) for r in x['rows']])
        for code,day in x['markets'].items():
            mine=[r for r in x['rows'] if r[0]==code]
            c.execute('insert into stock_markets values(?,?,?,?,?)',(uid,code,day,len({(r[2],r[3]) for r in mine}),sum(r[4] for r in mine)))
        # Old uploads go, except one that still holds a country's current stock.
        for r in c.execute('''select id from stock_uploads where kind=? and id not in (select id from stock_uploads where kind=? order by id desc limit ?)
            and id not in (select max(upload_id) from stock_markets group by market_code)''',(x['kind'],x['kind'],KEEP_UPLOADS)).fetchall():_remove(c,r['id'])
        c.commit();return uid
    except Exception:c.rollback();raise
    finally:c.close()

def _remove(c,uid):
    for t,col in (('stock_rows','upload_id'),('stock_markets','upload_id'),('stock_uploads','id')):c.execute(f'delete from {t} where {col}=?',(uid,))

def delete_upload(uid):
    c=db()
    try:_remove(c,int(uid));c.commit()
    finally:c.close()

def uploads(limit=60):
    """Newest first; each with its countries and what it replaced."""
    c=db()
    try:
        ups=[dict(r) for r in c.execute('select * from stock_uploads order by id desc limit ?',(limit,))]
        current={r['market_code']:r['u'] for r in c.execute('select market_code,max(upload_id) u from stock_markets group by market_code')}
        for u in ups:
            u['warnings']=json.loads(u['warnings'] or '[]');u['markets']=[]
            for m in c.execute('select * from stock_markets where upload_id=?',(u['id'],)):
                prev=c.execute('select units,stock_date from stock_markets where market_code=? and upload_id<? order by upload_id desc limit 1',(m['market_code'],u['id'])).fetchone()
                u['markets'].append({**dict(m),'name':MARKET_NAMES.get(m['market_code'],m['market_code']),'current':current.get(m['market_code'])==u['id'],
                    'prev_units':prev['units'] if prev else None,'prev_date':prev['stock_date'] if prev else None})
            u['units']=sum(m['units'] for m in u['markets'])
        return ups
    finally:c.close()

def bundled_images():
    try:return json.loads((BUNDLED_DIR/'index.json').read_text(encoding='utf-8'))
    except (OSError,ValueError):return {}

def current_stock():
    """{'markets':[...], 'products':[...]} for the stock page."""
    c=db()
    try:
        heads=c.execute('''select m.*,u.uploaded_at,u.kind from stock_markets m join stock_uploads u on u.id=m.upload_id
            where m.upload_id=(select max(upload_id) from stock_markets x where x.market_code=m.market_code)''').fetchall()
        rows=[]
        for h in heads:rows+=c.execute('select * from stock_rows where upload_id=? and market_code=? order by id',(h['upload_id'],h['market_code'])).fetchall()
        own={r['product_key']:r['filename'] for r in c.execute('select product_key,filename from stock_images')}
    finally:c.close()
    # One ref is one product everywhere, unless a sheet lists several names under it.
    per_sheet={}
    for r in rows:
        if r['ref']:per_sheet.setdefault((r['market_code'],r['ref']),set()).add(slug(r['name']))
    shared={ref for (_,ref),names in per_sheet.items() if len(names)>1}
    ref_key=lambda r:f"r-{slug(r['ref'])}"+(f"-{slug(r['name'])}" if r['ref'] in shared else '')
    by_name={}
    for r in rows:
        if r['ref']:by_name.setdefault(slug(r['name']),set()).add(ref_key(r))
    items={}
    for r in rows:
        if r['ref']:key=ref_key(r)
        else:  # Morocco has no ref: same name as an African product means same product
            match=by_name.get(slug(r['name']),());key=next(iter(match)) if len(match)==1 else 'n-'+slug(r['name'])
        p=items.setdefault(key,{'key':key,'ref':r['ref'],'names':{},'stock':{}})
        p['ref']=p['ref'] or r['ref'];p['names'][r['name']]=p['names'].get(r['name'],0)+1
        cities=p['stock'].setdefault(r['market_code'],{});cities[r['city']]=cities.get(r['city'],0)+r['qty']
    bundled=bundled_images();products=[]
    for p in items.values():
        img=None
        for k in [p['key']]+['n-'+slug(n) for n in p['names']]:
            if k in own:img='/stock-image/'+own[k];break
            if k in bundled:img='/static/products/'+bundled[k];break
        name=max(p['names'],key=lambda n:(p['names'][n],len(n)))
        products.append({'key':p['key'],'ref':p['ref'],'name':name,'aka':' '.join(p['names']),'img':img,
            'total':sum(sum(x.values()) for x in p['stock'].values()),'stock':{m:[[k,v] for k,v in x.items()] for m,x in p['stock'].items()}})
    products.sort(key=lambda p:(-p['total'],p['name'].lower()))
    order={code:i for i,(code,_,_) in enumerate(MARKETS)}
    markets=[]
    for h in sorted(heads,key=lambda h:order.get(h['market_code'],99)):
        code=h['market_code'];mine=[p for p in products if code in p['stock']]
        cities=[]
        for r in rows:
            if r['market_code']==code and r['city'] not in cities:cities.append(r['city'])
        markets.append({'code':code,'name':MARKET_NAMES.get(code,code),'kind':h['kind'],'date':h['stock_date'],'uploaded':h['uploaded_at'],'units':h['units'],
            'products':len(mine),'in_stock':sum(1 for p in mine if sum(v for _,v in p['stock'][code])>0),'cities':cities})
    return {'markets':markets,'products':products}

IMAGE_TYPES=((b'\xff\xd8\xff','jpg','image/jpeg'),(b'\x89PNG\r\n\x1a\n','png','image/png'),(b'RIFF','webp','image/webp'))

def save_image(key,data,user=''):
    if not re.fullmatch(r'[rn]-[a-z0-9-]{1,190}',key or ''):raise ValueError('Produit inconnu.')
    if len(data)>MAX_IMAGE:raise ValueError('Photo trop lourde (2 Mo maximum).')
    ext=next((e for sig,e,_ in IMAGE_TYPES if data.startswith(sig) and (e!='webp' or data[8:12]==b'WEBP')),None)
    if not ext:raise ValueError('Format non accepté : JPG, PNG ou WebP.')
    IMAGE_DIR.mkdir(parents=True,exist_ok=True)
    # New name on each change: browsers may cache the file for good.
    name=f"{key[:90]}.{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S%f')}.{ext}";(IMAGE_DIR/name).write_bytes(data)
    c=db()
    try:
        old=c.execute('select filename from stock_images where product_key=?',(key,)).fetchone()
        c.execute('insert into stock_images values(?,?,?,?) on conflict(product_key) do update set filename=excluded.filename,updated_at=excluded.updated_at,updated_by=excluded.updated_by',
            (key,name,datetime.now(timezone.utc).isoformat(timespec='seconds'),user));c.commit()
    finally:c.close()
    if old:(IMAGE_DIR/old['filename']).unlink(missing_ok=True)
    return '/stock-image/'+name

def image_file(name):
    """(bytes, content type) of an uploaded photo, or None."""
    if not re.fullmatch(r'[a-z0-9-]+\.\d+\.(jpg|png|webp)',name or ''):return None
    f=IMAGE_DIR/name
    return (f.read_bytes(),next(t for _,e,t in IMAGE_TYPES if name.endswith('.'+e))) if f.is_file() else None
