"""Browser interaction against real FastAPI via TestClient, no network."""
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
  b=p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']);page=b.new_page(viewport={'width':1366,'height':768},color_scheme='light');page.set_default_timeout(5000);errors=[];native=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:(native.append(d.message),d.dismiss()))
  def local_fetch(path,opts):
   r=client.request(opts.get('method','GET'),path,headers=opts.get('headers',{}),content=opts.get('body'));return {'ok':r.is_success,'data':r.json()}
  page.expose_function('localFetch',local_fetch)
  static=Path(__file__).resolve().parents[1]/'app/static';html=(static/'index.html').read_text();css=(static/'style.css').read_text();js=(static/'app.js').read_text()
  html=html.replace('<link rel="stylesheet" href="/static/style.css?v=016">','<style>'+css+'</style>').replace('<script src="/static/app.js?v=016" defer></script>','');page.set_content(html)
  page.evaluate('''()=>{for(const key of ['localStorage','sessionStorage']){const store=new Map();Object.defineProperty(window,key,{configurable:true,value:{getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,String(v)),removeItem:k=>store.delete(k)}})}window.fetch=async(url,opts={})=>{const r=await localFetch(url,opts);return {ok:r.ok,json:async()=>r.data}}}''');page.add_script_tag(content=js)
  page.evaluate("location.hash='account'");page.locator('input[name=identifier]').fill('admin@hanani.test');page.locator('input[name=password]').fill(demo_password('Demo!123456','admin@hanani.test'));page.locator('form button[type=submit]').click();expect(page.locator('#toast-message')).to_have_text('Đăng nhập thành công.');page.evaluate("location.hash='manage'");expect(page.locator('table')).to_be_visible();page.get_by_role('button',name='Khách hàng',exact=True).click();expect(page.get_by_text('21 khách hàng trong phạm vi quản lý.',exact=False)).to_be_visible();assert page.get_by_role('cell',name='Demo',exact=True).count()==20;print('PASS login toast and twenty demo customers',flush=True)
  page.get_by_role('button',name='Cơ sở',exact=True).click();row=page.get_by_role('row').filter(has_text='HANANI Mountain Villa');expect(row).to_be_visible();row.get_by_role('button',name='Ngừng bán',exact=True).click();expect(page.locator('#confirm-dialog')).to_be_visible();page.locator('#confirm-cancel').click();expect(page.locator('#confirm-dialog')).to_be_hidden();expect(row.get_by_role('button',name='Ngừng bán',exact=True)).to_be_visible();print('PASS custom confirmation cancel',flush=True)
  row.get_by_role('button',name='Ngừng bán',exact=True).click();page.locator('#confirm-ok').click();expect(row.get_by_role('button',name='Mở bán lại',exact=True)).to_be_visible();expect(page.locator('#toast-message')).to_contain_text('Đã ngừng bán');page.locator('#toast-close').click();row.get_by_role('button',name='Mở bán lại',exact=True).click();expect(row.get_by_role('button',name='Ngừng bán',exact=True)).to_be_visible();print('PASS stop and reopen',flush=True)
  page.locator('#themebutton').click();page.locator('[data-theme-choice=dark]').click();row.get_by_role('button',name='Xóa',exact=True).click();expect(page.locator('#confirm-dialog')).to_be_visible();assert page.locator('#confirm-dialog').evaluate("e=>getComputedStyle(e).backgroundColor")!='rgb(255, 255, 255)';page.keyboard.press('Escape');expect(page.locator('#confirm-dialog')).to_be_hidden();row.get_by_role('button',name='Xóa',exact=True).click();page.locator('#confirm-ok').click();expect(row).to_have_count(0);expect(page.locator('#toast-message')).to_contain_text('Đã xóa');print('PASS dark confirmation, Escape and delete',flush=True)
  row=page.get_by_role('row').filter(has_text='HANANI Garden');row.get_by_role('button',name='Xóa',exact=True).click();page.locator('#confirm-ok').click();expect(page.locator('#flash')).to_have_class('web-toast toast-error');expect(page.locator('#toast-message')).to_contain_text('lịch sử');expect(row).to_be_visible();print('PASS history conflict shown in web popup',flush=True)
  assert not native,native;assert not errors,errors;print('PASS no native browser dialogs or JS errors',flush=True);b.close()
