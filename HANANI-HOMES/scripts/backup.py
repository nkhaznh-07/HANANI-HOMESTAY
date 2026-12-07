"""Consistent online SQLite backup / guarded offline restore; never overwrites files."""
import argparse,sqlite3,os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def copy_verified(source,target):
    source,target=Path(source),Path(target)
    if not source.is_file() or target.exists() or source.resolve()==target.resolve():raise ValueError('Nguồn phải tồn tại; đích chưa tồn tại')
    target.parent.mkdir(parents=True,exist_ok=True)
    try:
        with sqlite3.connect(source.resolve().as_uri()+'?mode=ro',uri=True) as src,sqlite3.connect(target) as dst:
            src.backup(dst)
            if dst.execute('PRAGMA integrity_check').fetchone()[0]!='ok' or dst.execute('PRAGMA foreign_key_check').fetchall():raise ValueError('Database integrity failure')
    except Exception:
        target.unlink(missing_ok=True); raise
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['backup','restore']);p.add_argument('file');p.add_argument('--db',default=os.getenv('HANANI_DB',str(ROOT/'data/hanani.db')));p.add_argument('--offline',action='store_true');a=p.parse_args()
    if a.action=='restore' and not a.offline:p.error('Dừng ứng dụng trước, dùng --offline')
    copy_verified(a.db if a.action=='backup' else a.file,a.file if a.action=='backup' else a.db);print('Verified:',a.file if a.action=='backup' else a.db)
