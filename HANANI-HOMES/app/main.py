import asyncio,os,secrets,smtplib,logging
from contextlib import asynccontextmanager
from email.message import EmailMessage
from typing import Literal
from fastapi import FastAPI,Header,Query
from fastapi.responses import JSONResponse,FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel,Field,ConfigDict
from sqlalchemy.exc import IntegrityError
from .auth import *
from .reports import report
from .admin import install_admin
from .catalog import seed_catalog, public_gallery, catalog_options, AMENITIES, REGIONS, property_visible, room_gallery, sync_photo_catalog, local_photo
from .offers import find_offers
from .activity import payment_details,booking_timeline,activity_feed,refund_details
from .normalized import record_booking,record_stays,record_invoice,booking_details,current_policy
class DTO(BaseModel): model_config=ConfigDict(extra='forbid',str_strip_whitespace=True)
class Register(DTO): email:str; phone:str; name:str=Field(min_length=1,max_length=100); password:str
class Login(DTO): identifier:str; password:str=Field(max_length=128)
class RoomSelection(DTO):
    room_id:str; guests:int=Field(ge=1,le=30); adults:int|None=Field(None,ge=0,le=30); children:int|None=Field(None,ge=0,le=30)
class BookingInput(DTO): property_id:str; check_in:str; check_out:str; rooms:list[RoomSelection]=Field(min_length=1,max_length=10); promo:str=''
class WalkIn(BookingInput): customer_id:str
class PaymentInput(DTO): method:Literal['BANK_TRANSFER','CASH','CARD','OTHER']; purpose:Literal['BOOKING','BALANCE']='BOOKING'
class PaymentSettlement(DTO):
    channel_detail:str=Field(default='',max_length=150); external_reference:str=Field(default='',max_length=100)
class Charge(DTO): service_id:str|None=None; description:str=''; quantity:int=Field(ge=1,le=1000); unit_price:int=Field(default=0,ge=0,le=100000000)
class Message(DTO): body:str=Field(min_length=1,max_length=4000)
class BookingRequest(DTO):
    body:str=Field(min_length=1,max_length=4000); kind:Literal['CHANGE','CANCEL']='CHANGE'; check_in:str|None=None; check_out:str|None=None; rooms:list[RoomSelection]|None=Field(None,min_length=1,max_length=10)
class RequestDecision(DTO): reason:str=Field(min_length=1,max_length=2000)
class Review(DTO): rating:int=Field(ge=1,le=5); body:str=Field(min_length=1,max_length=4000); image:str=Field(default='',max_length=1000)
class Profile(DTO): name:str=Field(min_length=1,max_length=100); email:str; phone:str
class Password(DTO): old_password:str; new_password:str
class Reset(DTO): token:str; password:str
class Identifier(DTO): identifier:str

def send_mail(db):
    if not os.getenv('SMTP_HOST'):return
    with db.tx() as c: pending=rows(c,'SELECT o.*,u.email FROM outbox o JOIN users u ON u.id=o.user_id WHERE sent_at IS NULL ORDER BY o.created_at LIMIT 20')
    for item in pending:
        msg=EmailMessage(); msg['From']=os.environ['SMTP_FROM']; msg['To']=item['email']; msg['Subject']=item['subject']; msg.set_content(item['body'])
        with smtplib.SMTP(os.environ['SMTP_HOST'],int(os.getenv('SMTP_PORT','587')),timeout=10) as smtp:
            smtp.starttls()
            if os.getenv('SMTP_USER'):smtp.login(os.environ['SMTP_USER'],os.environ['SMTP_PASSWORD'])
            smtp.send_message(msg)
        with db.tx(True) as c:run(c,'UPDATE outbox SET sent_at=:n WHERE id=:id',n=now(),id=item['id'])
def create_app(db=None,worker=True):
    db=db or DB(); db.migrate()
    with db.tx(True) as c:
        for role,perms in ROLES.items():
            for p in perms:run(c,'INSERT INTO role_permissions(role,permission) VALUES(:r,:p) ON CONFLICT DO NOTHING',r=role,p=p)
        if one(c,"SELECT id FROM properties WHERE id='demo-hanoi'") or one(c,"SELECT version FROM schema_migrations WHERE version='013-catalog'"):
            seed_catalog(c);sync_photo_catalog(c)
    async def tick():
        while True:
            try:
                def work():
                    with db.tx(True) as c:expire(c)
                    send_mail(db)
                await asyncio.to_thread(work)
            except Exception:logging.exception('worker failed')
            await asyncio.sleep(15)
    @asynccontextmanager
    async def lifespan(app):
        task=asyncio.create_task(tick()) if worker else None
        try:yield
        finally:
            if task:task.cancel()
    app=FastAPI(title='HANANI HOMES',version='0.2.3',lifespan=lifespan); app.state.db=db
    @app.exception_handler(IntegrityError)
    async def conflict(request,exc):return JSONResponse(status_code=409,content={'detail':'Xung đột dữ liệu hoặc ràng buộc không hợp lệ'})
    @app.get('/api/health')
    def health():
        with db.tx() as c:one(c,'SELECT 1 AS ok')
        return {'status':'ok'}
    @app.post('/api/auth/register',status_code=201)
    def register(d:Register):
        with db.tx(True) as c:
            u=create_user(c,**d.model_dump()); notify(c,u['id'],'Đăng ký thành công'); audit(c,u['id'],None,'REGISTER',u['id'],{}); return u
    @app.post('/api/auth/login')
    def login(d:Login):
        with db.tx(True) as c:
            u=one(c,'SELECT * FROM users WHERE (email=:i OR phone=:i) AND active=1',i=d.identifier.lower())
            if not u or not verify(d.password,u['password_hash']):fail('Thông tin đăng nhập không đúng',401)
            audit(c,u['id'],None,'LOGIN',u['id'],{}); return {'token':token(c,u['id']),'user':account_info(c,u)}
    @app.post('/api/auth/logout')
    def logout(authorization:str=Header('')):
        with db.tx(True) as c:
            u=actor(c,authorization); run(c,'DELETE FROM sessions WHERE id=:id',id=hash_token(authorization[7:])); audit(c,u['id'],None,'LOGOUT',u['id'],{}); return {'ok':True}
    @app.post('/api/auth/forgot')
    def forgot(d:Identifier):
        with db.tx(True) as c:
            u=one(c,'SELECT id FROM users WHERE (email=:i OR phone=:i) AND active=1',i=d.identifier.lower())
            if u:
                t=secrets.token_urlsafe(32); insert(c,'reset_tokens',id=hash_token(t),user_id=u['id'],expires_at=(datetime.now(timezone.utc)+timedelta(minutes=30)).isoformat(timespec='microseconds')); insert(c,'outbox',id=uid(),user_id=u['id'],subject='Khôi phục mật khẩu',body='Mã đặt lại: '+t,created_at=now()); audit(c,None,None,'PASSWORD_RESET_REQUESTED',u['id'],{})
            return {'message':'Nếu tài khoản tồn tại, hướng dẫn sẽ được gửi qua email.'}
    @app.post('/api/auth/reset')
    def reset(d:Reset):
        with db.tx(True) as c:
            r=one(c,'SELECT * FROM reset_tokens WHERE id=:id AND used=0 AND expires_at>:n',id=hash_token(d.token),n=now())
            if not r:fail('Mã không hợp lệ hoặc hết hạn')
            run(c,'UPDATE users SET password_hash=:h WHERE id=:id',h=password_hash(d.password),id=r['user_id']); run(c,'UPDATE reset_tokens SET used=1 WHERE user_id=:id',id=r['user_id']); run(c,'DELETE FROM sessions WHERE user_id=:id',id=r['user_id']); audit(c,r['user_id'],None,'PASSWORD_RESET',r['user_id'],{}); return {'ok':True}
    @app.get('/api/me')
    def me(authorization:str=Header('')):
        with db.tx() as c:
            u=actor(c,authorization); return account_info(c,u)
    @app.patch('/api/me')
    def profile(d:Profile,authorization:str=Header('')):
        if '@' not in d.email or not d.phone.isdigit() or not 8<=len(d.phone)<=15:fail('Thông tin không hợp lệ')
        with db.tx(True) as c:
            u=actor(c,authorization); run(c,'UPDATE users SET name=:name,email=:email,phone=:phone WHERE id=:id',name=d.name,email=d.email.lower(),phone=d.phone,id=u['id']); audit(c,u['id'],None,'PROFILE_UPDATED',u['id'],{}); return {'ok':True}
    @app.post('/api/me/password')
    def change_password(d:Password,authorization:str=Header('')):
        with db.tx(True) as c:
            u=actor(c,authorization)
            if not verify(d.old_password,u['password_hash']):fail('Mật khẩu cũ không đúng')
            run(c,'UPDATE users SET password_hash=:h WHERE id=:id',h=password_hash(d.new_password),id=u['id']); run(c,'DELETE FROM sessions WHERE user_id=:id',id=u['id']); audit(c,u['id'],None,'PASSWORD_CHANGED',u['id'],{}); return {'ok':True}
    @app.get('/api/properties')
    def properties(city:str='',authorization:str=Header('')):
        with db.tx() as c:
            ids=scoped_public(c,authorization)
            return [{**p,'gallery':public_gallery(p)} for p in rows(c,'SELECT * FROM properties WHERE active=1 AND approved=1 AND LOWER(city) LIKE :city ORDER BY name',city='%'+city.lower()+'%') if (ids is None or p['id'] in ids) and property_visible(p)]
    @app.get('/api/catalog/options')
    def options(authorization:str=Header('')):
        data=catalog_options()
        if authorization:
            with db.tx() as c:
                u=actor(c,authorization)
                if u['role']=='RECEPTIONIST':data['regions']=[r for r in data['regions'] if r['city']==reception_city(c,u)]
        return data
    @app.get('/api/catalog/offers')
    def offers(check_in:str,check_out:str,city:str='',property_id:str='',rental_type:Literal['','ROOM','ENTIRE_HOME']='',adults:int=Query(2,ge=1,le=30),children:int=Query(0,ge=0,le=30),small_rooms:int=Query(1,ge=0,le=10),large_rooms:int=Query(0,ge=0,le=10),amenities:list[str]=Query(default=[]),sort:Literal['price','price_desc']='price',authorization:str=Header('')):
        interval(check_in,check_out,True)
        if city and city not in [r[2] for r in REGIONS]:fail('Địa điểm không thuộc danh sách')
        if any(a not in AMENITIES for a in amenities):fail('Tiện nghi không hợp lệ')
        if adults+children>30 or small_rooms+large_rooms>10:fail('Vượt giới hạn số khách hoặc phòng')
        if rental_type=='ROOM' and not small_rooms+large_rooms:fail('Chọn ít nhất một phòng')
        with db.tx(True) as c:
            ids=scoped_public(c,authorization); expire(c); return [r for r in find_offers(c,check_in,check_out,city,property_id,rental_type,adults,children,small_rooms,large_rooms,amenities,sort) if ids is None or r['property_id'] in ids]
    @app.get('/api/availability')
    def available(check_in:str,check_out:str,city:str='',property_id:str='',guests:int=Query(1,ge=1,le=30),max_price:int=Query(100000000,ge=0),amenity:str='',room_type:str='',sort:Literal['price','price_desc']='price',authorization:str=Header('')):
        interval(check_in,check_out,True)
        with db.tx(True) as c:
            ids=scoped_public(c,authorization); expire(c); result=rows(c,"SELECT r.id,r.number,r.property_id,r.room_type_id,t.name room_type,t.capacity,t.base_price,t.amenities,t.description,t.image room_image,t.area_m2,t.bed_count,p.name property_name,p.city FROM rooms r JOIN room_types t ON t.id=r.room_type_id JOIN properties p ON p.id=r.property_id WHERE p.active=1 AND p.approved=1 AND r.active=1 AND r.status<>'MAINTENANCE' AND t.capacity>=:g AND LOWER(p.city) LIKE :city AND (:p='' OR p.id=:p) AND LOWER(t.amenities) LIKE :am AND LOWER(t.name) LIKE :rt AND NOT EXISTS(SELECT 1 FROM allocations a WHERE a.room_id=r.id AND a.active=1 AND a.check_in<:b AND a.check_out>:a)",g=guests,city='%'+city.lower()+'%',p=property_id,am='%'+amenity.lower()+'%',rt='%'+room_type.lower()+'%',a=check_in,b=check_out)
            result=[r for r in result if (ids is None or r['property_id'] in ids) and property_visible(one(c,'SELECT * FROM properties WHERE id=:id',id=r['property_id'])) and local_photo(r['room_image'])]
            for r in result:
                rules=rows(c,'SELECT * FROM price_rules WHERE room_type_id=:id',id=r['room_type_id']); r['stay_price']=sum(nightly(r['base_price'],rules,d) for d in nights(check_in,check_out))
            return sorted([r for r in result if r['stay_price']<=max_price],key=lambda r:r['stay_price'],reverse=sort=='price_desc')
    @app.post('/api/bookings/quote')
    def get_quote(d:BookingInput,authorization:str=Header('')):
        with db.tx(True) as c:
            u=actor(c,authorization);
            if u['role']!='CUSTOMER':require(c,u,'operate',d.property_id)
            expire(c); return quote(c,u['id'],d.model_dump())
    def create_booking(c,u,customer,d):
        expire(c); q=quote(c,customer,d); bid=uid(); end=(datetime.now(timezone.utc)+timedelta(minutes=int(os.getenv('HOLD_MINUTES','15')))).isoformat(timespec='microseconds'); status='PAID' if q['total']==0 else 'PENDING_PAYMENT'
        b=insert(c,'bookings',id=bid,code='HN-'+bid[:8].upper(),customer_id=customer,property_id=d['property_id'],check_in=d['check_in'],check_out=d['check_out'],status=status,room_amount=q['room_amount'],discount=q['discount'],promo_code=q['promo_code'],promo_code_source='BOOKING_SNAPSHOT' if q['promo_code'] else None,total=q['total'],policy_snapshot=dump(q['policy']),price_snapshot=dump(q['rooms']),expires_at=end,created_at=now())
        for r in d['rooms']:
            insert(c,'booking_rooms',booking_id=bid,room_id=r['room_id'],property_id=b['property_id'],guests=r['guests'],adults=r.get('adults'),children=r.get('children')); insert(c,'allocations',id=uid(),room_id=r['room_id'],property_id=b['property_id'],booking_id=bid,check_in=b['check_in'],check_out=b['check_out'],kind='BOOKING' if status=='PAID' else 'HOLD',expires_at=end)
        record_booking(c,b)
        if q['promotion_id']:insert(c,'redemptions',booking_id=bid,promotion_id=q['promotion_id'],customer_id=customer)
        audit(c,u['id'],b['property_id'],'BOOKING_CREATED',bid,{'status':status,'promo_code':q['promo_code'],'discount':q['discount']}); notify(c,customer,'Đã tạo đơn '+b['code']); sync_rooms(c); return b
    @app.post('/api/bookings',status_code=201)
    def book(d:BookingInput,authorization:str=Header('')):
        with db.tx(True) as c:
            u=actor(c,authorization); require(c,u,'book'); return create_booking(c,u,u['id'],d.model_dump())
    @app.post('/api/staff/walk-in',status_code=201)
    def walk_in(d:WalkIn,authorization:str=Header('')):
        with db.tx(True) as c:
            u=actor(c,authorization); require(c,u,'operate',d.property_id)
            if not one(c,"SELECT id FROM users WHERE id=:id AND role='CUSTOMER' AND active=1",id=d.customer_id):fail('Khách không tồn tại')
            return create_booking(c,u,d.customer_id,d.model_dump())
    @app.get('/api/bookings')
    def bookings(authorization:str=Header(''),q:str=''):
        with db.tx(True) as c:
            u=actor(c,authorization); expire(c); bs=rows(c,'SELECT b.*,u.name customer_name,u.phone,p.name property_name,p.city FROM bookings b JOIN users u ON u.id=b.customer_id JOIN properties p ON p.id=b.property_id ORDER BY b.created_at DESC'); ids=scope(c,u)
            if u['role']!='CUSTOMER':require(c,u,'read')
            return [b for b in bs if (b['customer_id']==u['id'] if u['role']=='CUSTOMER' else ids is None or b['property_id'] in ids) and q.lower() in (b['code']+b['customer_name']+b['phone']).lower()]
    @app.get('/api/bookings/{bid}')
    def detail(bid:str,authorization:str=Header('')):
        with db.tx(True) as c:
            u=actor(c,authorization); expire(c); b=booking_access(c,u,bid); payments=payment_details(c,u,bid); return {**b,**booking_details(c,bid),'timeline':booking_timeline(c,u,b,payments),'rooms':rows(c,'SELECT br.*,r.number,r.status FROM booking_rooms br JOIN rooms r ON r.id=br.room_id WHERE booking_id=:id',id=bid),'bill':bill(c,b),'payments':payments,'invoice':one(c,'SELECT * FROM invoices WHERE booking_id=:id',id=bid),'review':one(c,'SELECT * FROM reviews WHERE booking_id=:id',id=bid),'refunds':refund_details(c,u,bid)}
    @app.post('/api/bookings/{bid}/payments')
    def payment(bid:str,d:PaymentInput,authorization:str=Header('')):
        with db.tx(True) as c:
            u=actor(c,authorization); expire(c); b=booking_access(c,u,bid,None if u['role']=='CUSTOMER' else 'operate')
            if (d.purpose=='BOOKING' and b['status']!='PENDING_PAYMENT') or (d.purpose=='BALANCE' and b['status']!='CHECKED_IN'):fail('Không đúng trạng thái thanh toán',409)
            amount=b['total'] if d.purpose=='BOOKING' else bill(c,b)['outstanding']
            if amount<=0:fail('Không còn khoản cần thanh toán')
            if one(c,"SELECT id FROM payments WHERE booking_id=:id AND status='PENDING'",id=bid):fail('Đang có giao dịch chờ xử lý',409)
            p=insert(c,'payments',id=uid(),booking_id=bid,amount=amount,method=d.method,status='PENDING',purpose=d.purpose,reference=uid(),created_at=now()); audit(c,u['id'],b['property_id'],'PAYMENT_CREATED',p['id'],{'amount':amount,'method':d.method,'purpose':d.purpose}); return p
    @app.post('/api/payments/{pid}/discard-legacy')
    def discard_legacy(pid:str,authorization:str=Header('')):
        with db.tx(True) as c:
            u=actor(c,authorization); expire(c); p=one(c,'SELECT * FROM payments WHERE id=:id',id=pid)
            if not p:fail('Giao dịch không tồn tại',404)
            b=booking_access(c,u,p['booking_id'],'operate')
            if p['method']!='DEMO' or p['status']!='PENDING':fail('Chỉ hủy yêu cầu thử nghiệm cũ đang chờ',409)
            payment_state(c,p,'FAILED',u['id']);notify(c,b['customer_id'],'Đã bỏ yêu cầu thanh toán cũ; vui lòng chọn phương thức mới.')
            return {'status':'FAILED'}
    @app.post('/api/payments/{pid}/{result}')
    def settle(pid:str,result:Literal['success','failure'],d:PaymentSettlement|None=None,authorization:str=Header('')):
        with db.tx(True) as c:
            u=actor(c,authorization); expire(c); p=one(c,'SELECT * FROM payments WHERE id=:id',id=pid)
            if not p:fail('Giao dịch không tồn tại',404)
            b=booking_access(c,u,p['booking_id'],'operate')
            if p['method'] not in ('BANK_TRANSFER','CASH','CARD','OTHER'):fail('Giao dịch lịch sử không hỗ trợ xác nhận nhận tiền; cần đối soát riêng',409)
            target='SUCCESS' if result=='success' else 'FAILED'
            if p['status']==target:return next(x for x in payment_details(c,u,b['id']) if x['id']==pid)
            if p['status']!='PENDING':fail('Giao dịch đã kết thúc; cần đối soát riêng',409)
            if target=='SUCCESS':
                if p['purpose']=='BOOKING' and b['status']!='PENDING_PAYMENT' or p['purpose']=='BALANCE' and b['status']!='CHECKED_IN':fail('Đơn không còn khả dụng',409)
                if p['purpose']=='BALANCE' and p['amount']!=bill(c,b)['outstanding']:fail('Số tiền đã thay đổi',409)
                if p['method']=='OTHER' and (not d or not d.channel_detail):fail('Cần ghi rõ phương thức thanh toán khác')
                run(c,'UPDATE payments SET paid_at=:n,channel_detail=:ch,external_reference=:ref WHERE id=:id',n=now(),id=pid,ch=(d.channel_detail or None) if d and p['method'] in ('BANK_TRANSFER','CARD','OTHER') else None,ref=(d.external_reference or None) if d and p['method'] in ('BANK_TRANSFER','CARD','OTHER') else None)
                if p['purpose']=='BOOKING':transition(c,b,'PAID',u['id']); run(c,"UPDATE allocations SET kind='BOOKING',expires_at=NULL WHERE booking_id=:id AND active=1",id=b['id'])
            elif p['purpose']=='BOOKING' and b['status']=='PENDING_PAYMENT':transition(c,b,'CANCELLED',u['id']); release(c,b)
            payment_state(c,p,target,u['id']); sync_rooms(c); notify(c,b['customer_id'],'Thanh toán '+target); return next(x for x in payment_details(c,u,b['id']) if x['id']==pid)
    @app.post('/api/bookings/{bid}/actions/{action}')
    def action(bid:str,action:Literal['confirm','verify','check-in','check-out','cancel','no-show'],authorization:str=Header('')):
        with db.tx(True) as c:
            u=actor(c,authorization); expire(c); b=booking_access(c,u,bid,None if action=='cancel' and u['role']=='CUSTOMER' else 'operate'); s=b['status']; t=today()
            if action=='confirm' and s=='PAID':transition(c,b,'CONFIRMED',u['id'])
            elif action=='verify' and s=='CONFIRMED':run(c,'UPDATE bookings SET verified=1 WHERE id=:id',id=bid); audit(c,u['id'],b['property_id'],'GUEST_VERIFIED',bid,{})
            elif action=='check-in' and s=='CONFIRMED':
                if not b['verified'] or not b['check_in']<=t<b['check_out']:fail('Chưa xác thực khách hoặc ngoài ngày lưu trú',409)
                for r in rows(c,'SELECT r.* FROM rooms r JOIN booking_rooms br ON br.room_id=r.id WHERE br.booking_id=:id',id=bid):
                    if not r['active'] or r['status'] not in ('AVAILABLE','RESERVED'):fail('Phòng chưa sẵn sàng',409)
                    if not one(c,"SELECT id FROM allocations WHERE booking_id=:b AND room_id=:r AND active=1 AND kind='BOOKING'",b=bid,r=r['id']):fail('Thiếu giữ chỗ',409)
                    run(c,"UPDATE rooms SET status='OCCUPIED' WHERE id=:id",id=r['id'])
                run(c,'UPDATE bookings SET actual_in=:n WHERE id=:id',n=now(),id=bid); transition(c,b,'CHECKED_IN',u['id']); record_stays(c,one(c,'SELECT * FROM bookings WHERE id=:id',id=bid),u['id'])
            elif action=='check-out' and s=='CHECKED_IN':
                invoice=bill(c,b)
                if invoice['outstanding']:fail('Chưa thanh toán đủ',409)
                issued=insert(c,'invoices',id=uid(),booking_id=bid,total=invoice['total'],items=dump(invoice['items']),issued_at=now()); record_invoice(c,b,issued); audit(c,u['id'],b['property_id'],'INVOICE_ISSUED',bid,{'amount':invoice['total']})
                for r in rows(c,'SELECT room_id FROM booking_rooms WHERE booking_id=:id',id=bid):
                    run(c,"UPDATE rooms SET status='CLEANING' WHERE id=:id",id=r['room_id']); insert(c,'housekeeping',id=uid(),room_id=r['room_id'],property_id=b['property_id'],status='PENDING',created_at=now())
                run(c,'UPDATE bookings SET actual_out=:n WHERE id=:id',n=now(),id=bid); run(c,'UPDATE allocations SET active=0 WHERE booking_id=:id',id=bid); transition(c,b,'COMPLETED',u['id']); run(c,'UPDATE luu_tru SET tra_luc=(SELECT actual_out FROM bookings WHERE id=:b),tra_boi=:u WHERE don_id=:b',b=bid,u=u['id'])
            elif action in ('cancel','no-show'):cancel_booking(c,b,u['id'],action)
            else:fail('Chuyển trạng thái không hợp lệ',409)
            sync_rooms(c); return one(c,'SELECT * FROM bookings WHERE id=:id',id=bid)
    @app.post('/api/bookings/{bid}/charges')
    def charge(bid:str,d:Charge,authorization:str=Header('')):
        with db.tx(True) as c:
            u=actor(c,authorization); b=booking_access(c,u,bid,'operate')
            if b['status']!='CHECKED_IN':fail('Khách không đang lưu trú',409)
            if one(c,"SELECT id FROM payments WHERE booking_id=:id AND status='PENDING'",id=bid):fail('Đang thanh toán; không thay đổi hóa đơn',409)
            if d.service_id:
                s=one(c,'SELECT * FROM services WHERE id=:id AND property_id=:p AND active=1',id=d.service_id,p=b['property_id'])
                if not s:fail('Dịch vụ không khả dụng',404)
                name,price=s['name'],s['price']
            else:
                if not d.description.strip():fail('Cần mô tả phụ thu')
                name,price=d.description,d.unit_price
            v=insert(c,'charges',id=uid(),booking_id=bid,service_id=d.service_id,description=name,quantity=d.quantity,unit_price=price,created_at=now()); audit(c,u['id'],b['property_id'],'CHARGE_CREATED',v['id'],v); return v
    @app.get('/api/bookings/{bid}/messages')
    def messages(bid:str,authorization:str=Header('')):
        with db.tx() as c:booking_access(c,actor(c,authorization),bid); return rows(c,'SELECT m.*,u.name sender FROM messages m JOIN users u ON u.id=m.sender_id WHERE booking_id=:id ORDER BY m.created_at',id=bid)
    @app.post('/api/bookings/{bid}/messages')
    def message(bid:str,d:Message,authorization:str=Header('')):
        with db.tx(True) as c:
            u=actor(c,authorization); b=booking_access(c,u,bid); m=insert(c,'messages',id=uid(),booking_id=bid,sender_id=u['id'],body=d.body,created_at=now()); audit(c,u['id'],b['property_id'],'MESSAGE_SENT',m['id'],{}); return m
    @app.post('/api/bookings/{bid}/review')
    def review(bid:str,d:Review,authorization:str=Header('')):
        with db.tx(True) as c:
            u=actor(c,authorization); b=booking_access(c,u,bid)
            if u['role']!='CUSTOMER' or b['status']!='COMPLETED' or not b['actual_in']:fail('Chỉ khách đã lưu trú hợp lệ được đánh giá',403)
            if d.image and not d.image.startswith('https://'):fail('URL ảnh cần HTTPS')
            r=insert(c,'reviews',id=uid(),booking_id=bid,**d.model_dump(),created_at=now()); audit(c,u['id'],b['property_id'],'REVIEW_CREATED',r['id'],{}); return r
    @app.get('/api/bookings/{bid}/changes')
    def list_changes(bid:str,authorization:str=Header('')):
        with db.tx() as c:
            booking_access(c,actor(c,authorization),bid)
            return rows(c,'SELECT * FROM change_requests WHERE booking_id=:b ORDER BY created_at DESC',b=bid)
    @app.post('/api/bookings/{bid}/changes')
    def change(bid:str,d:BookingRequest,authorization:str=Header('')):
        with db.tx(True) as c:
            u=actor(c,authorization); expire(c); b=booking_access(c,u,bid)
            if u['role']!='CUSTOMER':fail('Chỉ khách sở hữu đơn được gửi yêu cầu',403)
            if b['status'] not in (('PENDING_PAYMENT','PAID','CONFIRMED') if d.kind=='CANCEL' else ('PAID','CONFIRMED')) or (b['check_in']<=today() and b['status']!='PENDING_PAYMENT'):fail('Không thể gửi yêu cầu ở trạng thái hoặc thời điểm này',409)
            if one(c,"SELECT id FROM change_requests WHERE booking_id=:b AND status='OPEN'",b=bid):fail('Đơn đang có yêu cầu chờ xử lý',409)
            payload=None
            if d.kind=='CHANGE' and (d.check_in or d.check_out or d.rooms):
                a,z=d.check_in or b['check_in'],d.check_out or b['check_out'];interval(a,z,True)
                if a<=today():fail('Ngày nhận phòng mới phải sau hôm nay')
                selected=[r.model_dump() for r in d.rooms] if d.rooms else rows(c,'SELECT room_id,guests,adults,children FROM booking_rooms WHERE booking_id=:b',b=bid)
                payload=dump({'check_in':a,'check_out':z,'rooms':selected})
            r=insert(c,'change_requests',id=uid(),booking_id=bid,details=d.body,request_type=d.kind,request_payload=payload,created_at=now())
            audit(c,u['id'],b['property_id'],'REQUEST_CREATED',r['id'],{'type':d.kind,'booking_id':bid});return r
    @app.get('/api/staff/booking-requests')
    def staff_requests(authorization:str=Header('')):
        with db.tx() as c:
            u=actor(c,authorization);require(c,u,'operate');ids=scope(c,u)
            return [r for r in rows(c,'SELECT r.*,b.code,b.property_id,p.city,u.name customer_name FROM change_requests r JOIN bookings b ON b.id=r.booking_id JOIN properties p ON p.id=b.property_id JOIN users u ON u.id=b.customer_id ORDER BY r.created_at DESC') if ids is None or r['property_id'] in ids]
    @app.post('/api/staff/booking-requests/{rid}/{decision}')
    def resolve_request(rid:str,decision:Literal['approve','reject'],d:RequestDecision,authorization:str=Header('')):
        with db.tx(True) as c:
            u=actor(c,authorization);expire(c);r=one(c,'SELECT * FROM change_requests WHERE id=:id',id=rid)
            if not r:fail('Không tìm thấy yêu cầu',404)
            b=booking_access(c,u,r['booking_id'],'operate');bid=b['id']
            if r['status']!='OPEN':fail('Yêu cầu đã xử lý',409)
            if decision=='approve':
                if r['request_type']=='CANCEL':cancel_booking(c,b,u['id'])
                else:
                    if b['status'] not in ('PAID','CONFIRMED') or b['check_in']<=today():fail('Đơn không còn đủ điều kiện đổi',409)
                    if not r['request_payload']:fail('Yêu cầu cũ không có dữ liệu ngày/phòng cụ thể. Từ chối và đề nghị gửi lại.',409)
                    if one(c,'SELECT booking_id FROM redemptions WHERE booking_id=:b',b=bid):fail('Đơn có ưu đãi cần đối soát riêng; chưa hỗ trợ đổi tự động',409)
                    if one(c,"SELECT id FROM payments WHERE booking_id=:b AND status='PENDING'",b=bid):fail('Đang có giao dịch chờ xử lý',409)
                    payload=json.loads(r['request_payload']);interval(payload['check_in'],payload['check_out'],True)
                    if payload['check_in']<=today():fail('Ngày nhận mới phải sau hôm nay',409)
                    # Các bước cùng một giao dịch. Nếu quote thất bại, lịch cũ vẫn nguyên vẹn.
                    run(c,'UPDATE allocations SET active=0,superseded=1 WHERE booking_id=:b AND superseded=0',b=bid)
                    q=quote(c,b['customer_id'],{**payload,'property_id':b['property_id'],'promo':''})
                    if q['total']!=b['total']:fail('Giá mới khác số tiền cũ; cần xử lý chênh lệch thủ công',409)
                    old_rooms=rows(c,'SELECT * FROM booking_rooms WHERE booking_id=:b',b=bid)
                    run(c,'DELETE FROM booking_rooms WHERE booking_id=:b',b=bid)
                    run(c,'UPDATE bookings SET check_in=:a,check_out=:z,price_snapshot=:p,verified=0 WHERE id=:b',a=payload['check_in'],z=payload['check_out'],p=dump(q['rooms']),b=bid)
                    for x in payload['rooms']:
                        insert(c,'booking_rooms',booking_id=bid,room_id=x['room_id'],property_id=b['property_id'],guests=x['guests'],adults=x.get('adults'),children=x.get('children'))
                        insert(c,'allocations',id=uid(),room_id=x['room_id'],property_id=b['property_id'],booking_id=bid,check_in=payload['check_in'],check_out=payload['check_out'],kind='BOOKING')
                    record_booking(c,one(c,'SELECT * FROM bookings WHERE id=:id',id=bid))
                    audit(c,u['id'],b['property_id'],'BOOKING_CHANGED',bid,{'before':{'check_in':b['check_in'],'check_out':b['check_out'],'price_snapshot':b['price_snapshot'],'rooms':old_rooms},'after':payload});sync_rooms(c)
            state='APPROVED' if decision=='approve' else 'REJECTED'
            run(c,'UPDATE change_requests SET status=:s,processed_at=:n,processed_by=:u,resolution=:d WHERE id=:r',s=state,n=now(),u=u['id'],d=d.reason,r=rid)
            audit(c,u['id'],b['property_id'],'REQUEST_'+state,rid,{'booking_id':bid,'reason':d.reason});notify(c,b['customer_id'],'Yêu cầu '+b['code']+': '+('đã duyệt' if state=='APPROVED' else 'từ chối')+' — '+d.reason)
            return {'status':state}
    @app.post('/api/bookings/{bid}/complaints')
    def complaint(bid:str,d:Message,authorization:str=Header('')):
        with db.tx(True) as c:
            u=actor(c,authorization); b=booking_access(c,u,bid); r=insert(c,'complaints',id=uid(),property_id=b['property_id'],booking_id=bid,description=d.body,created_at=now()); audit(c,u['id'],b['property_id'],'COMPLAINT_CREATED',r['id'],{}); return r
    @app.get('/api/notifications')
    def notifications(authorization:str=Header('')):
        with db.tx() as c:
            u=actor(c,authorization); return rows(c,'SELECT * FROM notifications WHERE user_id=:id ORDER BY created_at DESC',id=u['id'])
    @app.get('/api/reports')
    def reports(start:str,end:str,property_id:str='',authorization:str=Header('')):
        
        if date_value(end)<=date_value(start) or (date_value(end)-date_value(start)).days>3660:fail('Khoảng báo cáo tối đa 10 năm')
        with db.tx() as c:
            u=actor(c,authorization); require(c,u,'report',property_id or None); ids=scope(c,u); return report(c,start,end,[property_id] if property_id else ids)
    @app.get('/api/activity')
    def activity(authorization:str=Header(''),limit:int=Query(200,ge=1,le=500),offset:int=Query(0,ge=0)):
        with db.tx() as c:
            u=actor(c,authorization); require(c,u,'read'); return activity_feed(c,u,scope(c,u),limit,offset)
    @app.get('/api/transactions')
    def all_transactions(authorization:str=Header('')):
        with db.tx() as c:
            u=actor(c,authorization); require(c,u,'read'); return payment_details(c,u,ids=scope(c,u))
    install_admin(app,db)
    app.mount('/static',StaticFiles(directory=ROOT/'app'/'static'),name='static')
    @app.get('/',include_in_schema=False)
    def index():return FileResponse(ROOT/'app'/'static'/'index.html')
    return app
