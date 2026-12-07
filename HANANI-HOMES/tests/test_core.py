from app.demo_credentials import demo_password
import os
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta,date
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import IntegrityError
from app.main import create_app
from app.seed import seed
from app.domain import *
@pytest.fixture
def env(tmp_path,monkeypatch):
    monkeypatch.setenv('DEMO_PAYMENTS','1'); monkeypatch.setenv('SEED_PASSWORD','Demo!123456'); db=DB('sqlite:///'+str(tmp_path/'test.db')); seed(db); app=create_app(db,worker=False)
    with TestClient(app) as client:
        headers={}
        for name in ['customer','admin','manager','reception','reception2']:
            r=client.post('/api/auth/login',json={'identifier':name+'@hanani.test','password':demo_password('Demo!123456',name+'@hanani.test')}); assert r.status_code==200,r.text; headers[name]={'Authorization':'Bearer '+r.json()['token']}
        yield client,headers,db
    db.engine.dispose()
def day(n=0):return (date_value(today())+timedelta(days=n)).isoformat()
def payload(a=0,b=1,room='demo-hanoi-double1',prop='demo-hanoi',guests=2,promo=''):
    return {'property_id':prop,'check_in':day(a),'check_out':day(b),'rooms':[{'room_id':room,'guests':guests}],'promo':promo}
def post(c,h,path,data=None):return c.post('/api'+path,headers=h,json=data)
def book(c,h,d=None):
    r=post(c,h,'/bookings',d or payload()); assert r.status_code==201,r.text;return r.json()
def pay(c,h,b,purpose='BOOKING'):
    r=post(c,h['customer'],f'/bookings/{b}/payments',{'method':'CASH','purpose':purpose}); assert r.status_code==200,r.text; p=r.json(); r=post(c,h['reception'],f"/payments/{p['id']}/success");assert r.status_code==200,r.text;return p
@pytest.mark.parametrize('a,b,c,d,want',[(1,3,3,5,False),(1,3,2,4,True),(1,5,2,3,True),(2,3,1,5,True),(1,3,1,3,True),(3,5,1,3,False)])
def test_overlap(a,b,c,d,want):assert overlaps(a,b,c,d)==want
@pytest.mark.parametrize('amount,kind,val,cap,want',[(500000,'PERCENT',10,0,50000),(500000,'PERCENT',90,100000,100000),(100,'FIXED',200,0,100),(105,'PERCENT',10,0,11)])
def test_discount(amount,kind,val,cap,want):assert discount(amount,{'min_order':0,'kind':kind,'value':val,'max_discount':cap})==want
@pytest.mark.parametrize('daystr,want',[('2026-12-04',700),('2026-12-05',700),('2026-12-06',500)])
def test_weekend(daystr,want):assert nightly(500,[{'id':'a','start_date':'2026-01-01','end_date':'2026-12-31','days':'4,5','price':700,'priority':20}],date.fromisoformat(daystr))==want
@pytest.mark.parametrize('invalid',['2026-02-30','2026-2-1','not-a-date'])
def test_invalid_date(invalid):
    with pytest.raises(Exception):date_value(invalid)
def test_auth(env):
    c,h,db=env; assert c.get('/api/me').status_code==401;assert c.post('/api/auth/login',json={'identifier':'customer@hanani.test','password':'wrong'}).status_code==401; assert 'password_hash' not in c.get('/api/me',headers=h['customer']).json();assert c.get('/api/manage/rooms',headers=h['customer']).status_code==403

def test_booking_concurrent(env):
    c,h,db=env
    with ThreadPoolExecutor(max_workers=2) as pool: results=list(pool.map(lambda _:post(c,h['customer'],'/bookings',payload()),range(2)))
    assert sorted(r.status_code for r in results)==[201,409]
    with db.tx() as conn:assert one(conn,'SELECT COUNT(*) n FROM allocations WHERE active=1')['n']==1

def test_db_overlap_trigger(env):
    c,h,db=env;b=book(c,h['customer'])
    with pytest.raises(IntegrityError):
        with db.tx(True) as conn:insert(conn,'allocations',id=uid(),room_id='demo-hanoi-double1',property_id='demo-hanoi',booking_id=b['id'],check_in=day(),check_out=day(1),kind='BOOKING')

def test_adjacent_and_capacity(env):
    c,h,db=env;book(c,h['customer']);book(c,h['customer'],payload(1,2));assert post(c,h['customer'],'/bookings',payload(3,4,guests=3)).status_code==409

def test_scope(env):
    c,h,db=env;b=book(c,h['customer']);bid=b['id'];assert c.get('/api/bookings/'+bid,headers=h['reception2']).status_code==403;assert post(c,h['reception2'],f'/bookings/{bid}/actions/confirm').status_code==403;assert c.get('/api/reports',params={'start':day(),'end':day(1),'property_id':'demo-dalat'},headers=h['manager']).status_code==403

def test_expire(env):
    c,h,db=env;b=book(c,h['customer']);
    with db.tx(True) as conn:run(conn,"UPDATE bookings SET expires_at='2000-01-01T00:00:00+00:00' WHERE id=:id",id=b['id']);expire(conn)
    assert c.get('/api/bookings/'+b['id'],headers=h['customer']).json()['status']=='CANCELLED';book(c,h['customer'])

def test_full_stay(env):
    c,h,db=env;b=book(c,h['customer'],payload(promo='HANANI10'));bid=b['id']; assert b['discount']>0; p=pay(c,h,bid);assert post(c,h['reception'],f"/payments/{p['id']}/success").status_code==200
    for action in ['confirm','verify','check-in']: assert post(c,h['reception'],f'/bookings/{bid}/actions/{action}').status_code==200
    assert post(c,h['customer'],f'/bookings/{bid}/review',{'rating':5,'body':'ok'}).status_code==403
    assert post(c,h['reception'],f'/bookings/{bid}/charges',{'service_id':'demo-hanoi-bbq','quantity':2}).status_code==200
    assert post(c,h['reception'],f'/bookings/{bid}/actions/check-out').status_code==409
    pay(c,h,bid,'BALANCE');assert post(c,h['reception'],f'/bookings/{bid}/actions/check-out').status_code==200
    detail=c.get('/api/bookings/'+bid,headers=h['customer']).json();assert detail['invoice']['total']==b['total']+600000;assert detail['rooms'][0]['status']=='CLEANING';assert post(c,h['manager'],'/staff/rooms/demo-hanoi-double1/clean').json()['status']=='AVAILABLE'
    assert post(c,h['customer'],f'/bookings/{bid}/review',{'rating':5,'body':'Tốt'}).status_code==200
    assert post(c,h['reception'],f'/bookings/{bid}/charges',{'service_id':'demo-hanoi-bbq','quantity':1}).status_code==409
    report=c.get('/api/reports',params={'start':day(-1),'end':day(2)},headers=h['admin']).json();assert all('BC'+str(i).zfill(2) in report for i in range(1,25));assert report['BC06']==600000;assert report['revenue']==detail['invoice']['total']

def test_refund(env):
    c,h,db=env;b=book(c,h['customer'],payload(5,6));bid=b['id'];pay(c,h,bid);assert post(c,h['customer'],f'/bookings/{bid}/actions/cancel').status_code==200;rr=c.get('/api/admin/refunds',headers=h['admin']).json()[0];assert post(c,h['manager'],f"/admin/refunds/{rr['id']}/approve").status_code==403
    for a in ['approve','complete']:assert post(c,h['admin'],f"/admin/refunds/{rr['id']}/{a}").status_code==200
    assert c.get('/api/bookings/'+bid,headers=h['customer']).json()['payments'][0]['status']=='REFUNDED'

def test_maintenance(env):
    c,h,db=env;assert post(c,h['manager'],'/staff/maintenance',{'room_id':'demo-hanoi-double1','check_in':day(2),'check_out':day(4)}).status_code==200;assert post(c,h['customer'],'/bookings',payload(2,3)).status_code==409

def test_snapshot(env):
    c,h,db=env;b=book(c,h['customer']);
    with db.tx(True) as conn:run(conn,"UPDATE room_types SET base_price=1 WHERE id='demo-hanoi-double'");run(conn,"UPDATE properties SET policy='{}' WHERE id='demo-hanoi'")
    r=c.get('/api/bookings/'+b['id'],headers=h['customer']).json();assert r['total']==b['total'];assert r['policy_snapshot']==b['policy_snapshot']

def test_demo_disabled(env,monkeypatch):
    c,h,db=env;b=book(c,h['customer']);monkeypatch.setenv('DEMO_PAYMENTS','0');assert post(c,h['customer'],f"/bookings/{b['id']}/payments",{'method':'DEMO'}).status_code==422;assert post(c,h['customer'],f"/bookings/{b['id']}/payments",{'method':'VNPAY'}).status_code==422

def test_home(env):
    c,h,db=env;assert c.get('/').status_code==200;assert 'HANANI' in c.get('/').text;assert c.get('/static/app.js').status_code==200;assert c.get('/openapi.json').status_code==200

def test_backup_restore(env,tmp_path):
    from scripts.backup import copy_verified
    c,h,db=env;b=book(c,h['customer']); copy_verified(tmp_path/'test.db',tmp_path/'snapshot.db');copy_verified(tmp_path/'snapshot.db',tmp_path/'restored.db'); restored=DB('sqlite:///'+str(tmp_path/'restored.db'))
    with restored.tx() as conn:assert one(conn,'SELECT code FROM bookings WHERE id=:id',id=b['id'])['code']==b['code']
    restored.engine.dispose()
