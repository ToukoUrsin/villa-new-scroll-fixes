"""after the fact, not in PLAN.md: PHerc0139 coverage by patches checked against the wraps, split into one-turn and jumping: cleancov.py PRED.npz TURNMAP.npz FILE..."""
import sys,numpy as np
from scipy.ndimage import binary_dilation; from scipy.spatial import cKDTree
z0,y0,x0=3648,2496,1536; P=np.load(sys.argv[1]); zs=P['zs']; pred=np.unpackbits(P['pred'],axis=-1).astype(bool)
q=np.load(sys.argv[2]); k=~np.isin(q['W'],[41,42,45,46,47]); T=q['T'][k]; C=q['C']; tr=cKDTree(q['X'][k]); ball=np.hypot(*np.mgrid[-3:4,-3:4])<=3.2
t=(np.arange(8)+.5)/8; u,w=[g.ravel()[None,:,None] for g in np.meshgrid(t,t)]
for f in sys.argv[3:]:
    Z=np.load(f); cov={c:np.zeros_like(pred) for c in('one turn','jumps')}; size={c:[] for c in cov}
    for n in Z.files:
        a=Z[n].astype(float); V=a[a[...,0]>0]; d,i=tr.query(V,distance_upper_bound=4.); g=np.isfinite(d)
        if g.sum()<50: continue
        c=np.stack([np.interp(V[:,0],C[:,0],C[:,j]) for j in(1,2)],-1); an=np.arctan2(V[:,1]-c[:,0],V[:,2]-c[:,1])/2/np.pi; an=an[g]; m=np.angle(np.exp(2j*np.pi*an).mean())/2/np.pi; an=m+(an-m+.5)%1-.5
        _,cn=np.unique(np.rint(T[i[g]]-an),return_counts=True); key='jumps' if 1-cn.max()/cn.sum()>=.1 else 'one turn'; size[key].append(len(V))
        v=a[...,0]>0; s=v[:-1,:-1]&v[:-1,1:]&v[1:,:-1]&v[1:,1:]; A,B,D,E=a[:-1,:-1][s],a[:-1,1:][s],a[1:,:-1][s],a[1:,1:][s]
        p=((1-u)*(1-w)*A[:,None]+(1-u)*w*B[:,None]+u*(1-w)*D[:,None]+u*w*E[:,None]).reshape(-1,3)-[z0,y0,x0]; r=np.rint((p[:,0]-zs[0])/16).astype(int); ok=(r>=0)&(r<len(zs)); p,r=p[ok],r[ok]; ok=np.abs(p[:,0]-zs[r])<=3; p,r=p[ok],r[ok]; y,x=np.rint(p[:,1]).astype(int),np.rint(p[:,2]).astype(int); ok=(y>=0)&(y<1920)&(x>=0)&(x<1920); cov[key][r[ok],y[ok],x[ok]]=1
    print(f.split('/')[-1],{c:(len(size[c]),'median vertices',int(np.median(size[c])),'coverage',round(float((np.stack([binary_dilation(b,ball) for b in cov[c]])&pred).sum()/pred.sum()),4)) for c in cov},flush=True)
