"""Offline Chromium UI check with real FastAPI TestClient, no external payment."""
import os,sys,tempfile
from pathlib import Path
from datetime import timedelta
from playwright.sync_api import sync_playwright,expect
from fastapi.testclient import TestClient
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app.demo_credentials import demo_password
from app.db import DB
from app.seed import seed
from app.main import create_app
from app.domain import today,date_value
os.environ['SEED_PASSWORD']='Demo!123456'
with tempfile.TemporaryDirectory() as tmp:
 db=DB('sqlite:///'+tmp+'/test.db');seed(db)
 with TestClient(create_app(db,worker=False)) as client,sync_playwright() as p:
  login=client.post('/api/auth/login',json={'identifier':'customer@hanani.test','password':demo_password('Demo!123456','customer@hanani.test')}).json()
  b=client.post('/api/bookings',headers={'Authorization':'Bearer '+login['token']},json={'property_id':'demo-hanoi','check_in':today(),'check_out':(date_value(today())+timedelta(days=1)).isoformat(),'rooms':[{'room_id':'demo-hanoi-double1','guests':2}],'promo':'HANANI10'});assert b.status_code==201,b.text;code=b.json()['code']
  browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']);page=browser.new_page(viewport={'width':1366,'height':768});page.set_default_timeout(8000);errors=[];native=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:(native.append(d.message),d.dismiss()))
  def local_fetch(path,opts):
   r=client.request(opts.get('method','GET'),path,headers=opts.get('headers',{}),content=opts.get('body'));return {'ok':r.is_success,'data':r.json()}
  page.expose_function('localFetch',local_fetch);static=Path(__file__).resolve().parents[1]/'app/static';html=(static/'index.html').read_text();css=(static/'style.css').read_text();js=(static/'app.js').read_text();html=html.replace('<link rel="stylesheet" href="/static/style.css?v=023">','<style>'+css+'</style>').replace('<script src="/static/app.js?v=023" defer></script>','');page.set_content(html)
  page.evaluate('''()=>{for(const key of ['localStorage','sessionStorage']){const store=new Map();Object.defineProperty(window,key,{configurable:true,value:{getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,String(v)),removeItem:k=>store.delete(k)}})}window.fetch=async(url,opts={})=>{const r=await localFetch(url,opts);return {ok:r.ok,json:async()=>r.data}}}''');page.add_script_tag(content=js)
  def sign_in(account):
   page.evaluate("location.hash='account'");page.locator('input[name=identifier]').fill(account+'@hanani.test');page.locator('input[name=password]').fill(demo_password('Demo!123456',account+'@hanani.test'));page.locator('#app form button[type=submit]').click();expect(page.locator('#nav').get_by_text('Đăng xuất',exact=True)).to_be_visible();page.evaluate("location.hash='bookings'")
  sign_in('customer');page.get_by_role('row').filter(has_text=code).get_by_role('button',name='Chi tiết').click();sel=page.locator('#modalbody select[name=method]');expect(sel).to_be_visible();assert sel.locator('option').evaluate_all('(xs)=>xs.map(x=>x.value)')==['CASH','CARD','BANK_TRANSFER','OTHER'];expect(page.locator('#modalbody').get_by_text('Mã giảm giá: HANANI10',exact=True)).to_be_visible();sel.select_option('BANK_TRANSFER');page.get_by_role('button',name='Gửi yêu cầu thanh toán').click();expect(page.get_by_text('Đang chờ nhân viên xác nhận đã nhận tiền.',exact=True)).to_be_visible();assert page.locator('#modalbody').get_by_role('button',name='Xác nhận đã nhận tiền',exact=False).count()==0;print('PASS customer: four methods, promo, no self-confirmation',flush=True)
  page.locator('#closemodal').click();page.locator('#nav').get_by_text('Đăng xuất',exact=True).click();sign_in('reception');page.evaluate("location.hash='transactions'");row=page.get_by_role('row').filter(has_text=code);row.get_by_role('button',name='Xác nhận đã nhận tiền',exact=True).click();expect(page.locator('#modalbody input[name=channel_detail]')).to_be_visible();page.locator('#modalbody input[name=channel_detail]').fill('Ngân hàng kiểm thử');page.locator('#modalbody input[name=external_reference]').fill('REF-023');page.locator('#modalbody').get_by_role('button',name='Xác nhận đã nhận tiền',exact=True).click();expect(row.get_by_text('Thành công',exact=True)).to_be_visible();expect(row.get_by_text('Reception Demo · Lễ tân',exact=True)).to_be_visible();expect(row.get_by_text('REF-023',exact=False)).to_be_visible();assert row.get_by_role('button',name='Xác nhận đã nhận tiền',exact=True).count()==0;print('PASS employee confirms from transactions, receipt and promo persisted',flush=True)
  assert not errors,errors;assert not native,native;browser.close()
 db.engine.dispose()
