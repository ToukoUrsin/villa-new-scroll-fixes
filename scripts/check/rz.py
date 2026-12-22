"""read a box of a public zarr v2 array with urllib only"""
import json,urllib.request,urllib.error,numpy as np,itertools
from concurrent.futures import ThreadPoolExecutor
import numcodecs
H='https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com/'
def get(u,n=4):
    for i in range(n):
        try: return urllib.request.urlopen(u,timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code in(403,404): return None
            if i==n-1: raise
        except Exception:
            if i==n-1: raise
def meta(p): return json.loads(get(H+p+'/.zarray'))
def box(p,lo,hi):
    m=meta(p); c=m['chunks']; hi=[min(a,b) for a,b in zip(hi,m['shape'])]; out=np.zeros([b-a for a,b in zip(lo,hi)],m['dtype'])
    cd=numcodecs.get_codec(m['compressor']) if m['compressor'] else None; sep=m.get('dimension_separator','.')
    def one(k):
        b=get(H+p+'/'+sep.join(map(str,k)))
        if b is None: return
        a=np.frombuffer(cd.decode(b) if cd else b,m['dtype']).reshape(c); s=[];d=[]
        for i in range(3):
            o=k[i]*c[i]; l=max(lo[i],o); h=min(hi[i],o+c[i]); s.append(slice(l-o,h-o)); d.append(slice(l-lo[i],h-lo[i]))
        out[tuple(d)]=a[tuple(s)]
    with ThreadPoolExecutor(16) as ex: list(ex.map(one,itertools.product(*[range(l//q,(h-1)//q+1) for l,h,q in zip(lo,hi,c)])))
    return out
