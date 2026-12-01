"""Validate country-level remise totals and read-only cumulative credit balances."""
import os
import tempfile
from pathlib import Path

tmp=tempfile.TemporaryDirectory()
os.environ["DATA_DIR"]=tmp.name
os.environ["DB_PATH"]=str(Path(tmp.name)/"credit-remises.sqlite3")
os.environ["UPLOAD_DIR"]=str(Path(tmp.name)/"uploads")

import app
import server

app.init_db()
aug=app.ensure_period(2026,8)
sep=app.ensure_period(2026,9)
c=app.db()
buyers=c.execute("select id,name from buyers order by id limit 2").fetchall()
b1,b2=buyers[0]["id"],buyers[1]["id"]
mar=app.market_id(c,"MAROC")
gabon=app.market_id(c,"GABON")
rdc=app.market_id(c,"RDC")
# In August buyer1 owes 977 MAD (100 USDT converted at 9.77).
c.execute("insert into adjustments(period_id,buyer_id,usdt_sent) values(?,?,100)",(aug,b1))
# September generated commission pays down 500 MAD of that old debt.
c.execute("""insert into deliveries(period_id,source,tracking_number,buyer_id,market_id,
product_raw,product_norm,price,base_commission_mad,status)
values(?,'MAROC','CREDIT-500',?,?,'Credit Item','credit item',300,500,'OK')""",
(sep,b1,mar))

for code,mid,name,gap,rate,decision,tracking in (
    ("GABON",gabon,"Gabon Product",1000,.015,"APPROVED","REM-GABON"),
    ("MAROC",mar,"Morocco Product",4,1.0,"PENDING","REM-MAROC"),
    ("RDC",rdc,"RDC Product",5,9.4,"APPROVED","REM-RDC"),
):
    c.execute("""insert into products(name,name_norm,market_id,price_local,local_mad)
        values(?,?,?,?,?)""",(name,app.norm(name),mid,gap+100,rate))
    prod=c.execute("select last_insert_rowid() id").fetchone()["id"]
    c.execute("""insert into deliveries(period_id,source,tracking_number,buyer_id,market_id,
        product_id,product_raw,product_norm,price,status)
        values(?,'GLOBAL',?,?,?,?,?,?,?,'OK')""",
        (sep,tracking,b2,mid,prod,name,app.norm(name),100))
    did=c.execute("select last_insert_rowid() id").fetchone()["id"]
    c.execute("""insert into remise_reviews(delivery_id,period_id,buyer_id,product_id,
    reference_price,delivered_price,gap_local,rate_mad,gap_mad,decision)
    values(?,?,?,?,?,?,?,?,?,?)""",
    (did,sep,b2,prod,100+gap,100,gap,rate,gap*rate,decision))
c.commit()
c.close()

remises=app.remise_rows(sep)
assert len(remises)==3
by_market={row["market"]:row for row in remises}
assert by_market["GABON"]["currency"]=="XAF"
assert by_market["RDC"]["currency"]=="USD"
assert by_market["MAROC"]["currency"]=="MAD"
assert by_market["GABON"]["gap_mad"]==15
assert by_market["RDC"]["gap_mad"]==47
assert by_market["MAROC"]["gap_mad"]==4
assert all(not row["rate_changed"] for row in remises)

ledger=app.credit_ledger(sep)
first=next(x for x in ledger if x["buyer"]["id"]==b1)
assert abs(first["total_created"]-977)<.00001,first
assert abs(first["total_repaid"]-500)<.00001,first
assert abs(first["current_credit"]-477)<.00001,first
assert first["history"][0]["month"]=="2026-08"
assert abs(first["history"][1]["opening"]-977)<.00001
assert abs(first["history"][1]["repaid"]-500)<.00001
assert abs(first["history"][1]["closing"]-477)<.00001
assert len(app.credit_ledger(aug))>=1

token=server.REQUEST_USER.set({"role":"ADMIN","name":"Admin"})
html=server.remises_page(sep).decode("utf-8")
credit_html=server.credit_history_page(sep).decode("utf-8")
server.REQUEST_USER.reset(token)
assert "Remises by country &amp; currency" in html
assert "Pending local totals:" in html
assert "remises-projected-mad" in html
assert "Pending Remises MAD" in html
assert "80% of Pending MAD" in html
assert "remises-buyer" in html and "remises-product" in html
assert "data-country-totals=" in html
assert "data-mad-gap=" in html and "data-local-gap=" in html
assert "Gabon" in html and "RDC" in html and "Morocco" in html
assert "credit-search" in credit_html
assert "Credit History" in credit_html
assert "977.00" in credit_html and "477.00" in credit_html
assert "500.00" in credit_html
assert "Credit History" in server.nav(sep)
c=app.db()
assert c.execute("select count(*) from remise_reviews").fetchone()[0]==3
assert c.execute("select count(*) from adjustments").fetchone()[0]==1
c.close()
print("PASS: country/currency remise totals, MAD rate, filters, cumulative credit carry/paydown, read-only data")
tmp.cleanup()
