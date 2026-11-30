from pathlib import Path
import json,subprocess,shlex,os,tempfile
r=Path('/home/icasula/e2-ouncevk-va-reserve-06d7dbd')
d=Path(__file__).resolve().parent
o=r/'t1370/evidence';o.mkdir(parents=True,exist_ok=True)
cs=json.loads((r/'src/build/host/compile_commands.json').read_text())
c=next(c for c in cs if c['file'].endswith('/disk_cache.c'))
a=shlex.split(c['command'])
# Same host flags/configuration; test the exact upstream Horizon store source.
a=a[:a.index('-MD')] if '-MD' in a else a
if '-DNDEBUG' in a:a.remove('-DNDEBUG')
def compile(src,name):
 args=a+['-c',str(src),'-o',str(o/name)]
 subprocess.run(args,cwd=c['directory'],check=True)
compile(r/'src/src/util/disk_cache_store.c','store-host.o')
compile(d/'cache.c','cache-test.o')
b=r/'src/build/host'
subprocess.run(['g++',str(o/'cache-test.o'),str(o/'store-host.o'),str(b/'src/util/libmesa_util.a'),str(b/'src/util/blake3/libblake3.a'),str(b/'src/c11/impl/libmesa_util_c11.a'),'-lz','-ldl','-lpthread','-lm','-o',str(o/'cache-test')],check=True)
env=dict(os.environ,MESA_SHADER_CACHE_DIR=tempfile.mkdtemp(prefix='cache-files-',dir=o))
subprocess.run([str(o/'cache-test')],env=env,check=True)
