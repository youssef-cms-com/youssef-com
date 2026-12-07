"""Check Review Center city actions and missing product guardrails."""
import os,tempfile
from pathlib import Path
tmp=tempfile.TemporaryDirectory()
os.environ['DATA_DIR']=tmp.name
os.environ['DB_PATH']=str(Path(tmp.name)/'test.sqlite3')
os.environ['UPLOAD_DIR']=str(Path(tmp.name)/'uploads')
import app,server
app.init_db()
pid=app.ensure_period(2026,10)
c=app.db()
c.execute("""insert into deliveries(period_id,source,tracking_number,city,product_raw,product_norm,price,status)
 values(?,'GLOBAL','TEST-TATA','Tataouine','Example Product',?,22000,'UNMAPPED COUNTRY')""",(pid,app.norm('Example Product')))
c.execute("""insert into deliveries(period_id,source,tracking_number,city,product_raw,product_norm,price,status)
 values(?,'GLOBAL','TEST-EXP','Expédition','Example Product',?,22000,'UNMAPPED COUNTRY')""",(pid,app.norm('Example Product')))
c.commit();c.close()
html=server.review_page(pid).decode()
assert 'Save city &amp; sync' in html
assert '/review/city/'+str(pid) in html
assert 'Assign per order' in html
assert 'id="expedition-review"' in html
assert 'Assign country first' in html
assert '/cities/'+str(pid)+'#new-city' in html
app.add_city_mapping('Tataouine','TUNISIA')
html=server.review_page(pid).decode()
assert 'Example Product' in html
assert 'Add product' in html
assert 'Assign country first' in html
c=app.db()
r=c.execute("select market_id from deliveries where tracking_number='TEST-TATA'").fetchone()
assert r['market_id'] is not None
c.close()
print('PASS: city action, per-order Expedition, product unlock after mapping')
tmp.cleanup()
