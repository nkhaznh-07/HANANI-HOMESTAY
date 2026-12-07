"""Optional browser check against a freshly seeded demo server (requires Playwright + Chromium)."""
import os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app.demo_credentials import demo_password
from playwright.sync_api import sync_playwright,expect
url=os.getenv('APP_URL','http://127.0.0.1:8765'); password=os.environ['SEED_PASSWORD']
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or None,headless=True,args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1440,'height':900}); errors=[]; page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url); expect(page.get_by_text('Phòng khả dụng',exact=True)).to_be_visible(); expect(page.get_by_role('button',name='Chọn phòng').first).to_be_visible(); print('PASS public search')
    page.get_by_role('link',name='Đăng nhập').click(); page.locator('input[name=identifier]').fill('customer@hanani.test'); page.locator('input[name=password]').fill(demo_password(password,'customer@hanani.test')); page.get_by_role('button',name='Đăng nhập').click(); expect(page.get_by_role('link',name='Đặt phòng')).to_be_visible(); print('PASS customer login')
    page.get_by_role('button',name='Chọn phòng').first.click(); page.get_by_role('button',name='Tính giá').click(); expect(page.get_by_role('button',name='Xác nhận giữ phòng')).to_be_visible(); page.get_by_role('button',name='Xác nhận giữ phòng').click(); expect(page.get_by_role('button',name='Chi tiết').first).to_be_visible(); print('PASS quote and hold via UI')
    page.get_by_role('button',name='Chi tiết').first.click(); expect(page.get_by_role('heading',name='Hóa đơn dự kiến')).to_be_visible(); page.get_by_role('button',name='Tạo thanh toán').click(); expect(page.get_by_role('button',name='Xác nhận DEMO')).to_be_visible(); page.get_by_role('button',name='Xác nhận DEMO').click(); expect(page.locator('#modalbody').get_by_text('Thành công',exact=True)).to_be_visible(); print('PASS demo payment via UI')
    page.get_by_role('button',name='Đóng',exact=True).click(); page.get_by_role('button',name='Đăng xuất').click(); page.get_by_role('link',name='Đăng nhập').click(); page.locator('input[name=identifier]').fill('admin@hanani.test'); page.locator('input[name=password]').fill(demo_password(password,'admin@hanani.test')); page.get_by_role('button',name='Đăng nhập').click(); expect(page.get_by_role('link',name='Báo cáo')).to_be_visible(); page.get_by_role('link',name='Báo cáo').click(); expect(page.get_by_text('BC24',exact=True)).to_be_visible(); print('PASS admin report dashboard')
    assert not errors,errors
    if os.getenv('SCREENSHOT'):page.screenshot(path=os.environ['SCREENSHOT'],full_page=True)
    browser.close()
