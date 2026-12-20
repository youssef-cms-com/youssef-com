"""Phone layout: drawer menu, bottom tab bar and table-to-card rules are shipped."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
# Never touch the repository's youssef.db while testing.
_TMP=tempfile.TemporaryDirectory()
os.environ["DATA_DIR"]=_TMP.name
os.environ["DB_PATH"]=str(Path(_TMP.name)/"mobile-ui.sqlite3")
os.environ["UPLOAD_DIR"]=str(Path(_TMP.name)/"uploads")
import server
import ui_v12

class MobileUiTests(unittest.TestCase):
    def render(self,role,**user):
        u={'name':'Test User','role':role,**user}
        with patch.object(server,'request_user',return_value=u), \
             patch.object(server,'period_list',return_value=[{'id':3,'label':'2026-11'}]), \
             patch.object(server,'review',side_effect=RuntimeError('no db')):
            return server.page('Review','<p>x</p>',{'id':3,'label':'2026-11','status':'OPEN'}).decode()

    def test_admin_gets_tab_bar_and_drawer_controls(self):
        html=self.render('ADMIN')
        self.assertIn('class="m-tabbar"',html)
        for href in ['/dashboard/3','/review/3','/buyers/3','/credits/3']:
            self.assertIn(f'<a href="{href}" data-tab=',html)
        self.assertIn('class="m-menu-btn" data-m-menu',html)
        self.assertIn('class="m-scrim" data-m-close',html)
        self.assertIn('class="m-close" data-m-close',html)
        self.assertIn('class="appbar-title"',html)
        # the drawer still holds every page
        self.assertIn('/opening-credits/3',html)
        self.assertIn('/users/3',html)

    def test_viewer_tab_bar_only_shows_own_pages(self):
        html=self.render('MEDIA_BUYER_VIEWER',buyer_id=7)
        tabbar=html.split('class="m-tabbar"',1)[1].split('</nav>',1)[0]
        self.assertIn('/buyer/3/7',tabbar)
        self.assertIn('/my-periods/3',tabbar)
        self.assertNotIn('/review/3',tabbar)
        self.assertNotIn('/credits/3',tabbar)

    def test_phone_css_and_js(self):
        css,js=ui_v12.V12_CSS,ui_v12.V12_JS
        self.assertIn('html.m-nav-open .sidebar{transform:none',css)
        self.assertIn('@media(max-width:760px)',css)
        self.assertIn('table.m-stack thead{display:none}',css)
        self.assertIn('font-size:16px!important',css)
        self.assertIn('env(safe-area-inset-bottom)',css)
        self.assertIn('function stackTables()',js)
        self.assertIn("classList.add('m-key')",js)
        self.assertIn("key==='Escape'",js)
        # phone rules stay inside media queries: desktop keeps its sidebar
        head=css.split('/* ---------- Phone & tablet ---------- */',1)[1].split('@media',1)[0]
        self.assertNotIn('position:fixed',head)

if __name__=='__main__':
    unittest.main()
