"""copy one window of a public prediction as a local zarr v2 (raw chunk files; the rest stays empty): window.py KEY Z0 Y0 X0 OUT"""
import sys,os,itertools,rz
from concurrent.futures import ThreadPoolExecutor
p,z,y,x,out=sys.argv[1],*map(int,sys.argv[2:5]),sys.argv[5]
os.makedirs(out,exist_ok=True); open(out+'/.zarray','wb').write(rz.get(rz.H+p+'/.zarray')); assert rz.meta(p)['chunks']==[192]*3
def one(k):
    b=rz.get(rz.H+p+'/'+'/'.join(map(str,k)))
    if b is None: return 0
    f=out+'/'+'/'.join(map(str,k)); os.makedirs(os.path.dirname(f),exist_ok=True); open(f,'wb').write(b); return 1
ks=list(itertools.product(range(z//192,z//192+4),range(y//192,y//192+10),range(x//192,x//192+10)))
with ThreadPoolExecutor(16) as ex: print('chunks',sum(ex.map(one,ks)),'of',len(ks))
