"""Regression: test spend reduces USDT payout deduction exactly once; unit commissions reflect actual delivered offers."""
import os
import tempfile
from pathlib import Path
from openpyxl import load_workbook

tmp=tempfile.TemporaryDirectory()
os.environ["DATA_DIR"]=tmp.name
os.environ["DB_PATH"]=str(Path(tmp.name)/"payout.sqlite3")
os.environ["UPLOAD_DIR"]=str(Path(tmp.name)/"uploads")

import app
import server

app.init_db()
pid=app.ensure_period(2026,9)
c=app.db()
buyer=c.execute("select id from buyers where name='Mohamed Boussous'").fetchone()["id"]
market=app.market_id(c,"RDC")
c.execute("""insert into products(name,name_norm,market_id,commission_usd,price_local,local_mad)
    values(?,?,?,?,?,?)""",("Test Product",app.norm("Test Product"),market,12,32,9.4))
product=c.execute("select last_insert_rowid() id").fetchone()["id"]
for price,commission in ((30,10),(32,12)):
    c.execute("insert into product_offers(product_id,price,commission) values(?,?,?)",(product,price,commission))
    c.execute("""insert into deliveries(period_id,source,tracking_number,buyer_id,market_id,
        product_id,product_raw,product_norm,price,base_commission_usd,status)
        values(?,'GLOBAL',?,?,?,?,?,?,?,?,'OK')""",
        (pid,str(price),buyer,market,product,"Test Product",app.norm("Test Product"),price,commission))
c.execute("insert into adjustments(period_id,buyer_id,usdt_sent,test_spend) values(?,?,?,?)",
    (pid,buyer,7000,63))
c.commit()
c.close()

x=app.buyer_calc(pid,buyer)
assert x["deductible_usdt"]==6937,x["deductible_usdt"]
assert abs(x["deductible_mad"]-6937*x["settings"]["usdt_mad"])<.00001
assert x["adj"]["usdt_sent"]==7000
assert x["adj"]["test_spend"]==63
assert len(x["products"])==1
p=x["products"][0]
assert p["unit_commissions"]==[10,12],p
assert p["unit_currency"]=="USD",p
assert p["deliveries"]==2,p

original_final=x["final"]
c=app.db()
c.execute("update adjustments set test_spend=0 where period_id=? and buyer_id=?",(pid,buyer))
c.commit();c.close()
baseline=app.buyer_calc(pid,buyer)
assert abs(x["final"]-baseline["final"]-63*x["settings"]["usdt_mad"])<.00001,(x["final"],baseline["final"])
# Reconciliation must still use gross sent (historical wallet accounting).
assert abs(x["recon_gap"]-baseline["recon_gap"]+63)<.00001
c=app.db()
c.execute("update adjustments set test_spend=63 where period_id=? and buyer_id=?",(pid,buyer))
c.commit();c.close()

token=server.REQUEST_USER.set({"role":"ADMIN","name":"Admin"})
html=server.buyer_page(pid,buyer).decode()
server.REQUEST_USER.reset(token)
assert "Commission / 1 PC" in html
assert "10.00 / 12.00 USD" in html
assert "6,937.00" in html
assert "Net USDT after test spend" in html
assert "Net USDT deduction base" in html

out=Path(tmp.name)/"commission.xlsx"
app.export_summary(pid,out)
ws=load_workbook(out,read_only=True).active
headers=[cell.value for cell in next(ws.iter_rows(max_row=1))]
assert "Test Spend USD" in headers
assert "Net USDT Deduction Base" in headers
row=next(row for row in list(ws.iter_rows(values_only=True))[1:] if row[0]=="Mohamed Boussous")
assert row[headers.index("USDT Sent")]==7000
assert row[headers.index("Test Spend USD")]==63
assert row[headers.index("Net USDT Deduction Base")]==6937
assert abs(row[headers.index("USDT Deduction MAD")]-x["deductible_mad"])<.00001

c=app.db()
c.execute("update adjustments set usdt_sent=20,test_spend=63 where period_id=? and buyer_id=?",(pid,buyer))
c.commit();c.close()
clamped=app.buyer_calc(pid,buyer)
assert clamped["deductible_usdt"]==0
assert clamped["deductible_mad"]==0
assert original_final!=baseline["final"]
print("PASS: 7000-63=6937; MAD deduction, payout, reconciliation, multi-offer unit commissions, buyer UI and export")
tmp.cleanup()
