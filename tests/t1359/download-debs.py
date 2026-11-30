import subprocess,shlex,urllib.request,urllib.parse,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent
pkgs="bison flex libfl2 libdrm-dev libclang-19-dev libclc-19-dev libclc-19 llvm-spirv-19 libllvmspirvlib-19-dev libllvmspirvlib19.1 spirv-tools spirv-headers".split()
s=(p/"deps-lock.txt").read_text()
for line in s.splitlines():
 if not line.startswith("'"): continue
 uri,name,*_=shlex.split(line)
 dest=p/'debs'/name
 if not dest.exists():
  subprocess.run(['curl','-fL','--max-time','120',urllib.parse.unquote(uri.replace('http:','https:')),'-o',str(dest)+'.part'],check=True)
  Path(str(dest)+'.part').rename(dest)
 assert hashlib.sha512(dest.read_bytes()).hexdigest() == _[1].split(':',1)[1]
 subprocess.run(['dpkg-deb','-x',str(dest),str(p/'deps')],check=True)
 print(name,flush=True)
