"""Audit the exact registered FV collar poles and archived histories; no time evolution."""
from pathlib import Path
import sys,json
import numpy as np
import mpmath as mp
from scipy.linalg import solve_banded
mp.mp.dps=65
h=mp.mpf('0.025');dt=mp.mpf('0.001');a=(dt/h)**2; face=mp.mpf(60)
cc=4*mp.pi*face**2/h; cen=mp.mpf('63.20915581')
x=[face+(mp.mpf(j)-160+mp.mpf('.5'))*h for j in range(241)]
l=[(xx-h/2)**2/(h*h*(xx*xx+h*h/12)) for xx in x]
r=[(xx+h/2)**2/(h*h*(xx*xx+h*h/12)) for xx in x]
def transfer(rho):
    s=(rho+1/rho-2)/h**2
    dl=s+l[0]+r[0]-l[0]*rho*x[0]/(x[0]-h)
    for j in range(1,160):dl=s+l[j]+r[j]-l[j]*r[j-1]/dl
    k1=r[159]/dl
    dr=s+l[239]+r[239]-r[239]*rho*x[239]/x[240]
    for j in range(238,159,-1):dr=s+l[j]+r[j]-r[j]*l[j+1]/dr
    k2=l[160]/dr
    return k1,k2,1-k1*k2
def inertia(rho):
    t=(rho+1/rho-2)/h**2
    diagonal=[l[j]+r[j]+t for j in range(240)]
    diagonal[0]-=l[0]*rho*x[0]/(x[0]-h)
    diagonal[-1]-=r[239]*rho*x[239]/x[240]
    piv=diagonal[0];n=int(piv<0);minimum=abs(piv)
    for j in range(1,240):
        piv=diagonal[j]-l[j]*r[j-1]/piv
        n+=int(piv<0);minimum=min(minimum,abs(piv))
    return dict(negativos=n,positivos=240-n,minimo_modulo_pivote=minimum)
def zero(in1,in2):
    f=lambda y:transfer(y)[2]
    assert f(in1)*f(in2)<0
    for j in range(160):
        p=(in1+in2)/2
        if f(in1)*f(p)<=0:in2=p
        else:in1=p
    return (in1+in2)/2
def data(rho,m,sgn):
    k1,k2,d=transfer(rho)
    s=(rho+1/rho-2)/h**2
    th=sgn*2*mp.asin(dt/2*mp.sqrt(m*m-s))
    w=mp.exp(mp.j*th)
    dD=mp.diff(lambda rho:transfer(rho)[2],rho)
    dlog=dD*(w-1/w)/(a*(1-1/rho**2))
    return dict(rho=rho,k1=k1,k2=k2,s=s,theta=th,w=w,amplificador=-1/dlog)
def mpcz(z):
    return mp.mpc(str(np.longdouble(z.real)),str(np.longdouble(z.imag)))
