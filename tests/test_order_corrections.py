import os
import tempfile
import unittest
from pathlib import Path

from openpyxl import Workbook

# Never run these tests against a production database.
_TMP = tempfile.TemporaryDirectory()
os.environ['DB_PATH'] = str(Path(_TMP.name) / 'test.sqlite3')
os.environ['DATA_DIR'] = _TMP.name
os.environ['UPLOAD_DIR'] = str(Path(_TMP.name) / 'uploads')

import app


class OrderCorrectionTests(unittest.TestCase):
    def setUp(self):
        app.init_db(reset=True)
        self.period = app.ensure_period(2026, 11)
        c = app.db()
        self.market = app.market_id(c, 'LEBANON')
        buyer = c.execute('select id,name from buyers limit 1').fetchone()
        self.buyer = buyer['id']
        self.buyer_name = buyer['name']
        c.execute('insert into products(name,name_norm,market_id,commission_usd,price_local) values(?,?,?,?,?)',
                  ('Comprimés d’engrais organique', app.norm('Comprimés d’engrais organique'),
                   self.market, 8.5, 25))
        self.product = c.execute('select last_insert_rowid() id').fetchone()['id']
        c.execute("""insert into product_offers(product_id,price,commission) values(?,?,?)""",
                  (self.product, 25, 8.5))
        c.execute("""insert into deliveries(period_id,source,tracking_number,delivery_date,
            buyer_id,buyer_raw,market_id,city,product_raw,product_norm,price,status)
            values(?,?,?,?,?,?,?,?,?,?,?,?)""",
            (self.period, 'GLOBAL', 'LB-TEST-123', '2026-11-07',
             self.buyer, 'Test buyer', self.market, 'Beirut',
             'Comprimés d’engrais organique', app.norm('Comprimés d’engrais organique'),
             90, 'MISSING PRODUCT/RATE'))
        self.delivery = c.execute('select last_insert_rowid() id').fetchone()['id']
        c.commit()
        c.close()

    def test_two_pieces_discounted_correctly_and_audited(self):
        app.save_order_correction(self.period, self.delivery, self.product, 2, 20,
                                  'Correct wrong imported amount 90 to 40', 1)
        c = app.db()
        d = c.execute('select * from deliveries where id=?',(self.delivery,)).fetchone()
        r = c.execute('select * from remise_reviews where delivery_id=?',(self.delivery,)).fetchone()
        audit = c.execute('select count(*) n from delivery_correction_audit').fetchone()['n']
        self.assertEqual(d['price'], 40)
        self.assertEqual(d['quantity'], 2)
        self.assertEqual(d['base_commission_usd'], 17)
        self.assertEqual(d['upsell_mad'], 0)
        self.assertEqual(d['upsell_decision'], 'NONE')
        self.assertIsNotNone(r)
        self.assertEqual(r['reference_price'], 50)
        self.assertEqual(r['delivered_price'], 40)
        self.assertEqual(r['gap_local'], 10)
        self.assertEqual(r['decision'], 'PENDING')
        self.assertEqual(audit, 1)
        c.close()
        app.sync_review_center()
        c=app.db()
        self.assertEqual(c.execute('select gap_local from remise_reviews where delivery_id=?',
                                   (self.delivery,)).fetchone()['gap_local'],10)
        c.close()

    def test_reimport_preserves_correction(self):
        app.save_order_correction(self.period,self.delivery,self.product,2,20,
                                  'Confirmed two pieces, not 90 USD',1)
        workbook=Workbook()
        sheet=workbook.active
        header=['Id','Delivery','Date','Sales Channel','Tracking Number','unused','Products','Price']+[
            'column_'+str(i) for i in range(8,18)]
        header[13]='City'
        header[17]='Delivery Man'
        sheet.append(header)
        row=['order-1','Delivered','2026-11-07',self.buyer_name,'LB-TEST-123','','Comprimés d’engrais organique',90]+['']*10
        row[13]='Beirut'
        sheet.append(row)
        path=Path(_TMP.name)/'reimport.xlsx'
        workbook.save(path)
        app.import_deliveries(self.period,path,True)
        c=app.db()
        d=c.execute('select * from deliveries where tracking_number=?',('LB-TEST-123',)).fetchone()
        self.assertEqual(d['price'],40)
        self.assertEqual(d['quantity'],2)
        self.assertEqual(d['base_commission_usd'],17)
        self.assertEqual(c.execute('select gap_local from remise_reviews where delivery_id=?',
                                   (d['id'],)).fetchone()['gap_local'],10)
        c.close()

    def test_invalid_correction_does_not_change_order(self):
        with self.assertRaises(ValueError):
            app.save_order_correction(self.period,self.delivery,self.product,2,-20,'Wrong price',1)
        c=app.db()
        self.assertEqual(c.execute('select price from deliveries where id=?',(self.delivery,)).fetchone()['price'],90)
        c.close()


if __name__=='__main__':
    unittest.main()
