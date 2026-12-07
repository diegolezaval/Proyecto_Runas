import json
import numpy as np
import mpmath as mp
from coeficientes import h,dt,x,l,r,zero,data
mp.mp.dps=65
def build(rho):
    s=(rho+1/rho-2)/h**2
    # Propagate from each truncation with its exact radiative boundary ratio.
    D=[s+l[j]+r[j] for j in range(240)]
    L=[mp.mpf(1)]
    L.append((D[0]-l[0]*rho*x[0]/(x[0]-h))*L[0]/r[0])
    for j in range(1,160):L.append((D[j]*L[j]-l[j]*L[j-1])/r[j])
    R=[mp.mpf(1)]
    R.append((D[-1]-r[239]*rho*x[239]/x[240])*R[0]/l[239])
    for j in range(238,160,-1):R.append((D[j]*R[-1]-r[j]*R[-2])/l[j])
    R=R[::-1]; f=[z/L[160] for z in L[:160]]+[z/R[0] for z in R]
    w=[h*(xx*xx+h*h/12) for xx in x[:240]]
    coef=[w[0]*h*h*l[0]*x[0]/(x[0]-h),w[-1]*h*h*r[239]*x[239]/x[240]]
    c=mp.fsum(wj*f1*f1 for wj,f1 in zip(w,f))
    tails=[coef[i]*f[j]**2*rho**2/(1-rho**2) for i,j in enumerate([0,239])]
    n=c+sum(tails)
    err=max(abs((D[j]*f[j]-l[j]*(f[j-1] if j else rho*x[0]/(x[0]-h)*f[0])-r[j]*(f[j+1] if j<239 else rho*x[239]/x[240]*f[239]))) for j in range(240))
    return dict(rho=float(rho),s=float(s),vec=np.array(f,float),weights=np.array(w,float),tip=np.array(coef,float),
        frac=float(c/n),norm=float(n),tails=list(map(float,tails)),res=float(err),
        aux={str(m):dict(theta=float(data(rho,m,1)['theta']),mu=float(m*m-s)) for m in (1,100)})
def all_modes():
    return [build(z) for z in [zero(mp.mpf('-.9999857'),mp.mpf('-.9999855')),zero(1-mp.mpf('3e-12'),1-mp.mpf('1e-12'))]]
if __name__=='__main__':
 print(json.dumps([{k:v for k,v in m.items() if k not in ('vec','weights','tip')} for m in all_modes()],indent=2))
