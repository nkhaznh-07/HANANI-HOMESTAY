from test_core import env,book,payload,post,pay
from app.db import run,one,rows
from app.domain import audit
from datetime import datetime
from sqlalchemy.exc import IntegrityError
import pytest

def test_payment_receipt_and_role_scope(env):
    c,h,db=env;b=book(c,h['customer'],payload(4,5));bid=b['id']
    p=post(c,h['customer'],f'/bookings/{bid}/payments',{'method':'BANK_TRANSFER'}).json();pid=p['id']
    assert post(c,h['customer'],f'/payments/{pid}/success').status_code==403
    assert post(c,h['reception2'],f'/payments/{pid}/success').status_code==403
    done=post(c,h['reception'],f'/payments/{pid}/success',{'channel_detail':'Ngân hàng thử nghiệm','external_reference':'TEST-001'});assert done.status_code==200,done.text
    paid_at=done.json()['paid_at'];assert datetime.fromisoformat(paid_at).utcoffset() is not None
    for role in ('customer','reception','manager','admin'):
        res=c.get('/api/bookings/'+bid,headers=h[role]);assert res.status_code==200;d=res.json();x=d['payments'][0]
        assert x['method']=='BANK_TRANSFER' and x['channel_detail']=='Ngân hàng thử nghiệm' and x['external_reference']=='TEST-001' and x['paid_at']==paid_at and x['result_at']==paid_at
        assert x['created_by']['role']=='CUSTOMER' and x['settled_by']['role']=='RECEPTIONIST'
        assert x['settled_by']['name'] if role!='customer' else x['settled_by']['name'] is None
        assert any(e['action']=='PAYMENT_STATUS' and e['details']['new']=='SUCCESS' for e in d['timeline'])
    assert c.get('/api/transactions',headers=h['customer']).status_code==403
    assert c.get('/api/transactions',headers=h['reception2']).json()==[]
    for role in ('reception','manager','admin'):assert any(x['id']==pid for x in c.get('/api/transactions',headers=h[role]).json())
    repeat=post(c,h['reception'],f'/payments/{pid}/success',{'channel_detail':'changed'});assert repeat.json()['paid_at']==paid_at and repeat.json()['channel_detail']=='Ngân hàng thử nghiệm'
    with pytest.raises(IntegrityError):
        with db.tx(True) as conn:run(conn,'UPDATE payments SET channel_detail=:v WHERE id=:id',v='modified',id=pid)

def test_activity_hierarchy_and_historical_snapshot(env):
    c,h,db=env;b=book(c,h['customer'],payload(3,4));bid=b['id'];pay(c,h,bid)
    assert post(c,h['reception'],f'/bookings/{bid}/actions/confirm').status_code==200
    assert post(c,h['admin'],f'/bookings/{bid}/actions/verify').status_code==200
    assert c.get('/api/activity',headers=h['customer']).status_code==403
    def events(role):return c.get('/api/activity',headers=h[role]).json()
    for role in ('reception','manager','admin'):assert any(e['action']=='BOOKING_CREATED' and e['booking_id']==bid for e in events(role))
    assert not any(e['booking_id']==bid for e in events('reception2'))
    for role in ('reception','manager'):assert not any(e['action']=='GUEST_VERIFIED' and e['booking_id']==bid for e in events(role))
    assert any(e['action']=='GUEST_VERIFIED' and e['booking_id']==bid for e in events('admin'))
    # A later role change must not relabel earlier events.
    with db.tx(True) as conn:
        rid=one(conn,"SELECT id FROM users WHERE email='reception@hanani.test'")['id'];run(conn,"UPDATE users SET name='Đổi tên',role='MANAGER' WHERE id=:id",id=rid)
    e=next(e for e in events('admin') if e['booking_id']==bid and e['action']=='BOOKING_STATUS' and e['details']['new']=='CONFIRMED');assert e['actor_role']=='RECEPTIONIST' and e['actor_name']!='Đổi tên'
    assert 'password_hash' not in str(events('admin'))

def test_timeline_refund_and_failed_payment(env):
    c,h,db=env;b=book(c,h['customer'],payload(8,9));bid=b['id'];p=pay(c,h,bid)
    assert post(c,h['customer'],f'/bookings/{bid}/actions/cancel').status_code==200
    r=c.get('/api/bookings/'+bid,headers=h['customer']).json()['refunds'][0]
    for action in ('approve','complete'):assert post(c,h['admin'],f"/admin/refunds/{r['id']}/{action}").status_code==200
    d=c.get('/api/bookings/'+bid,headers=h['customer']).json();assert d['refunds'][0]['decision_at'] and d['refunds'][0]['completed_at'];assert d['refunds'][0]['completed_by']['role']=='ADMIN';assert d['refunds'][0]['completed_by']['name'] is None
    assert [e['created_at'] for e in d['timeline']]==sorted(e['created_at'] for e in d['timeline']);assert any(e['action']=='REFUND_complete' for e in d['timeline'])
    b2=book(c,h['customer'],payload(11,12));p=post(c,h['customer'],f"/bookings/{b2['id']}/payments",{'method':'CASH'}).json();assert post(c,h['reception'],f"/payments/{p['id']}/failure").status_code==200
    x=c.get('/api/bookings/'+b2['id'],headers=h['customer']).json()['payments'][0];assert x['status']=='FAILED' and x['paid_at'] is None and x['result_at'] and not x['demo']

def test_legacy_no_fake_actor(env):
    c,h,db=env;b=book(c,h['customer'],payload(5,6));p=pay(c,h,b['id'])
    with db.tx(True) as conn:run(conn,'UPDATE audit SET actor_role=NULL,actor_name=NULL WHERE entity_id=:id',id=p['id'])
    d=c.get('/api/bookings/'+b['id'],headers=h['admin']).json();assert d['payments'][0]['paid_at'] and d['payments'][0]['settled_by']=={'name':None,'role':None}
    assert any(e['historical'] and e['entity_id']==p['id'] for e in d['timeline'])
