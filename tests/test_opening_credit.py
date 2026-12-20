"""Historical (pre-platform) credit is added to the cumulative payout only.

August: buyer generates 500 MAD. A credit of 1,200 MAD from May (before the
platform) is added to August.
  - month_final (August alone)   = +500
  - final (cumulative)           = 500 - 1,200 = -700 -> carried to September
September: buyer generates 300 MAD.
  - month_final = +300, final = 300 - 700 = -400
Deleting the credit restores the plain figures.
Also checks the daily deliveries chart KPIs stop at the last day with data.
"""
import os
import tempfile
from datetime import date
from pathlib import Path

tmp=tempfile.TemporaryDirectory()
os.environ["DATA_DIR"]=tmp.name
os.environ["DB_PATH"]=str(Path(tmp.name)/"opening-credit.sqlite3")
os.environ["UPLOAD_DIR"]=str(Path(tmp.name)/"uploads")

import app
import server
import mockup_dashboard

app.init_db()
aug=app.ensure_period(2026,8)
sep=app.ensure_period(2026,9)
c=app.db()
b1=c.execute("select id from buyers order by id limit 1").fetchone()["id"]
mar=app.market_id(c,"MAROC")
for pid,amount,tag in ((aug,500,"A"),(sep,300,"S")):
    c.execute("""insert into deliveries(period_id,source,tracking_number,buyer_id,market_id,
    product_raw,product_norm,price,base_commission_mad,status)
    values(?,'MAROC',?,?,?,'Item','item',300,?,'OK')""",(pid,"OC-"+tag,b1,mar,amount))
c.commit();c.close()

# Validation
for bad in (dict(source_month="2026-08"),dict(source_month="2026-13"),dict(amount="0"),dict(amount="abc"),dict(buyer_id="")):
    args=dict(buyer_id=b1,source_month="2026-05",amount="1200",apply_period_id=aug);args.update(bad)
    try:app.save_opening_credit(**args)
    except ValueError:pass
    else:raise AssertionError(f"accepted invalid credit {bad}")

app.save_opening_credit(b1,"2026-05","1,000",aug,"first entry","admin@test")
app.save_opening_credit(b1,"2026-05","1 200",aug,"corrected","admin@test")  # same month: replaces
rows=app.opening_credits()
assert len(rows)==1 and rows[0]["amount_mad"]==1200 and rows[0]["note"]=="corrected",rows
assert app.first_period_id()==aug

a=app.buyer_calc(aug,b1)
assert abs(a["opening_credit"]-1200)<1e-6 and a["carried_credit"]==0,a
assert abs(a["month_final"]-500)<1e-6,a["month_final"]
assert abs(a["final"]+700)<1e-6,a["final"]
s=app.buyer_calc(sep,b1)
assert abs(s["carried_credit"]-700)<1e-6 and s["opening_credit"]==0,s
assert abs(s["month_final"]-300)<1e-6 and abs(s["final"]+400)<1e-6,(s["month_final"],s["final"])

token=server.REQUEST_USER.set({"role":"ADMIN","name":"Admin","email":"admin@test"})
try:
    page=server.opening_credits_page(sep).decode("utf-8")
    buyer_html=server.buyer_page(aug,b1).decode("utf-8")
    assert "Crédits historiques" in server.nav(sep)
finally:
    server.REQUEST_USER.reset(token)
assert "Ajouter un crédit historique" in page and "2026-05" in page and "1,200.00" in page
assert "Crédit historique (avant plateforme)" in buyer_html and "MAD -700.00" in buyer_html

app.delete_opening_credit(rows[0]["id"])
assert app.opening_credits()==[]
assert abs(app.buyer_calc(aug,b1)["final"]-500)<1e-6
assert abs(app.buyer_calc(sep,b1)["final"]-300)<1e-6

# Deliveries chart: running month stops at the last day with data.
counts={1:10,2:20,3:30,8:40,9:50,10:60,11:70,12:80,13:90,14:100}
chart,kpis,note=mockup_dashboard.delivery_chart(counts,2026,12,31,today=date(2026,12,15))
assert '"last":14' in chart and "Projection fin de mois" in kpis
assert ">550<" in kpis and ">1,218<" in kpis  # total 550; 550/14*31 projected
assert "▲" in kpis and "490 vs 60" in kpis  # last 7 days vs the 7 before
chart,kpis,note=mockup_dashboard.delivery_chart(counts,2026,11,30,today=date(2026,12,15))
assert '"last":30' in chart and "Jours actifs" in kpis and "Projection" not in kpis
print("PASS: historical credit added to cumulative payout; delivery chart KPIs")
try:tmp.cleanup()
except PermissionError:pass
