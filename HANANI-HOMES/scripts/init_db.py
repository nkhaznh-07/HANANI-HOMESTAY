import sys,os,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app.db import DB
from app.seed import seed
from app.demo_credentials import master_secret,export_credentials
if '--seed' in sys.argv:
    master=os.getenv('SEED_PASSWORD') or master_secret()
    os.environ['SEED_PASSWORD']=master
    qa=os.getenv('QA_DEMO_PASSWORD') or master
    db=DB()
    if '--demo' in sys.argv and not db.sqlite:raise SystemExit('Chỉ nạp demo trên SQLite cục bộ.')
    seed(db)
    if '--demo' in sys.argv:
        from app.demo_data import add_demo
        print(json.dumps(add_demo(db,qa),ensure_ascii=False,indent=2))
    path,accounts=export_credentials(db,master,qa)
    print(f'Danh sách mật khẩu riêng: {path} ({sum(bool(r["Mat khau"]) for r in accounts)}/{len(accounts)} tài khoản)')
    db.engine.dispose()
else:DB().migrate()
print('Database ready')
