import secrets,hashlib
from datetime import datetime,timedelta,timezone
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError,InvalidHashError
from .domain import *
PH=PasswordHasher(time_cost=2,memory_cost=19456,parallelism=1)
ROLES={'CUSTOMER':{'book','own'},'RECEPTIONIST':{'operate','read'},'MANAGER':{'operate','read','manage','report'},'ADMIN':{'operate','read','manage','report','admin'}}
def hash_token(t): return hashlib.sha256(t.encode()).hexdigest()
def password_hash(p):
    if len(p)<10 or len(p)>128: fail('Mật khẩu cần 10–128 ký tự')
    return PH.hash(p)
def verify(p,h):
    try:return PH.verify(h,p)
    except (VerificationError,InvalidHashError):return False
def create_user(c,email,phone,name,password,role='CUSTOMER'):
    email=email.strip().lower(); phone=phone.strip(); name=name.strip()
    if '@' not in email or len(email)>254 or not phone.isdigit() or not 8<=len(phone)<=15 or not name: fail('Thông tin tài khoản không hợp lệ')
    u=insert(c,'users',id=uid(),email=email,phone=phone,name=name,password_hash=password_hash(password),role=role,created_at=now()); return public(u)
def public(u):return {k:v for k,v in u.items() if k not in ('password_hash',)}
def token(c,user):
    t=secrets.token_urlsafe(32); insert(c,'sessions',id=hash_token(t),user_id=user,expires_at=(datetime.now(timezone.utc)+timedelta(hours=12)).isoformat(timespec='microseconds')); return t
def actor(c,header):
    if not header.startswith('Bearer '): fail('Cần đăng nhập',401)
    u=one(c,'SELECT u.* FROM users u JOIN sessions s ON s.user_id=u.id WHERE s.id=:id AND s.expires_at>:n AND u.active=1',id=hash_token(header[7:]),n=now())
    if not u: fail('Phiên đăng nhập không hợp lệ',401)
    return u
def require(c,u,perm,prop=None):
    if not one(c,'SELECT permission FROM role_permissions WHERE role=:r AND permission=:p',r=u['role'],p=perm): fail('Không có quyền',403)
    if prop and u['role']!='ADMIN' and prop not in scope(c,u): fail('Ngoài phạm vi tỉnh/thành được phân công' if u['role']=='RECEPTIONIST' else 'Ngoài phạm vi cơ sở',403)
def booking_access(c,u,bid,perm=None):
    b=one(c,'SELECT * FROM bookings WHERE id=:id',id=bid)
    if not b: fail('Không tìm thấy đơn',404)
    if u['role']=='CUSTOMER':
        if perm or b['customer_id']!=u['id']: fail('Không có quyền',403)
    else: require(c,u,perm or 'read',b['property_id'])
    return b
def assigned_cities(c,user_id):
    return [r['city'] for r in rows(c,'SELECT DISTINCT p.city FROM assignments a JOIN properties p ON p.id=a.property_id WHERE a.user_id=:u ORDER BY p.city',u=user_id)]

def reception_city(c,u):
    if u['role']!='RECEPTIONIST':return None
    cities=assigned_cities(c,u['id'])
    # Legacy inconsistent assignments fail closed; do not choose an arbitrary province.
    return cities[0] if len(cities)==1 else None

def scope(c,u):
    if u['role']=='ADMIN':return None
    if u['role']=='RECEPTIONIST':
        city=reception_city(c,u)
        return [r['id'] for r in rows(c,'SELECT id FROM properties WHERE city=:city',city=city)] if city else []
    return [r['property_id'] for r in rows(c,'SELECT property_id FROM assignments WHERE user_id=:u',u=u['id'])]

def scoped_public(c,authorization):
    # Anonymous catalogue remains public; a signed-in receptionist sees their province only.
    if not authorization:return None
    u=actor(c,authorization)
    return scope(c,u) if u['role']=='RECEPTIONIST' else None

def account_info(c,u):
    return {**public(u),'properties':scope(c,u),'reception_city':reception_city(c,u)}
