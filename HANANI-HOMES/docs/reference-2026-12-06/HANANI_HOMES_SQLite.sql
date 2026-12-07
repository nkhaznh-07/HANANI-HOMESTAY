-- HANANI HOMES | SQLite 3.37+ | Tạo lược đồ trên cơ sở dữ liệu mới.
-- Bật foreign_keys trên mọi kết nối ứng dụng.
PRAGMA foreign_keys = ON;
BEGIN;

CREATE TABLE co_so (
 id INTEGER PRIMARY KEY, ma TEXT NOT NULL UNIQUE, ten TEXT NOT NULL,
 dia_chi TEXT NOT NULL, khu_vuc TEXT NOT NULL, mo_ta TEXT,
 email TEXT, dien_thoai TEXT,
 trang_thai TEXT NOT NULL DEFAULT 'NHAP'
   CHECK (trang_thai IN ('NHAP','HOAT_DONG','NGUNG')),
 cong_khai INTEGER NOT NULL DEFAULT 0 CHECK (cong_khai IN (0,1)),
 CHECK (cong_khai = 0 OR trang_thai = 'HOAT_DONG')
) STRICT;
CREATE TABLE tai_khoan (
 id INTEGER PRIMARY KEY, email TEXT COLLATE NOCASE UNIQUE, dien_thoai TEXT UNIQUE,
 mat_khau_bam TEXT NOT NULL, ho_ten TEXT NOT NULL, anh_dai_dien TEXT,
 trang_thai TEXT NOT NULL DEFAULT 'CHO_XAC_MINH'
   CHECK (trang_thai IN ('CHO_XAC_MINH','HOAT_DONG','KHOA')),
 tao_luc INTEGER NOT NULL DEFAULT (unixepoch()),
 CHECK (email IS NOT NULL OR dien_thoai IS NOT NULL)
) STRICT;
CREATE TABLE vai_tro (
 ma TEXT PRIMARY KEY, ten TEXT NOT NULL, pham_vi TEXT NOT NULL
   CHECK (pham_vi IN ('TOAN_CHUOI','CO_SO','CA_NHAN')),
 UNIQUE (ma, pham_vi)
) STRICT;
CREATE TABLE quyen (
 ma TEXT PRIMARY KEY, ten TEXT NOT NULL
) STRICT;
CREATE TABLE vai_tro_quyen (
 vai_tro_ma TEXT NOT NULL REFERENCES vai_tro(ma),
 quyen_ma TEXT NOT NULL REFERENCES quyen(ma),
 PRIMARY KEY (vai_tro_ma, quyen_ma)
) STRICT;
CREATE TABLE gan_vai_tro (
 tai_khoan_id INTEGER NOT NULL REFERENCES tai_khoan(id),
 vai_tro_ma TEXT NOT NULL, pham_vi TEXT NOT NULL DEFAULT 'TOAN_CHUOI',
 PRIMARY KEY (tai_khoan_id, vai_tro_ma),
 CHECK (pham_vi IN ('TOAN_CHUOI','CA_NHAN')),
 FOREIGN KEY (vai_tro_ma, pham_vi) REFERENCES vai_tro(ma, pham_vi)
) STRICT;
CREATE TABLE phan_cong_co_so (
 id INTEGER PRIMARY KEY, tai_khoan_id INTEGER NOT NULL REFERENCES tai_khoan(id),
 co_so_id INTEGER NOT NULL REFERENCES co_so(id),
 vai_tro_ma TEXT NOT NULL, pham_vi TEXT NOT NULL DEFAULT 'CO_SO' CHECK (pham_vi = 'CO_SO'),
 bat_dau INTEGER NOT NULL DEFAULT (unixepoch()), ket_thuc INTEGER,
 CHECK (ket_thuc IS NULL OR ket_thuc > bat_dau),
 UNIQUE (id, co_so_id),
 FOREIGN KEY (vai_tro_ma, pham_vi) REFERENCES vai_tro(ma, pham_vi)
) STRICT;
CREATE UNIQUE INDEX uq_phan_cong_dang_mo
 ON phan_cong_co_so(tai_khoan_id, co_so_id, vai_tro_ma) WHERE ket_thuc IS NULL;
CREATE TABLE khach_hang (
 id INTEGER PRIMARY KEY, tai_khoan_id INTEGER UNIQUE REFERENCES tai_khoan(id),
 ho_ten TEXT NOT NULL, email_lien_he TEXT, dien_thoai_lien_he TEXT,
 tao_luc INTEGER NOT NULL DEFAULT (unixepoch())
) STRICT;
CREATE TABLE ma_xac_thuc (
 id INTEGER PRIMARY KEY, tai_khoan_id INTEGER NOT NULL REFERENCES tai_khoan(id),
 muc_dich TEXT NOT NULL CHECK (muc_dich IN ('DANG_KY','DAT_LAI_MAT_KHAU')),
 kenh TEXT NOT NULL CHECK (kenh IN ('EMAIL','SMS')),
 ma_bam TEXT NOT NULL, het_han INTEGER NOT NULL, dung_luc INTEGER,
 so_lan_thu INTEGER NOT NULL DEFAULT 0 CHECK (so_lan_thu >= 0)
) STRICT;
CREATE TABLE chinh_sach (
 id INTEGER PRIMARY KEY, co_so_id INTEGER REFERENCES co_so(id),
 loai TEXT NOT NULL CHECK (loai IN ('DAT_PHONG','THANH_TOAN','HUY_PHONG','LUU_TRU')),
 noi_dung TEXT NOT NULL, hieu_luc_tu INTEGER NOT NULL,
 hieu_luc_den INTEGER, CHECK (hieu_luc_den IS NULL OR hieu_luc_den > hieu_luc_tu)
) STRICT;
CREATE TABLE loai_phong (
 id INTEGER PRIMARY KEY, co_so_id INTEGER NOT NULL REFERENCES co_so(id),
 ten TEXT NOT NULL, mo_ta TEXT, dien_tich_m2 REAL CHECK (dien_tich_m2 > 0),
 so_giuong INTEGER CHECK (so_giuong > 0), gia_co_ban INTEGER NOT NULL CHECK (gia_co_ban >= 0),
 UNIQUE (co_so_id, ten), UNIQUE (id, co_so_id)
) STRICT;
CREATE TABLE phong (
 id INTEGER PRIMARY KEY, co_so_id INTEGER NOT NULL REFERENCES co_so(id),
 loai_phong_id INTEGER NOT NULL, ma TEXT NOT NULL,
 suc_chua INTEGER NOT NULL CHECK (suc_chua > 0),
 dang_khai_thac INTEGER NOT NULL DEFAULT 1 CHECK (dang_khai_thac IN (0,1)),
 tinh_trang TEXT NOT NULL DEFAULT 'SAN_SANG'
   CHECK (tinh_trang IN ('SAN_SANG','DANG_SU_DUNG','DON_DEP','BAO_TRI')),
 UNIQUE (co_so_id, ma), UNIQUE (id, co_so_id),
 FOREIGN KEY (loai_phong_id, co_so_id) REFERENCES loai_phong(id, co_so_id)
) STRICT;
CREATE TABLE tien_nghi (
 id INTEGER PRIMARY KEY, ten TEXT NOT NULL UNIQUE, mo_ta TEXT
) STRICT;
CREATE TABLE tien_nghi_co_so (
 co_so_id INTEGER NOT NULL REFERENCES co_so(id), tien_nghi_id INTEGER NOT NULL REFERENCES tien_nghi(id),
 PRIMARY KEY (co_so_id, tien_nghi_id)
) STRICT;
CREATE TABLE tien_nghi_phong (
 phong_id INTEGER NOT NULL REFERENCES phong(id), tien_nghi_id INTEGER NOT NULL REFERENCES tien_nghi(id),
 PRIMARY KEY (phong_id, tien_nghi_id)
) STRICT;
CREATE TABLE hinh_anh_co_so (
 id INTEGER PRIMARY KEY, co_so_id INTEGER NOT NULL REFERENCES co_so(id),
 duong_dan TEXT NOT NULL, thu_tu INTEGER NOT NULL DEFAULT 0
) STRICT;
CREATE TABLE hinh_anh_phong (
 id INTEGER PRIMARY KEY, phong_id INTEGER NOT NULL REFERENCES phong(id),
 duong_dan TEXT NOT NULL, thu_tu INTEGER NOT NULL DEFAULT 0
) STRICT;
CREATE TABLE quy_tac_gia (
 id INTEGER PRIMARY KEY, co_so_id INTEGER NOT NULL REFERENCES co_so(id),
 loai_phong_id INTEGER, phong_id INTEGER, tu_ngay TEXT NOT NULL, den_ngay TEXT NOT NULL,
 mat_na_thu INTEGER NOT NULL DEFAULT 127 CHECK (mat_na_thu BETWEEN 1 AND 127),
 do_uu_tien INTEGER NOT NULL DEFAULT 0, gia_dem INTEGER NOT NULL CHECK (gia_dem >= 0),
 CHECK ((loai_phong_id IS NULL) <> (phong_id IS NULL)),
 CHECK (length(tu_ngay) = 10 AND date(tu_ngay, '+0 days') IS tu_ngay
    AND length(den_ngay) = 10 AND date(den_ngay, '+0 days') IS den_ngay AND tu_ngay < den_ngay),
 FOREIGN KEY (loai_phong_id, co_so_id) REFERENCES loai_phong(id, co_so_id),
 FOREIGN KEY (phong_id, co_so_id) REFERENCES phong(id, co_so_id)
) STRICT;
CREATE TABLE hang_thanh_vien (
 id INTEGER PRIMARY KEY, ten TEXT NOT NULL UNIQUE, so_dem_toi_thieu INTEGER NOT NULL UNIQUE CHECK (so_dem_toi_thieu >= 0)
) STRICT;
CREATE TABLE khuyen_mai (
 id INTEGER PRIMARY KEY, ten TEXT NOT NULL,
 loai TEXT NOT NULL CHECK (loai IN ('THUONG','THANH_VIEN','FLASH_SALE')),
 hang_id INTEGER REFERENCES hang_thanh_vien(id),
 co_so_id INTEGER REFERENCES co_so(id),
 bat_dau INTEGER NOT NULL, ket_thuc INTEGER NOT NULL,
 gia_tri_don_toi_thieu INTEGER NOT NULL DEFAULT 0 CHECK (gia_tri_don_toi_thieu >= 0),
 kieu_giam TEXT NOT NULL CHECK (kieu_giam IN ('SO_TIEN','PHAN_TRAM')),
 gia_tri_giam INTEGER NOT NULL CHECK (gia_tri_giam > 0),
 giam_toi_da INTEGER CHECK (giam_toi_da >= 0),
 hoat_dong INTEGER NOT NULL DEFAULT 1 CHECK (hoat_dong IN (0,1)),
 CHECK (bat_dau < ket_thuc),
 CHECK (kieu_giam <> 'PHAN_TRAM' OR gia_tri_giam <= 100),
 CHECK (loai <> 'THANH_VIEN' OR hang_id IS NOT NULL)
) STRICT;
CREATE TABLE ma_giam_gia (
 id INTEGER PRIMARY KEY, khuyen_mai_id INTEGER NOT NULL REFERENCES khuyen_mai(id),
 ma TEXT NOT NULL COLLATE NOCASE UNIQUE,
 gioi_han_tong INTEGER CHECK (gioi_han_tong > 0),
 gioi_han_moi_khach INTEGER CHECK (gioi_han_moi_khach > 0),
 hoat_dong INTEGER NOT NULL DEFAULT 1 CHECK (hoat_dong IN (0,1)),
 UNIQUE (id, khuyen_mai_id)
) STRICT;
CREATE TABLE don_dat_phong (
 id INTEGER PRIMARY KEY, ma TEXT NOT NULL UNIQUE, co_so_id INTEGER NOT NULL REFERENCES co_so(id),
 khach_id INTEGER NOT NULL REFERENCES khach_hang(id), chinh_sach_huy_id INTEGER REFERENCES chinh_sach(id),
 kenh TEXT NOT NULL CHECK (kenh IN ('TRUC_TUYEN','TAI_QUAY')),
 trang_thai TEXT NOT NULL DEFAULT 'CHO_THANH_TOAN'
   CHECK (trang_thai IN ('CHO_THANH_TOAN','DA_THANH_TOAN','DA_XAC_NHAN','DANG_LUU_TRU','HOAN_THANH','DA_HUY','KHONG_DEN')),
 tao_luc INTEGER NOT NULL DEFAULT (unixepoch()),
 tong_du_kien INTEGER NOT NULL DEFAULT 0 CHECK (tong_du_kien >= 0),
 phu_thu_du_kien INTEGER NOT NULL DEFAULT 0 CHECK (phu_thu_du_kien >= 0),
 thue_phi_du_kien INTEGER NOT NULL DEFAULT 0 CHECK (thue_phi_du_kien >= 0),
 CHECK (kenh <> 'TRUC_TUYEN' OR chinh_sach_huy_id IS NOT NULL),
 UNIQUE (id, co_so_id), UNIQUE (id, khach_id, co_so_id)
) STRICT;
CREATE TABLE lich_phong (
 id INTEGER PRIMARY KEY, co_so_id INTEGER NOT NULL, phong_id INTEGER NOT NULL, don_id INTEGER,
 loai TEXT NOT NULL CHECK (loai IN ('DAT_PHONG','BAO_TRI')),
 tu_ngay TEXT NOT NULL, den_ngay TEXT NOT NULL, so_khach INTEGER,
 trang_thai TEXT NOT NULL CHECK (trang_thai IN ('GIU_TAM','XAC_NHAN','KET_THUC','GIAI_PHONG')),
 het_han_giu INTEGER, ghi_chu TEXT,
 CHECK (length(tu_ngay) = 10 AND date(tu_ngay, '+0 days') IS tu_ngay
    AND length(den_ngay) = 10 AND date(den_ngay, '+0 days') IS den_ngay AND tu_ngay < den_ngay),
 CHECK ((loai = 'DAT_PHONG' AND don_id IS NOT NULL AND so_khach IS NOT NULL AND so_khach > 0)
     OR (loai = 'BAO_TRI' AND don_id IS NULL AND so_khach IS NULL AND trang_thai <> 'GIU_TAM')),
 CHECK ((trang_thai = 'GIU_TAM') = (het_han_giu IS NOT NULL)),
 FOREIGN KEY (phong_id, co_so_id) REFERENCES phong(id, co_so_id),
 FOREIGN KEY (don_id, co_so_id) REFERENCES don_dat_phong(id, co_so_id),
 UNIQUE (id, co_so_id, don_id)
) STRICT;
CREATE INDEX ix_lich_phong_khoang ON lich_phong(phong_id, tu_ngay, den_ngay);
CREATE INDEX ix_lich_don ON lich_phong(don_id);
CREATE INDEX ix_lich_giu ON lich_phong(het_han_giu) WHERE trang_thai = 'GIU_TAM';
CREATE TABLE gia_dem_da_chot (
 lich_id INTEGER NOT NULL REFERENCES lich_phong(id), ngay TEXT NOT NULL,
 don_gia INTEGER NOT NULL CHECK (don_gia >= 0),
 PRIMARY KEY (lich_id, ngay)
) STRICT;
CREATE TABLE ap_dung_khuyen_mai (
 don_id INTEGER PRIMARY KEY REFERENCES don_dat_phong(id),
 khuyen_mai_id INTEGER NOT NULL REFERENCES khuyen_mai(id), ma_giam_id INTEGER,
 so_tien_giam INTEGER NOT NULL CHECK (so_tien_giam >= 0),
 trang_thai TEXT NOT NULL CHECK (trang_thai IN ('GIU','DA_DUNG','GIAI_PHONG')),
 FOREIGN KEY (ma_giam_id, khuyen_mai_id) REFERENCES ma_giam_gia(id, khuyen_mai_id)
) STRICT;
CREATE TABLE yeu_cau_dat_phong (
 id INTEGER PRIMARY KEY, don_id INTEGER NOT NULL REFERENCES don_dat_phong(id),
 loai TEXT NOT NULL CHECK (loai IN ('DOI','HUY')), noi_dung TEXT NOT NULL,
 trang_thai TEXT NOT NULL DEFAULT 'CHO' CHECK (trang_thai IN ('CHO','DA_DUYET','TU_CHOI')),
 tao_luc INTEGER NOT NULL DEFAULT (unixepoch()),
 xu_ly_luc INTEGER, xu_ly_boi INTEGER REFERENCES tai_khoan(id), ly_do_xu_ly TEXT,
 CHECK ((trang_thai = 'CHO' AND xu_ly_luc IS NULL AND xu_ly_boi IS NULL)
     OR (trang_thai <> 'CHO' AND xu_ly_luc IS NOT NULL AND xu_ly_boi IS NOT NULL))
) STRICT;

CREATE TABLE giao_dich (
 id INTEGER PRIMARY KEY, don_id INTEGER NOT NULL REFERENCES don_dat_phong(id),
 ma_noi_bo TEXT NOT NULL UNIQUE, ma_doi_tac TEXT,
 phuong_thuc TEXT NOT NULL CHECK (phuong_thuc IN ('VNPAY','MOMO','CHUYEN_KHOAN','TIEN_MAT')),
 so_tien INTEGER NOT NULL CHECK (so_tien > 0),
 trang_thai TEXT NOT NULL DEFAULT 'CHO'
   CHECK (trang_thai IN ('CHO','THANH_CONG','THAT_BAI')),
 tao_luc INTEGER NOT NULL DEFAULT (unixepoch()), ket_qua_luc INTEGER,
 UNIQUE (phuong_thuc, ma_doi_tac),
 CHECK ((trang_thai = 'CHO') = (ket_qua_luc IS NULL))
) STRICT;
CREATE INDEX ix_giao_dich_don ON giao_dich(don_id);
CREATE TABLE hoan_tien (
 id INTEGER PRIMARY KEY, giao_dich_id INTEGER NOT NULL REFERENCES giao_dich(id),
 ma_noi_bo TEXT NOT NULL UNIQUE, ma_doi_tac TEXT,
 so_tien INTEGER NOT NULL CHECK (so_tien > 0), ly_do TEXT NOT NULL,
 trang_thai TEXT NOT NULL DEFAULT 'CHO_DUYET'
   CHECK (trang_thai IN ('CHO_DUYET','DANG_XU_LY','DA_HOAN','TU_CHOI','THAT_BAI')),
 nguoi_duyet INTEGER REFERENCES tai_khoan(id),
 tao_luc INTEGER NOT NULL DEFAULT (unixepoch()), ket_qua_luc INTEGER,
 CHECK (trang_thai NOT IN ('DANG_XU_LY','DA_HOAN','TU_CHOI','THAT_BAI') OR nguoi_duyet IS NOT NULL),
 CHECK ((trang_thai IN ('DA_HOAN','TU_CHOI','THAT_BAI')) = (ket_qua_luc IS NOT NULL))
) STRICT;
CREATE INDEX ix_hoan_tien_giao_dich ON hoan_tien(giao_dich_id);

CREATE TABLE luu_tru (
 id INTEGER PRIMARY KEY, co_so_id INTEGER NOT NULL, don_id INTEGER NOT NULL,
 lich_id INTEGER NOT NULL UNIQUE, nhan_luc INTEGER NOT NULL, tra_luc INTEGER,
 nhan_boi INTEGER NOT NULL, tra_boi INTEGER,
 UNIQUE (id, co_so_id), UNIQUE (id, don_id),
 CHECK (tra_luc IS NULL OR tra_luc >= nhan_luc),
 CHECK ((tra_luc IS NULL) = (tra_boi IS NULL)),
 FOREIGN KEY (lich_id, co_so_id, don_id) REFERENCES lich_phong(id, co_so_id, don_id),
 FOREIGN KEY (nhan_boi, co_so_id) REFERENCES phan_cong_co_so(id, co_so_id),
 FOREIGN KEY (tra_boi, co_so_id) REFERENCES phan_cong_co_so(id, co_so_id)
) STRICT;
CREATE TABLE loai_dich_vu (
 id INTEGER PRIMARY KEY, ten TEXT NOT NULL UNIQUE
) STRICT;
CREATE TABLE dich_vu (
 id INTEGER PRIMARY KEY, co_so_id INTEGER NOT NULL REFERENCES co_so(id),
 loai_id INTEGER REFERENCES loai_dich_vu(id), ten TEXT NOT NULL, mo_ta TEXT, anh TEXT,
 don_vi_tinh TEXT NOT NULL, don_gia INTEGER NOT NULL CHECK (don_gia >= 0),
 hoat_dong INTEGER NOT NULL DEFAULT 1 CHECK (hoat_dong IN (0,1)),
 UNIQUE (co_so_id, ten), UNIQUE (id, co_so_id)
) STRICT;
CREATE TABLE su_dung_dich_vu (
 id INTEGER PRIMARY KEY, co_so_id INTEGER NOT NULL, luu_tru_id INTEGER NOT NULL, dich_vu_id INTEGER NOT NULL,
 so_luong INTEGER NOT NULL CHECK (so_luong > 0), don_gia INTEGER NOT NULL CHECK (don_gia >= 0),
 ten_dich_vu TEXT NOT NULL, thoi_diem INTEGER NOT NULL DEFAULT (unixepoch()),
 ghi_nhan_boi INTEGER NOT NULL, trang_thai TEXT NOT NULL DEFAULT 'HOAN_THANH'
   CHECK (trang_thai IN ('YEU_CAU','XAC_NHAN','HOAN_THANH','HUY')),
 FOREIGN KEY (luu_tru_id, co_so_id) REFERENCES luu_tru(id, co_so_id),
 FOREIGN KEY (dich_vu_id, co_so_id) REFERENCES dich_vu(id, co_so_id),
 FOREIGN KEY (ghi_nhan_boi, co_so_id) REFERENCES phan_cong_co_so(id, co_so_id)
) STRICT;
CREATE TABLE phu_thu (
 id INTEGER PRIMARY KEY, co_so_id INTEGER NOT NULL, luu_tru_id INTEGER NOT NULL,
 noi_dung TEXT NOT NULL, so_tien INTEGER NOT NULL CHECK (so_tien >= 0),
 ghi_nhan_boi INTEGER NOT NULL, tao_luc INTEGER NOT NULL DEFAULT (unixepoch()),
 FOREIGN KEY (luu_tru_id, co_so_id) REFERENCES luu_tru(id, co_so_id),
 FOREIGN KEY (ghi_nhan_boi, co_so_id) REFERENCES phan_cong_co_so(id, co_so_id)
) STRICT;
CREATE TABLE hoa_don (
 id INTEGER PRIMARY KEY, don_id INTEGER NOT NULL UNIQUE REFERENCES don_dat_phong(id),
 ma TEXT NOT NULL UNIQUE, loai TEXT NOT NULL DEFAULT 'TONG_KET' CHECK (loai = 'TONG_KET'),
 trang_thai TEXT NOT NULL DEFAULT 'NHAP' CHECK (trang_thai IN ('NHAP','DA_PHAT_HANH')),
 phat_hanh_luc INTEGER,
 CHECK ((trang_thai = 'DA_PHAT_HANH') = (phat_hanh_luc IS NOT NULL))
) STRICT;
CREATE TABLE dong_hoa_don (
 id INTEGER PRIMARY KEY, hoa_don_id INTEGER NOT NULL REFERENCES hoa_don(id),
 loai TEXT NOT NULL CHECK (loai IN ('PHONG','DICH_VU','PHU_THU','THUE_PHI','GIAM_GIA')),
 noi_dung TEXT NOT NULL, so_luong INTEGER NOT NULL CHECK (so_luong > 0),
 don_gia INTEGER NOT NULL CHECK (don_gia >= 0),
 thanh_tien INTEGER GENERATED ALWAYS AS
   (CASE WHEN loai = 'GIAM_GIA' THEN -1 ELSE 1 END * so_luong * don_gia) STORED
) STRICT;
CREATE TABLE don_dep (
 id INTEGER PRIMARY KEY, co_so_id INTEGER NOT NULL, phong_id INTEGER NOT NULL, luu_tru_id INTEGER UNIQUE,
 phu_trach INTEGER, tao_luc INTEGER NOT NULL DEFAULT (unixepoch()), xong_luc INTEGER,
 trang_thai TEXT NOT NULL CHECK (trang_thai IN ('CHO','DANG_LAM','DA_XONG','HUY')),
 FOREIGN KEY (phong_id, co_so_id) REFERENCES phong(id, co_so_id),
 FOREIGN KEY (luu_tru_id, co_so_id) REFERENCES luu_tru(id, co_so_id),
 FOREIGN KEY (phu_trach, co_so_id) REFERENCES phan_cong_co_so(id, co_so_id),
 CHECK ((trang_thai = 'DA_XONG') = (xong_luc IS NOT NULL))
) STRICT;
CREATE TABLE ca_lam (
 id INTEGER PRIMARY KEY, co_so_id INTEGER NOT NULL, phan_cong_id INTEGER NOT NULL,
 bat_dau INTEGER NOT NULL, ket_thuc INTEGER NOT NULL, noi_dung_ban_giao TEXT, ban_giao_luc INTEGER,
 CHECK (bat_dau < ket_thuc),
 UNIQUE (id, co_so_id),
 FOREIGN KEY (phan_cong_id, co_so_id) REFERENCES phan_cong_co_so(id, co_so_id)
) STRICT;
CREATE TABLE cong_viec (
 id INTEGER PRIMARY KEY, co_so_id INTEGER NOT NULL, phan_cong_id INTEGER NOT NULL, ca_id INTEGER,
 tieu_de TEXT NOT NULL, noi_dung TEXT, han_xu_ly INTEGER,
 trang_thai TEXT NOT NULL CHECK (trang_thai IN ('CHO','DANG_LAM','DA_XONG','HUY')),
 FOREIGN KEY (phan_cong_id, co_so_id) REFERENCES phan_cong_co_so(id, co_so_id),
 FOREIGN KEY (ca_id, co_so_id) REFERENCES ca_lam(id, co_so_id)
) STRICT;
CREATE TABLE chi_phi (
 id INTEGER PRIMARY KEY, co_so_id INTEGER NOT NULL REFERENCES co_so(id),
 loai TEXT NOT NULL, noi_dung TEXT, so_tien INTEGER NOT NULL CHECK (so_tien > 0),
 ghi_nhan_luc INTEGER NOT NULL, ghi_nhan_boi INTEGER NOT NULL,
 FOREIGN KEY (ghi_nhan_boi, co_so_id) REFERENCES phan_cong_co_so(id, co_so_id)
) STRICT;

CREATE TABLE hoi_thoai (
 id INTEGER PRIMARY KEY, co_so_id INTEGER NOT NULL REFERENCES co_so(id),
 khach_id INTEGER NOT NULL REFERENCES khach_hang(id), don_id INTEGER,
 tao_luc INTEGER NOT NULL DEFAULT (unixepoch()),
 FOREIGN KEY (don_id, khach_id, co_so_id) REFERENCES don_dat_phong(id, khach_id, co_so_id)
) STRICT;
CREATE TABLE tin_nhan (
 id INTEGER PRIMARY KEY, hoi_thoai_id INTEGER NOT NULL REFERENCES hoi_thoai(id),
 nguoi_gui INTEGER NOT NULL REFERENCES tai_khoan(id), noi_dung TEXT NOT NULL,
 gui_luc INTEGER NOT NULL DEFAULT (unixepoch()), doc_luc INTEGER
) STRICT;
CREATE TABLE khieu_nai (
 id INTEGER PRIMARY KEY, co_so_id INTEGER NOT NULL REFERENCES co_so(id),
 khach_id INTEGER NOT NULL REFERENCES khach_hang(id), don_id INTEGER,
 nguoi_tiep_nhan INTEGER REFERENCES tai_khoan(id), nguoi_xu_ly INTEGER REFERENCES tai_khoan(id),
 noi_dung TEXT NOT NULL, phan_hoi TEXT, tao_luc INTEGER NOT NULL DEFAULT (unixepoch()),
 cap_xu_ly TEXT NOT NULL CHECK (cap_xu_ly IN ('CO_SO','TOAN_CHUOI')),
 trang_thai TEXT NOT NULL CHECK (trang_thai IN ('MOI','DANG_XU_LY','DA_GIAI_QUYET')),
 FOREIGN KEY (don_id, khach_id, co_so_id) REFERENCES don_dat_phong(id, khach_id, co_so_id)
) STRICT;
CREATE TABLE danh_gia (
 id INTEGER PRIMARY KEY, co_so_id INTEGER NOT NULL, khach_id INTEGER NOT NULL, don_id INTEGER NOT NULL UNIQUE,
 diem INTEGER NOT NULL CHECK (diem BETWEEN 1 AND 5), nhan_xet TEXT,
 trang_thai TEXT NOT NULL DEFAULT 'CONG_KHAI' CHECK (trang_thai IN ('CHO_DUYET','CONG_KHAI','AN')),
 tao_luc INTEGER NOT NULL DEFAULT (unixepoch()),
 UNIQUE (id, co_so_id),
 FOREIGN KEY (don_id, khach_id, co_so_id) REFERENCES don_dat_phong(id, khach_id, co_so_id)
) STRICT;
CREATE TABLE anh_danh_gia (
 id INTEGER PRIMARY KEY, danh_gia_id INTEGER NOT NULL REFERENCES danh_gia(id), duong_dan TEXT NOT NULL
) STRICT;
CREATE TABLE phan_hoi_danh_gia (
 id INTEGER PRIMARY KEY, danh_gia_id INTEGER NOT NULL, co_so_id INTEGER NOT NULL, phan_cong_id INTEGER NOT NULL,
 noi_dung TEXT NOT NULL, tao_luc INTEGER NOT NULL DEFAULT (unixepoch()),
 FOREIGN KEY (danh_gia_id, co_so_id) REFERENCES danh_gia(id, co_so_id),
 FOREIGN KEY (phan_cong_id, co_so_id) REFERENCES phan_cong_co_so(id, co_so_id)
) STRICT;
CREATE TABLE thong_bao (
 id INTEGER PRIMARY KEY, tai_khoan_id INTEGER REFERENCES tai_khoan(id),
 don_id INTEGER REFERENCES don_dat_phong(id),
 kenh TEXT NOT NULL CHECK (kenh IN ('EMAIL','SMS','TRONG_UNG_DUNG')),
 dich_nhan TEXT, tieu_de TEXT NOT NULL, noi_dung TEXT NOT NULL,
 trang_thai TEXT NOT NULL DEFAULT 'CHO' CHECK (trang_thai IN ('CHO','DA_GUI','LOI')),
 tao_luc INTEGER NOT NULL DEFAULT (unixepoch()), gui_luc INTEGER, doc_luc INTEGER,
 CHECK (tai_khoan_id IS NOT NULL OR dich_nhan IS NOT NULL)
) STRICT;
CREATE TABLE nhat_ky (
 id INTEGER PRIMARY KEY, co_so_id INTEGER REFERENCES co_so(id),
 tai_khoan_id INTEGER REFERENCES tai_khoan(id), hanh_dong TEXT NOT NULL,
 loai_doi_tuong TEXT NOT NULL, doi_tuong_id INTEGER,
 du_lieu TEXT, tao_luc INTEGER NOT NULL DEFAULT (unixepoch())
) STRICT;
CREATE TABLE lan_sao_luu (
 id INTEGER PRIMARY KEY, bat_dau INTEGER NOT NULL, ket_thuc INTEGER,
 trang_thai TEXT NOT NULL CHECK (trang_thai IN ('DANG_CHAY','THANH_CONG','THAT_BAI')),
 tham_chieu_ban_sao TEXT, chi_tiet TEXT, CHECK (ket_thuc IS NULL OR ket_thuc >= bat_dau)
) STRICT;

INSERT INTO vai_tro(ma, ten, pham_vi) VALUES
 ('ADMIN','Quản trị toàn chuỗi','TOAN_CHUOI'), ('QUAN_LY','Quản lý cơ sở','CO_SO'),
 ('LE_TAN','Lễ tân','CO_SO'), ('KHACH','Khách hàng','CA_NHAN');
CREATE INDEX ix_dat_phong_co_so ON don_dat_phong(co_so_id, trang_thai, tao_luc);
CREATE INDEX ix_dat_phong_khach ON don_dat_phong(khach_id, tao_luc);
CREATE INDEX ix_chi_phi_co_so ON chi_phi(co_so_id, ghi_nhan_luc);
CREATE INDEX ix_nhat_ky_co_so ON nhat_ky(co_so_id, tao_luc);


CREATE TRIGGER kiem_tra_lich_insert BEFORE INSERT ON lich_phong
BEGIN

 SELECT CASE WHEN NEW.trang_thai = 'GIU_TAM' AND NEW.het_han_giu <= unixepoch()
  THEN RAISE(ABORT, 'Thời hạn giữ phòng phải ở tương lai') END;
 SELECT CASE WHEN NEW.loai = 'DAT_PHONG' AND NEW.trang_thai IN ('GIU_TAM','XAC_NHAN')
 AND NOT EXISTS (
  SELECT 1 FROM phong p JOIN co_so c ON c.id = p.co_so_id
  WHERE p.id = NEW.phong_id AND p.dang_khai_thac = 1
    AND c.trang_thai = 'HOAT_DONG' AND p.suc_chua >= NEW.so_khach
    AND (p.tinh_trang <> 'BAO_TRI' OR EXISTS (
        SELECT 1 FROM lich_phong bt WHERE bt.phong_id = p.id AND bt.loai = 'BAO_TRI'
          AND bt.trang_thai = 'XAC_NHAN' AND bt.tu_ngay <= date('now','+7 hours')
          AND bt.den_ngay > date('now','+7 hours')
    ))
 ) THEN RAISE(ABORT, 'Phòng ngừng khai thác hoặc vượt sức chứa') END;
 SELECT CASE WHEN NEW.trang_thai <> 'GIAI_PHONG' AND EXISTS (
  SELECT 1 FROM lich_phong l WHERE l.phong_id = NEW.phong_id 
    AND l.tu_ngay < NEW.den_ngay AND NEW.tu_ngay < l.den_ngay
    AND (l.trang_thai IN ('XAC_NHAN','KET_THUC') OR
         (l.trang_thai = 'GIU_TAM' AND l.het_han_giu > unixepoch()))
 ) THEN RAISE(ABORT, 'Trùng lịch đặt phòng hoặc bảo trì') END;
END;

CREATE TRIGGER kiem_tra_hoan_tien_insert BEFORE INSERT ON hoan_tien
WHEN NEW.trang_thai IN ('CHO_DUYET','DANG_XU_LY','DA_HOAN')
BEGIN
 SELECT CASE WHEN NOT EXISTS (
  SELECT 1 FROM giao_dich g WHERE g.id = NEW.giao_dich_id AND g.trang_thai = 'THANH_CONG'
    AND NEW.so_tien + coalesce((
       SELECT sum(h.so_tien) FROM hoan_tien h
        WHERE h.giao_dich_id = g.id 
          AND h.trang_thai IN ('CHO_DUYET','DANG_XU_LY','DA_HOAN')
    ), 0) <= g.so_tien
 ) THEN RAISE(ABORT, 'Giao dịch chưa thành công hoặc vượt số tiền có thể hoàn') END;
END;
CREATE TRIGGER kiem_tra_danh_gia_insert BEFORE INSERT ON danh_gia
BEGIN
 SELECT CASE WHEN NOT EXISTS (
  SELECT 1 FROM don_dat_phong d JOIN luu_tru l ON l.don_id = d.id
  WHERE d.id = NEW.don_id AND d.khach_id = NEW.khach_id AND d.co_so_id = NEW.co_so_id
    AND d.trang_thai = 'HOAN_THANH' AND l.tra_luc IS NOT NULL
 ) THEN RAISE(ABORT, 'Chỉ khách đã trả phòng hợp lệ mới được đánh giá') END;
END;
CREATE TRIGGER kiem_tra_gia_dem_insert BEFORE INSERT ON gia_dem_da_chot
BEGIN
 SELECT CASE WHEN NOT EXISTS (
  SELECT 1 FROM lich_phong l WHERE l.id = NEW.lich_id AND l.loai = 'DAT_PHONG'
   AND NEW.ngay >= l.tu_ngay AND NEW.ngay < l.den_ngay
   AND date(NEW.ngay, '+0 days') IS NEW.ngay AND length(NEW.ngay) = 10
 ) THEN RAISE(ABORT, 'Ngày chốt giá ngoài khoảng lưu trú') END;
END;

CREATE TRIGGER kiem_tra_lich_update BEFORE UPDATE ON lich_phong
BEGIN

 SELECT CASE WHEN OLD.trang_thai = 'GIU_TAM' AND OLD.het_han_giu <= unixepoch()
   AND NEW.trang_thai NOT IN ('GIAI_PHONG')
  THEN RAISE(ABORT, 'Giữ phòng đã hết hạn') END;
 SELECT CASE WHEN NEW.trang_thai = 'GIU_TAM' AND NEW.het_han_giu <= unixepoch()
  THEN RAISE(ABORT, 'Thời hạn giữ phòng phải ở tương lai') END;
 SELECT CASE WHEN NEW.loai = 'DAT_PHONG' AND NEW.trang_thai IN ('GIU_TAM','XAC_NHAN')
 AND NOT EXISTS (
  SELECT 1 FROM phong p JOIN co_so c ON c.id = p.co_so_id
  WHERE p.id = NEW.phong_id AND p.dang_khai_thac = 1
    AND c.trang_thai = 'HOAT_DONG' AND p.suc_chua >= NEW.so_khach
    AND (p.tinh_trang <> 'BAO_TRI' OR EXISTS (
        SELECT 1 FROM lich_phong bt WHERE bt.phong_id = p.id AND bt.loai = 'BAO_TRI'
          AND bt.trang_thai = 'XAC_NHAN' AND bt.tu_ngay <= date('now','+7 hours')
          AND bt.den_ngay > date('now','+7 hours')
    ))
 ) THEN RAISE(ABORT, 'Phòng ngừng khai thác hoặc vượt sức chứa') END;
 SELECT CASE WHEN NEW.trang_thai <> 'GIAI_PHONG' AND EXISTS (
  SELECT 1 FROM lich_phong l WHERE l.phong_id = NEW.phong_id AND l.id <> OLD.id
    AND l.tu_ngay < NEW.den_ngay AND NEW.tu_ngay < l.den_ngay
    AND (l.trang_thai IN ('XAC_NHAN','KET_THUC') OR
         (l.trang_thai = 'GIU_TAM' AND l.het_han_giu > unixepoch()))
 ) THEN RAISE(ABORT, 'Trùng lịch đặt phòng hoặc bảo trì') END;
END;

CREATE TRIGGER kiem_tra_hoan_tien_update BEFORE UPDATE ON hoan_tien
WHEN NEW.trang_thai IN ('CHO_DUYET','DANG_XU_LY','DA_HOAN')
BEGIN
 SELECT CASE WHEN NOT EXISTS (
  SELECT 1 FROM giao_dich g WHERE g.id = NEW.giao_dich_id AND g.trang_thai = 'THANH_CONG'
    AND NEW.so_tien + coalesce((
       SELECT sum(h.so_tien) FROM hoan_tien h
        WHERE h.giao_dich_id = g.id AND h.id <> OLD.id
          AND h.trang_thai IN ('CHO_DUYET','DANG_XU_LY','DA_HOAN')
    ), 0) <= g.so_tien
 ) THEN RAISE(ABORT, 'Giao dịch chưa thành công hoặc vượt số tiền có thể hoàn') END;
END;
CREATE TRIGGER kiem_tra_danh_gia_update BEFORE UPDATE ON danh_gia
BEGIN
 SELECT CASE WHEN NOT EXISTS (
  SELECT 1 FROM don_dat_phong d JOIN luu_tru l ON l.don_id = d.id
  WHERE d.id = NEW.don_id AND d.khach_id = NEW.khach_id AND d.co_so_id = NEW.co_so_id
    AND d.trang_thai = 'HOAN_THANH' AND l.tra_luc IS NOT NULL
 ) THEN RAISE(ABORT, 'Chỉ khách đã trả phòng hợp lệ mới được đánh giá') END;
END;
CREATE TRIGGER kiem_tra_gia_dem_update BEFORE UPDATE ON gia_dem_da_chot
BEGIN
 SELECT CASE WHEN NOT EXISTS (
  SELECT 1 FROM lich_phong l WHERE l.id = NEW.lich_id AND l.loai = 'DAT_PHONG'
   AND NEW.ngay >= l.tu_ngay AND NEW.ngay < l.den_ngay
   AND date(NEW.ngay, '+0 days') IS NEW.ngay AND length(NEW.ngay) = 10
 ) THEN RAISE(ABORT, 'Ngày chốt giá ngoài khoảng lưu trú') END;
END;

CREATE TRIGGER kiem_tra_nhan_phong BEFORE INSERT ON luu_tru
BEGIN
 SELECT CASE WHEN NOT EXISTS (
  SELECT 1 FROM lich_phong l JOIN phong p ON p.id = l.phong_id
    JOIN don_dat_phong d ON d.id = l.don_id
    JOIN phan_cong_co_so pc ON pc.id = NEW.nhan_boi AND pc.co_so_id = l.co_so_id
    JOIN tai_khoan tk ON tk.id = pc.tai_khoan_id
  WHERE l.id = NEW.lich_id AND l.don_id = NEW.don_id AND l.co_so_id = NEW.co_so_id
    AND l.loai = 'DAT_PHONG' AND l.trang_thai = 'XAC_NHAN'
    AND d.trang_thai IN ('DA_XAC_NHAN','DANG_LUU_TRU') AND p.tinh_trang = 'SAN_SANG'
    AND pc.vai_tro_ma IN ('LE_TAN','QUAN_LY') AND tk.trang_thai = 'HOAT_DONG'
    AND pc.bat_dau <= NEW.nhan_luc AND (pc.ket_thuc IS NULL OR pc.ket_thuc > NEW.nhan_luc)
 ) THEN RAISE(ABORT, 'Đơn chưa xác nhận, phòng chưa sẵn sàng hoặc nhân viên ngoài phạm vi') END;
END;

CREATE TRIGGER giu_du_lieu_thanh_toan BEFORE UPDATE ON giao_dich
WHEN OLD.trang_thai = 'THANH_CONG' AND (
 NEW.trang_thai <> OLD.trang_thai OR NEW.so_tien <> OLD.so_tien OR
 NEW.don_id <> OLD.don_id OR NEW.ma_noi_bo <> OLD.ma_noi_bo OR
 NEW.phuong_thuc <> OLD.phuong_thuc OR NEW.ket_qua_luc IS NOT OLD.ket_qua_luc OR
 NEW.ma_doi_tac IS NOT OLD.ma_doi_tac
)
BEGIN
 SELECT RAISE(ABORT, 'Giao dịch đã thành công phải được giữ nguyên');
END;
CREATE TRIGGER giu_du_lieu_hoan_tien BEFORE UPDATE ON hoan_tien
WHEN OLD.trang_thai = 'DA_HOAN' AND (
 NEW.trang_thai <> OLD.trang_thai OR NEW.so_tien <> OLD.so_tien OR
 NEW.giao_dich_id <> OLD.giao_dich_id OR NEW.ma_noi_bo <> OLD.ma_noi_bo OR
 NEW.ma_doi_tac IS NOT OLD.ma_doi_tac OR NEW.ket_qua_luc IS NOT OLD.ket_qua_luc
)
BEGIN
 SELECT RAISE(ABORT, 'Khoản hoàn tiền đã hoàn tất phải được giữ nguyên');
END;
CREATE TRIGGER bao_ve_lich_sau_checkin BEFORE UPDATE ON lich_phong
WHEN EXISTS (SELECT 1 FROM luu_tru WHERE lich_id = OLD.id) AND (
 NEW.phong_id <> OLD.phong_id OR NEW.co_so_id <> OLD.co_so_id OR
 NEW.don_id IS NOT OLD.don_id OR NEW.tu_ngay <> OLD.tu_ngay OR NEW.trang_thai IN ('GIAI_PHONG','GIU_TAM') OR
 (NEW.trang_thai = 'KET_THUC' AND EXISTS (SELECT 1 FROM luu_tru WHERE lich_id = OLD.id AND tra_luc IS NULL))
)
BEGIN
 SELECT RAISE(ABORT, 'Lịch đã check-in chỉ được kết thúc sau khi trả phòng');
END;

CREATE VIEW v_trang_thai_thanh_toan AS
SELECT g.id AS giao_dich_id, g.don_id, g.so_tien,
 coalesce(sum(CASE WHEN h.trang_thai = 'DA_HOAN' THEN h.so_tien ELSE 0 END),0) AS da_hoan,
 CASE
  WHEN g.trang_thai <> 'THANH_CONG' THEN g.trang_thai
  WHEN sum(CASE WHEN h.trang_thai = 'DA_HOAN' THEN h.so_tien ELSE 0 END) = g.so_tien THEN 'DA_HOAN_TIEN'
  WHEN max(CASE WHEN h.trang_thai IN ('CHO_DUYET','DANG_XU_LY') THEN 1 ELSE 0 END) = 1 THEN 'DANG_HOAN_TIEN'
  WHEN sum(CASE WHEN h.trang_thai = 'DA_HOAN' THEN h.so_tien ELSE 0 END) > 0 THEN 'HOAN_MOT_PHAN'
  ELSE 'THANH_CONG'
 END AS trang_thai
FROM giao_dich g LEFT JOIN hoan_tien h ON h.giao_dich_id = g.id
GROUP BY g.id;

CREATE VIEW v_tong_hoa_don AS
SELECT h.id AS hoa_don_id, h.don_id, h.trang_thai,
 coalesce(sum(d.thanh_tien), 0) AS tong_tien
FROM hoa_don h LEFT JOIN dong_hoa_don d ON d.hoa_don_id = h.id
GROUP BY h.id;

CREATE VIEW v_thu_chi_ngay AS
WITH so_lieu AS (
 SELECT d.co_so_id, date(g.ket_qua_luc,'unixepoch','+7 hours') AS ngay,
        g.so_tien AS thu, 0 AS hoan, 0 AS chi
 FROM giao_dich g JOIN don_dat_phong d ON d.id = g.don_id WHERE g.trang_thai = 'THANH_CONG'
 UNION ALL
 SELECT d.co_so_id, date(h.ket_qua_luc,'unixepoch','+7 hours'), 0, h.so_tien, 0
 FROM hoan_tien h JOIN giao_dich g ON g.id = h.giao_dich_id JOIN don_dat_phong d ON d.id = g.don_id
 WHERE h.trang_thai = 'DA_HOAN'
 UNION ALL
 SELECT co_so_id, date(ghi_nhan_luc,'unixepoch','+7 hours'), 0, 0, so_tien FROM chi_phi
)
SELECT co_so_id, ngay, sum(thu) AS tong_thu, sum(hoan) AS tong_hoan, sum(chi) AS tong_chi,
 sum(thu-hoan) AS thuc_thu, sum(thu-hoan-chi) AS dong_tien_rong
FROM so_lieu GROUP BY co_so_id, ngay;

COMMIT;
