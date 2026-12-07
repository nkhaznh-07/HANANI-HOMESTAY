from datetime import date,datetime,timedelta,timezone
from zoneinfo import ZoneInfo
from fastapi import HTTPException
from .db import *
TZ=ZoneInfo('Asia/Ho_Chi_Minh')
def fail(message,status=400): raise HTTPException(status,message)
def today(): return datetime.now(TZ).date().isoformat()
def date_value(s):
    try:
        d=date.fromisoformat(s)
        if d.isoformat()!=s: raise ValueError()
        return d
    except (ValueError,TypeError): fail('Ngày phải có định dạng YYYY-MM-DD')
def interval(a,b, future=False):
    x,y=date_value(a),date_value(b)
    if y<=x or (y-x).days>90 or (future and a<today()): fail('Khoảng lưu trú không hợp lệ (1–90 đêm, không ở quá khứ)')
    return x,y
def nights(a,b):
    x,y=interval(a,b)
    return [x+timedelta(days=i) for i in range((y-x).days)]
def overlaps(a,b,c,d): return a<d and b>c
def nightly(base,rules,day):
    candidates=[r for r in rules if r['start_date']<=day.isoformat()<=r['end_date'] and (not r['days'] or str(day.weekday()) in r['days'].split(','))]
    return sorted(candidates,key=lambda r:(-r['priority'],r['id']))[0]['price'] if candidates else base
def discount(amount,p):
    if amount<p['min_order']: fail('Chưa đủ giá trị tối thiểu')
    value=(amount*p['value']+50)//100 if p['kind']=='PERCENT' else p['value']
    return min(amount,value,p['max_discount'] or amount)
def audit(c,actor,prop,action,entity,details):
    from .activity import snapshot,booking_for
    insert(c,'audit',id=uid(),actor_id=actor,property_id=prop,action=action,entity_id=entity,details=dump(details),created_at=now(),booking_id=booking_for(c,action,entity,details),**snapshot(c,actor))
def notify(c,user,body,subject='HANANI HOMES'):
    insert(c,'notifications',id=uid(),user_id=user,body=body,created_at=now()); insert(c,'outbox',id=uid(),user_id=user,subject=subject,body=body,created_at=now())
def transition(c,b,status,actor):
    run(c,'UPDATE bookings SET status=:s WHERE id=:id',s=status,id=b['id']); audit(c,actor,b['property_id'],'BOOKING_STATUS',b['id'],{'old':b['status'],'new':status}); notify(c,b['customer_id'],f"{b['code']}: {status}")
def release(c,b):
    run(c,'UPDATE allocations SET active=0 WHERE booking_id=:id',id=b['id']); run(c,'UPDATE redemptions SET active=0 WHERE booking_id=:id',id=b['id'])
def sync_rooms(c):
    t=today()
    run(c,"UPDATE rooms SET status=CASE WHEN EXISTS(SELECT 1 FROM allocations a WHERE a.room_id=rooms.id AND a.active=1 AND a.kind='MAINTENANCE' AND a.check_in<=:t AND a.check_out>:t) THEN 'MAINTENANCE' WHEN EXISTS(SELECT 1 FROM allocations a WHERE a.room_id=rooms.id AND a.active=1 AND a.kind='BOOKING' AND a.check_in<=:t AND a.check_out>:t) THEN 'RESERVED' ELSE 'AVAILABLE' END WHERE status IN ('AVAILABLE','RESERVED','MAINTENANCE')",t=t)
def expire(c):
    for b in rows(c,"SELECT * FROM bookings WHERE status='PENDING_PAYMENT' AND expires_at<=:n",n=now()):
        transition(c,b,'CANCELLED',None); release(c,b)
        for p in rows(c,"SELECT * FROM payments WHERE booking_id=:id AND status='PENDING'",id=b['id']): payment_state(c,p,'FAILED',None)
    sync_rooms(c)
def payment_state(c,p,state,actor):
    run(c,'UPDATE payments SET status=:s WHERE id=:id',s=state,id=p['id']); b=one(c,'SELECT property_id FROM bookings WHERE id=:id',id=p['booking_id']); audit(c,actor,b['property_id'],'PAYMENT_STATUS',p['id'],{'old':p['status'],'new':state,'amount':p['amount'],'method':p['method'],'purpose':p['purpose']})
def net_paid(c,bid):
    a=one(c,"SELECT COALESCE(SUM(amount),0) n FROM payments WHERE booking_id=:id AND status IN ('SUCCESS','REFUNDING','REFUNDED')",id=bid)['n']; r=one(c,"SELECT COALESCE(SUM(r.amount),0) n FROM refunds r JOIN payments p ON p.id=r.payment_id WHERE p.booking_id=:id AND r.status='COMPLETED'",id=bid)['n']; return int(a-r)
def bill(c,b):
    items=[{'description':'Tiền phòng sau giảm giá','quantity':1,'unit_price':b['total']}]+rows(c,'SELECT description,quantity,unit_price FROM charges WHERE booking_id=:id ORDER BY created_at',id=b['id']); total=sum(i['quantity']*i['unit_price'] for i in items); return {'items':items,'total':total,'paid':net_paid(c,b['id']),'outstanding':max(0,total-net_paid(c,b['id']))}
def quote(c,user,d):
    a,b=d['check_in'],d['check_out']; interval(a,b,True)
    prop=one(c,'SELECT * FROM properties WHERE id=:id AND active=1 AND approved=1',id=d['property_id'])
    from .catalog import property_visible, local_photo
    if not prop or not property_visible(prop): fail('Cơ sở không khả dụng',404)
    if not d['rooms'] or len(d['rooms'])>10 or len({r['room_id'] for r in d['rooms']})!=len(d['rooms']): fail('Danh sách phòng không hợp lệ')
    if prop['rental_type']=='ENTIRE_HOME' and (len(d['rooms'])!=1 or one(c,'SELECT COUNT(*) n FROM rooms WHERE property_id=:p AND active=1',p=prop['id'])['n']!=1):fail('Nguyên căn phải có đúng một đơn vị đặt độc quyền',409)
    lines=[]
    for r in d['rooms']:
        adults,children=r.get('adults'),r.get('children')
        if adults is not None or children is not None:
            if adults is None or children is None or adults<1 or children<0 or adults+children!=r['guests']:fail('Số người lớn và trẻ em không hợp lệ')
        room=one(c,'SELECT r.*,t.capacity,t.base_price,t.room_size,t.image FROM rooms r JOIN room_types t ON t.id=r.room_type_id WHERE r.id=:id AND r.property_id=:p AND r.active=1',id=r['room_id'],p=prop['id'])
        if not room or (room['room_size']!='ENTIRE' and not local_photo(room['image'])) or room['status']=='MAINTENANCE' or r['guests']>room['capacity'] or r['guests']<1: fail('Phòng hoặc sức chứa không hợp lệ',409)
        if (prop['rental_type']=='ENTIRE_HOME') != (room['room_size']=='ENTIRE'):fail('Loại thuê không hợp lệ',409)
        if one(c,'SELECT id FROM allocations WHERE room_id=:id AND active=1 AND check_in<:b AND check_out>:a',id=room['id'],a=a,b=b): fail('Phòng đã được đặt hoặc bảo trì',409)
        rules=rows(c,'SELECT * FROM price_rules WHERE room_type_id=:id',id=room['room_type_id']); lines.append({'room_id':room['id'],'guests':r['guests'],'adults':adults,'children':children,'nights':[{'date':day.isoformat(),'price':nightly(room['base_price'],rules,day)} for day in nights(a,b)]})
    subtotal=sum(n['price'] for l in lines for n in l['nights']); p=None; off=0
    if d.get('promo'):
        p=one(c,'SELECT * FROM promotions WHERE code=:code AND active=1 AND start_at<=:n AND end_at>:n AND (property_id IS NULL OR property_id=:p)',code=d['promo'].upper(),n=now(),p=prop['id'])
        if not p: fail('Mã ưu đãi không hợp lệ')
        if p['member_only'] and one(c,"SELECT COUNT(*) n FROM bookings WHERE customer_id=:id AND status='COMPLETED'",id=user)['n']<3: fail('Ưu đãi dành cho thành viên có ít nhất 3 lần lưu trú')
        if one(c,'SELECT COUNT(*) n FROM redemptions WHERE promotion_id=:id AND active=1',id=p['id'])['n']>=p['usage_limit']: fail('Mã đã hết lượt')
        off=discount(subtotal,p)
    return {'rooms':lines,'room_amount':subtotal,'discount':off,'total':subtotal-off,'policy':json.loads(prop['policy']),'promotion_id':p['id'] if p else None,'promo_code':p['code'] if p else None}


def cancel_booking(c,b,actor,action='cancel'):
    """Shared cancellation/no-show transition; called inside write transaction."""
    s=b['status']; t=today(); bid=b['id']
    if s not in ('PENDING_PAYMENT','PAID','CONFIRMED'):fail('Chuyển trạng thái không hợp lệ',409)
    if action=='no-show' and (s!='CONFIRMED' or t<b['check_out']):fail('Chỉ No-show sau ngày lưu trú dự kiến',409)
    if action=='cancel' and t>=b['check_in'] and s!='PENDING_PAYMENT':fail('Đã đến ngày nhận phòng; liên hệ cơ sở',409)
    policy=json.loads(b['policy_snapshot']); arrival=datetime.combine(date_value(b['check_in']),datetime.min.time(),TZ)+timedelta(hours=policy.get('check_in_hour',14)); hours=(arrival-datetime.now(TZ)).total_seconds()/3600; pct=100 if hours>=policy.get('free_cancel_hours',48) else policy.get('late_refund_percent',0)
    if action=='cancel':
        for p in rows(c,"SELECT * FROM payments WHERE booking_id=:id AND status='SUCCESS'",id=bid):
            amount=p['amount']*pct//100
            if amount:
                r=insert(c,'refunds',id=uid(),payment_id=p['id'],amount=amount,status='REQUESTED',reason='Hủy đặt phòng',created_at=now());audit(c,actor,b['property_id'],'REFUND_REQUESTED',r['id'],{'amount':amount,'method':p['method']})
    transition(c,b,'CANCELLED' if action=='cancel' else 'NO_SHOW',actor); release(c,b)
    for p in rows(c,"SELECT * FROM payments WHERE booking_id=:id AND status='PENDING'",id=bid):payment_state(c,p,'FAILED',actor)
    sync_rooms(c)
