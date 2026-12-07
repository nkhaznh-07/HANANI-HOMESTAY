"""Browser checks with real FastAPI TestClient; image network loading not tested."""
import os,sys,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from fastapi.testclient import TestClient
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app.demo_credentials import demo_password
from app.db import DB
from app.seed import seed
from app.main import create_app
from app.demo_data import add_demo
os.environ['SEED_PASSWORD']='Demo!123456';os.environ['DEMO_PAYMENTS']='1'
with tempfile.TemporaryDirectory() as tmp:
 db=DB('sqlite:///'+tmp+'/test.db');seed(db);add_demo(db,'QA-demo-123456')
 with TestClient(create_app(db,worker=False)) as client, sync_playwright() as p:
  b=p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']);page=b.new_page(viewport={'width':1366,'height':768},color_scheme='light');page.set_default_timeout(6000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  def local_fetch(path,opts):
   r=client.request(opts.get('method','GET'),path,headers=opts.get('headers',{}),content=opts.get('body'));return {'ok':r.is_success,'data':r.json()}
  page.expose_function('localFetch',local_fetch)
  static=Path(__file__).resolve().parents[1]/'app/static';html=(static/'index.html').read_text();css=(static/'style.css').read_text();js=(static/'app.js').read_text()
  html=html.replace('<link rel="stylesheet" href="/static/style.css?v=017">','<style>'+css+'</style>').replace('<script src="/static/app.js?v=017" defer></script>','');page.set_content(html)
  page.evaluate('''()=>{for(const key of ['localStorage','sessionStorage']){const store=new Map();Object.defineProperty(window,key,{configurable:true,value:{getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,String(v)),removeItem:k=>store.delete(k)}})}window.fetch=async(url,opts={})=>{const r=await localFetch(url,opts);return {ok:r.ok,json:async()=>r.data}}}''');page.add_script_tag(content=js)
  page.evaluate("location.hash='account'");page.locator('input[name=identifier]').fill('reception@hanani.test');page.locator('input[name=password]').fill(demo_password('Demo!123456','reception@hanani.test'));page.locator('form button[type=submit]').click();expect(page.locator('.province-chip')).to_have_text('Lễ tân · Hà Nội');expect(page.get_by_role('cell',name='Hà Nội',exact=True).first).to_be_visible();assert page.get_by_role('cell',name='Đà Lạt',exact=True).count()==0
  expect(page.locator('#nav').get_by_text('Khám phá',exact=True)).to_have_count(0)
  page.evaluate("location.hash='results'");expect(page.locator('#app h1')).to_have_text('Đặt phòng')
  page.locator('#nav').get_by_text('Vận hành',exact=True).click();expect(page.get_by_role('heading',name='Vận hành cơ sở')).to_be_visible();expect(page.locator('select[name=customer_id]')).to_be_visible();assert page.locator('select[name=room_id] option').count()>0;assert page.get_by_role('cell',name='Đà Lạt',exact=True).count()==0
  page.locator('#nav').get_by_text('Đăng xuất',exact=True).click();page.evaluate("location.hash='account'");page.locator('input[name=identifier]').fill('admin@hanani.test');page.locator('input[name=password]').fill(demo_password('Demo!123456','admin@hanani.test'));page.locator('form button[type=submit]').click();expect(page.get_by_role('heading',name='Đặt phòng')).to_be_visible();page.evaluate("location.hash='manage'");expect(page.get_by_role('button',name='Nhân viên',exact=True)).to_be_visible();page.get_by_role('button',name='Nhân viên',exact=True).click();row=page.get_by_role('row').filter(has_text='reception@hanani.test');expect(row).to_be_visible();row.get_by_role('button',name='Phân công',exact=True).click();expect(page.locator('#modal select[name=property_id]')).to_be_visible();assert all(x.startswith('Hà Nội ·') for x in page.locator('#modal select[name=property_id] option').all_text_contents());assert not errors,errors
  print('PASS: reception Hà Nội, no cross-province rows, restricted route, local walk-in selectors, admin assignment dropdown restricted; no JS errors.');b.close()
 db.engine.dispose()
