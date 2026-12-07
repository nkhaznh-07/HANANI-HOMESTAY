import os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from fastapi.testclient import TestClient
from app.demo_credentials import demo_password
from app.main import create_app
from app.domain import today,date_value,timedelta
from concurrent.futures import ThreadPoolExecutor
with TestClient(create_app(worker=False)) as c:
    h={'Authorization':'Bearer '+c.post('/api/auth/login',json={'identifier':'customer@hanani.test','password':demo_password(os.environ['SEED_PASSWORD'],'customer@hanani.test')}).json()['token']}
    d={'property_id':'demo-hanoi','check_in':today(),'check_out':(date_value(today())+timedelta(days=1)).isoformat(),'rooms':[{'room_id':'demo-hanoi-double1','guests':2}]}
    with ThreadPoolExecutor(max_workers=2) as pool: results=list(pool.map(lambda _:c.post('/api/bookings',headers=h,json=d),range(2)))
    assert sorted(r.status_code for r in results)==[201,409],[r.text for r in results]
    print('PostgreSQL smoke OK')
