from pathlib import Path
import subprocess,hashlib,json
d=Path(__file__).resolve().parent
r=Path('/home/icasula/e2-ouncevk-va-reserve-06d7dbd')
out=r/'t1368/evidence'
def call(*args): subprocess.run(args,check=True)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
libs=[Path('/opt/devkitpro/portlibs/switch2/lib/libouncevk.a'),r/'package/portlibs/switch2/lib/libouncevk.a']
before={str(p):sha(p) for p in libs}
call('python3',str(d/'run.py'))
call('python3',str(d/'run.py'),'--diagnostic-notext')
call('python3',str(d/'audit.py'))
after={str(p):sha(p) for p in libs}
assert before==after,'A library changed during the check'
# The production patch does not alter cache/memory source or official configuration.
cache_diff=subprocess.check_output(['git','-C',str(r/'src'),'diff','06d7dbd','HEAD','--','src/util','switch2/build/configure-native-headless.sh'],text=True)
assert not cache_diff
(out/'production-cache-diff.txt').write_text(cache_diff)
strict=json.loads((out/'strict/link-results.json').read_text())
for variant in ['original','candidate']:
 log=(out/'strict'/(variant+'.log')).read_text()
 assert strict[variant]['returncode']!=0 and 'read-only segment has dynamic relocations' in log
results=dict(library_hashes=after,production_cache_diff_empty=True,
 conclusion='candidate link blocked by live disk_cache_destroy_mmap -> munmap; mmap users discarded; no provider in 139 Horizon archives',
 diagnostic_limit='strict links both hit read-only dynamic relocations; diagnostic -z notext isolates mmap/munmap and does not allow undefined symbols',
 configuration='shader-cache enabled matches official 06d7dbd; no shader cache disable, mmap/munmap implementation, NRO or installed-library replacement',
 reproduction='source env.sh; python3 t1368/source/tests/t1368/check.py')
(out/'result.json').write_text(json.dumps(results,indent=2)+'\n')
print('PASS: reproducible link blocker identified; original/candidate inputs unchanged')
