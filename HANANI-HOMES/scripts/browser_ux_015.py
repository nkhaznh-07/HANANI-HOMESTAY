"""Offline browser exercise with real FastAPI TestClient; storage simulated when HTTP blocked."""
import os,sys,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from fastapi.testclient import TestClient
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app.demo_credentials import demo_password
from app.db import DB
from app.seed import seed
from app.main import create_app
os.environ['SEED_PASSWORD']='Demo!123456';os.environ['DEMO_PAYMENTS']='1'
with tempfile.TemporaryDirectory() as tmp:
 db=DB('sqlite:///'+tmp+'/test.db');seed(db)
 with TestClient(create_app(db,worker=False)) as client, sync_playwright() as p:
  b=p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']);page=b.new_page(viewport={'width':1366,'height':768},color_scheme='light');page.set_default_timeout(5000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  def local_fetch(path,opts):
   r=client.request(opts.get('method','GET'),path,headers=opts.get('headers',{}),content=opts.get('body'));return {'ok':r.is_success,'data':r.json()}
  page.expose_function('localFetch',local_fetch)
  static=Path(__file__).resolve().parents[1]/'app/static';html=(static/'index.html').read_text();css=(static/'style.css').read_text();js=(static/'app.js').read_text()
  html=html.replace('<link rel="stylesheet" href="/static/style.css?v=015">','<style>'+css+'</style>').replace('<script src="/static/app.js?v=015" defer></script>','');page.set_content(html)
  page.evaluate('''()=>{for(const key of ['localStorage','sessionStorage']){const store=new Map();Object.defineProperty(window,key,{configurable:true,value:{getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,String(v)),removeItem:k=>store.delete(k)}})}window.fetch=async(url,opts={})=>{const r=await localFetch(url,opts);return {ok:r.ok,json:async()=>r.data}}}''');page.add_script_tag(content=js)
  expect(page.locator('#destinations-section')).to_be_visible();assert page.locator('#homestays-section').count()==0;print('PASS home without results',flush=True)
  for choice in ['dark','light','system']:
   page.locator('#themebutton').click();expect(page.locator('#themepanel')).to_be_visible();page.locator(f'[data-theme-choice={choice}]').click();expect(page.locator('#themepanel')).to_be_hidden();expect(page.locator('html')).to_have_attribute('data-theme','dark' if choice=='dark' else 'light')
  # Computed style contrast for menu and theme buttons, in both explicit modes.
  for theme in ('light','dark'):
   page.locator('#themebutton').click();page.locator('[data-theme-choice='+theme+']').click();page.locator('#drawerbutton').hover();expect(page.locator('#drawerpane')).to_be_visible();
   ratio=page.locator('.drawer-link').first.evaluate(r'''e=>{let l=c=>{let a=c.match(/\d+/g).slice(0,3).map(x=>{x=+x/255;return x<=.04045?x/12.92:((x+.055)/1.055)**2.4});return .2126*a[0]+.7152*a[1]+.0722*a[2]};let s=getComputedStyle(e),a=l(s.color),b=l(s.backgroundColor);return (Math.max(a,b)+.05)/(Math.min(a,b)+.05)}''');assert ratio>=4.5,ratio;print('PASS menu text contrast',theme,round(ratio,2),flush=True);page.locator('#drawerclose').click()
  page.locator('#themebutton').click();page.locator('[data-theme-choice=system]').click();page.emulate_media(color_scheme='dark');expect(page.locator('html')).to_have_attribute('data-theme','dark');page.emulate_media(color_scheme='light');expect(page.locator('html')).to_have_attribute('data-theme','light');print('PASS theme selection and system',flush=True)
  page.locator('#drawerbutton').hover();expect(page.locator('#drawerpane')).to_be_visible();page.locator('#drawerbutton').click();assert page.locator('#drawerlinks').get_by_text('Đăng nhập / Đăng ký',exact=True).count()==1;assert page.locator('#drawerpane').bounding_box()['y']>=0;page.locator('#drawerclose').click();expect(page.locator('#drawerpane')).to_be_hidden();print('PASS menu hover click close and size',flush=True)
  page.locator('select[name=city]').select_option('Hà Giang');page.locator('.search-submit').click();expect(page.locator('.results-head h1')).to_have_text('Homestay phù hợp');expect(page.locator('.offer-card').first).to_be_visible();assert page.locator('.hero,#destinations-section,#services-section').count()==0;assert page.locator('select[name=city]').input_value()=='Hà Giang';assert all(x=='Hà Giang' for x in page.locator('.offer-card .art-label').all_text_contents());print('PASS results navigation and city filter',flush=True)
  page.locator('select[name=city]').select_option('Hà Nội');page.locator('select[name=rental_type]').select_option('ENTIRE_HOME');page.locator('.search-submit').click();expect(page.locator('.offer-card .art-label').first).to_have_text('Hà Nội');assert page.locator('select[name=small_rooms]').is_disabled();print('PASS update filters on results',flush=True)
  page.locator('.offer-card').first.get_by_role('button',name='Xem & đặt').click();page.get_by_role('button',name='Đăng nhập để đặt').click();expect(page.locator('.account-tabs')).to_be_visible();page.locator('.account-tabs').get_by_role('button',name='Đăng ký').click();expect(page.locator('input[name=email]')).to_be_visible();page.locator('.account-tabs').get_by_role('button',name='Đăng nhập').click();page.locator('input[name=identifier]').fill('customer@hanani.test');page.locator('input[name=password]').fill(demo_password('Demo!123456','customer@hanani.test'));page.locator('form button[type=submit]').click();expect(page.locator('.results-head')).to_be_visible();expect(page.locator('.offer-card').first).to_be_visible();assert page.locator('select[name=city]').input_value()=='Hà Nội';print('PASS account tabs and return to results',flush=True)
  page.locator('.offer-card').first.get_by_role('button',name='Xem & đặt').click();page.get_by_role('button',name='Tính giá').click();page.get_by_role('button',name='Xác nhận giữ chỗ').click();expect(page.get_by_role('heading',name='Đặt phòng',exact=True)).to_be_visible();print('PASS quote and hold through backend',flush=True)
  page.set_viewport_size({'width':390,'height':844});page.locator('#drawerbutton').click();expect(page.locator('#drawerpane')).to_be_visible();assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert page.locator('#drawerpane').bounding_box()['y']>=0;print('PASS mobile width and menu height',flush=True)
  assert not errors,errors;print('PASS no JS errors; injected HTML, simulated storage, actual API, no image network',flush=True);b.close()
