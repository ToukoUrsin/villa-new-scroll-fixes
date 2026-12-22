"""pack all tifxyz of a folder into one npz: collect.py DIR OUT.npz"""
import sys,glob,numpy as np,tifffile
r={}
for i,d in enumerate(sorted(glob.glob(sys.argv[1]+'/*.tifxyz'))): r[f'p{i:05d}']=np.stack([tifffile.imread(f'{d}/{c}.tif') for c in 'zyx'],-1).astype(np.float32)
np.savez_compressed(sys.argv[2],**r); print(len(r),'patches')
