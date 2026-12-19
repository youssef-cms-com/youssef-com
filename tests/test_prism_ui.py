"""Regression checks for the original mockup reconstruction and production data integrity."""
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
# Never touch the repository's youssef.db while testing.
_TMP=tempfile.TemporaryDirectory()
os.environ["DATA_DIR"]=_TMP.name
os.environ["DB_PATH"]=str(Path(_TMP.name)/"prism-ui.sqlite3")
os.environ["UPLOAD_DIR"]=str(Path(_TMP.name)/"uploads")
import app
import server
import mockup_dashboard as md

class MockupV11Tests(unittest.TestCase):
    def test_theme_globe_and_login(self):
        self.assertIn('v11: faithful reconstruction',server.APP_CSS)
        self.assertIn('html[data-theme="dark"]',server.APP_CSS)
        self.assertIn('requestAnimationFrame',server.MOCKUP_JS)
        self.assertIn('const WORLD=',server.MOCKUP_JS)
        self.assertIn('mockup-globe',server.MOCKUP_JS)
        class MarketDB:
            def execute(self,*args):return self
            def fetchall(self):return [{'code':'MAROC','name':'Morocco'}]
            def close(self):pass
        with patch.object(server,'request_user',return_value={'name':'Test User','role':'ADMIN'}), \
             patch.object(server,'period_list',return_value=[{'id':3,'label':'2026-11'}]), \
             patch.object(server,'db',return_value=MarketDB()):
            html=server.page('Dashboard','<p>Test content</p>',{'id':3,'label':'2026-11','status':'OPEN'}).decode()
        self.assertIn('Bonjour Test',html)
        self.assertIn('Synchroniser',html)
        self.assertIn('Tous les marchés',html)
        self.assertIn('toggleYoussefTheme()',html)
        self.assertIn("localStorage.setItem(key,t)",html)
        self.assertIn("localStorage.getItem(key)||'light'",html)
        self.assertIn('page-dashboard',html)
        self.assertIn('data-nav-link',html)
        login=server.login().decode()
        self.assertIn('page-login',login)
        self.assertIn('mockup-globe',login)
        self.assertIn('Se connecter',login)
        self.assertIn('Dark mode',login)
        self.assertIn('name="password"',login)
        self.assertNotIn('value="admin@youssef.com"',login)

    def test_dashboard_live_data_and_mockup_sections(self):
        old_db=app.DB
        with tempfile.TemporaryDirectory() as td:
            try:
                app.DB=Path(td)/'test.db'
                app.init_db(reset=True)
                c=app.db()
                c.execute("insert into periods(id,label,year,month) values(3,'2026-11',2026,11)")
                c.execute("insert into settings(period_id) values(3)")
                ids={x['code']:x['id'] for x in c.execute('select id,code from markets')}
                c.execute("insert into products(name,name_norm,market_id) values('Test','test',?)",(ids['LEBANON'],))
                c.execute("insert into product_offers(product_id,price,commission) values(1,30,10)")
                for i in range(10):
                    c.execute("insert into deliveries(period_id,market_id,delivery_date,base_commission_usd,status) values(3,?,'2026-11-05',10,'OK')",(ids['LEBANON'],))
                for i in range(5):
                    c.execute("insert into deliveries(period_id,market_id,delivery_date,base_commission_mad,status) values(3,?,'2026-11-10',50,'OK')",(ids['MAROC'],))
                c.commit();c.close()
                with patch.object(md,'period_summary',return_value=[]), \
                     patch.object(md,'african_upsell_stats',return_value={'pending':0}):
                    html=md.render_dashboard(3,lambda title,body,p:body,{'name':'Test User'})
                self.assertIn('Performance par marché',html)
                self.assertIn('Évolution des livraisons',html)
                self.assertIn('Media Buyers – Top Performance',html)
                self.assertIn('Répartition des commissions',html)
                self.assertIn('Actions rapides',html)
                self.assertIn('mockup-globe',html)
                self.assertIn('66.7%',html)
                self.assertIn('33.3%',html)
                self.assertIn('15',html)
                self.assertIn('Commissions générées',html)
                self.assertIn('Taux de confirmation non disponible',html)
                for link in ['/imports/3','/products/3','/review/3','/remises/3','/buyers/3','/export/3']:
                    self.assertIn(link,html)
                self.assertNotIn('6,842',html)
                self.assertNotIn('70.8%',html)
            finally:
                app.DB=old_db

if __name__=='__main__':
    unittest.main()
