"""Demo catalogue. Each entire home is one exclusive inventory unit."""
import json
from pathlib import Path
from .db import *
REGIONS=[('HA-GIANG','HG','Hà Giang','Núi đá, thung lũng và ruộng bậc thang'),('HA-NOI','HN','Hà Nội','Rừng thông Sóc Sơn, hồ và đồi Ba Vì'),('NINH-BINH','NB','Ninh Bình','Núi đá vôi, hồ và đồng lúa'),('HUE','HU','Huế','Nhà vườn, đồi thông và đầm nước'),('DA-LAT','DL','Đà Lạt','Rừng thông, sương mù và hồ Tuyền Lâm'),('DONG-THAP','DT','Đồng Tháp','Đầm sen, rừng tràm và sông nước'),('HO-CHI-MINH','HCM','Hồ Chí Minh','Vườn nhiệt đới, sông và rừng ngập mặn')]
AMENITY_GROUPS={'Sinh hoạt':['Wi-Fi','Điều hòa','Quạt','TV thông minh','Ổ cắm cạnh giường','Bàn làm việc'],'Bếp & ăn uống':['Bếp','Tủ lạnh','Lò vi sóng','Ấm đun nước','Nồi cơm điện','Dụng cụ nấu ăn','Bàn ăn','Nước uống'],'Phòng ngủ & tắm':['Chăn ga','Khăn tắm','Nước nóng','Máy sấy tóc','Dầu gội','Tủ quần áo','Rèm cản sáng'],'Gia đình & ngoài trời':['Sân vườn','Khu BBQ','Ban công','Chỗ đỗ xe','Không gian trẻ em','Bàn ghế ngoài trời'],'An toàn & vệ sinh':['Bình chữa cháy','Thiết bị báo khói','Hộp sơ cứu','Khóa cửa','Máy giặt','Dụng cụ vệ sinh']}
AMENITY_GROUPS['Sinh hoạt'] += ['Ghế sofa','Sách và trò chơi','Internet tốc độ cao','Bàn là','Móc treo quần áo']
AMENITY_GROUPS['Bếp & ăn uống'] += ['Bếp từ','Bát đĩa và dao kéo','Chảo và nồi','Máy pha cà phê','Gia vị cơ bản','Máy hút mùi','Tủ đông']
AMENITY_GROUPS['Phòng ngủ & tắm'] += ['Chăn dự phòng','Gối dự phòng','Xà phòng','Sữa tắm','Giấy vệ sinh','Dép trong nhà','Gương','Vòi sen']
AMENITY_GROUPS['Gia đình & ngoài trời'] += ['Ghế ăn trẻ em','Cũi trẻ em','Ô che nắng','Khu ăn ngoài trời','Hồ bơi','Võng']
AMENITY_GROUPS['An toàn & vệ sinh'] += ['Máy sấy quần áo','Giàn phơi','Thùng rác','Chổi và cây lau nhà','Báo khí CO','Đèn khẩn cấp']
# Optional equipment is selectable, not automatically promised at every property.
BASE_AMENITIES=[x for g in AMENITY_GROUPS.values() for x in g if x not in ('Hồ bơi','Cũi trẻ em','Ghế ăn trẻ em','Máy sấy quần áo','Máy pha cà phê','Báo khí CO','Khu BBQ','Ban công','Không gian trẻ em')]
AMENITIES=[x for g in AMENITY_GROUPS.values() for x in g]
ASSETS=ROOT/'app'/'static'/'images'
CATALOG=ROOT/'app'/'catalog_manifest.json'
def image_ref(folder,code,slot,fallback):
    rel=f'catalog/{folder}/{code}/{slot:02}.jpg' if code else f'catalog/{folder}/{slot:02}.jpg'
    return {'url':'/static/images/'+rel,'fallback':fallback,'illustration':not (ASSETS/rel).is_file()}
def seed_catalog(c):
    data=json.loads(CATALOG.read_text(encoding='utf-8'))
    for p in data['properties']:
        pid=p['id']
        if one(c,"SELECT id FROM audit WHERE action='DELETE_properties' AND entity_id=:id",id=pid):continue
        entire=p['rental_type']=='ENTIRE_HOME'; pine=p['region_code'] in ('HG','DL','HN')
        fallback='pine' if pine else 'garden'
        art=[fallback,('family-pine' if pine else 'family') if entire else ('double-pine' if pine else 'double'),('double-pine' if pine else 'double') if entire else ('family-pine' if pine else 'family'),'hero']
        gallery=[image_ref(p['folder'],p['code'],i,f) for i,f in enumerate(art,1)]
        if not one(c,'SELECT id FROM properties WHERE id=:id',id=pid):
            insert(c,'properties',id=pid,name=p['name'],city=p['city'],address='Địa chỉ demo — '+p['city'],description=p['scenery']+' · Dữ liệu minh họa đồ án.',active=1,approved=1,rental_type=p['rental_type'],amenities=', '.join(BASE_AMENITIES),gallery=dump(gallery),image=gallery[0]['url'])
            for suffix,typ,capacity,price,size in ([('entire','Nguyên căn',10,2400000,'ENTIRE')] if entire else [('double','Phòng nhỏ',2,550000,'SMALL'),('family','Phòng lớn',4,950000,'LARGE')]):
                tid=pid+'-'+suffix; idx=1 if entire else (2 if size=='SMALL' else 3)
                insert(c,'room_types',id=tid,property_id=pid,name=typ,capacity=capacity,base_price=price,amenities=', '.join(BASE_AMENITIES),description='Không gian riêng tư, đầy đủ tiện nghi (demo).',image=gallery[0]['url'] if entire else room_photo(p,size),room_size=size)
                for j in range(1 if entire else 2):insert(c,'rooms',id=tid+str(j+1),property_id=pid,room_type_id=tid,number='VILLA' if entire else ('1' if size=='SMALL' else '2')+'0'+str(j+1))
                insert(c,'price_rules',id=uid(),room_type_id=tid,start_date='2020-01-01',end_date='2099-12-31',days='4,5',price=price+150000,priority=20)
            for key,name,price in [('bbq','BBQ',300000),('laundry','Giặt là',50000),('airport','Đưa đón sân bay',400000),('breakfast','Ăn sáng',80000)]:insert(c,'services',id=pid+'-'+key,property_id=pid,name=name,price=price,unit='lượt')
        elif pid in ('demo-hanoi','demo-dalat') and one(c,'SELECT gallery FROM properties WHERE id=:id',id=pid)['gallery']=='[]':
            # Preserve legacy identities, rates, bookings and assignments; enrich only demo fields.
            run(c,"UPDATE properties SET gallery=:g,amenities=:am WHERE id=:id AND gallery='[]'",g=dump(gallery),am=', '.join(BASE_AMENITIES),id=pid)
            for suffix,idx in [('double',2),('family',3)]:
                run(c,"UPDATE room_types SET amenities=:am,image=CASE WHEN image='' THEN :img ELSE image END WHERE id=:id",am=', '.join(BASE_AMENITIES),img=gallery[idx-1]['url'],id=pid+'-'+suffix)
        # New catalogue never changes existing staff scope.

def room_photo(p,size):
    return f"/static/images/catalog/{p['folder']}/{p['code']}/ROOMS/{size}/01.jpg"

def local_photo(url):
    if not isinstance(url,str) or not url.startswith('/static/images/'):return False
    rel=url.removeprefix('/static/images/'); path=ASSETS/rel
    return '..' not in Path(rel).parts and not Path(rel).is_absolute() and path.suffix.lower() in ('.jpg','.jpeg','.png','.webp') and path.is_file()

def public_gallery(p):
    try: items=json.loads(p.get('gallery','[]'))
    except (ValueError,TypeError):items=[]
    result=[]
    if local_photo(p.get('image')):result.append({'url':p['image'],'label':'Toàn cảnh','illustration':False})
    for i,x in enumerate(items):
        if not isinstance(x,dict) or not local_photo(x.get('url')):continue
        if any(y['url']==x['url'] for y in result):continue
        label=x.get('label') or (['Toàn cảnh','Không gian sinh hoạt chung','Cảnh quan','Tiện nghi'] if p.get('rental_type')=='ROOM' else ['Toàn cảnh','Không gian sinh hoạt','Phòng ngủ','Cảnh quan'])[min(i,3)]
        result.append({'url':x['url'],'label':label,'illustration':False})
    return result

def property_visible(p):
    if local_photo(p.get('image')):return True
    try: items=json.loads(p.get('gallery','[]'))
    except (ValueError,TypeError):return False
    return bool(items and isinstance(items[0],dict) and local_photo(items[0].get('url')))

def room_gallery(image):
    if not local_photo(image):return []
    result=[{'url':image,'label':'Ảnh phòng','illustration':False}]
    if image.endswith('/01.jpg') and '/ROOMS/' in image:
        extra=image[:-6]+'02.jpg'
        if local_photo(extra):result.append({'url':extra,'label':'Góc nhìn khác','illustration':False})
    return result

def sync_photo_catalog(c):
    # One-time enrichment; preserve user edits on subsequent starts.
    if one(c,"SELECT version FROM schema_migrations WHERE version='013-catalog'"):return
    for p in json.loads(CATALOG.read_text(encoding='utf-8'))['properties']:
        pid=p['id']; cover=f"/static/images/catalog/{p['folder']}/{p['code']}/01.jpg"
        r=one(c,'SELECT * FROM properties WHERE id=:id',id=pid)
        if not r:continue
        if not local_photo(r['image']):run(c,'UPDATE properties SET image=:img WHERE id=:id',img=cover,id=pid)
        if r['amenities'] in ('Wi-Fi, Điều hòa, Quạt, TV thông minh, Ổ cắm cạnh giường, Bàn làm việc, Bếp, Tủ lạnh, Lò vi sóng, Ấm đun nước, Nồi cơm điện, Dụng cụ nấu ăn, Bàn ăn, Nước uống, Chăn ga, Khăn tắm, Nước nóng, Máy sấy tóc, Dầu gội, Tủ quần áo, Rèm cản sáng, Sân vườn, Khu BBQ, Ban công, Chỗ đỗ xe, Không gian trẻ em, Bàn ghế ngoài trời, Bình chữa cháy, Thiết bị báo khói, Hộp sơ cứu, Khóa cửa, Máy giặt, Dụng cụ vệ sinh','Wi-Fi, Bếp, Sân vườn'):
            run(c,'UPDATE properties SET amenities=:a WHERE id=:id',a=', '.join(BASE_AMENITIES),id=pid)
        for t in rows(c,'SELECT * FROM room_types WHERE property_id=:id',id=pid):
            image=cover if t['room_size']=='ENTIRE' else room_photo(p,t['room_size'])
            if not local_photo(t['image']) or '/ROOMS/' not in t['image'] and t['image'].startswith('/static/images/catalog/'):
                run(c,'UPDATE room_types SET image=:img WHERE id=:id',img=image,id=t['id'])
    run(c,"INSERT INTO schema_migrations(version) VALUES('013-catalog')")

def catalog_options():
    result=[]
    for folder,code,city,scenery in REGIONS:
        gallery=[{'url':g['url'],'label':f'Góc nhìn {i}','illustration':False} for i in range(1,5) if local_photo((g:=image_ref('DESTINATIONS',folder,i,'garden'))['url'])]
        if gallery:result.append({'city':city,'scenery':scenery,'gallery':gallery})
    services=[{'name':name,'url':url} for key,name in [('bbq','Tiệc BBQ'),('laundry','Giặt là'),('airport','Đưa đón sân bay'),('breakfast','Ăn sáng'),('decoration','Trang trí'),('experience','Trải nghiệm')] if local_photo(url:='/static/images/catalog/SERVICES/'+key+'.jpg')]
    return {'regions':result,'amenities':AMENITY_GROUPS,'services':services}
