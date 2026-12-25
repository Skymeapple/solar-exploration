"""Test 3b: why the simulator shows ~900 m at 30 d. Tensorgator's float32 mean-anomaly
range reduction (prop_cuda_fast._phase) is only accurate if p - k*TWO_PI_HI is evaluated
as a single fused multiply-add. A real GPU compiler usually contracts it; the CUDA
simulator never does. This replays _phase in numpy float32 both ways."""
from tensorgator.constants import RE
import numpy as np
from tensorgator.elements import orbital_invariants, split_float32
f32=np.float32
def fma(a,b,c): return f32(np.float64(a)*np.float64(b)+np.float64(c))
TP=6.283185307179586; hi=f32(TP); lo=f32(TP-float(hi))
rng=np.random.default_rng(1); n=6
el=np.column_stack([RE+rng.uniform(350e3,1200e3,n),rng.uniform(0,0.01,n),np.radians(rng.uniform(30,98,n)),rng.uniform(0,2*np.pi,n),rng.uniform(0,2*np.pi,n),rng.uniform(0,2*np.pi,n)])
inv=orbital_invariants(el); nhi,nlo=split_float32(inv['n_tot']); M0=inv['M0'].astype(f32)
for T in (86400., 10*86400., 30*86400.):
  t=f32(T)
  for s in range(n):
    exact=(inv['M0'][s]+inv['n_tot'][s]*T)%TP
    p=f32(nhi[s]*t); q=f32(fma(nhi[s],t,-p)+f32(nlo[s]*t)); k=f32(np.rint(f32(p*f32(1/TP))))
    r_nofma=f32(f32(p-f32(k*hi))-f32(k*lo)); r_fma=f32(fma(-k,hi,p)-f32(k*lo))
    for name,r in (("no-contract",r_nofma),("contract",r_fma)):
      M=f32(f32(r+q)+M0[s]); err=((float(M)-exact+np.pi)%TP-np.pi)*el[s,0]
      if s==1: print(f"T={T/86400:4.0f} d sat1 {name:11s} along-track err {err:9.2f} m")
