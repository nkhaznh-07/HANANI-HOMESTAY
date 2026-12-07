from .domain import *
from .catalog import public_gallery, property_visible, room_gallery

def split_guests(selected,adults,children):
    if not selected or adults<len(selected) or adults+children>sum(r['capacity'] for r in selected):return None
    a=[1]*len(selected); kids=[0]*len(selected); left=adults-len(selected)
    for i,r in enumerate(selected):
        n=min(left,r['capacity']-a[i]);a[i]+=n;left-=n
    for i,r in enumerate(selected):
        n=min(children,r['capacity']-a[i]);kids[i]=n;children-=n
    return [dict(room_id=r['id'],guests=a[i]+kids[i],adults=a[i],children=kids[i]) for i,r in enumerate(selected)] if not left and not children else None

def find_offers(c,a,b,city,pid,rental,adults,children,small,large,amenities,sort):
    props=rows(c,"SELECT * FROM properties WHERE active=1 AND approved=1 AND (:city='' OR city=:city) AND (:p='' OR id=:p) AND (:r='' OR rental_type=:r)",city=city,p=pid,r=rental)
    result=[]
    for p in props:
        if not property_visible(p):continue
        if not set(amenities)<=set(x.strip() for x in p['amenities'].split(',')):continue
        available=rows(c,"SELECT r.id,r.number,t.name,t.capacity,t.room_size,t.base_price,t.id type_id,t.image,t.area_m2,t.bed_count,t.amenities,t.description FROM rooms r JOIN room_types t ON t.id=r.room_type_id WHERE r.property_id=:p AND r.active=1 AND r.status<>'MAINTENANCE' AND NOT EXISTS(SELECT 1 FROM allocations a WHERE a.room_id=r.id AND a.active=1 AND a.check_in<:b AND a.check_out>:a) ORDER BY r.id",p=p['id'],a=a,b=b)
        available=[r for r in available if (r["room_size"]=="ENTIRE" or room_gallery(r["image"]))]
        for r in available:
            r["gallery"]=room_gallery(r["image"])
            rules=rows(c,'SELECT * FROM price_rules WHERE room_type_id=:id',id=r['type_id']);r['stay_price']=sum(nightly(r['base_price'],rules,d) for d in nights(a,b))
        if p['rental_type']=='ENTIRE_HOME':
            # One exclusive unit; room-count fields are not used for whole-home rental.
            if one(c,'SELECT COUNT(*) n FROM rooms WHERE property_id=:p AND active=1',p=p['id'])['n']!=1:continue
            selected=[r for r in available if r['room_size']=='ENTIRE']
        else:
            # Choose higher capacity first for feasibility, then lower price; no false availability.
            ss=sorted([r for r in available if r['room_size']=='SMALL'],key=lambda r:(-r['capacity'],r['stay_price'],r['id']))[:small];ll=sorted([r for r in available if r['room_size']=='LARGE'],key=lambda r:(-r['capacity'],r['stay_price'],r['id']))[:large]
            if len(ss)!=small or len(ll)!=large:continue
            selected=ss+ll
        guests=split_guests(selected,adults,children)
        if guests is None:continue
        result.append({'property_id':p['id'],'name':p['name'],'city':p['city'],'description':p['description'],'rental_type':p['rental_type'],'amenities':p['amenities'].split(', '),'gallery':public_gallery(p),'image':p['image'],'rooms':selected,'selection':guests,'stay_price':sum(r['stay_price'] for r in selected),'capacity':sum(r['capacity'] for r in selected)})
    return sorted(result,key=lambda r:r['stay_price'],reverse=sort=='price_desc')
