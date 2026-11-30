from pathlib import Path
import subprocess,json,hashlib,sys
r=Path(__file__).resolve().parent
b=r/'src/build/native-headless'
out=r/'evidence';out.mkdir(exist_ok=True)
prefix='/opt/devkitpro/devkitA64/bin/aarch64-none-elf-'
def run(*args): return subprocess.check_output(args,text=True)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
lib=r/'package/portlibs/switch2/lib/libouncevk.a'
assert run(prefix+'ar','t',str(lib)).splitlines()==['vulkan.o']
headers=run(prefix+'readelf','-h',str(lib));(out/'archive-readelf.txt').write_text(headers)
assert 'AArch64' in headers and 'REL (Relocatable file)' in headers
syms=run(prefix+'nm','--defined-only',str(lib));(out/'symbols.txt').write_text(syms)
for s in ['vkGetInstanceProcAddr','vkCreateInstance','__nx_gpu_exit','nvkmd_nvgpu_native_device_prepare','util_vma_heap_alloc_addr']:
 assert s in syms,s
assert b'native fixed_va_reserve requested' in lib.read_bytes()
commands=json.loads((b/'compile_commands.json').read_text())
objects=[]
for c in commands:
 p=Path(c['directory'])/c['output'] if 'output' in c else None
 if p is None:
  import shlex
  a=shlex.split(c['command']);p=Path(c['directory'])/a[a.index('-o')+1]
 if not p.exists(): continue
 if p.suffix=='.o' and '/opt/devkitpro/devkitA64/bin/' in c.get('command',''):
  hdr=run(prefix+'readelf','-h',str(p))
  assert 'AArch64' in hdr,str(p)
  objects.append(dict(path=str(p.relative_to(r)),sha256=sha(p),source=c['file'],command=c.get('command')))
owner=[o for o in objects if o['source'].endswith('nvkmd_nvgpu_native_device_owner.c')]
assert len(owner)==1
owner_path=r/owner[0]['path']
dep=run('ninja','-C',str(b),'-t','deps',str(owner_path.relative_to(b)))
assert 'nvkmd_nvgpu_native_va_reserve.h' in dep
(out/'owner-deps.txt').write_text(dep)
dis=run(prefix+'objdump','-dr',str(owner_path));(out/'owner-disassembly.txt').write_text(dis)
assert 'util_vma_heap_alloc_addr' in dis
inputs={}
for tree in [r/'scripts',r/'debs',r/'cross-include',r/'cross-lib']:
 for p in sorted(tree.rglob('*')):
  if p.is_file(): inputs[str(p.relative_to(r))]=sha(p)
for p in [Path('/opt/devkitpro/libounce/lib/libounce.a'),Path('/opt/devkitpro/portlibs/switch/lib/libz.a')]:
 inputs[str(p)]=sha(p)
archives={}
for p in sorted(b.rglob('*.a')):
 archives[str(p.relative_to(r))]=sha(p)
undefined=run(prefix+'nm','-u',str(lib))
(out/'undefined-symbols.txt').write_text(undefined)
manifest=dict(input_archives=archives,unresolved_symbols=undefined.splitlines(),upstream='06d7dbd',checkpoint='3f906ed',commit=run('git','-C',str(r/'src'),'rev-parse','HEAD').strip(),library_sha256=sha(lib),library_bytes=lib.stat().st_size,objects=objects,inputs=inputs)
(out/'provenance.json').write_text(json.dumps(manifest,indent=2)+'\n')
(out/'compile_commands.json').write_bytes((b/'compile_commands.json').read_bytes())
print('PASS: AArch64 archive, required symbols, fixed reserve string/call/header; '+str(len(objects))+' object hashes')
print(sha(lib),lib)
