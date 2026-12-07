from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from test_core import env,day,post,book,payload
from app.db import rows,one,run
from app.catalog import AMENITIES

def offers(c,**params):
    r=c.get('/api/catalog/offers',params={'check_in':day(),'check_out':day(1),**params});assert r.status_code==200,r.text;return r.json()
def test_catalog_49(env):
    c,h,db=env;ps=c.get('/api/properties').json();assert len(ps)==34
    assert Counter(p['rental_type'] for p in ps)=={'ROOM':17,'ENTIRE_HOME':17}
    for city,n in Counter(p['city'] for p in ps).items():
        assert 1<=n<=7
    assert all(1<=len(p['gallery'])<=4 for p in ps)
    opts=c.get('/api/catalog/options').json();assert len(opts['regions'])==7 and all(1<=len(r['gallery'])<=4 for r in opts['regions']);assert len(AMENITIES)>=30
    assert len(offers(c))==34

def test_filter_and_multi_room(env):
    c,h,db=env;rs=offers(c,city='Hà Giang',rental_type='ROOM',adults=3,children=2,small_rooms=1,large_rooms=1,amenities=['Wi-Fi','Bếp'])
    assert len(rs)==3
    for r in rs:
        assert len(r['rooms'])==2 and {x['room_size'] for x in r['rooms']}=={'SMALL','LARGE'}
        assert sum(x['adults'] for x in r['selection'])==3 and sum(x['children'] for x in r['selection'])==2
        assert all(x['guests']==x['adults']+x['children'] for x in r['selection'])
    r=rs[0]; d={'property_id':r['property_id'],'check_in':day(),'check_out':day(1),'rooms':r['selection']}; b=book(c,h['customer'],d)
    with db.tx() as conn:assert sum(r['children'] for r in rows(conn,'SELECT * FROM booking_rooms WHERE booking_id=:id',id=b['id']))==2
    assert offers(c,city='Hà Giang',rental_type='ROOM',adults=1,children=4,small_rooms=1,large_rooms=1)==[]
    assert offers(c,city='Hà Giang',rental_type='ROOM',adults=3,children=0,small_rooms=1,large_rooms=0)==[]

def test_whole_home_exclusive(env):
    c,h,db=env;rs=offers(c,city='Hà Giang',rental_type='ENTIRE_HOME',adults=5,children=2,small_rooms=0,large_rooms=0);assert len(rs)==4
    r=rs[0];d={'property_id':r['property_id'],'check_in':day(),'check_out':day(1),'rooms':r['selection']}
    with ThreadPoolExecutor(max_workers=2) as ex: status=list(ex.map(lambda _:post(c,h['customer'],'/bookings',d).status_code,range(2)))
    assert sorted(status)==[201,409];assert len(offers(c,city='Hà Giang',rental_type='ENTIRE_HOME',adults=5,children=2))==3
    assert post(c,h['admin'],'/manage/rooms',{'property_id':r['property_id'],'room_type_id':r['rooms'][0]['type_id'],'number':'EXTRA'}).status_code==409

def test_invalid_search_and_guests(env):
    c,h,db=env
    for p in [{'city':'Sai địa điểm'},{'amenities':'XYZ'},{'adults':0},{'rental_type':'ROOM','small_rooms':0,'large_rooms':0}]:assert c.get('/api/catalog/offers',params={'check_in':day(),'check_out':day(1),**p}).status_code in (400,422)
    d=payload();d['rooms'][0].update(adults=1,children=2);assert post(c,h['customer'],'/bookings',d).status_code==400

def test_seed_idempotence_and_scope(env):
    c,h,db=env;from app.catalog import seed_catalog
    with db.tx(True) as conn:
        before=rows(conn,'SELECT * FROM assignments');run(conn,"UPDATE properties SET amenities='Wi-Fi' WHERE id='demo-hanoi'");seed_catalog(conn);seed_catalog(conn)
        assert len(rows(conn,'SELECT * FROM properties'))==49;assert rows(conn,'SELECT * FROM assignments')==before;assert one(conn,"SELECT amenities FROM properties WHERE id='demo-hanoi'")['amenities']=='Wi-Fi'

def test_import_real_image_and_ignore_shortcuts(tmp_path):
    from scripts.import_images import import_photos,plan
    from PIL import Image
    src=tmp_path/'source'; dest=tmp_path/'dest';p=src/'HANANI-IMAGES'/'HA-GIANG'/'HG04';p.mkdir(parents=True)
    Image.new('RGB',(600,400),'red').save(p/'08.jpg');(p/'01.url').write_text('not an image')
    assert import_photos(src,dest)==[('catalog/HA-GIANG/HG04/04.jpg','IMPORTED')]
    assert (dest/'catalog/HA-GIANG/HG04/04.jpg').is_file() and not (dest/'catalog/HA-GIANG/HG04/01.jpg').exists()
    assert import_photos(src,dest)==[('catalog/HA-GIANG/HG04/04.jpg','KEPT')]
    assert len(set(plan().values()))==317
