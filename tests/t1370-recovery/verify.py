from pathlib import Path
import subprocess,hashlib,json,re
s=Path(__file__).resolve().parents[2];r=s.parent;o=r/'t1370-recovery';e=o/'evidence'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(*args):return subprocess.check_output(args,text=True)
prefix='/opt/devkitpro/devkitA64/bin/aarch64-none-elf-'
ref=r/'t1370/package/portlibs/switch2/lib/libouncevk.a'
lib=o/'package/portlibs/switch2/lib/libouncevk.a'
assert sha(ref)=='0860cb732797d06236708c195934a1a0a601d0e3468bffd5e245eb79727cfa1f'
def symbols(p):return set(line.split()[-1] for line in run(prefix+'nm','-g','--defined-only',str(p)).splitlines() if len(line.split())>=3)
old=symbols(ref);new=symbols(lib)
assert old<=new
assert new-old=={'ouncevk_native_recovery_snapshot','nvkmd_nvgpu_native_budget_snapshot'},new-old
(e/'api-symbols.json').write_text(json.dumps(dict(kept=len(old),added=sorted(new-old),version=1,size=224),indent=2)+'\n')
n=s/'src/nouveau/vulkan/nvkmd/nvgpu'
# Old public ABI and fixed VA reservation header remain byte identical.
for f in ['nvkmd_nvgpu_discovery.h','nvkmd_nvgpu_native_va_reserve.h']:
 orig=subprocess.check_output(['git','-C',str(s),'show','a904c24b:src/nouveau/vulkan/nvkmd/nvgpu/'+f])
 assert orig==(n/f).read_bytes(),f
for f in ['src/util/disk_cache.c','src/util/disk_cache_store.c']:
 assert subprocess.check_output(['git','-C',str(s),'show','a904c24b:'+f])==(s/f).read_bytes()
owner=next((s/'build/native-headless').rglob('*native_device_owner.c.o'))
assert 'util_vma_heap_alloc_addr' in run(prefix+'objdump','-dr',str(owner))
link=json.loads((e/'strict/link-results.json').read_text())
assert all(x['returncode']==0 for x in link.values())
nm=run(prefix+'nm','-u',str(e/'strict/candidate.elf'))
assert not re.search(r'\b(mmap|munmap)\b',nm)
subprocess.run(['git','-C',str(s),'diff','--check'],check=True)
objects=[next((s/'build/native-headless').rglob('*'+name+'.c.o')) for name in ['nvkmd_nvgpu_discovery','nvkmd_nvgpu_native_chunked','nvkmd_nvgpu_native_device_owner']]
receipt=dict(object_hashes={str(p.relative_to(s)):sha(p) for p in objects},reference_sha256=sha(ref),library_sha256=sha(lib),library_bytes=lib.stat().st_size,api_version=1,api_size=224,tests=json.loads((e/'tests.json').read_text()),limits='CPU source-extracted functions with mocked GPU/heap services on host ASan/UBSan and ARM64 QEMU; strict Horizon link only, no GPU or console run')
(e/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print('PASS baseline immutable; legacy ABI/exports retained; additive v1/224 API; strict links; fixed VA and disk cache unchanged')
print(sha(lib),lib)
