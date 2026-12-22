"""M1-M3 of check/PLAN.md: analyse.py SCROLL Z0 Y0 X0 PRED.npz TURNMAP.npz|- FILE.npz..."""
import sys,json,numpy as np
from scipy.ndimage import distance_transform_edt,binary_dilation
from scipy.spatial import cKDTree
S=sys.argv[1]; z0,y0,x0=map(int,sys.argv[2:5]); P=np.load(sys.argv[5]); zs=P['zs']; pred=np.unpackbits(P['pred'],axis=-1).astype(bool); m=P['mask']
ins=np.zeros_like(pred)
for i,z in enumerate(zs):
    k=min(max(int((z0+z)//16-z0//16),0),len(m)-1); d=distance_transform_edt(np.pad(m[k],1))[1:-1,1:-1]*16>100
    yy=np.minimum((y0+np.arange(1920))//16,d.shape[0]-1); xx=np.minimum((x0+np.arange(1920))//16,d.shape[1]-1); ins[i]=d[np.ix_(yy,xx)]
surf=pred&ins; N=surf.sum()
tm=None
if sys.argv[6]!='-':
    q=np.load(sys.argv[6]); keep=~np.isin(q['W'],[41,42,45,46,47]); tm=(cKDTree(q['X'][keep]),q['T'][keep],q['W'][keep],q['C'])
ball=np.hypot(*np.mgrid[-3:4,-3:4])<=3.2
def dens(a,s=8):
    v=np.isfinite(a).all(-1)&(a[...,0]>0); q=v[:-1,:-1]&v[:-1,1:]&v[1:,:-1]&v[1:,1:]
    A,B,C,D=a[:-1,:-1][q],a[:-1,1:][q],a[1:,:-1][q],a[1:,1:][q]; t=(np.arange(s)+.5)/s; u,w=[g.ravel()[None,:,None] for g in np.meshgrid(t,t)]
    ar=.5*(np.linalg.norm(np.cross(B-A,C-A),axis=-1)+np.linalg.norm(np.cross(B-D,C-D),axis=-1))
    return ((1-u)*(1-w)*A[:,None]+(1-u)*w*B[:,None]+u*(1-w)*C[:,None]+u*w*D[:,None]).reshape(-1,3),float(ar.sum()),a[v]
out={}
for f in sys.argv[7:]:
    Z=np.load(f); cov=np.zeros_like(pred); area=0; jump=[]; 
    for k in Z.files:
        pts,ar,ver=dens(Z[k]); area+=ar
        r=np.rint((pts[:,0]-z0-zs[0])/16).astype(int); ok=(r>=0)&(r<len(zs)); ok[ok]&=np.abs(pts[ok,0]-z0-zs[r[ok]])<=3
        y=np.rint(pts[:,1]-y0).astype(int); x=np.rint(pts[:,2]-x0).astype(int); ok&=(y>=0)&(y<1920)&(x>=0)&(x<1920); cov[r[ok],y[ok],x[ok]]=1
        if tm:
            t,T,W,C=tm; d,i=t.query(ver,distance_upper_bound=4.0); g=np.isfinite(d)
            if g.sum()<50: continue
            c=np.stack([np.interp(ver[g][:,0],C[:,0],C[:,j]) for j in(1,2)],-1); a=np.arctan2(ver[g][:,1]-c[:,0],ver[g][:,2]-c[:,1])/2/np.pi
            mid=np.angle(np.exp(2j*np.pi*a).mean())/2/np.pi; a=mid+(a-mid+.5)%1-.5; n=np.rint(T[i[g]]-a).astype(int); u,cn=np.unique(n,return_counts=True); main=cn.max(); jump.append((ar,1-main/cn.sum(),len(ver),int(g.sum()),len(u)))
    cov=np.stack([binary_dilation(c,ball) for c in cov]); r=dict(patches=len(Z.files),area_cm2_raw=area*(9.362e-4)**2,coverage=float((cov&surf).sum()/N))
    if tm and jump:
        J=np.array(jump); b=J[:,1]>=.1; r.update(matched_patches=len(J),jump_patches=float(b.mean()),jump_area=float(J[b,0].sum()/J[:,0].sum()),off_turn_vertices=float((J[:,1]*J[:,3]).sum()/J[:,3].sum()),clean_area_cm2=float(J[~b,0].sum()*(9.362e-4)**2))
    out[f.split('/')[-1]]=r; print(S,f.split('/')[-1],json.dumps({k:(round(v,4) if isinstance(v,float) else v) for k,v in r.items()}),flush=True)
json.dump(out,open(f'{sys.argv[5][:-4]}_result.json','w'),indent=1)
