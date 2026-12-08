"""UI-only regression checks: theme, sidebar, dashboard data and links."""
import unittest
from unittest.mock import patch
import server

class FakeCursor:
    def fetchall(self):
        return [{'market':'Lebanon','code':'LEBANON','deliveries':10},
                {'market':'Maroc','code':'MAROC','deliveries':5}]
class FakeDB:
    def execute(self,*args,**kwargs):
        return FakeCursor()
    def close(self):
        pass

class PrismUITests(unittest.TestCase):
    def test_theme_styles_and_persistent_toggle(self):
        self.assertIn('Prism UI',server.APP_CSS)
        self.assertIn('html[data-theme="dark"]',server.APP_CSS)
        self.assertIn('html[data-theme="dark"] .sidebar',server.APP_CSS)
        self.assertIn('data-nav-link',server.PRISM_JS)
        with patch.object(server,'request_user',return_value={'name':'Test User','role':'ADMIN'}), \
             patch.object(server,'period_list',return_value=[{'id':3,'label':'2026-11'}]):
            html=server.page('Dashboard','<p>Test content</p>',{'id':3,'label':'2026-11','status':'OPEN'}).decode()
        self.assertIn('toggleYoussefTheme()',html)
        self.assertIn("localStorage.setItem(key,t)",html)
        self.assertIn('Switch to light mode',html)
        self.assertIn('data-nav-link',html)
        self.assertIn('Prism UI',html)
        self.assertIn('Remises (Déductions)',html)
        self.assertIn("localStorage.getItem(key)||'light'",html)
        self.assertIn('Review Center',html)

    def test_dashboard_uses_live_market_counts_not_demo_values(self):
        with patch.object(server,'period',return_value={'id':3,'label':'2026-11','status':'OPEN'}), \
             patch.object(server,'period_summary',return_value=[]), \
             patch.object(server,'review',return_value=([],[],[])), \
             patch.object(server,'african_upsell_stats',return_value={'pending':0}), \
             patch.object(server,'db',return_value=FakeDB()), \
             patch.object(server,'request_user',return_value={'name':'Test User','role':'ADMIN'}), \
             patch.object(server,'page',side_effect=lambda title,body,p:body):
            html=server.dashboard(3)
        self.assertIn('Bonjour Test',html)
        self.assertIn('Performance par marché',html)
        self.assertIn('15',html)
        self.assertIn('66.7%',html)
        self.assertIn('33.3%',html)
        for link in ['/imports/3','/products/3','/review/3','/remises/3','/buyers/3','/export/3']:
            self.assertIn(link,html)
        self.assertIn('Final Payout',html)

if __name__=='__main__':
    unittest.main()
