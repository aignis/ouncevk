from pathlib import Path
r=Path(__file__).resolve().parent
import shutil
d=r/'cross-include'
d.mkdir(exist_ok=True)
for p in (r/'src/switch2/toolchain/cross-include').glob('*'):
 if p.is_file(): shutil.copy2(p,d/p.name)
for name in ['xf86drm.h','xf86drmMode.h']:
 shutil.copy2(r/'deps/usr/include'/name,d/name)
shutil.copytree(r/'deps/usr/include/libdrm',d,dirs_exist_ok=True)
shutil.copytree(r/'deps/usr/include/libdrm',d/'libdrm',dirs_exist_ok=True)
out=r/'pkgconfig';out.mkdir(exist_ok=True)
for p in (r/'deps').rglob('*.pc'):
 s=p.read_text().replace('prefix=/usr','prefix='+str(r/'deps/usr'))
 (out/p.name).write_text(s)

p=r/'deps/usr/lib/llvm-19/lib/libclang-cpp.so'
if not p.exists():
 if p.is_symlink(): p.unlink()
 p.symlink_to('/usr/lib/llvm-19/lib/libclang-cpp.so.19.1')
