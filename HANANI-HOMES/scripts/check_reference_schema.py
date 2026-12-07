"""Kiểm tra SQL gốc độc lập; không thay đổi DB đang chạy."""
import sqlite3,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def check():
    with sqlite3.connect(':memory:') as c:
        c.executescript((ROOT/'docs/reference-2026-12-06/HANANI_HOMES_SQLite.sql').read_text(encoding='utf-8-sig'))
        return {'sqlite':sqlite3.sqlite_version,'objects':dict(c.execute("SELECT type,COUNT(*) FROM sqlite_master WHERE name NOT LIKE 'sqlite_%' GROUP BY type")),'integrity':c.execute('PRAGMA integrity_check').fetchone()[0],'foreign_key_errors':c.execute('PRAGMA foreign_key_check').fetchall()}
if __name__=='__main__':
    data=check();print(json.dumps(data,ensure_ascii=False,indent=2));assert data['integrity']=='ok' and not data['foreign_key_errors']
