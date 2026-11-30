from pathlib import Path
import subprocess,json,re,hashlib
r=Path('/home/icasula/e2-ouncevk-va-reserve-06d7dbd')
out=r/'t1368/evidence';out.mkdir(exist_ok=True)
prefix='/opt/devkitpro/devkitA64/bin/aarch64-none-elf-'
def cmd(*args): return subprocess.check_output(args,text=True,stderr=subprocess.DEVNULL)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
b=r/'src/build/native-headless'
objects=[b/'src/util/libmesa_util.a.p'/n for n in ['disk_cache.c.o','disk_cache_os.c.o','os_memory_fd.c.o']]
references=[]
for p in objects:
 text=cmd(prefix+'objdump','-r',str(p));(out/(p.name+'.relocs.txt')).write_text(text)
 section=''
 for l in text.splitlines():
  if l.startswith('RELOCATION RECORDS FOR'): section=l
  if re.search(r'\b(mmap|munmap)(?:\+|$)',l): references.append(dict(object=str(p),section=section,relocation=l))
libs=[]
for d in ['/opt/devkitpro/libounce/lib','/opt/devkitpro/libnx/lib','/opt/devkitpro/portlibs/switch/lib','/opt/devkitpro/portlibs/switch2/lib','/opt/devkitpro/devkitA64/aarch64-none-elf/lib']:
 libs+=sorted(Path(d).glob('*.a'))
libs=[p for p in libs if p.open('rb').read(8)==b'!<arch>\n']
symbols=cmd(prefix+'nm','-A','-g','--defined-only',*[str(p) for p in libs])
definitions=[l for l in symbols.splitlines() if re.search(r' [TWVDB] (mmap|munmap)$',l)]
(out/'horizon-libraries.json').write_text(json.dumps(dict(libraries=[dict(path=str(p),sha256=sha(p)) for p in libs],definitions=definitions),indent=2)+'\n')
original=Path('/opt/devkitpro/portlibs/switch2/lib/libouncevk.a')
candidate=r/'package/portlibs/switch2/lib/libouncevk.a'
defined=cmd(prefix+'nm','--defined-only',str(candidate))
for ref in references:
 function=ref['section'].split('.text.',1)[1].split(']',1)[0]
 ref['function']=function
 ref['packaged']=bool(re.search(r' [tTwW] '+re.escape(function)+r'$',defined,re.MULTILINE))
assert all(not v['packaged'] for v in references if Path(v['object']).name=='os_memory_fd.c.o')
for name,p in [('original',original),('candidate',candidate)]:
 (out/(name+'-undefined.txt')).write_text(cmd(prefix+'nm','-u',str(p)))
 for func in ['disk_cache_mmap_cache_index','disk_cache_destroy_mmap','disk_cache_destroy']:
  text=cmd(prefix+'objdump','-dr','-j','.text.'+func,str(p))
  (out/(name+'-'+func+'.txt')).write_text(text)
configuration=json.loads((b/'meson-info/intro-buildoptions.json').read_text())
options={v['name']:v['value'] for v in configuration if v['name'] in ['shader-cache','vulkan-drivers','llvm','nvk-libounce-nx']}
(out/'audit.json').write_text(json.dumps(dict(references=references,options=options,original_sha256=sha(original),candidate_sha256=sha(candidate),horizon_definitions=definitions),indent=2)+'\n')
for ref in references: print(Path(ref['object']).name,ref['section'],ref['relocation'].split()[-1])
print('Horizon archives scanned:',len(libs),'mmap/munmap definitions:',len(definitions))
print('Build options:',options)
# Evidence must demonstrate discarded mmap but live destructor/munmap.
results=json.loads((out/'diagnostic-notext/link-results.json').read_text())
assert results['original']['returncode']==0
assert results['candidate']['returncode']!=0
log=(out/'diagnostic-notext/candidate.log').read_text()
assert "undefined reference to \x60munmap'" in log
assert "undefined reference to \x60mmap'" not in log
assert 'removing unused section' in log and '.text.disk_cache_mmap_cache_index' in log
assert not definitions
print('PASS: comparison reproduces candidate-only munmap link failure; mmap discarded; no Horizon provider')
