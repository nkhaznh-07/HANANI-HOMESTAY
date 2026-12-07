from test_core import env
from app.demo_data import add_demo
from app.demo_credentials import demo_password,export_credentials,reset_demo_passwords,expected_accounts
from app.db import one,rows
from app.auth import create_user

def test_unique_30_demo_credentials(env,tmp_path):
    client,headers,db=env
    assert add_demo(db,'QA-demo-123456')['created_bookings']==20
    path,accounts=export_credentials(db,'Demo!123456','QA-demo-123456',path=tmp_path/'accounts.csv')
    assert path.is_file() and len(accounts)==30 and len({r['Mat khau'] for r in accounts})==30
    assert set(r['Email'] for r in accounts)==set(expected_accounts())
    for r in accounts:
        assert client.post('/api/auth/login',json={'identifier':r['Email'],'password':r['Mat khau']}).status_code==200
    assert client.post('/api/auth/login',json={'identifier':'manager@hanani.test','password':demo_password('Demo!123456','admin@hanani.test')}).status_code==401
    assert client.post('/api/auth/login',json={'identifier':'admin@hanani.test','password':'Demo!123456'}).status_code==401
    _,again=export_credentials(db,'Different-master-123',path=path)
    assert again==accounts

def test_reset_demo_only(env,tmp_path):
    client,headers,db=env
    add_demo(db,'QA-demo-123456')
    with db.tx(True) as c:
        custom=create_user(c,'real@example.test','0981234567','Khách tự tạo','Personal!12345')
        old=one(c,'SELECT password_hash FROM users WHERE id=:id',id=custom['id'])['password_hash']
        bookings=rows(c,'SELECT * FROM bookings ORDER BY id')
    assert len(reset_demo_passwords(db,'New-master-123456'))==30
    assert client.get('/api/me',headers=headers['admin']).status_code==401
    with db.tx() as c:
        assert rows(c,'SELECT * FROM bookings ORDER BY id')==bookings
        assert one(c,'SELECT password_hash FROM users WHERE id=:id',id=custom['id'])['password_hash']==old
    assert client.post('/api/auth/login',json={'identifier':'real@example.test','password':'Personal!12345'}).status_code==200
    assert client.post('/api/auth/login',json={'identifier':'admin@hanani.test','password':demo_password('Demo!123456','admin@hanani.test')}).status_code==401
    _,accounts=export_credentials(db,'New-master-123456',path=tmp_path/'new.csv')
    assert len(accounts)==30 and len({r['Mat khau'] for r in accounts})==30
