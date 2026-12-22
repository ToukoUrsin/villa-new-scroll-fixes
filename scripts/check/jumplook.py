"""6 random 'jumping' preset patches on the CT, with the published wraps: jumplook.py JOBDIR FILE.npz TURNMAP.npz VKEY OUT.png"""
import sys,numpy as np; sys.path.insert(0,sys.argv[1]); import rz
from scipy.spatial import cKDTree
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
Z=np.load(sys.argv[2]); q=np.load(sys.argv[3]); k=~np.isin(q['W'],[41,42,45,46,47]); X=q['X'][k];T=q['T'][k];C=q['C']; tr=cKDTree(X); L=[]
def lab(P):
    d,i=tr.query(P,distance_upper_bound=4.); g=np.isfinite(d); c=np.stack([np.interp(P[:,0],C[:,0],C[:,j]) for j in(1,2)],-1); a=np.arctan2(P[:,1]-c[:,0],P[:,2]-c[:,1])/2/np.pi
    return g,i,a
for n in Z.files:
    P=Z[n].astype(float); v=P[...,0]>0; V=P[v]; g,i,a=lab(V)
    if g.sum()<50: continue
    m=np.angle(np.exp(2j*np.pi*a).mean())/2/np.pi; a=m+(a-m+.5)%1-.5; t=np.full(len(V),99); t[g]=np.rint(T[i[g]]-a[g]); u,c=np.unique(t[g],return_counts=True); 
    if 1-c.max()/c.sum()>=.1: L.append((n,V,t,u[c.argmax()]))
print('jumping',len(L)); rng=np.random.default_rng(5); pick=[L[j] for j in rng.choice(len(L),6,replace=False)]
f,ax=plt.subplots(2,3,figsize=(18,12))
for A,(n,V,t,m) in zip(ax.ravel(),pick):
    zz=np.rint(V[:,0]).astype(int); best=max(np.unique(zz),key=lambda z:len(set(t[abs(zz-z)<=10])-{99})*1000+(abs(zz-z)<=10).sum()); s=abs(zz-best)<=10; W=V[s]
    y0,y1=int(W[:,1].min()-40),int(W[:,1].max()+40); x0,x1=int(W[:,2].min()-40),int(W[:,2].max()+40); im=rz.box(sys.argv[4]+'/0',(best,y0,x0),(best+1,y1,x1))[0]
    A.imshow(im,cmap='gray',extent=(x0,x1,y1,y0)); w=(abs(X[:,0]-best)<=10)&(X[:,1]>y0)&(X[:,1]<y1)&(X[:,2]>x0)&(X[:,2]<x1); A.scatter(X[w,2],X[w,1],s=4,c='cyan',linewidths=0)
    A.scatter(W[:,2],W[:,1],s=26,c=['#888' if q==99 else '#2c2' if q==m else '#f33' for q in t[s]],linewidths=0); A.set_title(f'{n} z{best} main {m} others {sorted(set(t[t!=99])-{m})} n={len(V)}',fontsize=9)
plt.tight_layout(); plt.savefig(sys.argv[5],dpi=70)
