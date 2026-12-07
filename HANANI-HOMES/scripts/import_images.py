"""Import actual local photos, not .url shortcuts. Safe archive reading, no extraction."""
import argparse, io, json, zipfile, sys
from pathlib import Path, PurePosixPath
from PIL import Image, ImageOps
ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'app'/'static'/'images'
DATA=json.loads((ROOT/'app'/'catalog_manifest.json').read_text(encoding='utf-8'))
EXTS={'.jpg','.jpeg','.png','.webp'}
FOLDERS={p['folder']:p['region_code'] for p in DATA['properties']}
LIMIT=30*1024*1024

def plan():
    entries={}
    for p in DATA['properties']:
        prefix=f"{p['folder']}/{p['code']}"
        # original 191 archive uses 02 living, 03 bedroom, 08 view for whole houses
        for i in range(1,5):
            entries[f'{prefix}/{i:02}']=f'catalog/{prefix}/{i:02}.jpg'
        if p['rental_type']=='ROOM':
            for size in ('SMALL','LARGE'):
                for i in (1,2):entries[f'{prefix}/ROOMS/{size}/{i:02}']=f'catalog/{prefix}/ROOMS/{size}/{i:02}.jpg'
        if p['rental_type']=='ENTIRE_HOME':entries[f'{prefix}/08']=f'catalog/{prefix}/04.jpg'
        else:entries[f'{prefix}/06']=f'catalog/{prefix}/04.jpg'
    for folder in FOLDERS:
        for i in range(1,5):entries[f'DESTINATIONS/{folder}/{i:02}']=f'catalog/DESTINATIONS/{folder}/{i:02}.jpg'
        entries[f'DESTINATIONS/{folder.lower()}']=f'catalog/DESTINATIONS/{folder}/01.jpg'
    for r in DATA['shared']:
        p=PurePosixPath(r['path'])
        if p.parts[0] in ('BANNERS','SERVICES'):entries[str(p.with_suffix(''))]=f'catalog/{p}'
    entries['LOGO/logo']='logo.png'
    return entries

def import_photos(path, dest=DEST, replace=False):
    entries=plan(); results=[]; seen=set()
    def process(name, read):
        parts=PurePosixPath(name.replace('\\','/')).parts
        if not parts or '..' in parts or PurePosixPath(name).suffix.lower() not in EXTS:return
        for i in range(len(parts)):
            key=str(PurePosixPath(*parts[i:]).with_suffix(''))
            if key in entries:break
        else:return
        target=dest/entries[key]; rel=entries[key]
        if rel in seen:return
        if target.exists() and not replace:results.append((rel,'KEPT'));seen.add(rel);return
        try:
            raw=read()
            if len(raw)>LIMIT:raise ValueError('File quá lớn')
            with Image.open(io.BytesIO(raw)) as original:
                if original.format not in ('JPEG','PNG','WEBP'):raise ValueError('Sai định dạng')
                im=ImageOps.exif_transpose(original); im.load()
                if min(im.size)<250:raise ValueError('Ảnh quá nhỏ')
                im.thumbnail((1920,1920)); target.parent.mkdir(parents=True,exist_ok=True)
                buf=io.BytesIO();im.convert('RGBA' if target.suffix=='.png' else 'RGB').save(buf,'PNG' if target.suffix=='.png' else 'JPEG',**({} if target.suffix=='.png' else {'quality':88,'optimize':True}))
                target.write_bytes(buf.getvalue());seen.add(rel);results.append((rel,'IMPORTED'))
        except Exception as exc:results.append((rel,'INVALID: '+str(exc)))
    if path.is_dir():
        for p in sorted(path.rglob('*')):
            if p.is_file() and not p.is_symlink():process(p.relative_to(path).as_posix(),lambda p=p:p.read_bytes() if p.stat().st_size<=LIMIT else b'')
    else:
        with zipfile.ZipFile(path) as z:
            for item in sorted(z.infolist(),key=lambda x:x.filename):
                if not item.is_dir() and item.file_size<=LIMIT:process(item.filename,lambda item=item:z.read(item))
    return results
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('source',type=Path);parser.add_argument('--replace',action='store_true');a=parser.parse_args()
    results=import_photos(a.source,replace=a.replace)
    for p,s in results:print(s,p)
    expected=set(plan().values()); present=sum((DEST/p).is_file() for p in expected)
    print(f'Đã có {present}/{len(expected)} file ảnh theo danh mục. Ảnh chưa có sẽ không hiển thị.')
