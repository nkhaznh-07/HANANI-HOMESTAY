from test_core import env,book,payload,post
from app.db import run,one


def test_four_manual_methods_and_promo_snapshot(env):
    c,h,db=env
    for i,method in enumerate(('CASH','CARD','BANK_TRANSFER','OTHER')):
        b=book(c,h['customer'],payload(20+i,21+i,promo='HANANI10' if i==0 else ''));bid=b['id']
        p=post(c,h['customer'],f'/bookings/{bid}/payments',{'method':method});assert p.status_code==200,p.text;pid=p.json()['id']
        assert post(c,h['customer'],f'/payments/{pid}/success').status_code==403
        assert post(c,h['reception2'],f'/payments/{pid}/success').status_code==403
        assert c.get('/api/bookings/'+bid,headers=h['customer']).json()['payments'][0]['paid_at'] is None
        if method=='OTHER':assert post(c,h['reception'],f'/payments/{pid}/success').status_code==400
        details={'channel_detail':'POS thử nghiệm' if method=='CARD' else 'Kênh thử nghiệm','external_reference':'REF-'+str(i)} if method!='CASH' else {}
        settled=post(c,h['reception'],f'/payments/{pid}/success',details);assert settled.status_code==200,settled.text
        for role in ('customer','reception','manager','admin'):
            d=c.get('/api/bookings/'+bid,headers=h[role]).json();x=d['payments'][0];assert x['method']==method and x['paid_at'] and x['status']=='SUCCESS'
            assert x['promo_code']==('HANANI10' if i==0 else None) and x['booking_discount']==b['discount']
            if method!='CASH':assert x['channel_detail']==details['channel_detail'] and x['external_reference']==details['external_reference']
        if i==0:
            with db.tx(True) as conn:run(conn,"UPDATE promotions SET code='RENAMED10' WHERE code='HANANI10'")
            d=c.get('/api/bookings/'+bid,headers=h['customer']).json();assert d['promo_code']=='HANANI10' and d['promo_code_source']=='BOOKING_SNAPSHOT'
    assert {p['method'] for p in c.get('/api/transactions',headers=h['reception']).json()}=={'CASH','CARD','BANK_TRANSFER','OTHER'}
    assert c.get('/api/transactions',headers=h['reception2']).json()==[]


def test_walkin_promo_and_card_balance(env):
    c,h,db=env
    with db.tx() as conn:customer=one(conn,"SELECT id FROM users WHERE email='customer@hanani.test'")['id']
    res=post(c,h['reception'],'/staff/walk-in',{**payload(promo='HANANI10'),'customer_id':customer});assert res.status_code==201,res.text;bid=res.json()['id']
    p=post(c,h['reception'],f'/bookings/{bid}/payments',{'method':'CASH'}).json();assert post(c,h['reception'],f"/payments/{p['id']}/success").status_code==200
    for action in ('confirm','verify','check-in'):assert post(c,h['reception'],f'/bookings/{bid}/actions/{action}').status_code==200
    assert post(c,h['reception'],f'/bookings/{bid}/charges',{'service_id':'demo-hanoi-bbq','quantity':1}).status_code==200
    p=post(c,h['reception'],f'/bookings/{bid}/payments',{'method':'CARD','purpose':'BALANCE'}).json();assert post(c,h['reception'],f"/payments/{p['id']}/success",{'channel_detail':'POS','external_reference':'POS-1'}).status_code==200
    assert post(c,h['reception'],f'/bookings/{bid}/actions/check-out').status_code==200
    d=c.get('/api/bookings/'+bid,headers=h['customer']).json();assert d['invoice'] and d['promo_code']=='HANANI10' and d['bill']['outstanding']==0 and {p['method'] for p in d['payments']}=={'CASH','CARD'}
    assert sum(x['thanh_tien'] for x in d['invoice_lines'])==d['invoice']['total']
