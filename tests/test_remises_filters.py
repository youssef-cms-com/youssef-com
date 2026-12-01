"""Regression checks for Remises Review search and filters."""
import os
import tempfile
from pathlib import Path

tmp=tempfile.TemporaryDirectory()
os.environ["DATA_DIR"]=tmp.name
os.environ["DB_PATH"]=str(Path(tmp.name)/"remises-test.sqlite3")
os.environ["UPLOAD_DIR"]=str(Path(tmp.name)/"uploads")

import app
import server

app.init_db()
pid=app.ensure_period(2026,9)
c=app.db()
buyer=c.execute("select id from buyers limit 1").fetchone()["id"]
m=app.market_id(c,"MAROC")
c.execute("insert into products(name,name_norm,market_id,commission_mad,price_local,local_mad) values(?,?,?,?,?,?)",("Test Earphones",app.norm("Test Earphones"),m,50,299,1))
product=c.execute("select last_insert_rowid() id").fetchone()["id"]
for tracking,raw,price in (("TRACK-ONE","Test Earphones",280),("TRACK-TWO","Test Earphones",270)):
    c.execute("""insert into deliveries(period_id,source,tracking_number,buyer_id,market_id,
    product_id,product_raw,price,status) values(?, 'MAROC',?,?,?,?,?,?,'OK')""",
    (pid,tracking,buyer,m,product,raw,price))
    did=c.execute("select last_insert_rowid() id").fetchone()["id"]
    c.execute("""insert into remise_reviews(delivery_id,period_id,buyer_id,product_id,reference_price,
    delivered_price,gap_local,rate_mad,gap_mad,decision)
    values(?,?,?,?,?,?,?,?,?,'PENDING')""",
    (did,pid,buyer,product,299,price,299-price,1,299-price))
c.commit()
c.execute("""update remise_reviews set decision='REJECTED'
    where delivery_id in (select id from deliveries where tracking_number='TRACK-TWO')""")
c.commit()
before=c.execute("select count(*) n from remise_reviews where period_id=?",(pid,)).fetchone()["n"]
c.close()

ctx=server.REQUEST_USER.set({"role":"ADMIN","name":"Admin"})
page=server.remises_page(pid).decode("utf-8")
server.REQUEST_USER.reset(ctx)
assert 'id="remises-search"' in page
assert 'id="remises-buyer"' in page
assert 'id="remises-product"' in page
assert 'id="remises-status"' in page
assert 'id="remises-clear"' in page
assert 'id="remises-visible-count"' in page
assert 'data-remise-row' in page
assert 'data-search=' in page
assert "TRACK-ONE" in page and "TRACK-TWO" in page
assert 'name="decision" value="APPROVED"' in page
assert 'name="decision" value="REJECTED"' in page
assert 'All media buyers' in page and 'All products' in page
assert 'filterRows()' in page and "addEventListener('click'" in page
assert 'data-status="REJECTED"' in page
assert 'background:#fff0f0;color:#9f2626;' in page
assert '<strong style="color:#b91c1c">REJECTED</strong>' in page
assert 'Pending Remises MAD' in page
assert '80% of Pending MAD' in page
assert 'remises-projected-mad' in page
c=app.db()
assert c.execute("select count(*) n from remise_reviews where period_id=?",(pid,)).fetchone()["n"]==before
c.close()
print("PASS: searchable/remise-filterable page, approval forms retained, no database mutation")
tmp.cleanup()
