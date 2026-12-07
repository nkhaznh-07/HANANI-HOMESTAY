"""Bảng chi tiết theo ERD 2026-12-06; giữ UUID tương thích bản 0.1.8.
Các snapshot cũ chỉ được chuyển từ dữ liệu có thật, không suy diễn nhân viên/giá.
"""
import json
from datetime import date, timedelta
from .db import rows,one,run,insert,uid,now,dump


def issue(c,kind,key,detail):
    run(c,'INSERT INTO migration_issues(id,entity_type,entity_id,detail) VALUES(:i,:k,:e,:d) ON CONFLICT(entity_type,entity_id,detail) DO NOTHING',i=uid(),k=kind,e=key,d=detail)


def policy_content(value):
    return dump(dict(sorted(json.loads(value).items())))


def current_policy(c,pid,value):
    value=policy_content(value)
    p=one(c,"SELECT * FROM chinh_sach WHERE co_so_id=:p AND nguon='CURRENT' AND hieu_luc_den IS NULL",p=pid)
    if p and p['noi_dung']==value:return p['id']
    stamp=now()
    if p:run(c,'UPDATE chinh_sach SET hieu_luc_den=:n WHERE id=:id',n=stamp,id=p['id'])
    return insert(c,'chinh_sach',id=uid(),co_so_id=pid,loai='HUY_PHONG',noi_dung=value,hieu_luc_tu=stamp,ghi_nhan_luc=stamp,nguon='CURRENT')['id']


def record_booking(c,b,legacy=False):
    bid=b['id']
    if not one(c,'SELECT booking_id FROM booking_policy_link WHERE booking_id=:id',id=bid):
        if legacy:
            # Không biết hiệu lực lịch sử, chỉ biết snapshot tại lúc tạo đơn.
            pid=insert(c,'chinh_sach',id=uid(),co_so_id=b['property_id'],loai='HUY_PHONG',noi_dung=policy_content(b['policy_snapshot']),ghi_nhan_luc=b['created_at'],nguon='BOOKING_SNAPSHOT')['id']
        else:pid=current_policy(c,b['property_id'],b['policy_snapshot'])
        insert(c,'booking_policy_link',booking_id=bid,policy_id=pid)
    try:
        snapshots=json.loads(b['price_snapshot']); start=date.fromisoformat(b['check_in']); end=date.fromisoformat(b['check_out'])
        expected={(start+timedelta(days=i)).isoformat() for i in range((end-start).days)}
        if not isinstance(snapshots,list):raise ValueError('snapshot không phải danh sách')
        all_rows=[]; seen=set()
        for line in snapshots:
            rid=line['room_id']; rates=line['nights']; dates=[n['date'] for n in rates]
            if rid in seen or set(dates)!=expected or len(dates)!=len(expected) or any(type(n['price']) is not int or n['price']<0 for n in rates):raise ValueError('giá đêm không hợp lệ')
            seen.add(rid)
            a=rows(c,"SELECT id FROM allocations WHERE booking_id=:b AND room_id=:r AND check_in=:a AND check_out=:z AND kind<>'MAINTENANCE' AND superseded=0",b=bid,r=rid,a=b['check_in'],z=b['check_out'])
            if len(a)!=1:raise ValueError('không xác định được lịch phòng duy nhất')
            all_rows.extend((a[0]['id'],n['date'],n['price']) for n in rates)
        rooms={r['room_id'] for r in rows(c,'SELECT room_id FROM booking_rooms WHERE booking_id=:b',b=bid)}
        if seen!=rooms or sum(r[2] for r in all_rows)!=b['room_amount']:raise ValueError('tổng giá hoặc danh sách phòng không khớp')
    except (KeyError,TypeError,ValueError) as e:
        if not legacy:raise
        issue(c,'booking',bid,'Không chuyển giá đêm: '+str(e));return
    for a,d,p in all_rows:run(c,'INSERT INTO gia_dem_da_chot(lich_id,ngay,don_gia) VALUES(:a,:d,:p) ON CONFLICT(lich_id,ngay) DO NOTHING',a=a,d=d,p=p)


def record_stays(c,b,actor=None,legacy=False):
    if not b['actual_in']:return
    for r in rows(c,'SELECT room_id FROM booking_rooms WHERE booking_id=:id',id=b['id']):
        a=rows(c,"SELECT * FROM allocations WHERE booking_id=:b AND room_id=:r AND kind='BOOKING' AND superseded=0",b=b['id'],r=r['room_id'])
        if len(a)!=1:
            if legacy:issue(c,'stay',b['id'],'Không xác định được lịch lưu trú của phòng '+r['room_id']);continue
            raise ValueError('Thiếu lịch lưu trú')
        if one(c,'SELECT id FROM luu_tru WHERE lich_id=:id',id=a[0]['id']):continue
        insert(c,'luu_tru',id=uid(),co_so_id=b['property_id'],don_id=b['id'],lich_id=a[0]['id'],phong_id=r['room_id'],nhan_luc=b['actual_in'],tra_luc=b['actual_out'],nhan_boi=actor,tra_boi=None,nguon='LEGACY' if legacy else 'LIVE')


def record_invoice(c,b,i):
    if one(c,'SELECT id FROM dong_hoa_don WHERE hoa_don_id=:id',id=i['id']):return
    # Dòng tiền phòng gốc và giảm giá riêng, đối chiếu hóa đơn đã phát hành.
    lines=[('PHONG','Tiền phòng trước giảm giá',1,b['room_amount'])]
    if b['discount']:lines.append(('GIAM_GIA','Giảm giá',1,b['discount']))
    lines.extend(('DICH_VU' if x['service_id'] else 'PHU_THU',x['description'],x['quantity'],x['unit_price']) for x in rows(c,'SELECT * FROM charges WHERE booking_id=:id ORDER BY created_at,id',id=b['id']))
    total=sum((-1 if k=='GIAM_GIA' else 1)*q*p for k,_,q,p in lines)
    if total!=i['total']:
        issue(c,'invoice',i['id'],'Không tái tạo được dòng hóa đơn từ dữ liệu nguồn; giữ hóa đơn JSON gốc.');return
    for n,(k,s,q,p) in enumerate(lines):insert(c,'dong_hoa_don',id=uid(),hoa_don_id=i['id'],thu_tu=n,loai=k,noi_dung=s,so_luong=q,don_gia=p)


def backfill(c):
    for p in rows(c,'SELECT id,policy FROM properties'):current_policy(c,p['id'],p['policy'])
    for b in rows(c,'SELECT * FROM bookings'):
        record_booking(c,b,legacy=True);record_stays(c,b,legacy=True)
        i=one(c,'SELECT * FROM invoices WHERE booking_id=:id',id=b['id'])
        if i:record_invoice(c,b,i)


def booking_details(c,bid):
    return {'payment_states':rows(c,'SELECT * FROM v_trang_thai_thanh_toan WHERE don_id=:b ORDER BY giao_dich_id',b=bid),'nightly_rates':rows(c,'SELECT g.*,a.room_id FROM gia_dem_da_chot g JOIN allocations a ON a.id=g.lich_id WHERE a.booking_id=:b AND a.superseded=0 ORDER BY a.room_id,g.ngay',b=bid),'stays':rows(c,'SELECT * FROM luu_tru WHERE don_id=:b ORDER BY phong_id',b=bid),'invoice_lines':rows(c,"SELECT d.*,CASE WHEN loai='GIAM_GIA' THEN -so_luong*don_gia ELSE so_luong*don_gia END thanh_tien FROM dong_hoa_don d JOIN invoices i ON i.id=d.hoa_don_id WHERE i.booking_id=:b ORDER BY d.thu_tu",b=bid),'policy_version':one(c,'SELECT p.* FROM chinh_sach p JOIN booking_policy_link l ON l.policy_id=p.id WHERE l.booking_id=:b',b=bid)}
