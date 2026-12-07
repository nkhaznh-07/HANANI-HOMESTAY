"""Read models for payment receipts and scoped activity; never invent historical actors."""
import json
from datetime import datetime,timezone
from .db import rows,one,run,dump
RANK={'CUSTOMER':0,'RECEPTIONIST':1,'MANAGER':2,'ADMIN':3}
BOOK_ACTIONS={'BOOKING_CREATED','BOOKING_STATUS','BOOKING_CHANGED','DEMO_BOOKING_CREATED','GUEST_VERIFIED','INVOICE_ISSUED'}
ENTITIES={'PAYMENT_':'payments','REFUND_':'refunds','REQUEST_':'change_requests','CHARGE_':'charges','MESSAGE_':'messages','REVIEW_':'reviews','COMPLAINT_':'complaints'}

def booking_for(c,action,entity,details):
    if action in BOOK_ACTIONS:return entity
    if action=='UPDATE_complaints':
        r=one(c,'SELECT booking_id FROM complaints WHERE id=:id',id=entity)
        return r['booking_id'] if r else None
    # Use typed relations, not an arbitrary entity identifier supplied by a client.
    if action.startswith('REFUND_'):
        r=one(c,'SELECT p.booking_id FROM refunds r JOIN payments p ON p.id=r.payment_id WHERE r.id=:id',id=entity)
        return r['booking_id'] if r else None
    for prefix,table in ENTITIES.items():
        if action.startswith(prefix):
            r=one(c,f'SELECT booking_id FROM {table} WHERE id=:id',id=entity)
            return r['booking_id'] if r else None
    return None

def backfill_activity(c):
    for a in rows(c,'SELECT * FROM audit'):
        # Old role/name at event time cannot be proved. Retain original actor_id.
        bid=booking_for(c,a['action'],a['entity_id'],{})
        run(c,'UPDATE audit SET booking_id=:b,actor_role=:r WHERE id=:id',b=bid,r='SYSTEM' if a['actor_id'] is None else None,id=a['id'])

def snapshot(c,actor):
    if actor is None:return {'actor_name':'Hệ thống','actor_role':'SYSTEM','actor_scope':None}
    u=one(c,'SELECT name,role FROM users WHERE id=:id',id=actor)
    if not u:return {'actor_name':None,'actor_role':None,'actor_scope':None}
    ids=[]
    if u['role']=='RECEPTIONIST':
        cities=rows(c,'SELECT DISTINCT p.city FROM assignments a JOIN properties p ON p.id=a.property_id WHERE a.user_id=:id',id=actor)
        if len(cities)==1:ids=[r['id'] for r in rows(c,'SELECT id FROM properties WHERE city=:city',city=cities[0]['city'])]
    elif u['role']=='MANAGER':ids=[r['property_id'] for r in rows(c,'SELECT property_id FROM assignments WHERE user_id=:id',id=actor)]
    return {'actor_name':u['name'],'actor_role':u['role'],'actor_scope':dump(ids)}

def actor_visible(u,a):
    return u['role']=='ADMIN' or a.get('actor_id')==u['id'] or (a.get('actor_role') in RANK and RANK[a['actor_role']]<RANK[u['role']])

def actor_info(u,a):
    if not a:return {'name':None,'role':None}
    return {'name':a.get('actor_name') if actor_visible(u,a) or a.get('actor_role')=='SYSTEM' else None,'role':a.get('actor_role')}

def allowed_property_sql(ids,column):
    if ids is None:return '1=1',{}
    if not ids:return '1=0',{}
    p={f'p{i}':v for i,v in enumerate(ids)}
    return column+' IN ('+','.join(':'+k for k in p)+')',p

def payment_details(c,u,bid=None,ids=None):
    cond,params=allowed_property_sql(ids,'b.property_id')
    if bid is not None:cond+=' AND b.id=:bid';params['bid']=bid
    ps=rows(c,'SELECT p.*,b.code booking_code,b.property_id,b.customer_id,b.promo_code,b.promo_code_source,b.discount booking_discount,b.room_amount booking_room_amount,pr.name property_name,pr.city,u.name customer_name FROM payments p JOIN bookings b ON b.id=p.booking_id JOIN properties pr ON pr.id=b.property_id JOIN users u ON u.id=b.customer_id WHERE '+cond+' ORDER BY p.created_at DESC',**params)
    events=rows(c,"SELECT a.* FROM audit a JOIN bookings b ON b.id=a.booking_id WHERE "+cond+" AND a.action IN ('PAYMENT_CREATED','PAYMENT_STATUS') ORDER BY a.created_at,a.id",**params)
    grouped={}
    for e in events:grouped.setdefault(e['entity_id'],[]).append(e)
    for p in ps:
        es=grouped.get(p['id'],[]); created=next((e for e in es if e['action']=='PAYMENT_CREATED'),None)
        settled=next((e for e in es if e['action']=='PAYMENT_STATUS' and json.loads(e['details']).get('new') in ('SUCCESS','FAILED')),None)
        p.update(created_by=actor_info(u,created),settled_by=actor_info(u,settled),result_at=(p['paid_at'] or (settled['created_at'] if settled else None)),last_event_at=es[-1]['created_at'] if es else None,demo=p['method']=='DEMO',source_note='Mô phỏng — không chuyển tiền thật' if p['method']=='DEMO' else 'Đối soát thủ công tại hệ thống' if p['method'] in ('CASH','BANK_TRANSFER','CARD','OTHER') else 'Cổng thanh toán')
        # A receipt displays the employee's snapshot name to authorized viewers of this booking.
        # Internal audit still obeys the role hierarchy. Failed payments are not receipts.
        confirmed=next((e for e in es if e['action']=='PAYMENT_STATUS' and json.loads(e['details']).get('new')=='SUCCESS' and e.get('actor_role') in ('ADMIN','MANAGER','RECEPTIONIST')),None)
        manual=p['method'] in ('CASH','BANK_TRANSFER','CARD','OTHER')
        p['confirmed_by']={'name':confirmed.get('actor_name'),'role':confirmed.get('actor_role')} if manual and confirmed else {'name':None,'role':None}
        p['confirmed_at']=p['paid_at'] if manual and confirmed else None
        p['source_note']='Dữ liệu thử nghiệm cũ (không phải tiền thực nhận)' if p['method']=='DEMO' else 'Dữ liệu mẫu của đồ án (không phải tiền thực nhận)' if p['id'].startswith('qa-payment-') else 'Nhân viên đối soát trực tiếp' if manual else 'Giao dịch lịch sử'
        p['can_confirm']=u['role'] in ('ADMIN','MANAGER','RECEPTIONIST') and manual and p['status']=='PENDING'
        # Do not expose the account ID of another actor as part of a receipt.
        p.pop('customer_id',None)
    return ps

def event_public(u,a,internal=False):
    d=json.loads(a['details']); info=actor_info(u,a)
    out={k:a.get(k) for k in ('id','action','entity_id','property_id','booking_id','created_at')}
    out.update(actor_name=info['name'],actor_role=info['role'],historical=a.get('actor_role') is None)
    if internal and u['role']=='ADMIN':out['details']=d;out['actor_id']=a.get('actor_id')
    else:out['details']={k:d[k] for k in ('old','new','status','amount','method','purpose','type','promo_code','discount') if k in d and isinstance(d[k],(str,int,float))}
    return out

def activity_feed(c,u,ids,limit=200,offset=0):
    if u['role']=='ADMIN':
        data=rows(c,'SELECT a.*,p.name property_name,p.city FROM audit a LEFT JOIN properties p ON p.id=a.property_id ORDER BY a.created_at DESC,a.id DESC LIMIT :lim OFFSET :off',lim=limit,off=offset)
    else:
        cond,params=allowed_property_sql(ids,'a.property_id')
        # Unscoped events are visible only to their actor or when the historic staff scope is entirely within the viewer scope.
        candidates=rows(c,'SELECT a.*,p.name property_name,p.city FROM audit a LEFT JOIN properties p ON p.id=a.property_id WHERE ('+cond+' OR a.property_id IS NULL) ORDER BY a.created_at DESC,a.id DESC',**params)
        data=[]
        for a in candidates:
            if not actor_visible(u,a):continue
            if a['property_id'] is None and a['actor_id']!=u['id']:
                historical_scope=json.loads(a['actor_scope'] or '[]')
                if not historical_scope or not set(historical_scope)<=set(ids or []):continue
            data.append(a)
        data=data[offset:offset+limit]
    return [{**event_public(u,a,True),'property_name':a['property_name'],'city':a['city']} for a in data]

def booking_timeline(c,u,b,payments):
    bid=b['id']; events=rows(c,'SELECT * FROM audit WHERE booking_id=:b ORDER BY created_at,id',b=bid)
    result=[event_public(u,e) for e in events if e['action'] in BOOK_ACTIONS or e['action']=='UPDATE_complaints' or e['action'].startswith(('PAYMENT_','REFUND_','REQUEST_','CHARGE_','MESSAGE_','REVIEW_','COMPLAINT_'))]
    def add(action,time,entity,details=None):
        if time:result.append({'id':'record-'+action+'-'+entity,'action':action,'created_at':time,'entity_id':entity,'booking_id':bid,'property_id':b['property_id'],'actor_name':None,'actor_role':None,'historical':True,'details':details or {},'recorded_fact':True})
    # Persisted historical facts only, with no inferred performer or fictitious timestamps.
    if not any(e['action']=='BOOKING_CREATED' for e in result):add('BOOKING_CREATED',b['created_at'],bid)
    for p in payments:
        if not any(e['entity_id']==p['id'] and e['action']=='PAYMENT_CREATED' for e in result):add('PAYMENT_CREATED',p['created_at'],p['id'],{'method':p['method'],'amount':p['amount']})
        if not any(e['entity_id']==p['id'] and e['action']=='PAYMENT_STATUS' and e['details'].get('new')=='SUCCESS' for e in result):add('PAYMENT_STATUS',p['paid_at'],p['id'],{'new':'SUCCESS','amount':p['amount'],'method':p['method']})
    for state,key in [('CHECKED_IN','actual_in'),('COMPLETED','actual_out')]:
        if not any(e['action']=='BOOKING_STATUS' and e['details'].get('new')==state for e in result):add('BOOKING_STATUS',b[key],bid,{'new':state})
    invoice=one(c,'SELECT id,issued_at FROM invoices WHERE booking_id=:b',b=bid)
    if invoice and not any(e['action']=='INVOICE_ISSUED' for e in result):add('INVOICE_ISSUED',invoice['issued_at'],invoice['id'])
    for r in rows(c,'SELECT r.* FROM refunds r JOIN payments p ON p.id=r.payment_id WHERE p.booking_id=:b',b=bid):
        if not any(e['action']=='REFUND_REQUESTED' and e['entity_id']==r['id'] for e in result):add('REFUND_REQUESTED',r['created_at'],r['id'],{'amount':r['amount']})
    for table,action in [('charges','CHARGE_CREATED'),('messages','MESSAGE_SENT'),('reviews','REVIEW_CREATED'),('complaints','COMPLAINT_CREATED'),('change_requests','REQUEST_CREATED')]:
        for r in rows(c,f'SELECT * FROM {table} WHERE booking_id=:b',b=bid):
            if not any(e['action']==action and e['entity_id']==r['id'] for e in result):add(action,r['created_at'],r['id'])
            if table=='change_requests' and r.get('processed_at') and r['status'] in ('APPROVED','REJECTED') and not any(e['action']=='REQUEST_'+r['status'] and e['entity_id']==r['id'] for e in result):add('REQUEST_'+r['status'],r['processed_at'],r['id'])
    def chronological(e):
        t=datetime.fromisoformat(e['created_at']);return (t if t.tzinfo else t.replace(tzinfo=timezone.utc),e['id'])
    return sorted(result,key=chronological)

def refund_details(c,u,bid=None):
    cond=' WHERE p.booking_id=:b' if bid else ''; params={'b':bid} if bid else {}
    data=rows(c,'SELECT r.*,p.booking_id,p.method FROM refunds r JOIN payments p ON p.id=r.payment_id'+cond+' ORDER BY r.created_at DESC',**params)
    es=rows(c,"SELECT a.* FROM audit a WHERE a.action IN ('REFUND_approve','REFUND_reject','REFUND_complete')"+(' AND a.booking_id=:b' if bid else '')+' ORDER BY a.created_at',**params)
    grouped={}
    for e in es:grouped.setdefault(e['entity_id'],{})[e['action']]=e
    for r in data:
        events=grouped.get(r['id'],{}); decision=events.get('REFUND_approve') or events.get('REFUND_reject'); complete=events.get('REFUND_complete')
        r.update(decision_at=decision['created_at'] if decision else None,decision_by=actor_info(u,decision),completed_at=complete['created_at'] if complete else None,completed_by=actor_info(u,complete))
    return data
