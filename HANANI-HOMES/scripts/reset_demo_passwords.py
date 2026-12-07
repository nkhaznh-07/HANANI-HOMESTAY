"""Explicit, offline local reset of the recognized demo accounts only."""
import sys,sqlite3,datetime
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app.db import DB
from app.demo_credentials import master_secret,reset_demo_passwords,export_credentials,credential_path

if __name__=='__main__':
    db=DB();name=db.engine.url.database
    if not db.sqlite or not name or name==':memory:' or not Path(name).is_file():raise SystemExit('Cần cơ sở dữ liệu SQLite cục bộ đã tồn tại.')
    print('Dừng máy chủ trước khi đổi mật khẩu. Chỉ đổi tài khoản demo nhận diện được, không đổi khách hàng tự đăng ký.')
    if input('Nhập YES để sao lưu và đổi mật khẩu demo: ').strip()!='YES':raise SystemExit('Đã hủy.')
    source=Path(name).resolve();backup=source.parent/'backups'/('before-demo-password-reset-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.db');backup.parent.mkdir(exist_ok=True)
    with sqlite3.connect(source) as src,sqlite3.connect(backup) as dst:src.backup(dst)
    master=master_secret();changed=reset_demo_passwords(db,master)
    path,accounts=export_credentials(db,master)
    print(f'Đã đổi mật khẩu {len(changed)} tài khoản demo. Phiên đăng nhập cũ đã bị thu hồi.')
    print('Danh sách:',path);print('Bản sao database:',backup)
    print('Giữ kín file CSV và bản sao database. Không tải lên GitHub hoặc dùng ở production.')
    db.engine.dispose()
