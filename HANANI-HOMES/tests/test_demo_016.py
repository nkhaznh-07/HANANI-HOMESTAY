from app.demo_credentials import demo_password
from test_core import env,book,post
from app.demo_data import add_demo
from app.main import create_app
from app.db import one,rows

def test_demo_data_and_repeat(env):
    c,h,db=env
    result=add_demo(db,'QA-demo-123456');assert result['created_users']==20 and result['created_bookings']==20,result
    again=add_demo(db,'Other-demo-123456');assert again['existing_users']==20 and again['existing_bookings']==20,again
    for i in range(1,21):
        r=c.post('/api/auth/login',json={'identifier':f'customer{i:02}@hanani.test','password':demo_password('QA-demo-123456',f'customer{i:02}@hanani.test')});assert r.status_code==200
        assert len(c.get('/api/bookings',headers={'Authorization':'Bearer '+r.json()['token']}).json())==1
    with db.tx() as conn:
        assert len(rows(conn,"SELECT * FROM invoices WHERE id LIKE 'qa-%'"))==6
        assert len(rows(conn,"SELECT DISTINCT status FROM bookings WHERE id LIKE 'qa-%'"))==7
        assert not rows(conn,"SELECT * FROM outbox WHERE user_id LIKE 'qa-%'")

def test_delete_catalog_no_resurrection(env):
    c,h,db=env
    pid='hg04'
    assert c.delete('/api/manage/properties/'+pid+'?permanent=true',headers=h['manager']).status_code==403
    r=c.delete('/api/manage/properties/'+pid+'?permanent=true',headers=h['admin']);assert r.status_code==200,r.text
    create_app(db,worker=False)
    with db.tx() as conn:assert not one(conn,'SELECT id FROM properties WHERE id=:id',id=pid)

def test_stop_vs_delete_history(env):
    c,h,db=env;b=book(c,h['customer']);path='/api/manage/rooms/demo-hanoi-double1'
    assert c.patch(path,headers=h['manager'],json={'active':0}).status_code==409
    assert post(c,h['customer'],'/bookings/'+b['id']+'/actions/cancel').status_code==200
    assert c.patch(path,headers=h['manager'],json={'active':0}).status_code==200
    assert c.delete(path+'?permanent=true',headers=h['manager']).status_code==409
    assert c.patch(path,headers=h['manager'],json={'active':1}).status_code==200
