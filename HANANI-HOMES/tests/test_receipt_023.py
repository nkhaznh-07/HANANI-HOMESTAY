from test_core import env,book,payload,post
from app.db import insert,rows,run
from app.domain import now,uid
from app.demo_data import add_demo


def test_staff_receipt_only_and_visible_to_booking_viewers(env):
    c,h,db=env
    b=book(c,h['customer'],payload(7,8,promo='HANANI10'));bid=b['id']
    for method in ('DEMO','VNPAY','MOMO'):
        assert post(c,h['customer'],f'/bookings/{bid}/payments',{'method':method}).status_code==422
    p=post(c,h['customer'],f'/bookings/{bid}/payments',{'method':'CARD'}).json();pid=p['id']
    d=c.get('/api/bookings/'+bid,headers=h['customer']).json()['payments'][0]
    assert not d['can_confirm'] and not d['confirmed_at'] and d['promo_code']=='HANANI10'
    assert post(c,h['customer'],f'/payments/{pid}/success').status_code==403
    assert post(c,h['reception2'],f'/payments/{pid}/success').status_code==403
    assert post(c,h['reception'],f'/payments/{pid}/success',{'actor_name':'Fake'}).status_code==422
    done=post(c,h['reception'],f'/payments/{pid}/success',{'channel_detail':'POS','external_reference':'TX-01'}).json()
    expected=c.get('/api/me',headers=h['reception']).json()['name']
    assert done['confirmed_by']=={'name':expected,'role':'RECEPTIONIST'} and done['confirmed_at']==done['paid_at'] and not done['can_confirm']
    for role in ('customer','reception','manager','admin'):
        p=c.get('/api/bookings/'+bid,headers=h[role]).json()['payments'][0]
        assert p['confirmed_by']==done['confirmed_by'] and p['confirmed_at']==done['confirmed_at'] and p['promo_code']=='HANANI10'
    repeat=post(c,h['admin'],f'/payments/{pid}/success').json();assert repeat['confirmed_by']==done['confirmed_by'] and repeat['confirmed_at']==done['confirmed_at']
    assert c.get('/api/bookings/'+bid,headers=h['reception2']).status_code==403
    assert c.get('/api/activity',headers=h['customer']).status_code==403
    with db.tx(True) as conn:
        assert len(rows(conn,"SELECT * FROM audit WHERE entity_id=:id AND action='PAYMENT_STATUS'",id=pid))==1
        run(conn,"UPDATE users SET name='Tên mới' WHERE email='reception@hanani.test'")
    assert c.get('/api/bookings/'+bid,headers=h['customer']).json()['payments'][0]['confirmed_by']['name']==expected


def test_legacy_pending_can_be_discarded_without_releasing_booking(env):
    c,h,db=env;b=book(c,h['customer'],payload(9,10));bid=b['id'];pid=uid()
    with db.tx(True) as conn:insert(conn,'payments',id=pid,booking_id=bid,amount=b['total'],method='DEMO',status='PENDING',purpose='BOOKING',reference=uid(),created_at=now())
    assert post(c,h['customer'],f'/payments/{pid}/discard-legacy').status_code==403
    assert post(c,h['reception'],f'/payments/{pid}/success').status_code==409
    assert post(c,h['reception'],f'/payments/{pid}/discard-legacy').status_code==200
    d=c.get('/api/bookings/'+bid,headers=h['customer']).json();assert d['status']=='PENDING_PAYMENT' and d['payments'][0]['method']=='DEMO' and d['payments'][0]['status']=='FAILED' and not d['payments'][0]['confirmed_at']
    assert post(c,h['customer'],f'/bookings/{bid}/payments',{'method':'CASH'}).status_code==200


def test_fresh_sample_payment_types_and_promo(env):
    c,h,db=env;assert add_demo(db,'QA-demo-123456')['created_bookings']==20
    payments=c.get('/api/transactions',headers=h['admin']).json();assert {p['method'] for p in payments}=={'CASH','CARD','BANK_TRANSFER','OTHER'}
    assert any(p['promo_code']=='HANANI10' and p['booking_discount']>0 for p in payments)
    assert all('Dữ liệu mẫu' in p['source_note'] and not p['confirmed_at'] for p in payments)
