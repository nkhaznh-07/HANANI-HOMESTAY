from test_core import env, day, post


def test_form_options_scope(env):
    c,h,db=env
    path='/api/staff/form-options'
    assert c.get(path,headers=h['customer']).status_code==403
    assert c.get(path,headers=h['reception']).status_code==403
    a=c.get(path,headers=h['admin']).json(); m=c.get(path,headers=h['manager']).json()
    assert len(a['properties'])>len(m['properties'])>0
    ids={p['id'] for p in m['properties']}
    assert 'demo-hanoi' in ids and 'demo-dalat' not in ids
    assert all(t['property_id'] in ids for t in m['room_types']+m['staff'])
    assert all('password_hash' not in t and 'email' not in t for t in a['staff'])


def test_management_creates_and_updates(env):
    c,h,db=env; pid='demo-hanoi'; staff=c.get('/api/staff/form-options',headers=h['manager']).json()['staff']; uid=next(x['id'] for x in staff if x['property_id']==pid and x['role']=='RECEPTIONIST')
    samples={'prices':{'room_type_id':'demo-hanoi-double','start_date':day(),'end_date':day(3),'days':'0,4,5','price':650000,'priority':20},'services':{'property_id':pid,'name':'Dịch vụ kiểm thử','price':50000,'unit':'lượt','active':1},'expenses':{'property_id':pid,'category':'Điện','description':'Chi phí thử','amount':20000,'expense_date':day()},'shifts':{'property_id':pid,'user_id':uid,'start_at':day()+'T08:00:00+07:00','end_at':day()+'T16:00:00+07:00','notes':'Ca sáng'},'tasks':{'property_id':pid,'user_id':uid,'description':'Dọn sân vườn','status':'OPEN'}}
    changes={'prices':{'price':690000},'services':{'price':60000},'expenses':{'amount':30000},'shifts':{'notes':'Đã bàn giao'},'tasks':{'status':'DONE'}}
    for k,d in samples.items():
        path='/manage/'+k; r=post(c,h['manager'],path,d);assert r.status_code==201,r.text;rid=r.json()['id']
        r=c.patch('/api'+path+'/'+rid,headers=h['manager'],json=changes[k]);assert r.status_code==200,r.text
        assert all(r.json()[key]==v for key,v in changes[k].items())
        assert c.patch('/api'+path+'/'+rid,headers=h['reception2'],json=changes[k]).status_code==403
        assert any(x['id']==rid for x in c.get('/api'+path,headers=h['manager']).json())
    assert post(c,h['manager'],'/manage/services',{'property_id':'demo-dalat','name':'Ngoài phạm vi','price':1000}).status_code==403
    assert post(c,h['manager'],'/manage/tasks',{**samples['tasks'],'user_id':'nonexistent'}).status_code==400


def test_invalid_intervals(env):
    c,h,db=env; d={'room_type_id':'demo-hanoi-double','start_date':day(2),'end_date':day(1),'price':10000}
    assert post(c,h['admin'],'/manage/prices',d).status_code==400
    assert post(c,h['admin'],'/manage/prices',{**d,'end_date':day(3),'days':'7'}).status_code==400
    r=post(c,h['admin'],'/manage/prices',{**d,'end_date':day(3)});assert r.status_code==201
    assert c.patch('/api/manage/prices/'+r.json()['id'],headers=h['admin'],json={'end_date':day()}).status_code==400
