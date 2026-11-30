from pathlib import Path
import subprocess,json,hashlib,re,os
r=Path('/home/icasula/e2-ouncevk-va-reserve-06d7dbd')
out=r/'t1370/evidence'
prefix='/opt/devkitpro/devkitA64/bin/aarch64-none-elf-'
def cmd(*a):return subprocess.check_output(a,text=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
lib=r/'t1370/package/portlibs/switch2/lib/libouncevk.a'
b=r/'src/build/native-headless'
owner=next(b.rglob('*native_device_owner.c.o'))
cache=b/'src/util/libmesa_util.a.p/disk_cache.c.o'
rel=cmd(prefix+'objdump','-r',str(cache))
(out/'cache-relocations.txt').write_text(rel)
assert not re.search(r'\b(munmap|disk_cache_destroy_mmap)\b',rel)
for s in ['util_queue_finish','util_queue_destroy','disk_cache_store_fini','ralloc_free']: assert s in rel,s
results=json.loads((out/'strict/link-results.json').read_text())
for name in ['original','candidate']:
 log=(out/'strict'/(name+'.log')).read_text()
 assert results[name]['returncode']==0
 assert 'read-only segment has dynamic relocations' not in log
 assert 'undefined reference' not in log, name
 assert not any('notext' in arg for arg in results[name]['command'])
log=(out/'strict/candidate.log').read_text()
assert "removing unused section '.text.disk_cache_destroy_mmap'" in log
assert "removing unused section '.text.disk_cache_mmap_cache_index'" in log
dis=cmd(prefix+'objdump','-dr',str(owner));assert 'util_vma_heap_alloc_addr' in dis
assert b'native fixed_va_reserve requested' in lib.read_bytes()
assert 'AArch64' in cmd(prefix+'readelf','-h',str(lib))
with (out/'allocator.log').open('w') as f:
 subprocess.run([str(r/'tests/va-reserve-asan')],stdout=f,stderr=subprocess.STDOUT,check=True,env=dict(os.environ,ASAN_OPTIONS='detect_leaks=1'))
assert cmd('git','-C',str(r/'src'),'diff','3f906ed','--','src/nouveau')==''
options=json.loads((b/'meson-info/intro-buildoptions.json').read_text())
assert next(v['value'] for v in options if v['name']=='shader-cache')=='enabled'
inputs=[cache,b/'src/util/libmesa_util.a',owner,lib,r/'src/src/util/disk_cache.c',r/'src/src/util/disk_cache_store.c']
receipt=dict(inputs={str(p):sha(p) for p in inputs},bytes=lib.stat().st_size,upstream='06d7dbd',reserve_checkpoint='3f906ed',link='strict real Horizon -fPIE flags; original and candidate link successfully; no undefined references',cache='real upstream store host write/close/reopen/read exact bytes; GPU execution not tested',va='checkpoint source and owner unchanged; allocator ASan/UBSan PASS')
(out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print('PASS: no live munmap; cleanup retained; reserve unchanged; cache remains enabled; strict -fPIE original/candidate links PASS')
print(sha(lib),lib)
