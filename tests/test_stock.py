"""Stock import and pages, with made-up products (no real stock data)."""
import http.client, io, os, re, sys, tempfile, threading
from pathlib import Path

TMP = tempfile.mkdtemp()
os.environ.update(DATA_DIR=TMP, DB_PATH=str(Path(TMP) / 'test.db'), UPLOAD_DIR=str(Path(TMP) / 'uploads'))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import app, server, stock
from openpyxl import Workbook

app.init_db(); stock.ensure_schema()


def book(*sheets):
    wb = Workbook(); wb.remove(wb.active)
    for name, rows in sheets:
        ws = wb.create_sheet(name)
        for r in rows: ws.append(r)
    b = io.BytesIO(); wb.save(b); return b.getvalue()


def africa(day, kin=10, togo=True):
    sheets = [('RDC', [[None, f'RDC {day}'], [], ['Ref', 'PRODUITS ', 'KINSHASA', 'Goma'],
                       [7.0, 'Lampe Test', kin, 5], [8, 'Vide', None, 0], [15, 'Pack 6', 1, 0], [15, 'Pack 12', 2, 0]]),
              ('Congo', [[f'Congo {day}'], ['Ref', 'PRODUITS', 'BRAZZAVILLE', 'PN'], [7, 'lampe test', 3, 'abc'], [9, 'Radio', -4, 6]])]
    if togo: sheets.append(('Togo', [[f'Togo {day}'], ['Ref', 'PRODUITS', 'TOGO'], [7, 'Lampe Test', 20]]))
    return book(*sheets)


MAROC = book(('Feuil1', [['REFERENCE', 'QUANTITE'], ['LAMPE TEST', 100], ['Produit Maroc', 4]]), ('Feuil2', []))


def find(name): return next(p for p in stock.current_stock()['products'] if p['name'].lower() == name.lower())


# --- parsing ---
x = stock.parse_workbook(africa('21-12-26'))
assert x['kind'] == 'AFRICA' and x['markets'] == {'RDC': '2026-12-21', 'CONGO': '2026-12-21', 'TOGO': '2026-12-21'}
assert ('CONGO', 'Pointe-Noire', '9', 'Radio', 6) in x['rows'] and ('TOGO', '', '7', 'Lampe Test', 20) in x['rows']
assert len(x['warnings']) == 2 and 'abc' in x['warnings'][0] and '-4' in x['warnings'][1]
for bad in (b'not excel', book(('A', [['Nom', 'Prix'], ['x', 1]])), book(('F', [['REFERENCE', 'QUANTITE'], ['x', None]]))):
    try: stock.parse_workbook(bad)
    except ValueError: pass
    else: raise AssertionError('invalid file accepted')

# --- current stock: countries, cities, Morocco matched by name ---
first = stock.save_upload('a.xlsx', africa('21-12-26'), 'T'); stock.save_upload('m.xlsx', MAROC, 'T')
p = find('Lampe Test')
assert p['total'] == 138 and p['stock'] == {'RDC': [['Kinshasa', 10], ['Goma', 5]], 'CONGO': [['Brazzaville', 3], ['Pointe-Noire', 0]], 'TOGO': [['', 20]], 'MAROC': [['', 100]]}
assert find('Pack 6')['total'] == 1 and find('Pack 12')['total'] == 2, 'one ref with two names stays two products'

# --- next day: replaced, and a country missing from the file keeps its stock ---
second = stock.save_upload('b.xlsx', africa('22-12-26', kin=2, togo=False), 'T')
s = stock.current_stock(); dates = {m['code']: m['date'] for m in s['markets']}
assert dates == {'MAROC': None, 'RDC': '2026-12-22', 'CONGO': '2026-12-22', 'TOGO': '2026-12-21'}
assert find('Lampe Test')['total'] == 130
stock.KEEP_UPLOADS = 1
third = stock.save_upload('c.xlsx', africa('23-12-26', kin=1, togo=False), 'T')
assert find('Lampe Test')['stock']['TOGO'] == [['', 20]], 'pruning must not lose a country'
assert [u['id'] for u in stock.uploads() if u['kind'] == 'AFRICA'] == [third, first]
stock.KEEP_UPLOADS = 30
stock.delete_upload(third)
assert find('Lampe Test')['stock']['RDC'][0] == ['Kinshasa', 10], 'deleting restores the previous stock'

# --- pages, rights, upload and photo over HTTP ---
httpd = server.ThreadingHTTPServer(('127.0.0.1', 0), server.H); threading.Thread(target=httpd.serve_forever, daemon=True).start()
c = app.db(); c.execute("insert or ignore into periods(id,label,year,month) values(1,'Test 2026',2026,12)")
for role in ('ADMIN', 'MANAGER', 'MEDIA_BUYER_VIEWER'):
    uid = c.execute('insert into users(email,name,password_hash,role,buyer_id) values(?,?,?,?,1)', (role, '<T>', 'x', role)).lastrowid
    server.SESS[role] = {'id': uid}
c.commit(); c.close()


def call(method, path, role='MANAGER', body=None, ctype=''):
    h = http.client.HTTPConnection('127.0.0.1', httpd.server_port)
    h.request(method, path, body, {'Cookie': f'sid={role}', 'Content-Type': ctype}); r = h.getresponse(); return r.status, r.read(), dict(r.getheaders())


def upload(role, *files):
    body = b''.join(b'--B\r\nContent-Disposition: form-data; name="files"; filename="%s"\r\nContent-Type: application/octet-stream\r\n\r\n%s\r\n' % (n.encode(), d) for n, d in files) + b'--B--\r\n'
    return call('POST', '/stock-upload/1', role, body, 'multipart/form-data; boundary=B')


status, html, _ = call('GET', '/stock/1'); assert status == 200 and b'id="sk-data"' in html and b'type="file"' not in html
status, html, _ = call('GET', '/stock-upload/1'); assert status == 200 and b'id="sk-files"' in html
PNG = b'\x89PNG\r\n\x1a\n' + b'0' * 20
for m, path in (('GET', '/stock/1'), ('GET', '/stock-upload/1'), ('GET', '/stock-image/x.1.png'), ('POST', '/stock-image/r-7'), ('POST', f'/stock-upload/delete/1/{first}')):
    assert call(m, path, 'MEDIA_BUYER_VIEWER', PNG if m == 'POST' else None)[0] == 403, path
assert upload('MEDIA_BUYER_VIEWER', ('a.xlsx', MAROC))[0] == 403
before = len(stock.uploads())
status, _, h = upload('MANAGER', ('af.xlsx', africa('24-12-26')), ('ma.xlsx', MAROC))
assert status in (302, 303) and len(stock.uploads()) == before + 2
status, html, _ = call('GET', h['Location']); assert status == 200 and html.count(b'sk-result') == 2 and b'<T>' not in html
status, html, _ = upload('MANAGER', ('ma.xlsx', MAROC), ('bad.xlsx', b'zzz')); assert status == 400 and b'bad.xlsx' in html and html.count(b'sk-result') == 1
status, url, _ = call('POST', '/stock-image/r-7', body=PNG); assert status == 200 and url.startswith(b'/stock-image/r-7.')
assert find('Lampe Test')['img'] == url.decode() and call('GET', url.decode())[1] == PNG
assert call('POST', '/stock-image/r-7', body=b'<svg onload=x>')[0] == 400
assert call('POST', '/stock-image/..%2Fx', body=PNG)[0] == 400
assert call('GET', '/stock-image/..%2Ftest.db')[0] == 404

# --- bundled photos ---
idx = stock.bundled_images(); assert idx
for key, name in idx.items(): assert re.fullmatch(r'[rn]-[a-z0-9-]+', key) and (stock.BUNDLED_DIR / name).is_file(), key
httpd.shutdown(); print('stock tests OK')
