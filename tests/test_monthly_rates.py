"""Regression: saving USD/USDT rates immediately changes payouts without re-import."""
import os, tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    os.environ['DATA_DIR']=folder
    os.environ['DB_PATH']=str(Path(folder)/'rates-test.db')
    os.environ['UPLOAD_DIR']=str(Path(folder)/'uploads')
    import app, server
    app.init_db()
    pid=app.ensure_period(2026,10)
    other=app.ensure_period(2026,11)
    c=app.db()
    buyer=c.execute('select id from buyers limit 1').fetchone()['id']
    market=c.execute("select id from markets where code='RDC'").fetchone()['id']
    c.execute("""insert into deliveries(period_id,buyer_id,market_id,base_commission_usd,base_commission_mad,upsell_mad)
                 values(?,?,?,10,0,0)""",(pid,buyer,market))
    c.execute("insert into spend(period_id,buyer_id,market_id,spend_usd) values(?,?,?,2)",(pid,buyer,market))
    c.execute("insert into adjustments(period_id,buyer_id,usdt_sent,test_spend) values(?,?,5,1)",(pid,buyer))
    c.commit()
    c.close()
    before=app.buyer_calc(pid,buyer)
    unchanged=app.buyer_calc(other,buyer)
    form={'maroc_spend_mad':'9.77','other_usd_mad':'10.00','usdt_mad':'11.00',
          'upsell_maroc':'20','upsell_africa':'25','remise_pct':'80'}
    result=app.save_monthly_settings(pid,form)
    after=app.buyer_calc(pid,buyer)
    assert abs(before['base_mad']-94)<.001, before
    assert abs(after['base_mad']-100)<.001, after
    assert abs(after['spend_mad']-20)<.001, after
    assert abs(after['deductible_mad']-44)<.001, after
    assert abs(after['final']-56)<.001, after
    assert result['buyers_updated']==1, result
    assert abs(result['after_total']-result['before_total']-1.08)<.001, result
    assert app.buyer_calc(other,buyer)['final']==unchanged['final']
    html=server.settings_page(pid,'Verified sync').decode()
    assert 'Verified sync' in html and 'selected month' in html
    assert 'action="/settings/' in html
    try:
        app.save_monthly_settings(pid,{**form,'usdt_mad':'0'})
    except ValueError:
        pass
    else:
        raise AssertionError('Invalid rate was accepted')
    assert abs(app.buyer_calc(pid,buyer)['final']-56)<.001
    print('PASS: monthly USD and USDT rates immediately recalculate financial views')
