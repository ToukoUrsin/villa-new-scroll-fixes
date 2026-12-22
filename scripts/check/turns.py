
"""continuous winding coordinate of a tifxyz mesh about the centre line"""
import json,numpy as np
def centre(path):
    c=json.load(open(path))['control_points']; U=np.array(sorted((p['z'],p['y'],p['x']) for p in c),float)
    # light smoothing: hand points can jump
    zg=np.arange(U[0,0],U[-1,0]+1,200.); g=np.stack([np.interp(zg,U[:,0],U[:,i]) for i in(1,2)],-1)
    k=np.ones(5)/5; g=np.stack([np.convolve(np.pad(g[:,i],2,mode='edge'),k,'valid') for i in(0,1)],-1)
    return lambda z:np.stack([np.interp(z,zg,g[:,i]) for i in(0,1)],-1)
def turn(P,cen):
    """turns (float) per grid cell: angle about the centre / 2pi, unwrapped along columns, consistent over rows"""
    z=P[...,0]; c=cen(np.nan_to_num(z)); a=np.arctan2(P[...,1]-c[...,0],P[...,2]-c[...,1])/2/np.pi
    v=np.isfinite(a); d=np.diff(a,axis=1); d-=np.round(d); 
    # median step per column, then snap every row to the column curve
    m=np.nanmedian(d,axis=0); m=np.where(np.isfinite(m),m,0); base=np.r_[0,np.cumsum(m)]
    off=a-base; o0=np.nanmedian(np.exp(2j*np.pi*off).real),np.nanmedian(np.exp(2j*np.pi*off).imag); o0=np.arctan2(o0[1],o0[0])/2/np.pi
    e=off-o0; return a-np.round(e)
