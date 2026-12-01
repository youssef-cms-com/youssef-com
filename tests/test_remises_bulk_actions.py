"""Bulk Remises Review changes selected IDs only, is month scoped, and remains atomic."""
import os
import tempfile
from pathlib import Path

tmp=tempfile.TemporaryDirectory()
os.environ["DATA_DIR"]=tmp.name
os.environ["DB_PATH"]=str(Path(tmp.name)/"bulk.sqlite3")
os.environ["UPLOAD_DIR"]=str(Path(tmp.name)/"uploads")
import app
import server

app.init_db()
month=app.ensure_period(2026,9)
other=app.ensure_period(2026,8)
c=app.db()
buyer=c.execute("select id from buyers limit 1").fetchone()["id"]
market=app.market_id(c,"MAROC")
c.execute("insert into products(name,name_norm,market_id,commission_mad,price_local,local_mad) values(?,?,?,?,?,?)",
          ("Bulk Test",app.norm("Bulk Test"),market,30,299,1))
product=c.execute("select last_insert_rowid() id").fetchone()["id"]
ids=[]
for period,track in [(month,"B-1"),(month,"B-2"),(month,"B-3"),(other,"OTHER")]:
    c.execute("""insert into deliveries(period_id,source,tracking_number,buyer_id,market_id,
       product_id,product_raw,price,status) values(?,'MAROC',?,?,?,?,?,280,'OK')""",
       (period,track,buyer,market,product,"Bulk Test"))
    did=c.execute("select last_insert_rowid() id").fetchone()["id"]
    c.execute("""insert into remise_reviews(delivery_id,period_id,buyer_id,product_id,
       reference_price,delivered_price,gap_local,rate_mad,gap_mad,decision)
       values(?,?,?,?,299,280,19,1,19,'PENDING')""",(did,period,buyer,product))
    ids.append(c.execute("select last_insert_rowid() id").fetchone()["id"])
c.commit();c.close()

changed=app.decide_remise(month,[str(ids[0]),str(ids[1]),str(ids[1])],"APPROVED")
assert changed==2
c=app.db()
def get(rid):
    return c.execute("select decision,decided_at from remise_reviews where id=?",(rid,)).fetchone()
assert get(ids[0])["decision"]=="APPROVED"
assert get(ids[1])["decision"]=="APPROVED"
assert get(ids[2])["decision"]=="PENDING"
assert get(ids[3])["decision"]=="PENDING"
assert app.buyer_calc(month,buyer)["adj"]["approved_remise_mad"]==38
c.close()

# Atomic protection: foreign-month selected ID invalidates the entire batch.
try:
    app.decide_remise(month,[ids[0],ids[3]],"REJECTED")
    raise AssertionError("Wrong-month ID accepted")
except ValueError:
    pass
c=app.db()
assert get(ids[0])["decision"]=="APPROVED"
c.close()

assert app.decide_remise(month,[ids[0],ids[1]],"REJECTED")==2
c=app.db()
assert get(ids[0])["decision"]=="REJECTED"
assert get(ids[1])["decision"]=="REJECTED"
assert app.buyer_calc(month,buyer)["adj"]["approved_remise_mad"]==0
c.close()
assert app.decide_remise(month,[ids[0],ids[1]],"PENDING")==2
c=app.db()
assert get(ids[0])["decision"]=="PENDING"
assert get(ids[0])["decided_at"] is None
assert get(ids[2])["decision"]=="PENDING"
assert get(ids[3])["decision"]=="PENDING"
c.close()
for vals,decision in [([], "APPROVED"),([ids[0]],"WRONG"),(["not-an-id"],"REJECTED")]:
    try:
        app.decide_remise(month,vals,decision)
        raise AssertionError("Invalid batch accepted")
    except ValueError:
        pass

ctx=server.REQUEST_USER.set({"role":"ADMIN","name":"Admin"})
html=server.remises_page(month).decode()
server.REQUEST_USER.reset(ctx)
assert 'id="remises-select-all"' in html
assert 'id="remises-selected-count"' in html
assert 'name="selected_ids"' in html
assert 'action="/remises/bulk/' in html
assert 'name="decision" value="APPROVED" data-remise-bulk' in html
assert 'name="decision" value="REJECTED" data-remise-bulk' in html
assert 'name="decision" value="PENDING" data-remise-bulk' in html
assert 'class="remise-select"' in html
print("PASS: bulk approve/reject/pending, existing payout, month scoping, atomic validation and UI")
tmp.cleanup()
