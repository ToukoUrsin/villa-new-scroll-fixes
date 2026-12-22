# windows for the check: python -I windows.py MESHROOT ; prints z0,y0,x0 (chunk-aligned) per scroll
import sys,glob,json,numpy as np,tifffile,zarr
C=192;W=10
H='https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com/'
MR=sys.argv[2]
pts=[]
for d in sorted(glob.glob(MR+'/PHerc0139/*on-20250728140407-9.362um.tifxyz')):
    if '__w' not in d: continue
    x,y,z=[tifffile.imread(f'{d}/{c}.tif')[::4,::4] for c in 'xyz']; v=z>0; pts.append(np.stack([z[v],y[v],x[v]],-1))
p=(np.concatenate(pts)//C).astype(int); h=np.zeros((112,40,40)); np.add.at(h,(p[:,0],p[:,1],p[:,2]),1)
s=h.cumsum(0).cumsum(1).cumsum(2); s=np.pad(s,((1,0),)*3)
def box(z,y,x,dz=4,dy=W,dx=W):
    f=lambda a,b,c:s[a,b,c]; return f(z+dz,y+dy,x+dx)-f(z,y+dy,x+dx)-f(z+dz,y,x+dx)-f(z+dz,y+dy,x)+f(z,y,x+dx)+f(z,y+dy,x)+f(z+dz,y,x)-f(z,y,x)
b=max(((box(z,y,x),z*C,y*C,x*C) for z in range(108) for y in range(0,30) for x in range(0,30)))
print('PHerc0139',b, 'of', len(p))
sys.path.insert(0,sys.argv[1]); sys.argv.pop(1); import rz
def ct(s,v):
    p=f"PHerc{s}/volumes/{v}/5"; n=rz.meta(p)["shape"]; return p,n
for s,v in [a.split('=') for a in sys.argv[2:]]:
    p,n=ct(s,v); k=n[0]//2; m=rz.box(p,(k,0,0),(k+1,n[1],n[2]))[0]>0; yy,xx=np.nonzero(m); cy,cx=[int((np.median(q))*32) for q in (yy,xx)]
    r=lambda c: max(0,round((c-W*C/2)/C))*C
    print(s,v,n,'z0',((n[0]*32//2-300)//C)*C,'yx0',r(cy),r(cx),'bbox',yy.min()*32,yy.max()*32,xx.min()*32,xx.max()*32,'area',m.mean())
