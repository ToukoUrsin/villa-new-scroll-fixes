"""PHerc0139 wraps in my window with one continuous turn number per mesh point: turnmap.py T2ROOT Z0 Y0 X0 OUT.npz"""
import sys,numpy as np,warnings; warnings.filterwarnings('ignore')
import types; _m=types.ModuleType('skimage.measure'); _m.find_contours=None; sys.modules['skimage']=types.ModuleType('skimage'); sys.modules['skimage.measure']=_m  # only used by functions I do not call
T2=sys.argv[1]; sys.path.insert(0,T2+'/scripts'); import tfz,turns
from wraps139 import table,pair_dist
z0,y0,x0=map(int,sys.argv[2:5]); R=T2+'/data/meshes/PHerc0139'
la=tfz.meshes(R,'on-20250728140407-9.362um-t2.tifxyz'); hi=tfz.meshes(R,'on-20260930100252-2.399um.tifxyz'); lo=tfz.meshes(R,sys.argv[6])
c0=turns.centre(T2+'/data/umb/PHerc0139.json')
# affine 2.4 um -> 9.36 um frame from the same meshes in both frames
A=[];Q=[]
for k in la:
    if k not in hi: continue
    a,b=tfz.load(hi[k]),tfz.load(la[k])
    if a.shape!=b.shape: continue
    v=np.isfinite(a[...,0])&np.isfinite(b[...,0]); i=np.nonzero(v.ravel())[0][::997]; A.append(a.reshape(-1,3)[i]); Q.append(b.reshape(-1,3)[i])
A=np.concatenate(A);Q=np.concatenate(Q); M,_,_,_=np.linalg.lstsq(np.c_[A,np.ones(len(A))],Q,rcond=None); e=np.linalg.norm(np.c_[A,np.ones(len(A))]@M-Q,axis=1); print('affine residual vx median',np.median(e),'p99',np.percentile(e,99),'n',len(A),'meshes',len(lo))
zz=np.arange(3000,80000,200.); C=np.c_[zz,c0(zz),np.ones(len(zz))]@M; o=np.argsort(C[:,0]); C=C[o]
cen=lambda z:np.stack([np.interp(z,C[:,0],C[:,i]) for i in(1,2)],-1)
T={}
for k,d in sorted(lo.items()):
    P=tfz.load(d); t=turns.turn(P,cen); T[k[0]]=(P,t,table(P,t,nz=10.,nt=.004))
ks=sorted(T); off={ks[0]:0}; bad=[]
for a,b in zip(ks[:-1],ks[1:]):
    r=[]
    for d in range(-3,4):
        q=pair_dist(T[a][2],T[b][2],d,cen)
        if q: r.append((float(np.median(np.abs(q[0]))),d,len(q[0]),float(np.mean(np.abs(q[0])<5))))
    r.sort(); off[b]=off[a]+(0 if (a,b) in (('w041','w042'),('w045','w046')) else -1); print(a,b,'step',r[0] if r else None,'next',r[1] if len(r)>1 else None)
X=[];N=[];W=[]
for i,k in enumerate(ks):
    P,t,_=T[k]; t=t+off[k]
    # densify x2 by midpoints
    def mid(A): B=(A[:-1]+A[1:])/2; return B
    for a,b in ((P,t),(mid(P),mid(t)),(mid(P.swapaxes(0,1)),mid(t.T))):
        v=np.isfinite(a[...,0])&np.isfinite(b); p=a[v]; q=b[v]; m=(p>=[z0-20,y0-20,x0-20]).all(1)&(p<[z0+620,y0+1940,x0+1940]).all(1); X.append(p[m]);N.append(q[m]);W.append(np.full(m.sum(),int(k[1:])))
X=np.concatenate(X);N=np.concatenate(N);W=np.concatenate(W); print('points',len(X),'wraps',np.unique(W))
np.savez(sys.argv[5],X=X,T=N,W=W,C=C)
