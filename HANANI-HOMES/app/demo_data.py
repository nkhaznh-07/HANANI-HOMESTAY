"""Opt-in fictional customer data for local QA; no email or payment provider calls."""
from .auth import password_hash
from .demo_credentials import demo_password
from .domain import *
from .catalog import property_visible, local_photo

NAMES=['Nguyễn Minh Anh','Trần Hoàng Nam','Lê Thu Hà','Phạm Gia Bảo','Vũ Ngọc Linh','Đặng Đức Huy','Bùi Thanh Mai','Đỗ Quang Vinh','Hoàng Khánh Vy','Ngô Tuấn Kiệt','Phan Thảo My','Lương Nhật Minh','Trịnh Bảo Ngọc','Mai Anh Tuấn','Nguyễn Hoài An','Trần Hải Đăng','Lê Phương Linh','Phạm Đức Anh','Võ Khánh Hòa','Đinh Thanh Tâm']
SCENARIOS=[('COMPLETED',-12,-10),('COMPLETED',-7,-5),('CHECKED_IN',0,2),('CONFIRMED',3,5),('PAID',5,7),('PENDING_PAYMENT',7,9),('CANCELLED',-4,-2),('NO_SHOW',-3,-1),('COMPLETED',-3,-2),('CONFIRMED',10,12),('COMPLETED',-18,-15),('CONFIRMED',4,6),('PAID',6,8),('CHECKED_IN',0,3),('COMPLETED',-8,-6),('CANCELLED',-5,-3),('NO_SHOW',-2,-1),('CONFIRMED',12,14),('COMPLETED',-5,-2),('PAID',9,11)]
CITIES=['Hà Nội','Hà Nội','Hà Nội','Hà Nội','Đà Lạt','Hà Giang','Ninh Bình','Huế','Đồng Tháp','Hồ Chí Minh','Đà Lạt','Hà Giang','Ninh Bình','Huế','Đồng Tháp','Hồ Chí Minh','Đà Lạt','Hà Giang','Ninh Bình','Huế']
RECEPTION_DEMOS=[('hg','Hà Giang'),('nb','Ninh Bình'),('hu','Huế'),('dt','Đồng Tháp'),('hcm','Hồ Chí Minh')]

def add_demo(db,password):
    if not 10<=len(password)<=128:fail('Mật khẩu cần 10–128 ký tự')
    result={'created_users':0,'created_bookings':0,'existing_users':0,'existing_bookings':0,'created_receptionists':0,'skipped':[]}
    with db.tx(True) as c:
        expire(c)
        candidates=rows(c,"SELECT r.*,t.capacity,t.base_price,t.room_size,t.image FROM rooms r JOIN room_types t ON t.id=r.room_type_id WHERE r.active=1 AND r.status='AVAILABLE' ORDER BY CASE WHEN r.property_id='demo-hanoi' THEN 0 WHEN r.property_id='demo-dalat' THEN 1 ELSE 2 END,r.id")
        props={p['id']:p for p in rows(c,'SELECT * FROM properties WHERE active=1 AND approved=1') if property_visible(p)}
        for j,(slug,city) in enumerate(RECEPTION_DEMOS,1):
            rid='qa-reception-'+slug; email='reception-'+slug+'@hanani.test'; phone='099991000'+str(j)
            if one(c,'SELECT id FROM users WHERE id=:id',id=rid):continue
            if one(c,'SELECT id FROM users WHERE email=:e OR phone=:p',e=email,p=phone):result['skipped'].append(email+': trùng tài khoản');continue
            anchor=next((p for p in props.values() if p['city']==city),None)
            if not anchor:result['skipped'].append(email+': không còn cơ sở phù hợp');continue
            insert(c,'users',id=rid,email=email,phone=phone,name='Lễ tân '+city+' (Demo)',password_hash=password_hash(demo_password(password,email)),role='RECEPTIONIST',created_at=now())
            insert(c,'assignments',user_id=rid,property_id=anchor['id']);result['created_receptionists']+=1
        for i,(name,(state,start,end)) in enumerate(zip(NAMES,SCENARIOS),1):
            tag=f'{i:02}'; customer='qa-customer-'+tag; bid='qa-booking-'+tag; email=f'customer{tag}@hanani.test';phone='09999000'+tag
            existing=one(c,'SELECT * FROM users WHERE id=:id',id=customer)
            if not existing:
                if one(c,'SELECT id FROM users WHERE email=:e OR phone=:p',e=email,p=phone):result['skipped'].append(email+': trùng tài khoản');continue
                insert(c,'users',id=customer,email=email,phone=phone,name=name,password_hash=password_hash(demo_password(password,email)),role='CUSTOMER',created_at=now());result['created_users']+=1
            else:
                if existing['role']!='CUSTOMER' or not existing['active']:result['skipped'].append(email+': tài khoản không khả dụng');continue
                result['existing_users']+=1
            if one(c,'SELECT id FROM bookings WHERE id=:id',id=bid):result['existing_bookings']+=1;continue
            a=(date_value(today())+timedelta(days=start)).isoformat();b=(date_value(today())+timedelta(days=end)).isoformat()
            # A distinct available room per scenario when possible, avoiding real bookings, including historical overlaps.
            def suitable(r):
                return r['property_id'] in props and props[r['property_id']]['city']==CITIES[i-1] and r['capacity']>=2 and (r['room_size']=='ENTIRE' or local_photo(r['image'])) and not one(c,'SELECT id FROM allocations WHERE room_id=:r AND check_in<:b AND check_out>:a AND (active=1 OR kind=\'BOOKING\')',r=r['id'],a=a,b=b)
            room=next((r for r in candidates if suitable(r)),None)
            if not room:result['skipped'].append(email+': không còn phòng phù hợp tại '+CITIES[i-1]);continue
            candidates.remove(room); prop=props[room['property_id']];rid=room['id']
            rules=rows(c,'SELECT * FROM price_rules WHERE room_type_id=:id',id=room['room_type_id']); ns=[{'date':d.isoformat(),'price':nightly(room['base_price'],rules,d)} for d in nights(a,b)]; total=sum(n['price'] for n in ns)
            if total<=0:result['skipped'].append(email+': giá demo bằng 0');continue
            stamp=lambda d,h=9:datetime.combine(date_value(d),datetime.min.time(),TZ).replace(hour=h).astimezone(timezone.utc).isoformat(timespec='microseconds')
            created=stamp((date_value(a)-timedelta(days=2)).isoformat()) if start<=0 else now()
            paid=state in ('PAID','CONFIRMED','CHECKED_IN','COMPLETED','NO_SHOW'); active=state in ('PENDING_PAYMENT','PAID','CONFIRMED','CHECKED_IN'); expires=(datetime.now(timezone.utc)+timedelta(minutes=30)).isoformat(timespec='microseconds')
            children=1 if i%3==0 else 0; adults=1 if children else 2
            promo=one(c,"SELECT * FROM promotions WHERE id='demo-promo' AND code='HANANI10' AND active=1") if paid and i in (1,5,11,14) else None
            reduction=discount(total,promo) if promo and not promo['member_only'] and promo['property_id'] in (None,prop['id']) and promo['start_at']<=created<promo['end_at'] and total>=promo['min_order'] and (not promo['usage_limit'] or one(c,"SELECT COUNT(*) n FROM redemptions WHERE promotion_id=:p AND active=1",p=promo['id'])['n']<promo['usage_limit']) else 0
            gross=total;total-=reduction
            insert(c,'bookings',id=bid,code='QA-HN-'+tag,customer_id=customer,property_id=prop['id'],check_in=a,check_out=b,status=state,room_amount=gross,discount=reduction,promo_code=promo['code'] if reduction else None,promo_code_source='BOOKING_SNAPSHOT' if reduction else None,total=total,policy_snapshot=prop['policy'],price_snapshot=dump([{'room_id':rid,'guests':2,'adults':adults,'children':children,'nights':ns}]),expires_at=expires,created_at=created,verified=int(state in ('CHECKED_IN','COMPLETED')),actual_in=(now() if state=='CHECKED_IN' else stamp(a,14)) if state in ('CHECKED_IN','COMPLETED') else None,actual_out=stamp(b,11) if state=='COMPLETED' else None)
            if reduction:insert(c,'redemptions',booking_id=bid,promotion_id=promo['id'],customer_id=customer)
            insert(c,'booking_rooms',booking_id=bid,room_id=rid,property_id=prop['id'],guests=2,adults=adults,children=children)
            insert(c,'allocations',id='qa-allocation-'+tag,room_id=rid,property_id=prop['id'],booking_id=bid,check_in=a,check_out=b,kind='BOOKING' if paid else 'HOLD',active=int(active),expires_at=None if paid else expires)
            if state not in ('CANCELLED','PENDING_PAYMENT'):
                method=('CASH','CARD','BANK_TRANSFER','OTHER')[(i-1)%4]
                insert(c,'payments',id='qa-payment-'+tag,booking_id=bid,amount=total,method=method,status='SUCCESS' if paid else 'PENDING',purpose='BOOKING',reference='QA-PAY-'+tag,created_at=created,paid_at=created if paid else None,channel_detail='Kênh dữ liệu mẫu' if method!='CASH' else None)
            if state=='COMPLETED':
                invoice=bill(c,one(c,'SELECT * FROM bookings WHERE id=:id',id=bid));insert(c,'invoices',id='qa-invoice-'+tag,booking_id=bid,total=invoice['total'],items=dump(invoice['items']),issued_at=stamp(b,11));insert(c,'reviews',id='qa-review-'+tag,booking_id=bid,rating=5 if i%2 else 4,body='Đánh giá mô phỏng: không gian thoải mái, tiện nghi.',created_at=stamp(b,12));insert(c,'housekeeping',id='qa-clean-'+tag,room_id=rid,property_id=prop['id'],status='DONE',created_at=stamp(b,11),completed_at=stamp(b,12))
            if state=='CHECKED_IN':run(c,"UPDATE rooms SET status='OCCUPIED' WHERE id=:id",id=rid)
            insert(c,'notifications',id='qa-notice-'+tag,user_id=customer,body='[Dữ liệu demo] Đơn QA-HN-'+tag+' đã được tạo.',created_at=now());audit(c,None,prop['id'],'DEMO_BOOKING_CREATED',bid,{'status':state});result['created_bookings']+=1
        sync_rooms(c)
        from .normalized import backfill
        backfill(c)
    return result
