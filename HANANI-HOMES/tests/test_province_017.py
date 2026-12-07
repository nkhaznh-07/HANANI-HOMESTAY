from app.demo_credentials import demo_password
from test_core import env, day, post, payload
from app.demo_data import add_demo
from app.db import one, rows, run, insert


def login(c,email,password='Demo!123456'):
    r=c.post('/api/auth/login',json={'identifier':email,'password':demo_password(password,email)})
    assert r.status_code==200,r.text
    return {'Authorization':'Bearer '+r.json()['token']}


def test_reception_province_read_and_actions(env):
    c,h,db=env
    result=add_demo(db,'QA-demo-123456')
    assert result['created_bookings']==20 and result['created_receptionists']==5,result
    locations={'reception':'Hà Nội','reception2':'Đà Lạt','reception-hg':'Hà Giang','reception-nb':'Ninh Bình','reception-hu':'Huế','reception-dt':'Đồng Tháp','reception-hcm':'Hồ Chí Minh'}
    all_bookings=c.get('/api/bookings',headers=h['admin']).json()
    assert len(all_bookings)==20 and len({b['city'] for b in all_bookings})==7
    with db.tx() as conn:
        assert len(rows(conn,"SELECT DISTINCT p.city FROM bookings b JOIN properties p ON p.id=b.property_id WHERE b.id LIKE 'qa-%'"))==7
        by_id={p['id']:p['city'] for p in rows(conn,'SELECT id,city FROM properties')}
        pay_ids={p['booking_id']:p['id'] for p in rows(conn,'SELECT id,booking_id FROM payments')}
    for account,city in locations.items():
        headers=h[account] if account in h else login(c,account+'@hanani.test','QA-demo-123456')
        me=c.get('/api/me',headers=headers).json();assert me['reception_city']==city
        assert set(me['properties'])=={k for k,v in by_id.items() if v==city}
        local=c.get('/api/bookings',headers=headers).json();assert local and all(b['city']==city for b in local)
        assert {b['id'] for b in local}=={b['id'] for b in all_bookings if b['city']==city}
        users=c.get('/api/staff/users',headers=headers).json();assert {u['id'] for u in users}=={b['customer_id'] for b in local}
        for endpoint in ('rooms','calendar','services'):
            rs=c.get('/api/staff/'+endpoint,headers=headers);assert rs.status_code==200
            assert all(by_id[x['property_id']]==city for x in rs.json())
        assert all(p['city']==city for p in c.get('/api/properties',headers=headers).json())
        assert [p['city'] for p in c.get('/api/catalog/options',headers=headers).json()['regions']]==[city]
        foreign=next(b for b in all_bookings if b['city']!=city and b['id'] in pay_ids)
        bid=foreign['id'];pid=foreign['property_id']
        assert c.get('/api/bookings/'+bid,headers=headers).status_code==403
        for action in ('confirm','verify','check-in','check-out','cancel','no-show'):
            assert post(c,headers,'/bookings/'+bid+'/actions/'+action).status_code==403
        assert post(c,headers,'/payments/'+pay_ids[bid]+'/success').status_code==403
        assert c.get('/api/bookings/'+bid+'/messages',headers=headers).status_code==403
        assert post(c,headers,'/bookings/'+bid+'/charges',{'description':'QA','quantity':1,'unit_price':100}).status_code==403
        assert post(c,headers,'/staff/walk-in',{**payload(prop=pid), 'customer_id':foreign['customer_id']}).status_code==403
        assert post(c,headers,'/bookings/quote',payload(prop=pid)).status_code==403
        assert not c.get('/api/catalog/offers',headers=headers,params={'check_in':day(25),'check_out':day(26),'city':foreign['city']}).json()
        assert not c.get('/api/availability',headers=headers,params={'check_in':day(25),'check_out':day(26),'city':foreign['city']}).json()
        assert c.get('/api/manage/properties',headers=headers).status_code==403
    assert len({p['city'] for p in c.get('/api/properties').json()})==7


def test_assignment_reject_cross_province_and_transfer(env):
    c,h,db=env;admin=h['admin'];rec=h['reception']
    me=c.get('/api/me',headers=rec).json();rid=me['id']
    assert c.post('/api/staff/users/'+rid+'/assignments',headers=admin,json={'property_id':'demo-dalat'}).status_code==409
    with db.tx() as conn:
        hn=next(p['id'] for p in rows(conn,"SELECT id FROM properties WHERE city='Hà Nội' AND id<>'demo-hanoi'"))
    assert c.post('/api/staff/users/'+rid+'/assignments',headers=admin,json={'property_id':hn}).status_code==200
    assert c.patch('/api/manage/properties/'+hn,headers=admin,json={'city':'Huế'}).status_code==409
    for prop in ('demo-hanoi',hn):assert c.delete('/api/staff/users/'+rid+'/assignments/'+prop,headers=admin).status_code==200
    assert c.get('/api/me',headers=rec).json()['properties']==[]
    assert c.get('/api/staff/rooms',headers=rec).json()==[]
    assert c.post('/api/staff/users/'+rid+'/assignments',headers=admin,json={'property_id':'demo-dalat'}).status_code==200
    assert c.get('/api/me',headers=rec).json()['reception_city']=='Đà Lạt'
    assert all(r['city']=='Đà Lạt' for r in c.get('/api/staff/rooms',headers=rec).json())


def test_legacy_conflicts_fail_closed_and_role_change(env):
    c,h,db=env;admin=h['admin'];rec=h['reception']
    rid=c.get('/api/me',headers=rec).json()['id'];mid=c.get('/api/me',headers=h['manager']).json()['id']
    with db.tx(True) as conn:
        insert(conn,'assignments',user_id=rid,property_id='demo-dalat')
        insert(conn,'assignments',user_id=mid,property_id='demo-dalat')
    assert c.get('/api/me',headers=rec).json()['reception_city'] is None
    assert c.get('/api/staff/rooms',headers=rec).json()==[]
    assert c.get('/api/bookings',headers=rec).json()==[]
    assert c.get('/api/properties',headers=rec).json()==[]
    assert c.patch('/api/staff/users/'+mid,headers=admin,json={'role':'RECEPTIONIST'}).status_code==409
    assert c.delete('/api/staff/users/'+rid+'/assignments/demo-dalat',headers=admin).status_code==200
    assert c.get('/api/me',headers=rec).json()['reception_city']=='Hà Nội'
    no_anchor={'name':'Lễ tân mới','email':'new-rec@hanani.test','phone':'0999900099','role':'RECEPTIONIST','password':'Demo!123456'}
    assert post(c,admin,'/staff/users',no_anchor).status_code==400
    assert post(c,admin,'/staff/users',{**no_anchor,'property_id':'demo-hanoi'}).status_code==201


def test_same_province_multiple_properties_walk_in(env):
    c,h,db=env;rec=h['reception'];admin=h['admin']
    with db.tx() as conn:
        p=next(r for r in rows(conn,"SELECT r.id,r.property_id,t.image FROM rooms r JOIN properties p ON p.id=r.property_id JOIN room_types t ON t.id=r.room_type_id WHERE p.city='Hà Nội' AND p.id<>'demo-hanoi' AND p.rental_type='ROOM' ORDER BY r.id") if __import__('app.catalog',fromlist=['local_photo']).local_photo(r['image']))
    u=post(c,rec,'/staff/users',{'name':'Khách tại quầy','email':'new-guest@hanani.test','phone':'0999999876','role':'CUSTOMER','password':'Demo!123456','property_id':p['property_id']});assert u.status_code==201,u.text
    d={**payload(20,21,room=p['id'],prop=p['property_id']), 'customer_id':u.json()['id']}
    b=post(c,rec,'/staff/walk-in',d);assert b.status_code==201,b.text
    assert c.get('/api/bookings/'+b.json()['id'],headers=rec).status_code==200
    assert c.get('/api/bookings/'+b.json()['id'],headers=h['reception2']).status_code==403
