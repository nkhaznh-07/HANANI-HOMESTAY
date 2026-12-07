import os, json, uuid
from pathlib import Path
from contextlib import contextmanager
from datetime import datetime, timezone
from sqlalchemy import create_engine, event, text
from sqlalchemy.exc import IntegrityError
ROOT=Path(__file__).resolve().parents[1]
def uid(): return str(uuid.uuid4())
def now(): return datetime.now(timezone.utc).isoformat(timespec='microseconds')
def dump(v): return json.dumps(v,ensure_ascii=False,separators=(',',':'))
class DB:
    def __init__(self,url=None):
        self.url=url or os.getenv('DATABASE_URL','sqlite:///'+str(ROOT/'data'/'hanani.db'))
        self.sqlite=self.url.startswith('sqlite:')
        if self.sqlite and self.url.startswith('sqlite:///'): Path(self.url[10:]).parent.mkdir(parents=True,exist_ok=True)
        self.engine=create_engine(self.url,connect_args={'check_same_thread':False,'timeout':20} if self.sqlite else {},pool_pre_ping=True)
        if self.sqlite:
            @event.listens_for(self.engine,'connect')
            def configure(dbapi,_):
                dbapi.execute('PRAGMA foreign_keys=ON'); dbapi.execute('PRAGMA busy_timeout=20000'); dbapi.execute('PRAGMA journal_mode=WAL')
    def migrate(self):
        with self.engine.begin() as c:
            c.execute(text('CREATE TABLE IF NOT EXISTS schema_migrations(version TEXT PRIMARY KEY)'))
        for version,file in [('001','001.sql'),('002','002_sqlite.sql' if self.sqlite else '002_postgres.sql'),('003','003.sql'),('004','004.sql')]+([('005','005_sqlite.sql')] if self.sqlite else [])+[('006','006.sql')]+([('007','007_sqlite.sql')] if self.sqlite else [])+[('008','008.sql')]:
            with self.tx(write=True) as c:
                if one(c,'SELECT version FROM schema_migrations WHERE version=:v',v=version): continue
                sql=(ROOT/'migrations'/file).read_text(encoding="utf-8")
                if file in ('002_sqlite.sql','005_sqlite.sql','007_sqlite.sql'): statements=sql.strip().splitlines()
                else: statements=sql.split(';')
                for s in statements:
                    if s.strip(): c.exec_driver_sql(s.strip())
                if version=='004':
                    from .normalized import backfill
                    backfill(c)
                if version=='006':
                    from .activity import backfill_activity
                    backfill_activity(c)
                run(c,'INSERT INTO schema_migrations(version) VALUES(:v)',v=version)
    @contextmanager
    def tx(self,write=False):
        with self.engine.connect() as c:
            try:
                if write:
                    if self.sqlite: c.exec_driver_sql('BEGIN IMMEDIATE')
                    else: c.execute(text('SELECT pg_advisory_xact_lock(48190421)'))
                yield c
                c.commit()
            except BaseException:
                c.rollback(); raise

def run(c,sql,**p): return c.execute(text(sql),p)
def rows(c,sql,**p): return [dict(r) for r in run(c,sql,**p).mappings()]
def one(c,sql,**p):
    r=run(c,sql,**p).mappings().first(); return dict(r) if r else None
def insert(c,table,**data):
    fields=','.join(data); vals=','.join(':'+k for k in data)
    run(c,f'INSERT INTO {table} ({fields}) VALUES ({vals})',**data)
    return data
