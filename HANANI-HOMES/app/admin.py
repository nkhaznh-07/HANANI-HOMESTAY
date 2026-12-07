import os, base64, io
from PIL import Image, ImageOps
from .catalog import ASSETS, REGIONS, AMENITIES, local_photo, property_visible
from fastapi import Header, Body
from pydantic import BaseModel, Field, ConfigDict
from typing import Literal
from .auth import *
from .normalized import current_policy
from .activity import payment_details,activity_feed,refund_details
# Explicit allowlist; no table or column names originate from arbitrary requests.
RESOURCES={
 'properties':('properties','id',{'name':str,'city':str,'address':str,'description':str,'amenities':str,'image':str,'active':int,'approved':int,'policy':dict,'rental_type':str}),
 'room-types':('room_types','property_id',{'property_id':str,'name':str,'capacity':int,'base_price':int,'amenities':str,'description':str,'image':str,'room_size':str,'area_m2':float,'bed_count':int}),
 'rooms':('rooms','property_id',{'property_id':str,'room_type_id':str,'number':str,'active':int}),
 'prices':('price_rules',None,{'room_type_id':str,'start_date':str,'end_date':str,'days':str,'price':int,'priority':int}),
 'services':('services','property_id',{'property_id':str,'name':str,'price':int,'unit':str,'active':int}),
 'expenses':('expenses','property_id',{'property_id':str,'category':str,'description':str,'amount':int,'expense_date':str}),
 'shifts':('shifts','property_id',{'property_id':str,'user_id':str,'start_at':str,'end_at':str,'notes':str}),
 'tasks':('tasks','property_id',{'property_id':str,'user_id':str,'description':str,'status':str}),
 'promotions':('promotions','property_id',{'code':str,'property_id':str,'kind':str,'value':int,'min_order':int,'max_discount':int,'start_at':str,'end_at':str,'usage_limit':int,'active':int,'member_only':int}),
 'complaints':('complaints','property_id',{'status':str,'resolution':str}),
}
REQUIRED={ 'properties':{'name','city','address'},'room-types':{'property_id','name','capacity','base_price'},'rooms':{'property_id','room_type_id','number'},'prices':{'room_type_id','start_date','end_date','price'},'services':{'property_id','name','price'},'expenses':{'property_id','category','description','amount','expense_date'},'shifts':{'property_id','user_id','start_at','end_at'},'tasks':{'property_id','user_id','description'},'promotions':{'code','kind','value','start_at','end_at','usage_limit'}}
ADMIN_ONLY={'promotions'}
def get_spec(resource):
    if resource not in RESOURCES: fail('Danh mục không tồn tại',404)
    return RESOURCES[resource]
def prop_for(c,res,r):
    if res=='properties':return r.get('id')
    if res=='prices':
        t=one(c,'SELECT property_id FROM room_types WHERE id=:id',id=r.get('room_type_id'))
        if not t: fail('Loại phòng không tồn tại')
        return t['property_id']
    return r.get('property_id')
def validate(res,d,fields,creating=False):
    if not d or set(d)-set(fields): fail('Trường dữ liệu không được hỗ trợ')
    if creating and REQUIRED.get(res,set())-set(d): fail('Thiếu trường bắt buộc: '+', '.join(sorted(REQUIRED[res]-set(d))))
    for k,v in d.items():
        if res=='promotions' and k=='property_id' and v is None:continue
        if k=='area_m2' and type(v) in (int,float):
            if not 0<v<=10000:fail('Diện tích không hợp lệ')
            continue
        if k=='bed_count' and (type(v) is not int or not 1<=v<=100):fail('Số giường không hợp lệ')
        if type(v) is not fields[k]: fail('Kiểu dữ liệu sai: '+k)
        if isinstance(v,str) and len(v)>5000: fail('Dữ liệu quá dài')
        if k in ('active','approved','member_only') and v not in (0,1): fail('Cờ chỉ nhận 0 hoặc 1')
        if k in ('price','base_price','amount','value','min_order','max_discount') and not 0<=v<=1000000000: fail('Số tiền không hợp lệ')
        if k in ('capacity','usage_limit') and v<=0: fail('Giá trị phải dương')
        if k in ('start_date','end_date','expense_date'): date_value(v)
        if k in ('start_at','end_at'):
            try:
                dt=datetime.fromisoformat(v)
                if dt.tzinfo is None: raise ValueError()
                d[k]=dt.astimezone(timezone.utc).isoformat(timespec='microseconds')
            except ValueError: fail('Thời điểm cần ISO 8601 kèm múi giờ')
        if k in ('name','number','city','address','description','category','code') and not (k=='description' and res in ('properties','room-types')) and not v.strip(): fail('Không được để trống: '+k)
        if k=='city' and v not in [r[2] for r in REGIONS]:fail('Địa điểm không thuộc danh sách')
        if k=='days' and v and (any(x not in '0 1 2 3 4 5 6'.split() for x in v.split(',')) or len(v.split(','))!=len(set(v.split(',')))):fail('Ngày trong tuần không hợp lệ')
        if k=='kind' and res=='promotions' and v not in ('PERCENT','FIXED'):fail('Kiểu giảm giá không hợp lệ')
        if k=='rental_type' and v not in ('ROOM','ENTIRE_HOME'):fail('Hình thức thuê không hợp lệ')
        if k=='room_size' and v not in ('SMALL','LARGE','ENTIRE'):fail('Kích cỡ phòng không hợp lệ')
        if k=='policy':
            limits={'free_cancel_hours':(0,720),'late_refund_percent':(0,100),'check_in_hour':(0,23),'check_out_hour':(0,23)}
            if set(v)!=set(limits) or any(type(v[k]) is not int or not a<=v[k]<=b for k,(a,b) in limits.items()): fail('Chính sách không hợp lệ')
            d[k]=dump(v)
    if res=='promotions' and 'code' in d:d['code']=d['code'].upper()
    if res=='complaints' and d.get('status','OPEN') not in ('OPEN','IN_PROGRESS','RESOLVED'):fail('Trạng thái khiếu nại sai')
    if res=='tasks' and d.get('status','OPEN') not in ('OPEN','IN_PROGRESS','DONE'):fail('Trạng thái công việc sai')
    return d
def validate_combined(res,d):
    if res=='prices' and d['end_date']<d['start_date']:fail('Ngày kết thúc không được trước ngày bắt đầu')
    if res in ('shifts','promotions') and d['end_at']<=d['start_at']:fail('Thời điểm kết thúc phải sau thời điểm bắt đầu')
    if res=='promotions' and d['kind']=='PERCENT' and d['value']>100:fail('Phần trăm giảm không được vượt quá 100')

class Staff(BaseModel):
    model_config=ConfigDict(extra='forbid')
    email:str; phone:str; name:str; password:str; role:Literal['RECEPTIONIST','MANAGER','ADMIN','CUSTOMER']; property_id:str|None=None
class Assign(BaseModel): property_id:str
class Maintenance(BaseModel): room_id:str; check_in:str; check_out:str
class ReviewUpdate(BaseModel): reply:str|None=Field(None,max_length=4000); visible:bool|None=None
class UserUpdate(BaseModel): name:str|None=Field(None,min_length=1,max_length=100); active:bool|None=None; role:Literal['RECEPTIONIST','MANAGER','ADMIN','CUSTOMER']|None=None

def install_admin(app,db):
    @app.get('/api/manage/{res}')
    def list_resources(res:str,authorization:str=Header('')):
        table,_,_=get_spec(res)
        with db.tx() as c:
            u=actor(c,authorization); require(c,u,'admin' if res in ADMIN_ONLY else 'manage'); ids=scope(c,u)
            result=[r for r in rows(c,f'SELECT * FROM {table}') if ids is None or prop_for(c,res,r) in ids]
            if res=='properties':
                for r in result:r['has_cover']=property_visible(r)
            return result
    @app.post('/api/manage/{res}',status_code=201)
    def create_resource(res:str,d:dict=Body(...),authorization:str=Header('')):
        table,_,fields=get_spec(res)
        if res not in REQUIRED: fail('Không hỗ trợ tạo qua API này',405)
        capacity=d.pop('capacity',10) if res=='properties' else 10
        price=d.pop('base_price',2400000) if res=='properties' else 2400000
        if res=='properties' and (type(capacity) is not int or not 1<=capacity<=30 or type(price) is not int or not 0<=price<=1000000000):fail('Sức chứa hoặc giá không hợp lệ')
        d=validate(res,d,fields,True); validate_combined(res,d)
        with db.tx(True) as c:
            u=actor(c,authorization); prop=prop_for(c,res,d); require(c,u,'admin' if res in ADMIN_ONLY else 'manage',prop)
            if res=='properties' and u['role']!='ADMIN':d['approved']=0
            if res in ('shifts','tasks') and not one(c,"SELECT a.user_id FROM assignments a JOIN users u ON u.id=a.user_id WHERE a.user_id=:u AND a.property_id=:p AND u.active=1 AND u.role IN ('MANAGER','RECEPTIONIST')",u=d['user_id'],p=prop): fail('Nhân viên chưa được phân công tại cơ sở hoặc đã ngừng hoạt động')
            if res in ('room-types','rooms'):
                p=one(c,'SELECT rental_type FROM properties WHERE id=:id',id=prop)
                if p and p['rental_type']=='ENTIRE_HOME':fail('Nguyên căn đã có đơn vị đặt độc quyền; không thêm phòng',409)
                if res=='room-types' and d.get('room_size')=='ENTIRE':fail('Cơ sở thuê phòng không có loại nguyên căn')
                if res=='room-types' and 'room_size' not in d:d['room_size']='LARGE' if d['capacity']>2 else 'SMALL'
            r=insert(c,table,id=uid(),**d)
            if res=='properties':
                current_policy(c,r['id'],one(c,'SELECT policy FROM properties WHERE id=:id',id=r['id'])['policy'])
                if u['role']=='MANAGER':insert(c,'assignments',user_id=u['id'],property_id=r['id'])
                if d.get('rental_type')=='ENTIRE_HOME':
                    tid=uid();insert(c,'room_types',id=tid,property_id=r['id'],name='Nguyên căn',capacity=capacity,base_price=price,room_size='ENTIRE')
                    insert(c,'rooms',id=uid(),property_id=r['id'],room_type_id=tid,number='VILLA')
            audit(c,u['id'],prop or (r['id'] if res=='properties' else None),'CREATE_'+res,r['id'],d); return r
    @app.patch('/api/manage/{res}/{rid}')
    def update_resource(res:str,rid:str,d:dict=Body(...),authorization:str=Header('')):
        table,_,fields=get_spec(res); d=validate(res,d,fields)
        with db.tx(True) as c:
            u=actor(c,authorization); r=one(c,f'SELECT * FROM {table} WHERE id=:id',id=rid)
            if not r: fail('Không tìm thấy',404)
            prop=prop_for(c,res,r); require(c,u,'admin' if res in ADMIN_ONLY else 'manage',prop); validate_combined(res,{**r,**d})
            if res=='room-types' and 'room_size' in d:
                p=one(c,'SELECT rental_type FROM properties WHERE id=:id',id=prop)
                if (p['rental_type']=='ENTIRE_HOME') != (d['room_size']=='ENTIRE'):fail('Không chuyển loại hình thuê qua kích cỡ phòng',409)
            if res=='properties' and 'approved' in d: require(c,u,'admin')
            if res=='properties' and 'city' in d and d['city']!=r['city'] and one(c,"SELECT a.user_id FROM assignments a JOIN users u ON u.id=a.user_id WHERE a.property_id=:p AND u.role='RECEPTIONIST'",p=rid):fail('Cơ sở đang được dùng để phân công lễ tân. Hãy gỡ phân công trước khi đổi tỉnh/thành.',409)
            if res=='properties' and 'rental_type' in d and d['rental_type']!=r['rental_type']:fail('Không đổi hình thức thuê của cơ sở đã tạo',409)
            if any(k in d and d[k]!=r.get(k) for k in ('property_id','room_type_id','user_id')): fail('Không chuyển phạm vi dữ liệu bằng cập nhật')
            if res in ('rooms','properties') and d.get('active')==0:
                col='room_id' if res=='rooms' else 'property_id'
                if one(c,f"SELECT id FROM allocations WHERE {col}=:id AND active=1 AND (check_out>:t OR booking_id IN (SELECT id FROM bookings WHERE status='CHECKED_IN'))",id=rid,t=today()): fail('Còn khách đang lưu trú hoặc lịch sử dụng tương lai; chưa thể ngừng bán.',409)
            updates=','.join(k+'=:'+k for k in d); run(c,f'UPDATE {table} SET {updates} WHERE id=:rid',rid=rid,**d)
            if res=='properties' and 'policy' in d:current_policy(c,rid,d['policy'])
            audit(c,u['id'],prop,'UPDATE_'+res,rid,{'before':{k:r[k] for k in d},'after':d}); return one(c,f'SELECT * FROM {table} WHERE id=:id',id=rid)
    @app.delete('/api/manage/{res}/{rid}')
    def delete_inventory(res:str,rid:str,permanent:bool=False,authorization:str=Header('')):
        if res not in ('properties','rooms'):fail('Chỉ hỗ trợ xóa nhà và phòng',405)
        table,_,_=get_spec(res)
        with db.tx(True) as c:
            u=actor(c,authorization);r=one(c,f'SELECT * FROM {table} WHERE id=:id',id=rid)
            if not r:fail('Không tìm thấy',404)
            prop=prop_for(c,res,r);require(c,u,'manage',prop)
            if not permanent:fail('Vui lòng tải lại giao diện (Ctrl+F5) và xác nhận xóa vĩnh viễn.',409)
            col='room_id' if res=='rooms' else 'property_id'
            history=('booking_rooms','allocations','housekeeping') if res=='rooms' else ('bookings','allocations','housekeeping','expenses','shifts','tasks','complaints')
            if any(one(c,f'SELECT 1 AS found FROM {t} WHERE {col}=:id LIMIT 1',id=rid) for t in history):
                fail('Đã có lịch sử nghiệp vụ; không thể xóa vĩnh viễn. Hãy chọn Ngừng bán.',409)
            if res=='rooms':
                if one(c,"SELECT id FROM properties WHERE id=:p AND rental_type='ENTIRE_HOME'",p=prop):
                    fail('Đây là đơn vị đặt nguyên căn. Hãy quản lý hoặc xóa cả cơ sở.',409)
            else:
                if one(c,'SELECT 1 AS found FROM charges ch JOIN services s ON ch.service_id=s.id WHERE s.property_id=:id LIMIT 1',id=rid) or one(c,'SELECT 1 AS found FROM redemptions r JOIN promotions p ON p.id=r.promotion_id WHERE p.property_id=:id LIMIT 1',id=rid):
                    fail('Đã có giao dịch dịch vụ hoặc ưu đãi; hãy chọn Ngừng bán.',409)
                # Remove configuration only; never cascade into business history.
                run(c,'DELETE FROM price_rules WHERE room_type_id IN (SELECT id FROM room_types WHERE property_id=:id)',id=rid)
                for child in ('rooms','room_types','assignments','services','promotions'):
                    run(c,f'DELETE FROM {child} WHERE property_id=:id',id=rid)
            run(c,f'DELETE FROM {table} WHERE id=:id',id=rid)
            # Audit also prevents the sample catalogue from re-creating deleted properties.
            audit(c,u['id'],prop,'DELETE_'+res,rid,{'name':r.get('name',r.get('number')),'snapshot':r});return {'ok':True,'deleted':True}
    @app.post('/api/manage/photos/{pid}')
    def upload_photo(pid:str,d:dict=Body(...),authorization:str=Header('')):
        with db.tx(True) as c:
            u=actor(c,authorization);require(c,u,'manage',pid)
            p=one(c,'SELECT * FROM properties WHERE id=:id',id=pid)
            if not p:fail('Không tìm thấy cơ sở',404)
            kind=d.get('kind');tid=d.get('room_type_id');t=None
            if kind=='room':
                t=one(c,'SELECT * FROM room_types WHERE id=:id AND property_id=:p',id=tid,p=pid)
                if not t:fail('Không tìm thấy loại phòng',404)
            elif kind not in ('cover','gallery'):fail('Loại ảnh không hợp lệ')
            encoded=d.get('data','')
            if not isinstance(encoded,str) or len(encoded)>16*1024*1024:fail('Ảnh quá lớn')
            try:
                raw=base64.b64decode(encoded,validate=True)
                with Image.open(io.BytesIO(raw)) as im:
                    if im.format not in ('JPEG','PNG','WEBP') or im.width*im.height>24000000 or min(im.size)<250:raise ValueError()
                    im=ImageOps.exif_transpose(im).convert('RGB');im.thumbnail((1920,1920));buf=io.BytesIO();im.save(buf,'JPEG',quality=90,optimize=True)
            except Exception:fail('File ảnh JPG/PNG/WebP không hợp lệ (tối thiểu 250px)')
            rel='uploads/'+uid()+'.jpg';path=ASSETS/rel;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(buf.getvalue());url='/static/images/'+rel
            if kind=='room':run(c,'UPDATE room_types SET image=:img WHERE id=:id',img=url,id=tid)
            elif kind=='cover':
                run(c,'UPDATE properties SET image=:img WHERE id=:id',img=url,id=pid)
                if p['rental_type']=='ENTIRE_HOME':run(c,"UPDATE room_types SET image=:img WHERE property_id=:id AND room_size='ENTIRE'",img=url,id=pid)
            else:
                gallery=json.loads(p['gallery']);gallery.append({'url':url,'label':'Ảnh bổ sung'});run(c,'UPDATE properties SET gallery=:g WHERE id=:id',g=dump(gallery),id=pid)
            audit(c,u['id'],pid,'UPLOAD_PHOTO',pid,{'kind':kind,'url':url});return {'url':url}
    @app.get('/api/staff/form-options')
    def form_options(authorization:str=Header('')):
        """Only data needed by management forms; no passwords or unrelated assignments."""
        with db.tx() as c:
            u=actor(c,authorization); require(c,u,'manage'); ids=scope(c,u)
            properties=[p for p in rows(c,'SELECT id,name,city,active,rental_type FROM properties ORDER BY city,name') if ids is None or p['id'] in ids]
            allowed={p['id'] for p in properties}
            room_types=[t for t in rows(c,'SELECT id,property_id,name FROM room_types ORDER BY name') if t['property_id'] in allowed]
            staff=[r for r in rows(c,"SELECT u.id,u.name,u.role,u.active,a.property_id FROM assignments a JOIN users u ON u.id=a.user_id WHERE u.role IN ('MANAGER','RECEPTIONIST') ORDER BY u.name") if r['property_id'] in allowed]
            return {'properties':properties,'room_types':room_types,'staff':staff,'amenities':AMENITIES}
    @app.get('/api/staff/users')
    def staff_users(authorization:str=Header('')):
        with db.tx() as c:
            u=actor(c,authorization); require(c,u,'read'); ids=scope(c,u)
            all_u=rows(c,'SELECT id,email,phone,name,role,active,created_at FROM users')
            if ids is not None:
                allowed={r['user_id'] for r in rows(c,'SELECT * FROM assignments') if r['property_id'] in ids}|{r['customer_id'] for r in rows(c,'SELECT customer_id,property_id FROM bookings') if r['property_id'] in ids}
                all_u=[r for r in all_u if r['id'] in allowed and (u['role']!='RECEPTIONIST' or r['role']=='CUSTOMER')]
            for r in all_u:
                if r['role']=='RECEPTIONIST':r['reception_city']=reception_city(c,r)
                if u['role']=='ADMIN' and r['role'] in ('MANAGER','RECEPTIONIST'):
                    r['assignments']=[x['property_id'] for x in rows(c,'SELECT property_id FROM assignments WHERE user_id=:u',u=r['id'])]
                    r['assigned_cities']=assigned_cities(c,r['id'])
            return all_u
    @app.post('/api/staff/users',status_code=201)
    def staff_create(d:Staff,authorization:str=Header('')):
        with db.tx(True) as c:
            u=actor(c,authorization)
            if d.role=='CUSTOMER': require(c,u,'operate',d.property_id); 
            elif d.role=='RECEPTIONIST':require(c,u,'manage',d.property_id)
            else: require(c,u,'admin')
            if (u['role']!='ADMIN' or d.role=='RECEPTIONIST') and not d.property_id: fail('Cần chọn cơ sở để phân công tỉnh/thành')
            if d.property_id and not one(c,'SELECT id FROM properties WHERE id=:id',id=d.property_id):fail('Cơ sở không tồn tại',404)
            r=create_user(c,d.email,d.phone,d.name,d.password,d.role)
            if d.property_id and d.role!='ADMIN': insert(c,'assignments',user_id=r['id'],property_id=d.property_id)
            audit(c,u['id'],d.property_id,'USER_CREATED',r['id'],{'role':d.role}); return r
    @app.patch('/api/staff/users/{rid}')
    def staff_update(rid:str,d:UserUpdate,authorization:str=Header('')):
        with db.tx(True) as c:
            u=actor(c,authorization); target=one(c,'SELECT * FROM users WHERE id=:id',id=rid)
            if not target:fail('Không tìm thấy',404)
            if u['role']!='ADMIN':
                require(c,u,'manage'); ids=scope(c,u); target_ids=scope(c,target)
                if target['role']!='RECEPTIONIST' or not target_ids or not set(target_ids)<=set(ids) or d.role is not None:fail('Không có quyền quản lý tài khoản này',403)
            else:require(c,u,'admin')
            if u['id']==rid and (d.active is False or d.role and d.role!='ADMIN'): fail('Không tự khóa hoặc hạ quyền')
            updates=d.model_dump(exclude_none=True)
            if 'active' in updates:updates['active']=int(updates['active'])
            if not updates:fail('Không có thay đổi')
            if d.role=='RECEPTIONIST' and len(assigned_cities(c,rid))>1:fail('Lễ tân chỉ được phân công tại một tỉnh/thành. Hãy gỡ các phân công khác trước.',409)
            run(c,'UPDATE users SET '+','.join(k+'=:'+k for k in updates)+' WHERE id=:id',id=rid,**updates); run(c,'DELETE FROM sessions WHERE user_id=:id',id=rid); audit(c,u['id'],None,'USER_UPDATED',rid,updates); return {'ok':True}
    @app.post('/api/staff/users/{rid}/assignments')
    def assign(rid:str,d:Assign,authorization:str=Header('')):
        with db.tx(True) as c:
            u=actor(c,authorization); require(c,u,'admin'); target=one(c,'SELECT role FROM users WHERE id=:id',id=rid)
            if not target or target['role'] not in ('MANAGER','RECEPTIONIST'):fail('Chỉ phân công nhân viên')
            prop=one(c,'SELECT city FROM properties WHERE id=:id',id=d.property_id)
            if not prop:fail('Cơ sở không tồn tại',404)
            if target['role']=='RECEPTIONIST' and any(city!=prop['city'] for city in assigned_cities(c,rid)):fail('Lễ tân chỉ được phân công tại một tỉnh/thành. Gỡ phân công cũ trước khi chuyển tỉnh.',409)
            run(c,'INSERT INTO assignments(user_id,property_id) VALUES(:u,:p) ON CONFLICT DO NOTHING',u=rid,p=d.property_id); audit(c,u['id'],d.property_id,'ASSIGN_PROPERTY',rid,{}); return {'ok':True}
    @app.delete('/api/staff/users/{rid}/assignments/{pid}')
    def unassign(rid:str,pid:str,authorization:str=Header('')):
        with db.tx(True) as c:
            u=actor(c,authorization); require(c,u,'admin'); run(c,'DELETE FROM assignments WHERE user_id=:u AND property_id=:p',u=rid,p=pid); audit(c,u['id'],pid,'UNASSIGN_PROPERTY',rid,{}); return {'ok':True}
    @app.get('/api/staff/rooms')
    def staff_rooms(authorization:str=Header('')):
        with db.tx(True) as c:
            u=actor(c,authorization); require(c,u,'read'); expire(c); ids=scope(c,u); return [r for r in rows(c,'SELECT r.*,p.name property_name,p.city,t.name room_type FROM rooms r JOIN properties p ON p.id=r.property_id JOIN room_types t ON t.id=r.room_type_id') if ids is None or r['property_id'] in ids]
    @app.get('/api/staff/services')
    def services(authorization:str=Header('')):
        with db.tx() as c:
            u=actor(c,authorization); require(c,u,'read'); ids=scope(c,u); return [r for r in rows(c,'SELECT * FROM services WHERE active=1') if ids is None or r['property_id'] in ids]
    @app.get('/api/staff/calendar')
    def calendar(authorization:str=Header('')):
        with db.tx(True) as c:
            u=actor(c,authorization); require(c,u,'read'); expire(c); ids=scope(c,u); return [r for r in rows(c,'SELECT * FROM allocations WHERE active=1 ORDER BY check_in') if ids is None or r['property_id'] in ids]
    @app.post('/api/staff/maintenance')
    def maintenance(d:Maintenance,authorization:str=Header('')):
        interval(d.check_in,d.check_out,True)
        with db.tx(True) as c:
            u=actor(c,authorization); expire(c); r=one(c,'SELECT * FROM rooms WHERE id=:id',id=d.room_id)
            if not r:fail('Không tìm thấy phòng',404)
            require(c,u,'manage',r['property_id'])
            if r['status']=='OCCUPIED' and d.check_in<=today():fail('Phòng đang sử dụng',409)
            a=insert(c,'allocations',id=uid(),room_id=r['id'],property_id=r['property_id'],check_in=d.check_in,check_out=d.check_out,kind='MAINTENANCE'); sync_rooms(c); audit(c,u['id'],r['property_id'],'MAINTENANCE_CREATED',a['id'],{}); return a
    @app.post('/api/staff/maintenance/{rid}/complete')
    def maintenance_done(rid:str,authorization:str=Header('')):
        with db.tx(True) as c:
            u=actor(c,authorization); a=one(c,"SELECT * FROM allocations WHERE id=:id AND kind='MAINTENANCE' AND active=1",id=rid)
            if not a:fail('Không tìm thấy',404)
            require(c,u,'manage',a['property_id']); run(c,'UPDATE allocations SET active=0 WHERE id=:id',id=rid); sync_rooms(c); audit(c,u['id'],a['property_id'],'MAINTENANCE_DONE',rid,{}); return {'ok':True}
    @app.post('/api/staff/rooms/{rid}/clean')
    def clean(rid:str,authorization:str=Header('')):
        with db.tx(True) as c:
            u=actor(c,authorization); r=one(c,'SELECT * FROM rooms WHERE id=:id',id=rid)
            if not r:fail('Không tìm thấy phòng',404)
            require(c,u,'manage',r['property_id'])
            if r['status']!='CLEANING':fail('Phòng không chờ dọn',409)
            run(c,"UPDATE housekeeping SET status='DONE',completed_at=:n WHERE room_id=:id AND status='PENDING'",n=now(),id=rid); run(c,"UPDATE rooms SET status='AVAILABLE' WHERE id=:id",id=rid); sync_rooms(c); audit(c,u['id'],r['property_id'],'ROOM_CLEANED',rid,{}); return one(c,'SELECT * FROM rooms WHERE id=:id',id=rid)
    @app.get('/api/admin/refunds')
    def refunds(authorization:str=Header('')):
        with db.tx() as c:
            u=actor(c,authorization); require(c,u,'admin'); return refund_details(c,u)
    @app.post('/api/admin/refunds/{rid}/{decision}')
    def refund(rid:str,decision:Literal['approve','reject','complete'],authorization:str=Header('')):
        with db.tx(True) as c:
            u=actor(c,authorization); require(c,u,'admin'); r=one(c,'SELECT * FROM refunds WHERE id=:id',id=rid)
            if not r:fail('Không tìm thấy',404)
            p=one(c,'SELECT * FROM payments WHERE id=:id',id=r['payment_id']); b=one(c,'SELECT * FROM bookings WHERE id=:id',id=p['booking_id']);
            if decision in ('approve','reject') and r['status']=='REQUESTED':
                state='APPROVED' if decision=='approve' else 'REJECTED'; run(c,'UPDATE refunds SET status=:s,approved_by=:u WHERE id=:id',s=state,u=u['id'],id=rid)
                if decision=='approve':payment_state(c,p,'REFUNDING',u['id'])
            elif decision=='complete' and r['status']=='APPROVED':
                if p['method']=='DEMO' and os.getenv('DEMO_PAYMENTS')!='1':fail('Demo bị tắt')
                if p['method'] not in ('DEMO','CASH','BANK_TRANSFER'):fail('Chưa có đối soát cổng thanh toán',503)
                run(c,"UPDATE refunds SET status='COMPLETED' WHERE id=:id",id=rid); total=one(c,"SELECT SUM(amount) n FROM refunds WHERE payment_id=:id AND status='COMPLETED'",id=p['id'])['n']; payment_state(c,p,'REFUNDED' if total==p['amount'] else 'SUCCESS',u['id']); state='COMPLETED'
            else:fail('Chuyển trạng thái hoàn tiền không hợp lệ',409)
            audit(c,u['id'],b['property_id'],'REFUND_'+decision,rid,{'status':state}); notify(c,b['customer_id'],'Hoàn tiền: '+state); return {'status':state}
    @app.get('/api/staff/reviews')
    def reviews(authorization:str=Header('')):
        with db.tx() as c:
            u=actor(c,authorization); require(c,u,'manage'); ids=scope(c,u); return [r for r in rows(c,'SELECT r.*,b.property_id FROM reviews r JOIN bookings b ON b.id=r.booking_id') if ids is None or r['property_id'] in ids]
    @app.patch('/api/staff/reviews/{rid}')
    def update_review(rid:str,d:ReviewUpdate,authorization:str=Header('')):
        with db.tx(True) as c:
            u=actor(c,authorization); r=one(c,'SELECT r.*,b.property_id FROM reviews r JOIN bookings b ON b.id=r.booking_id WHERE r.id=:id',id=rid)
            if not r:fail('Không tìm thấy',404)
            require(c,u,'manage',r['property_id']); changes=d.model_dump(exclude_none=True)
            if not changes:fail('Không có thay đổi')
            if 'visible' in changes:require(c,u,'admin'); changes['visible']=int(changes['visible'])
            run(c,'UPDATE reviews SET '+','.join(k+'=:'+k for k in changes)+' WHERE id=:id',id=rid,**changes); audit(c,u['id'],r['property_id'],'REVIEW_UPDATED',rid,changes); return {'ok':True}
    @app.get('/api/admin/audit')
    def logs(authorization:str=Header('')):
        with db.tx() as c:
            u=actor(c,authorization); require(c,u,'admin'); return activity_feed(c,u,None,500)
    @app.get('/api/admin/transactions')
    def transactions(authorization:str=Header('')):
        with db.tx() as c:
            u=actor(c,authorization); require(c,u,'admin'); return payment_details(c,u)
