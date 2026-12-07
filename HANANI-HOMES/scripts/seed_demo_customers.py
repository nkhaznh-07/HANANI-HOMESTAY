"""Add demo accounts without changing existing passwords."""
import os,sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app.db import DB
from app.main import create_app
from app.demo_data import add_demo
from app.demo_credentials import master_secret,export_credentials
if __name__=='__main__':
    db=DB()
    if not db.sqlite:raise SystemExit('Chỉ chạy công cụ demo này trên SQLite cục bộ.')
    create_app(db,worker=False)
    master=os.getenv('QA_DEMO_PASSWORD') or master_secret()
    print(json.dumps(add_demo(db,master),ensure_ascii=False,indent=2))
    path,accounts=export_credentials(db,master,os.getenv('SEED_PASSWORD'))
    print(f'Danh sách mật khẩu riêng: {path} ({sum(bool(r["Mat khau"]) for r in accounts)}/{len(accounts)} tài khoản)')
    db.engine.dispose()
