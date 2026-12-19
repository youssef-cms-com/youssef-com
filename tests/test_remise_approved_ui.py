"""Regression checks for Remises Review approved highlighting and filtered totals."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
# Never touch the repository's youssef.db while testing.
_TMP=tempfile.TemporaryDirectory()
os.environ["DATA_DIR"]=_TMP.name
os.environ["DB_PATH"]=str(Path(_TMP.name)/"remise-ui.sqlite3")
os.environ["UPLOAD_DIR"]=str(Path(_TMP.name)/"uploads")
import server

def row(id, decision, buyer, gap):
    return dict(id=id, decision=decision, buyer=buyer, product='Test product',
        tracking_number=f'TRACK-{id}', market='LEBANON', market_name='Lebanon',
        currency='USD', delivered_price=20.0, reference_price=25.0,
        gap_local=gap/9.4, gap_mad=gap, applied_rate=9.4, rate_changed=False)

class DummyDb:
    def execute(self, *_args, **_kwargs):
        return self
    def fetchone(self):
        return {'remise_pct':0.8}
    def close(self):
        pass

class RemiseApprovedViewTests(unittest.TestCase):
    def test_approved_green_and_filter_sensitive_kpis(self):
        sample=[row(1,'APPROVED','Buyer A',94),row(2,'PENDING','Buyer A',47),
                row(3,'APPROVED','Buyer B',188),row(4,'REJECTED','Buyer B',10)]
        with patch.object(server,'remise_rows',return_value=sample), \
             patch.object(server,'period',return_value={'id':12,'label':'2026-11'}), \
             patch.object(server,'db',return_value=DummyDb()), \
             patch.object(server,'page',side_effect=lambda _title,body,_p:body):
            html=server.remises_page(12)
        self.assertIn('id="remises-approved-mad">282.00',html)
        self.assertIn('id="remises-approved-deduction-mad">225.60',html)
        self.assertIn('id="remises-pending-mad">47.00',html)
        self.assertIn('class="remise-approved-row"',html)
        self.assertIn('class="remise-rejected-row"',html)
        self.assertIn('decision approved',html)
        self.assertIn("document.getElementById('remises-approved-mad').textContent=number(approved)",html)
        self.assertIn("document.getElementById('remises-approved-deduction-mad').textContent=number(approved*pct)",html)
        self.assertIn("tr.dataset.buyer===b",html)
        self.assertIn("tr.dataset.status===st",html)
        self.assertIn("if(!show)continue",html)
        self.assertIn("cell.approved+=value",html)
        self.assertIn("if(waiting)",html)
        self.assertIn("v.approved*pct",html)

if __name__=='__main__':
    unittest.main()
