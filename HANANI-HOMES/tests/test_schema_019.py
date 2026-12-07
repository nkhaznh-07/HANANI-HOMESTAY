import pytest
from test_core import env,day,payload,post,book,pay
from app.db import one,rows,run,insert,uid,now
from sqlalchemy.exc import IntegrityError
from scripts.check_reference_schema import check

def test_reference_schema():
    r=check();assert r['objects']['table']==48 and r['objects']['trigger']==12 and r['objects']['view']==3 and r['integrity']=='ok' and not r['foreign_key_errors']

def test_snapshot_and_policy_version(env):
    c,h,db=env;b=book(c,h['customer'],payload(2,4));bid=b['id'];d=c.get('/api/bookings/'+bid,headers=h['customer']).json();assert len(d['nightly_rates'])==2 and sum(x['don_gia'] for x in d['nightly_rates'])==b['room_amount'];old=d['policy_version']['id']
    policy={'free_cancel_hours':24,'late_refund_percent':25,'check_in_hour':14,'check_out_hour':12}
    assert c.patch('/api/manage/properties/demo-hanoi',headers=h['admin'],json={'policy':policy}).status_code==200
    assert c.get('/api/bookings/'+bid,headers=h['customer']).json()['policy_version']['id']==old
    b2=book(c,h['customer'],payload(9,11));assert c.get('/api/bookings/'+b2['id'],headers=h['customer']).json()['policy_version']['id']!=old
    with pytest.raises(IntegrityError):
        with db.tx(True) as conn:run(conn,'UPDATE gia_dem_da_chot SET don_gia=1 WHERE lich_id=:a',a=d['nightly_rates'][0]['lich_id'])
    with pytest.raises(IntegrityError):
        with db.tx(True) as conn:insert(conn,'gia_dem_da_chot',lich_id=d['nightly_rates'][0]['lich_id'],ngay=day(20),don_gia=1)

def test_stay_and_invoice_lines(env):
    c,h,db=env;b=book(c,h['customer'],payload(promo='HANANI10'));bid=b['id'];pay(c,h,bid)
    for a in ['confirm','verify','check-in']:assert post(c,h['reception'],f'/bookings/{bid}/actions/{a}').status_code==200
    d=c.get('/api/bookings/'+bid,headers=h['customer']).json();assert len(d['stays'])==1 and d['stays'][0]['nhan_boi'] and d['stays'][0]['tra_luc'] is None
    assert post(c,h['reception'],f'/bookings/{bid}/charges',{'service_id':'demo-hanoi-bbq','quantity':2}).status_code==200
    pay(c,h,bid,'BALANCE');assert post(c,h['reception'],f'/bookings/{bid}/actions/check-out').status_code==200
    d=c.get('/api/bookings/'+bid,headers=h['customer']).json();assert d['stays'][0]['tra_boi'] and d['stays'][0]['tra_luc'];assert {x['loai'] for x in d['invoice_lines']}=={'PHONG','DICH_VU','GIAM_GIA'};assert sum(x['thanh_tien'] for x in d['invoice_lines'])==d['invoice']['total']
    with db.tx() as conn:assert one(conn,'SELECT tong_tien FROM v_tong_hoa_don WHERE don_id=:b',b=bid)['tong_tien']==d['invoice']['total']

def test_request_cancel_scope(env):
    c,h,db=env;b=book(c,h['customer'],payload(5,6));bid=b['id'];pay(c,h,bid)
    r=post(c,h['customer'],f'/bookings/{bid}/changes',{'kind':'CANCEL','body':'Đổi kế hoạch'});assert r.status_code==200;rid=r.json()['id'];path=f'/staff/booking-requests/{rid}/approve'
    assert post(c,h['reception2'],path,{'reason':'Không có quyền'}).status_code==403
    assert c.get('/api/staff/booking-requests',headers=h['reception2']).json()==[]
    assert post(c,h['reception'],path,{'reason':'Hủy đúng chính sách'}).status_code==200
    d=c.get('/api/bookings/'+bid,headers=h['customer']).json();assert d['status']=='CANCELLED' and d['refunds'] and d['payment_states'][0]['trang_thai']=='DANG_HOAN_TIEN'
    assert post(c,h['reception'],path,{'reason':'lặp'}).status_code==409

def test_change_success_and_conflict(env):
    c,h,db=env;b=book(c,h['customer'],payload(3,4));bid=b['id'];pay(c,h,bid)
    blocker=book(c,h['customer'],payload(10,11));r=post(c,h['customer'],f'/bookings/{bid}/changes',{'body':'Đổi lịch','check_in':day(10),'check_out':day(11)});assert r.status_code==200;rid=r.json()['id'];path=f'/staff/booking-requests/{rid}/approve'
    assert post(c,h['reception'],path,{'reason':'Kiểm tra'}).status_code==409
    with db.tx() as conn:assert one(conn,'SELECT active,superseded FROM allocations WHERE booking_id=:b',b=bid)=={'active':1,'superseded':0}
    assert post(c,h['customer'],f"/bookings/{blocker['id']}/actions/cancel").status_code==200
    assert post(c,h['reception'],path,{'reason':'Đã kiểm tra'}).status_code==200
    d=c.get('/api/bookings/'+bid,headers=h['customer']).json();assert d['check_in']==day(10) and d['total']==b['total'] and d['nightly_rates'][0]['ngay']==day(10)
    with db.tx() as conn:assert sorted(x['superseded'] for x in rows(conn,'SELECT superseded FROM allocations WHERE booking_id=:b',b=bid))==[0,1]

def test_refund_immutable(env):
    c,h,db=env;b=book(c,h['customer'],payload(5,6));p=pay(c,h,b['id']);
    with pytest.raises(IntegrityError):
        with db.tx(True) as conn:run(conn,'UPDATE payments SET amount=amount+1 WHERE id=:p',p=p['id'])
    with pytest.raises(IntegrityError):
        with db.tx(True) as conn:insert(conn,'refunds',id=uid(),payment_id=p['id'],amount=p['amount']+1,status='REQUESTED',reason='test',created_at=now())

def test_room_metadata(env):
    c,h,db=env;r=c.patch('/api/manage/room-types/demo-hanoi-double',headers=h['manager'],json={'area_m2':23.5,'bed_count':1});assert r.status_code==200 and r.json()['area_m2']==23.5
    assert c.patch('/api/manage/room-types/demo-hanoi-double',headers=h['manager'],json={'bed_count':-1}).status_code==400
    res=c.get('/api/availability',params={'check_in':day(2),'check_out':day(3),'property_id':'demo-hanoi'}).json();matching=[x for x in res if x['room_type_id']=='demo-hanoi-double'];assert matching and all(x['area_m2']==23.5 and x['bed_count']==1 for x in matching)
