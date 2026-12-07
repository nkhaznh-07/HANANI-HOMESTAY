import os
from datetime import date,timedelta
from .auth import *
from .main import create_app
from .catalog import seed_catalog
from .demo_credentials import demo_password, export_credentials, master_secret

def seed(db):
    pw=os.getenv('SEED_PASSWORD')
    if not pw:raise SystemExit('Set SEED_PASSWORD (>=10 chars) first')
    create_app(db,worker=False)
    with db.tx(True) as c:
        if one(c,'SELECT id FROM properties WHERE id=:id',id='demo-hanoi') or one(c,"SELECT version FROM schema_migrations WHERE version='013-catalog'"):
            seed_catalog(c); return
        for pid,name,city in [('demo-hanoi','HANANI Garden','Hà Nội'),('demo-dalat','HANANI Pine','Đà Lạt')]:
            insert(c,'properties',id=pid,name=name,city=city,address='Địa chỉ minh họa',description='Không gian nghỉ dưỡng yên tĩnh, thiết kế gần gũi thiên nhiên.',active=1,approved=1,amenities='Wi-Fi, Bếp, Sân vườn')
            for suffix,typ,capacity,price in [('double','Phòng đôi',2,550000),('family','Phòng gia đình',4,950000)]:
                tid=pid+'-'+suffix; insert(c,'room_types',id=tid,property_id=pid,name=typ,capacity=capacity,base_price=price,amenities='Wi-Fi, Điều hòa',description='Phòng sáng, tiện nghi')
                for j in range(2):insert(c,'rooms',id=tid+str(j+1),property_id=pid,room_type_id=tid,number=('1' if suffix=='double' else '2')+'0'+str(j+1))
                insert(c,'price_rules',id=uid(),room_type_id=tid,start_date='2020-01-01',end_date='2099-12-31',days='4,5',price=price+150000,priority=20)
            insert(c,'services',id=pid+'-bbq',property_id=pid,name='BBQ',price=300000,unit='lượt'); insert(c,'services',id=pid+'-laundry',property_id=pid,name='Giặt là',price=50000,unit='lượt')
        for i,(name,role) in enumerate([('admin','ADMIN'),('manager','MANAGER'),('reception','RECEPTIONIST'),('customer','CUSTOMER'),('reception2','RECEPTIONIST')]):
            u=create_user(c,name+'@hanani.test','090000000'+str(i),name.capitalize()+' Demo',demo_password(pw,name+'@hanani.test'),role)
            if role in ('MANAGER','RECEPTIONIST'):insert(c,'assignments',user_id=u['id'],property_id='demo-dalat' if name=='reception2' else 'demo-hanoi')
        insert(c,'promotions',id='demo-promo',code='HANANI10',kind='PERCENT',value=10,min_order=100000,max_discount=500000,start_at='2020-01-01T00:00:00.000000+00:00',end_at='2099-12-31T00:00:00.000000+00:00',usage_limit=100)
        seed_catalog(c)
        from .normalized import backfill
        backfill(c)
if __name__=='__main__':
    os.environ['SEED_PASSWORD']=os.getenv('SEED_PASSWORD') or master_secret()
    db=DB();seed(db);path,_=export_credentials(db,os.environ['SEED_PASSWORD']);print('Danh sách tài khoản demo:',path);db.engine.dispose()
