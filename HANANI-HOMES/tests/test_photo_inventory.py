import base64,io,json,hashlib
from pathlib import Path
from PIL import Image
from test_core import env,day,post,book,payload
from app.catalog import AMENITIES

def test_photos_and_hidden(env):
    c,h,db=env
    public=c.get('/api/properties').json(); allp=c.get('/api/manage/properties',headers=h['admin']).json()
    assert len(public)==34 and len(allp)==49 and sum(not p['has_cover'] for p in allp)==15
    assert 'dl04' not in {p['id'] for p in public}
    for p in public:
        for g in p['gallery']:
            assert not g['illustration'] and c.get(g['url']).status_code==200
    o=c.get('/api/catalog/options').json();assert len(o['services'])==6 and sum(len(x['gallery']) for x in o['regions'])==19 and len(AMENITIES)==65
    assert c.get('/api/catalog/offers',params={'check_in':day(),'check_out':day(1),'property_id':'dl04','rental_type':'ENTIRE_HOME'}).json()==[]
    assert post(c,h['customer'],'/bookings',{'property_id':'dl04','check_in':day(),'check_out':day(1),'rooms':[{'room_id':'dl04-entire1','guests':2}]}).status_code==404

def test_manager_add_home_upload_and_delete(env,monkeypatch,tmp_path):
    c,h,db=env;import app.catalog as cat;import app.admin as adm
    monkeypatch.setattr(cat,'ASSETS',tmp_path/'assets');monkeypatch.setattr(adm,'ASSETS',tmp_path/'assets')
    data={'name':'Nhà thử nghiệm','city':'Hà Nội','address':'Địa chỉ thử nghiệm','rental_type':'ENTIRE_HOME','approved':1,'capacity':8,'base_price':900000}
    r=post(c,h['manager'],'/manage/properties',data);assert r.status_code==201,r.text;pid=r.json()['id'];assert r.json()['approved']==0
    assert pid in {p['id'] for p in c.get('/api/manage/properties',headers=h['manager']).json()}
    assert c.patch('/api/manage/properties/'+pid,headers=h['manager'],json={'approved':1}).status_code==403
    assert c.patch('/api/manage/properties/'+pid,headers=h['admin'],json={'approved':1}).status_code==200
    assert pid not in {p['id'] for p in c.get('/api/properties').json()}
    b=io.BytesIO();Image.new('RGB',(500,400),'green').save(b,'JPEG');data={'kind':'cover','data':base64.b64encode(b.getvalue()).decode()}
    assert post(c,h['customer'],'/manage/photos/'+pid,data).status_code==403
    assert post(c,h['manager'],'/manage/photos/'+pid,{'kind':'cover','data':'not-an-image'}).status_code==400
    r=post(c,h['manager'],'/manage/photos/'+pid,data);assert r.status_code==200,r.text;assert (cat.ASSETS/r.json()['url'].removeprefix('/static/images/')).is_file()
    assert pid in {p['id'] for p in c.get('/api/properties').json()}
    offer=c.get('/api/catalog/offers',params={'check_in':day(),'check_out':day(1),'property_id':pid,'rental_type':'ENTIRE_HOME','adults':4,'children':2}).json()[0]
    b=book(c,h['customer'],{'property_id':pid,'check_in':day(),'check_out':day(1),'rooms':offer['selection']})
    assert c.delete('/api/manage/properties/'+pid+'?permanent=true',headers=h['manager']).status_code==409
    assert post(c,h['customer'],'/bookings/'+b['id']+'/actions/cancel').status_code==200
    assert c.delete('/api/manage/properties/'+pid+'?permanent=true',headers=h['manager']).status_code==409
    assert c.patch('/api/manage/properties/'+pid,headers=h['manager'],json={'active':0}).status_code==200
    assert pid not in {p['id'] for p in c.get('/api/properties').json()}
    assert c.get('/api/bookings/'+b['id'],headers=h['customer']).status_code==200

def test_room_create_archive_scope(env):
    c,h,db=env
    d={'property_id':'demo-hanoi','room_type_id':'demo-hanoi-double','number':'NEW-101'}
    r=post(c,h['manager'],'/manage/rooms',d);assert r.status_code==201,r.text;rid=r.json()['id']
    assert c.delete('/api/manage/rooms/demo-dalat-double1'+'?permanent=true',headers=h['manager']).status_code==403
    assert c.delete('/api/manage/rooms/'+rid+'?permanent=true',headers=h['customer']).status_code==403
    assert c.patch('/api/manage/rooms/'+rid,headers=h['manager'],json={'active':0}).status_code==200
    assert c.patch('/api/manage/rooms/'+rid,headers=h['manager'],json={'active':1}).status_code==200
    assert c.delete('/api/manage/rooms/'+rid+'?permanent=true',headers=h['manager']).status_code==200
    assert c.patch('/api/manage/rooms/'+rid,headers=h['manager'],json={'active':1}).status_code==404
    book(c,h['customer']);assert c.delete('/api/manage/rooms/demo-hanoi-double1'+'?permanent=true',headers=h['manager']).status_code==409

def test_assets_manifest_bytes():
    root=Path(__file__).resolve().parents[1];m=json.loads((root/'docs/IMAGE-MANIFEST.json').read_text(encoding='utf-8'));seen=set()
    for i in m['images']:
        p=root/'app/static/images'/('logo.png' if i['path']=='LOGO/logo.png' else 'catalog/'+i['path']);raw=p.read_bytes();digest=hashlib.sha256(raw).hexdigest();assert digest not in seen;seen.add(digest);assert i['sha256']==digest
        with Image.open(io.BytesIO(raw)) as im:im.verify()
    assert len(seen)==199
