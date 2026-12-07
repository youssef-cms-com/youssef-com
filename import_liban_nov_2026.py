"""Idempotent Lebanon November 2026 product-offer import.
Run only when LIBAN_NOV_2026_PRODUCTS_V1=1. Never deletes any existing data.
"""
from datetime import datetime
import sqlite3

RAW = "Lecteur de cartes mémoire|40|13\nSac à bandoulière|25|8.5\nParfum de voiture|25|8.5\nBody sans manches à col|30|10.5\nGilet gainant|25|8.5\nParfum Terre d’Horse|25|8.5\nPortefeuille MagSafe 3-en-1|25|8.5\nCache-compteur électrique|50|15.5\nProjecteur de portière de voiture|25|8.5\nBrosse de massage du cuir chevelu|25|8.5\nAntivol bloque-disque pour moto|25|8.5\nMarmite électrique multifonction|65|18.5\nSac à dos de voyage multipoches|65|18.5\nPastilles de bain de bouche|25|8.5\nAppareil repulpant pour les lèvres|30|10.5\nMini machine à laver portable|35|11.5\nStylo réparateur de rayures pour voiture|25|8.5\nSpray anti-punaises de lit|25|8.5\nCeinture de sudation|25|8.5\nCiseaux électriques rotatifs|40|13\nExtincteur automatique|25|8.5\nMontre-bracelet élégante|40|13\nMusical Bubble Lamp|35|11.5\nStylo détachant pour vêtements|25|8.5\nChaussettes médicales de compression|25|8.5\nCoffret Retinol|25|8.5\nBombes de bain|30|10.5\nGants tactiles imperméables|30|10.5\nPompe électrique|25|8.5\nFiltre à eau pour robinet|30|10.5\nProjecteur solaire|40|13\nHumidificateur LED multi-modes|30|10.5\nTransat Bébé Électrique Musical|55|16.5\nPortable Bottle Warmer|35|11.5\nMagic Massage Sticker|35|11.5\nKit de bandes de lifting|25|8.5\nInclinomètre numérique|40|13\nCaméra endoscopique|45|14\nCeinture lombaire gonflable|50|15.5\nVeilleuse projecteur LED|40|13\nBandes invisibles de lifting facial|25|8.5\nChargeur GAN 2-en-1|35|11.5\nÉcouteurs sans fil TWS|40|13\nCoussin de retournement médical|35|11.5\nClé USB 7 Langues|30|10.5\nMini caméra de sécurité|30|10.5\nTableau mémo acrylique|30|10.5\nTesteur de disjoncteur|35|11.5\nMatelas de voiture pliable portable|40|13\nChaise haute pliante pour bébé|35|11.5\nAntivol mécanique pour voiture|35|11.5\nPeigne applicateur d’huile|25|8.5\nFoot peeling spray|25|8.5\nRetractable Baby Barrier|50|15.5\nMini Body Camera|45|14\nAspirateur robot nettoyeur et balayeur|35|11.5\nValise d’Art Professionnelle pour Enfants|35|11.5\nMontre tactique militaire BESTA|40|13\nComprimés d’engrais organique|25|8.5\nCoupe-herbe|55|16.5\nSupport de Téléphone 3-en-1 Multifonction|30|10.5\nArroseur de jardin|25|8.5\nBouton de chasse d’eau|30|10.5\nSouffleur Ultra Léger|40|13\nBody Coverage Perfector|25|8.5\nTrancheuse légumes multifonction|30|10.5\nPheromone Perfume Men|25|8.5\nConvertisseur 12V/220V|30|10\nChargeur de voiture|35|11.5\nBriquet à flamme pliable|29|9\nBiberon à paille|29|9"

def apply_liban_nov_2026(db, norm, recalculate_offers=None):
    rows = []
    for line in RAW.splitlines():
        name, price, commission = line.split('|')
        rows.append((name.strip(), float(price), float(commission)))
    if len(rows) != 71 or len({norm(n) for n,_,_ in rows}) != 71:
        raise RuntimeError('Lebanon import failed validation: expected 71 distinct products')
    if any('console de jeu' in norm(n) for n,_,_ in rows):
        raise RuntimeError('Excluded product found in import')
    c = db()
    touched = []
    try:
        c.execute('create table if not exists one_time_product_imports(batch text primary key, imported_at text, new_products int, new_offers int, updated_offers int)')
        if c.execute("select 1 from one_time_product_imports where batch='LIBAN_NOV_2026_V1'").fetchone():
            return {'status':'already_imported','expected':71}
        mid = c.execute("select id from markets where code='LEBANON'").fetchone()
        if not mid: raise RuntimeError('Lebanon market missing')
        mid = mid['id']
        # SQLite-level backup stored on the persistent Railway volume.
        from app import DB
        backup_path = DB.with_name('youssef_before_liban_nov_2026_import.db')
        if not backup_path.exists():
            backup = sqlite3.connect(str(backup_path))
            try: c.backup(backup)
            finally: backup.close()
        rate_row = c.execute("select mad_rate from currency_rates where currency='USD'").fetchone() if c.execute("select name from sqlite_master where type='table' and name='currency_rates'").fetchone() else None
        usd_rate = float(rate_row['mad_rate']) if rate_row and rate_row['mad_rate'] else 9.4
        added = offers = updated = 0
        now = datetime.now().isoformat(timespec='seconds')
        c.execute('begin immediate')
        for name,price,commission in rows:
            p = c.execute('select id from products where name_norm=? and market_id=?',(norm(name),mid)).fetchone()
            if p:
                product_id = p['id']
                c.execute('update products set name=?,commission_usd=?,price_local=? where id=?',
                          (name,commission,price,product_id))
            else:
                c.execute('insert into products(name,name_norm,market_id,commission_usd,commission_mad,price_local,local_mad) values(?,?,?,?,?,?,?)',
                          (name,norm(name),mid,commission,0,price,usd_rate))
                product_id = c.execute('select last_insert_rowid() id').fetchone()['id']
                c.execute('insert into commission_rules(product_id,start_date,end_date,amount,currency,note,created_at) values(?,?,?,?,?,?,?)',
                          (product_id,'1900-01-01',None,commission,'USD','Lebanon Nov 2026 approved catalog',now))
                added += 1
            existing = c.execute('select id,commission from product_offers where product_id=? and price=?',(product_id,price)).fetchone()
            if existing:
                if abs(float(existing['commission'])-commission)>0.000001:
                    c.execute('update product_offers set commission=?,note=? where id=?',(commission,'Lebanon Nov 2026 approved price/commission',existing['id']))
                    updated += 1
                    touched.append(product_id)
            else:
                c.execute('insert into product_offers(product_id,price,commission,note,created_at) values(?,?,?,?,?)',
                          (product_id,price,commission,'Lebanon Nov 2026 approved price/commission',now))
                offers += 1
                touched.append(product_id)
        c.execute('insert into one_time_product_imports(batch,imported_at,new_products,new_offers,updated_offers) values(?,?,?,?,?)',
                  ('LIBAN_NOV_2026_V1',now,added,offers,updated))
        c.commit()
        total = c.execute('select count(*) n from products where market_id=? and name_norm in ('+','.join('?' for _ in rows)+')',
                          (mid,*[norm(n) for n,_,_ in rows])).fetchone()['n']
        if total != 71: raise RuntimeError('Post-import validation failed: not all 71 products present')
        return {'status':'imported','expected':71,'verified':total,'new_products':added,'new_offers':offers,'updated_offers':updated,'recalc_needed':len(set(touched))}
    except Exception:
        c.rollback()
        raise
    finally:
        c.close()
