
"""Put single-wrap meshes on one continuous turn scale from their geometry, not from their wNNN numbers.
The end of wrap k runs over the start of wrap k-1: the integer that makes equal turns coincide in space is taken."""
import sys,json,numpy as np,warnings; warnings.filterwarnings('ignore')
import tfz,turns
def table(P,T,nz=40.,nt=.004):
    v=np.isfinite(P[...,0])&np.isfinite(T); z=(P[...,0][v]//nz).astype(int); t=np.round(T[v]/nt).astype(int)
    o=np.lexsort((t,z)); key=z[o]*100000+t[o]+50000; q=P[v][o]; u,i,c=np.unique(key,return_index=True,return_counts=True); s=np.add.reduceat(q,i,axis=0)/c[:,None]; return u,s
def pair_dist(a,b,d,cen,nt=.004):
    """radial distance between mesh a and mesh b where T_a = T_b + d"""
    ua,sa=a; ub,sb=b; k=ub+int(round(d/nt)); j=np.searchsorted(ua,k); j=np.clip(j,0,len(ua)-1); m=ua[j]==k
    if m.sum()<200: return None
    ra=np.linalg.norm(sa[j[m]][:,1:]-cen(sa[j[m]][:,0]),axis=1); rb=np.linalg.norm(sb[m][:,1:]-cen(sb[m][:,0]),axis=1); return ra-rb,sb[m]
if __name__=='__main__':
    D=sys.argv[1]; cen=turns.centre(D+'/umb/PHerc0139.json'); M={}
    for k,d in sorted(tfz.meshes(D+'/meshes/PHerc0139','20260102150214-2.399um.tifxyz').items()):
        P=tfz.load(d); T=turns.turn(P,cen); M[k[0]]=table(P,T)
    ks=sorted(M); off={ks[0]:0}; rep=[]
    for a,b in zip(ks[:-1],ks[1:]):
        r=[]
        for d in range(-2,3):
            q=pair_dist(M[a],M[b],d,cen)     # T_a = T_b + d
            if q: r.append((d,len(q[0]),float(np.median(np.abs(q[0]))),float(np.mean(np.abs(q[0])<20)),float(np.median(q[0]))))
        r.sort(key=lambda x:x[2]); print(a,b,[(d,n,round(m),round(s,2),round(g)) for d,n,m,s,g in r])
