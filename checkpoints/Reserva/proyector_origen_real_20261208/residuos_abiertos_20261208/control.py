"""Independent dense oracle for the forward/back sweeps and native-phase sum."""
import json,sys,ctypes as ct
from pathlib import Path
import numpy as np
import mpmath as mp
from calcular import simple_lib,fromout,low,high
mp.mp.dps=75
out=Path(sys.argv[1]).resolve();lib=simple_lib(out.parent/'control_intervalo.so')
N=31; j=8; g=mp.mpf('.25')
rng=np.random.default_rng(274)
B=np.ascontiguousarray(rng.integers(-50,51,size=(3,N))/256.)
aux=np.ascontiguousarray(rng.integers(-4,5,size=(2,N))/4096.)
def hit(x,y):
    assert low(fromout(x))<=y<=high(fromout(x)), (x,y)
for sg,l in [(1,'-0.03'),(-1,'6599.21')]:
    lam=mp.mpf(l);sh=-lam if sg==1 else lam-6400
    vv=np.empty((3,4),dtype=float);piv=ct.c_double()
    a,b,k=map(mp.mpf,('.31','-.13','.72'))
    s=lambda x:mp.nstr(x,70).encode()
    args=[s(x) for x in [sh,sh,k,k,g,a,a,b,b]]
    assert lib.resolvente(N,3,sg,N,j,B,aux,*args,vv,ct.byref(piv))>0
    mat=mp.matrix(N)
    for i in range(N):
        D=3*i*i+3*i+1
        lo=mp.mpf(4800*i*i)/D;hi=mp.mpf(4800*(i+1)*(i+1))/D
        mat[i,i]=hi+lo-lam
        if i>0:mat[i,i-1]=-lo
        if i<N-1:mat[i,i+1]=-hi
        else:mat[i,i]-=sg*hi*g
    for ii,y in enumerate(B):
        x=mp.lu_solve(mat,mp.matrix([mp.mpf(w) for w in y]))
        oracle=x[j]-k*x[j-1]-sum(x[i]*(a*float(aux[0,i])+b*float(aux[1,i])) for i in range(N))
        hit(vv[ii,:2],oracle);hit(vv[ii,2:],x[N-1])
q=np.ascontiguousarray(rng.integers(-100,101,size=(59,2,3))/256.)
p=np.ascontiguousarray(rng.integers(-40,41,size=(59,6))/256.)
theta=mp.mpf('.113'),-mp.mpf('.113')
h=mp.mpf('.72');a=mp.mpf('.31');b=-mp.mpf('.13')
for f in (0,1):
    for th in theta:
        e=mp.exp(mp.j*th);sn=mp.sin(th);cs=mp.cos(th)
        meas=np.empty(8,dtype=float)
        v=[z for x in (h,a,b,cs,sn) for z in [mp.nstr(x,70).encode()]*2]
        lib.historia(len(q),f,q,p,*v,meas)
        w=mp.mpc(0)
        for n in range(len(q)):
            def fun(j):
                return q[n,1,j]-h*q[n,0,j]-a*p[n,j]-b*p[n,j+3]
            w+=(fun(2) if f else fun(0)+mp.j*fun(1))*e**n
        for j,x in enumerate((w.real,w.imag,(e**len(q)).real,(e**len(q)).imag)):hit(meas[2*j:2*j+2],x)
out.write_text(json.dumps({'soluciones_fv_en_recinto':6,'controles_historia':4,'oraculo':'LU densa y suma directa con mpmath 75 dps','pasan':True},indent=2,sort_keys=True)+'\n')
