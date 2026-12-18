"""Monthly final payout is shown next to the cumulative one.

August: buyer only spends 100 USDT -> final -977 MAD (becomes credit).
September: buyer generates 500 MAD.
  - month_final (this month alone)  = +500
  - final (cumulative, after credit) = 500 - 977 = -477
"""
import os
import tempfile
from pathlib import Path

tmp=tempfile.TemporaryDirectory()
os.environ["DATA_DIR"]=tmp.name
os.environ["DB_PATH"]=str(Path(tmp.name)/"month-final.sqlite3")
os.environ["UPLOAD_DIR"]=str(Path(tmp.name)/"uploads")

import app
import server

app.init_db()
aug=app.ensure_period(2026,8)
sep=app.ensure_period(2026,9)
c=app.db()
b1=c.execute("select id from buyers order by id limit 1").fetchone()["id"]
mar=app.market_id(c,"MAROC")
c.execute("insert into adjustments(period_id,buyer_id,usdt_sent) values(?,?,100)",(aug,b1))
c.execute("""insert into deliveries(period_id,source,tracking_number,buyer_id,market_id,
product_raw,product_norm,price,base_commission_mad,status)
values(?,'MAROC','MONTH-500',?,?,'Month Item','month item',300,500,'OK')""",(sep,b1,mar))
c.commit();c.close()

a=app.buyer_calc(aug,b1)
assert abs(a["final"]+977)<1e-6,a["final"]
assert abs(a["month_final"]+977)<1e-6,a["month_final"]  # first month: no carried credit

s=app.buyer_calc(sep,b1)
assert abs(s["auto_credit"]-977)<1e-6,s["auto_credit"]
assert abs(s["month_final"]-500)<1e-6,s["month_final"]
assert abs(s["final"]+477)<1e-6,s["final"]
assert abs(s["carry_forward"]-477)<1e-6  # carry still based on cumulative

hist=app.buyer_history(sep,b1)
assert [round(h["month_final"],2) for h in hist]==[-977.0,500.0],hist
assert [round(h["final"],2) for h in hist]==[-977.0,-477.0],hist

token=server.REQUEST_USER.set({"role":"ADMIN","name":"Admin"})
try:
    buyer_html=server.buyer_page(sep,b1).decode("utf-8")
    months_html=server.periods_page(sep).decode("utf-8")
    cards_html=server.buyers_page(sep).decode("utf-8")
    dash_html=server.dashboard(sep).decode("utf-8")
finally:
    server.REQUEST_USER.reset(token)
token=server.REQUEST_USER.set({"role":"MEDIA_BUYER_VIEWER","name":"Viewer","buyer_id":b1})
try:
    viewer_html=server.viewer_periods_page(sep).decode("utf-8")
finally:
    server.REQUEST_USER.reset(token)

assert "payout-pair" in buyer_html and "Ce mois" in buyer_html and "Cumulé" in buyer_html
assert "MAD 500.00" in buyer_html and "MAD -477.00" in buyer_html
assert "Final payout mois MAD" in buyer_html and "Final payout cumulé MAD" in buyer_html
assert "Payout Mois MAD" in months_html and "Payout Cumulé MAD" in months_html
assert "Payout mois" in cards_html and "Payout cumulé" in cards_html
assert "Payout mois MAD" in dash_html and "Payout cumulé MAD" in dash_html
assert "Final Payout Mois MAD" in viewer_html and "Final Payout Cumulé MAD" in viewer_html
print("PASS: monthly final payout shown beside cumulative payout")
try:tmp.cleanup()
except PermissionError:pass
