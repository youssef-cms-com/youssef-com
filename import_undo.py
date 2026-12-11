"""Safely remove the active data set associated with one monthly import.

Legacy imports are snapshots of a complete source (MAROC/GLOBAL deliveries) or
a complete market (SPEND), not append-only row batches. Only the latest import
for that source/market is eligible for data removal. Earlier import records
remain historical evidence and are not individually deletable.
"""
import sqlite3
import secrets
from pathlib import Path
from datetime import datetime

def _source_key(row):
    kind=str(row['kind'] or '')
    if kind in ('DELIVERIES_MAROC','DELIVERIES_GLOBAL'):
        return kind
    if kind=='SPEND' and row['market_code']:
        return 'SPEND:'+str(row['market_code'])
    return None

def import_delete_preview(c, row):
    """Return what a delete would affect; None for non-current/history-only rows."""
    key=_source_key(row)
    if not key:return None
    pid=int(row['period_id'])
    if key.startswith('SPEND:'):
        newest=c.execute("select max(id) from imports where period_id=? and kind='SPEND' and market_code=?",
                         (pid,row['market_code'])).fetchone()[0]
        if newest!=row['id']:return None
        market=c.execute('select id from markets where code=?',(row['market_code'],)).fetchone()
        if not market:return None
        count=c.execute('select count(*) from spend where period_id=? and market_id=?',
                        (pid,market['id'])).fetchone()[0]
        return dict(key=key,rows=count,remises=0)
    newest=c.execute('select max(id) from imports where period_id=? and kind=?',(pid,key)).fetchone()[0]
    if newest!=row['id']:return None
    source='GLOBAL' if key=='DELIVERIES_GLOBAL' else 'MAROC'
    count=c.execute('select count(*) from deliveries where period_id=? and source=?',(pid,source)).fetchone()[0]
    remises=c.execute("""select count(*) from remise_reviews where delivery_id in
                         (select id from deliveries where period_id=? and source=?)""",(pid,source)).fetchone()[0]
    return dict(key=key,rows=count,remises=remises)

def remove_active_import(db, db_path, period_id, import_id, expected_filename, actor_id):
    """Backup first, delete current imported rows and dependent reviews atomically."""
    c=db()
    try:
        row=c.execute('select * from imports where id=? and period_id=?',(import_id,period_id)).fetchone()
        if not row:raise ValueError('Import introuvable pour ce mois.')
        if str(expected_filename or '')!=row['filename']:
            raise ValueError('Le nom du fichier ne correspond pas : suppression annulée.')
        preview=import_delete_preview(c,row)
        if preview is None:raise ValueError('Import historique ou non pris en charge. Seul le dernier import actif de chaque source peut être supprimé.')
        if preview['rows']<=0:raise ValueError('Aucune donnée active associée à cet import. Aucune suppression effectuée.')
        path=Path(db_path)
        directory=path.parent/'import_undo_backups'
        directory.mkdir(parents=True,exist_ok=True)
        backup=directory/('before_import_delete_'+str(period_id)+'_'+str(import_id)+'_'+datetime.now().strftime('%Y%m%d_%H%M%S')+'_'+secrets.token_hex(4)+'.sqlite3')
        temp=backup.with_suffix('.tmp')
        try:
            with sqlite3.connect(str(temp)) as target:
                c.backup(target)
                if target.execute('pragma integrity_check').fetchone()[0]!='ok':
                    raise RuntimeError('La sauvegarde de la base est invalide.')
            temp.replace(backup)
        finally:
            temp.unlink(missing_ok=True)
        c.execute('begin immediate')
        try:
            current=c.execute('select * from imports where id=? and period_id=?',(import_id,period_id)).fetchone()
            if not current or import_delete_preview(c,current) is None:
                raise ValueError('Les données ont changé : recommencez.')
            key=preview['key']
            if key.startswith('SPEND:'):
                mid=c.execute('select id from markets where code=?',(current['market_code'],)).fetchone()['id']
                c.execute('delete from spend where period_id=? and market_id=?',(period_id,mid))
            else:
                src='GLOBAL' if key=='DELIVERIES_GLOBAL' else 'MAROC'
                for table in ('remise_reviews','offer_recalc_audit'):
                    exists=c.execute("select 1 from sqlite_master where type='table' and name=?",(table,)).fetchone()
                    if not exists:continue
                    c.execute(f"""delete from {table} where delivery_id in
                         (select id from deliveries where period_id=? and source=?)""",(period_id,src))
                c.execute('delete from deliveries where period_id=? and source=?',(period_id,src))
            c.execute("""create table if not exists import_delete_audit(
                 id integer primary key,period_id integer,import_id integer,kind text,market_code text,
                 filename text,rows_deleted integer,remises_deleted integer,actor_id integer,
                 backup_path text,created_at text)""")
            c.execute("""insert into import_delete_audit(period_id,import_id,kind,market_code,
                 filename,rows_deleted,remises_deleted,actor_id,backup_path,created_at)
                 values(?,?,?,?,?,?,?,?,?,?)""",
                 (period_id,import_id,current['kind'],current['market_code'],current['filename'],
                  preview['rows'],preview['remises'],actor_id,str(backup),datetime.now().isoformat(timespec='seconds')))
            c.execute('delete from imports where id=? and period_id=?',(import_id,period_id))
            c.commit()
        except Exception:
            c.rollback()
            raise
        return dict(rows=preview['rows'],remises=preview['remises'],backup=str(backup),filename=row['filename'])
    finally:
        c.close()
