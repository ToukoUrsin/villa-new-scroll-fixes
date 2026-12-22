
"""tifxyz reading and plane cuts."""
import os,re,glob,json,numpy as np,tifffile
from skimage.measure import find_contours
from scipy.ndimage import map_coordinates

def load(d):
    x,y,z=[tifffile.imread(f'{d}/{c}.tif').astype(np.float32) for c in 'xyz']
    bad=(z<=0)|~np.isfinite(z)|(x<=0)|(y<=0)
    P=np.stack([z,y,x],-1); P[bad]=np.nan
    return P

def cut(P,z0,min_pts=3,max_edge=6.0):
    """polylines (y,x) + grid position (row,col) where the mesh crosses the plane z=z0"""
    Z=P[...,0]
    rows=np.where((np.nanmin(Z,1)<=z0)&(np.nanmax(Z,1)>=z0))[0] if Z.size else []
    if len(rows)==0: return []
    r0,r1=max(rows[0]-1,0),min(rows[-1]+2,Z.shape[0])
    sub=Z[r0:r1]
    out=[]
    for c in find_contours(np.where(np.isnan(sub),-1e9,sub),z0,mask=~np.isnan(sub)):
        if len(c)<min_pts: continue
        yx=np.stack([bil(P[r0:r1,:,i],c) for i in (1,2)],-1)
        ok=np.isfinite(yx).all(1)
        if ok.sum()>=min_pts: out.append((yx[ok],c[ok]+[r0,0]))
    return out

def bil(A,c):
    r,q=c[:,0],c[:,1]; r0=np.clip(np.floor(r).astype(int),0,A.shape[0]-1); q0=np.clip(np.floor(q).astype(int),0,A.shape[1]-1)
    r1=np.minimum(r0+1,A.shape[0]-1); q1=np.minimum(q0+1,A.shape[1]-1); fr=r-r0; fq=q-q0
    def t(a,w): return np.where(w>1e-9,a*w,0)
    return t(A[r0,q0],(1-fr)*(1-fq))+t(A[r1,q0],fr*(1-fq))+t(A[r0,q1],(1-fr)*fq)+t(A[r1,q1],fr*fq)

def resample(p,step=1.0):
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    if d[-1]<step: return p
    s=np.arange(0,d[-1],step); return np.stack([np.interp(s,d,p[:,i]) for i in range(p.shape[1])],-1)

def resample2(q,step=1.0):
    """resample (y,x,extra...) by arc length of the first two columns"""
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[:,:2],axis=0),axis=1))]
    if d[-1]<step: return q[:1]
    s=np.arange(0,d[-1],step); return np.stack([np.interp(s,d,q[:,i]) for i in range(q.shape[1])],-1)

def meshes(root,suffix):
    r={}
    for d in sorted(glob.glob(f'{root}/*{suffix}')):
        w=re.search(r'__(w\d+)',d)
        if not w: continue
        w=w.group(1); seg=os.path.basename(d).split('__')[0]
        r[(w,seg)]=d
    return r
