from pathlib import Path
import subprocess,os,json,hashlib,sys
r=Path('/home/icasula/e2-ouncevk-va-reserve-06d7dbd')
d=Path(__file__).resolve().parent
mode='strict'
out=r/'t1370-recovery/evidence'/mode;out.mkdir(parents=True,exist_ok=True)
prefix='/opt/devkitpro/devkitA64/bin/aarch64-none-elf-'
env=dict(os.environ,DEVKITPRO='/opt/devkitpro',TMPDIR=str(r/'tmp'),XDG_CACHE_HOME=str(r/'cache'))
def run(args,name):
 p=subprocess.run(args,env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 (out/(name+'.log')).write_text(p.stdout)
 return p
args=[prefix+'gcc','-fPIE','-ftls-model=local-exec','-mcpu=cortex-a78c+crypto','-mtp=soft','-ffunction-sections','-fdata-sections','-I'+str(r/'t1370-recovery/package/portlibs/switch2/include'),'-c',str(d/'link-client.c'),'-o',str(out/'client.o')]
p=run(args,'compile');assert p.returncode==0,p.stdout
results={}
for name,lib in [('original',r/'t1370/package/portlibs/switch2/lib/libouncevk.a'),('candidate',r/'t1370-recovery/package/portlibs/switch2/lib/libouncevk.a')]:
 if name == 'candidate':
  p=run([prefix+'gcc','-fPIE','-ftls-model=local-exec','-mcpu=cortex-a78c+crypto','-mtp=soft','-ffunction-sections','-fdata-sections','-I'+str(r/'t1370-recovery/package/portlibs/switch2/include'),'-c',str(d/'recovery-client.c'),'-o',str(out/'api.o')],'api-compile');assert p.returncode==0,p.stdout
 args=[prefix+'g++','-fPIE','-mcpu=cortex-a78c+crypto','-mtp=soft','-specs=/opt/devkitpro/libnx/switch.specs',str(out/'client.o'),str(lib),'-L/opt/devkitpro/libounce/lib','-L/opt/devkitpro/libnx/lib','-lnx','-lm','-Wl,-Map='+str(out/(name+'.map')),'-Wl,--print-gc-sections','-o',str(out/(name+'.elf'))]
 if name == 'candidate': args[1:1]=[str(out/'api.o'),'-Wl,--undefined=recovery_link_probe']
 p=run(args,name)
 assert p.returncode==0,p.stdout[-4000:]
 results[name]=dict(command=args,returncode=p.returncode,sha256=hashlib.sha256(lib.read_bytes()).hexdigest(),library=str(lib))
 print(name,'rc',p.returncode)
 for l in p.stdout.splitlines():
  if 'undefined reference' in l: print(l)
(out/'link-results.json').write_text(json.dumps(results,indent=2)+'\n')
