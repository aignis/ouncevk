from pathlib import Path
import shutil
d=Path(__file__).resolve().parent
r=d.parents[2]
assert r.name=='e2-ouncevk-va-reserve-06d7dbd',r
for p in d.glob('*'):
 if p.is_file() and p.name not in ['restore-recipes.py','mman.h']: shutil.copy2(p,r/p.name)
for name in ['scripts','tests']: shutil.copytree(d/name,r/name,dirs_exist_ok=True)
p=r/'cross-include/sys';p.mkdir(parents=True,exist_ok=True)
shutil.copy2(d/'mman.h',p/'mman.h')
print('Recipes restored to',r)
