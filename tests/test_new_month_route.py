"""Regression: POST /new must be reachable and return a dashboard redirect."""
import os
import tempfile
from pathlib import Path
from unittest.mock import patch

tmp=tempfile.TemporaryDirectory()
os.environ['DATA_DIR']=tmp.name
os.environ['DB_PATH']=str(Path(tmp.name)/'new_month.sqlite3')
os.environ['UPLOAD_DIR']=str(Path(tmp.name)/'uploads')
import app
import server

app.init_db()
with patch.object(server,'can_operate',return_value=True):
    class FakeHandler:
        form=lambda self:{'year':'2026','month':'12'}
        forbidden=lambda self,msg: (_ for _ in ()).throw(AssertionError(msg))
        redirect=lambda self,url: ('redirect',url)
    handler=FakeHandler()
    # Verify the real POST handler via an in-memory HTTP server, not a copied code path.
    from http.server import ThreadingHTTPServer
    from threading import Thread
    from urllib.request import build_opener, HTTPRedirectHandler, Request
    class NoRedirect(HTTPRedirectHandler):
        def redirect_request(self,req,fp,code,msg,headers,newurl):return None
    httpd=ThreadingHTTPServer(('127.0.0.1',0),server.Handler)
    thread=Thread(target=httpd.serve_forever,daemon=True)
    thread.start()
    try:
        # Authentication and form parsing are mocked, but routing is real.
        with patch.object(server.Handler,'authed',return_value=True),patch.object(server.Handler,'set_request_user',return_value=None),patch.object(server.Handler,'form',return_value={'year':'2026','month':'12'}):
            try:
                build_opener(NoRedirect()).open(Request('http://127.0.0.1:%s/new'%httpd.server_port,data=b'year=2026&month=12',method='POST'),timeout=5)
            except Exception as e:
                from urllib.error import HTTPError
                assert isinstance(e,HTTPError) and e.code==302,(type(e),e)
                assert e.headers['Location'].startswith('/dashboard/'),e.headers
    finally:
        httpd.shutdown()
c=app.db()
p=c.execute("select id from periods where label='2026-12'").fetchone()
assert p is not None
assert c.execute('select period_id from settings where period_id=?',(p['id'],)).fetchone()
c.close()
print('PASS: new month POST creates 2026-12 and redirects to dashboard')
tmp.cleanup()
