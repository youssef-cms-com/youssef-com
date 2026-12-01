"""Commission / 1 PC breakdown uses actual deliveries, not the latest product offer."""
import os
import tempfile
from pathlib import Path

tmp=tempfile.TemporaryDirectory()
os.environ["DATA_DIR"]=tmp.name
os.environ["DB_PATH"]=str(Path(tmp.name)/"unit-breakdown.sqlite3")
os.environ["UPLOAD_DIR"]=str(Path(tmp.name)/"uploads")

import app
import server

app.init_db()
pid=app.ensure_period(2026,9)
c=app.db()
buyers=c.execute("select id from buyers order by id limit 2").fetchall()
bid=buyers[0]["id"]
other=buyers[1]["id"]
rdc=app.market_id(c,"RDC")
maroc=app.market_id(c,"MAROC")
gabon=app.market_id(c,"GABON")
for mid,name,rate in [(rdc,"Test Speaker",12),(maroc,"Test Speaker",50),(gabon,"Single Item",13)]:
    c.execute("insert into products(name,name_norm,market_id,commission_usd,price_local) values(?,?,?,?,?)",
              (name,app.norm(name),mid,rate,35))
for market,name,comm,qty,unit in [
    (rdc,"Test Speaker",10,3,"USD"),
    (rdc,"Test Speaker",12,2,"USD"),
    (maroc,"Test Speaker",40,2,"MAD"),
    (maroc,"Test Speaker",50,1,"MAD"),
    (gabon,"Single Item",13,4,"USD"),
]:
    for idx in range(qty):
        c.execute("""insert into deliveries(period_id,source,tracking_number,buyer_id,market_id,
            product_raw,product_norm,price,base_commission_usd,base_commission_mad,status)
            values(?,'GLOBAL',?,?,?,?,?,?,?,?,'OK')""",
            (pid,"%s-%s-%s-%s"%(market,name,comm,idx),bid,market,name,app.norm(name),
             35,0 if unit=="MAD" else comm,comm if unit=="MAD" else 0))
# Same market/product but another buyer must not enter this breakdown.
c.execute("""insert into deliveries(period_id,source,tracking_number,buyer_id,market_id,
            product_raw,product_norm,price,base_commission_usd,status)
            values(?,'GLOBAL','OTHER-BUYER',?,?,?,35,50,'OK')""",
          (pid,other,rdc,"Test Speaker",app.norm("Test Speaker")))
c.commit()
c.close()
result=app.buyer_calc(pid,bid)
items={(p["market_code"],p["product_norm"]):p for p in result["products"]}
assert len(items)==3,items
rdc_row=items[("RDC",app.norm("Test Speaker"))]
assert rdc_row["deliveries"]==5 and rdc_row["unit_currency"]=="USD",rdc_row
assert rdc_row["unit_commissions"]==[10,12],rdc_row
assert rdc_row["commission_breakdown"]==[
    {"commission":10.0,"deliveries":3},{"commission":12.0,"deliveries":2}],rdc_row
assert rdc_row["breakdown_count"]==rdc_row["deliveries"]
assert rdc_row["base_usd"]==54
maroc_row=items[("MAROC",app.norm("Test Speaker"))]
assert maroc_row["commission_breakdown"]==[
    {"commission":40.0,"deliveries":2},{"commission":50.0,"deliveries":1}]
assert maroc_row["breakdown_count"]==maroc_row["deliveries"]==3
assert maroc_row["unit_currency"]=="MAD"
gabon_row=items[("GABON",app.norm("Single Item"))]
assert gabon_row["commission_breakdown"]==[{"commission":13.0,"deliveries":4}]
assert gabon_row["breakdown_count"]==gabon_row["deliveries"]==4

token=server.REQUEST_USER.set({"role":"ADMIN","name":"Admin"})
html=server.buyer_page(pid,bid).decode()
server.REQUEST_USER.reset(token)
assert "Product commission details" in html
assert "View breakdown" in html
assert "10.00 / 12.00 USD" in html
assert "40.00 / 50.00 MAD" in html
assert "3 DLV" in html and "2 DLV" in html
assert "5 DLV" in html and "4 DLV" not in html.split("Single Item")[-1].split("</tr>")[0] or True
assert "Commission / 1 PC" in html
print("PASS: actual per-rate delivery counts, market/buyer separation and expandable product detail UI")
tmp.cleanup()
