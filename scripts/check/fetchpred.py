"""window of the prediction at every 16th slice, and the whole level-4 mask slices: fetchpred.py JOBDIR PKEY VKEY Z0 Y0 X0 OUT"""
import sys,numpy as np; sys.path.insert(0,sys.argv[1]); import rz
p,v=sys.argv[2:4]; z,y,x=map(int,sys.argv[4:7])
a=rz.box(p,(z,y,x),(z+600,y+1920,x+1920))>0; zs=np.arange(8,600,16)
n=rz.meta(v+'/4')['shape']; m=rz.box(v+'/4',(z//16,0,0),((z+600)//16+1,n[1],n[2]))>0
np.savez_compressed(sys.argv[7],pred=np.packbits(a[zs],axis=-1),zs=zs,mask=m); print(p.split('/')[0],'surface share',a.mean(),'mask',m.shape,m.mean())
