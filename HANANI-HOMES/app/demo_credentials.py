"""Local demo credentials. The master is never a login password or stored here."""
import base64,csv,hashlib,hmac,os,secrets,tempfile
from pathlib import Path
from .auth import password_hash,verify
from .db import ROOT,rows,run

BASE=[('admin','ADMIN'),('manager','MANAGER'),('reception','RECEPTIONIST'),('customer','CUSTOMER'),('reception2','RECEPTIONIST')]
EXTRA=[('hg','Hà Giang'),('nb','Ninh Bình'),('hu','Huế'),('dt','Đồng Tháp'),('hcm','Hồ Chí Minh')]
ROLES={'ADMIN':'Admin','MANAGER':'Quản lý','RECEPTIONIST':'Lễ tân','CUSTOMER':'Khách hàng'}

def master_secret():
    return secrets.token_urlsafe(32)

def demo_password(master,email):
    if not 10<=len(master)<=128:raise ValueError('Khóa tạo mật khẩu demo cần 10–128 ký tự')
    digest=hmac.new(master.encode('utf-8'),('HANANI-demo-v018:'+email.lower()).encode('utf-8'),hashlib.sha256).digest()
    return 'Hn!'+base64.urlsafe_b64encode(digest[:15]).decode('ascii')+'7a'

def expected_accounts():
    result={name+'@hanani.test':(role,'090000000'+str(i),None) for i,(name,role) in enumerate(BASE)}
    result.update({'reception-'+slug+'@hanani.test':('RECEPTIONIST','099991000'+str(i),'qa-reception-'+slug) for i,(slug,_) in enumerate(EXTRA,1)})
    result.update({f'customer{i:02}@hanani.test':('CUSTOMER',f'09999000{i:02}',f'qa-customer-{i:02}') for i in range(1,21)})
    return result

def eligible(c):
    expected=expected_accounts()
    return [u for u in rows(c,'SELECT id,email,phone,role,password_hash,active FROM users ORDER BY email') if u['email'] in expected and (u['role'],u['phone'])==expected[u['email']][:2] and (expected[u['email']][2] is None or u['id']==expected[u['email']][2])]

def credential_path(db):
    name=db.engine.url.database
    return (Path(name).resolve().parent if db.sqlite and name and name!=':memory:' else ROOT/'data')/'demo-accounts.csv'

def export_credentials(db,*masters,path=None):
    """Only export verified credentials. Preserve previously exported valid ones."""
    path=Path(path or credential_path(db));path.parent.mkdir(parents=True,exist_ok=True)
    prior={}
    if path.is_file():
        with path.open(encoding='utf-8-sig',newline='') as f:
            prior={r['Email']:r['Mat khau'] for r in csv.DictReader(f) if r.get('Email') and r.get('Mat khau','').startswith('Hn!')}
    result=[]
    with db.tx() as c:
        for u in eligible(c):
            email=u['email'];candidates=list(dict.fromkeys([demo_password(m,email) for m in masters if m]+([prior[email]] if email in prior else [])))
            pw=next((v for v in candidates if verify(v,u['password_hash'])),'') if u['active'] else ''
            status='Sẵn sàng' if pw else ('Đã khóa' if not u['active'] else 'Mật khẩu cũ/đã đổi; không xuất')
            result.append({'Email':email,'Vai tro':ROLES[u['role']],'Mat khau':pw,'Trang thai':status})
    # mkstemp is owner-only on POSIX; on Windows the local folder ACL applies.
    fd,tmp=tempfile.mkstemp(prefix='.demo-accounts-',suffix='.tmp',dir=path.parent)
    try:
        with os.fdopen(fd,'w',encoding='utf-8-sig',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=['Email','Vai tro','Mat khau','Trang thai']);writer.writeheader();writer.writerows(result)
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
    return path,result

def reset_demo_passwords(db,master):
    """Explicit local reset: keep all business data, invalidate old sessions/tokens."""
    if not db.sqlite:raise ValueError('Chỉ đổi mật khẩu demo trên SQLite cục bộ.')
    changed=[]
    with db.tx(True) as c:
        for u in eligible(c):
            if not u['active']:continue
            run(c,'UPDATE users SET password_hash=:h WHERE id=:id',h=password_hash(demo_password(master,u['email'])),id=u['id'])
            run(c,'DELETE FROM sessions WHERE user_id=:id',id=u['id'])
            run(c,'DELETE FROM reset_tokens WHERE user_id=:id',id=u['id'])
            changed.append(u['email'])
    return changed
