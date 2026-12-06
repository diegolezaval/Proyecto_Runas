"""Exact harmonic discrete Green check in a homogeneous port, no M2 integration."""
import json
import numpy as np
h=.025;dt=.001
x=np.array([-.5,.5])*h
def fixture(xs,m,omega):
    X=(2*np.sin(dt*omega/2)/dt)**2-m*m
    if X>0:
        k=2/h*np.arcsin(.5*h*np.sqrt(X))
        a=np.exp(-1j*k*h); z=np.exp(-1j*k*abs(x-xs))
        kind='propagante'
    else:
        k=2/h*np.arcsinh(.5*h*np.sqrt(-X))
        a=np.exp(-k*h); z=np.exp(-k*abs(x-xs))
        kind='evanescente'
    # (delta_t**2 - L_free) Z is a point load at xs. Its amplitude is below.
    return z,1j*np.sin(dt*omega)/dt*z,kind,(2-X*h*h-2*a)/h**2
def flux(q,v):
    return ((v[...,0]+v[...,1]).conj()*(q[...,1]-q[...,0])).real/h
rows={}
for label,m,om in [('Phi_lenta',1,1.08427),('Phi_rapida',1,3.2),('chi_libre',100,104),('chi_forzada',100,2.12)]:
    for lado in [-1,1]:
        a,b,kind,load=fixture(lado*10.5*h,m,om)
        f=float(flux(a,b))
        if kind=='evanescente':assert abs(f)<1e-14
        else:assert lado*f>0
        rows[f'{label}_{lado}']={'tipo':kind,'flujo_hacia_dentro':f,'fuente_abs':float(abs(load))}
# Outgoing mode plus a below-mass forced, non-transporting response. The face has no
# independent inward traveling component, even though the signed net can fluctuate.
f0,f1,_,_=fixture(-10.5*h,1,3.2)
e0,e1,_,_=fixture(10.5*h,1,.7)
t=np.arange(0,8.,dt)
f0=np.exp(1j*3.2*t[:,None])*f0; f1=np.exp(1j*3.2*t[:,None])*f1
e0=np.exp(.7j*t[:,None])*e0; e1=np.exp(.7j*t[:,None])*e1
cross=flux(f0+e0,f1+e1)-flux(f0,f1)-flux(e0,e1)
assert np.max(abs(cross))>1e-2
rows['cruce_sin_onda_entrante']={'L1_cruce':float(np.trapezoid(abs(cross),x=t)),'L1_propia_evanescente':float(np.trapezoid(abs(flux(e0,e1)),x=t))}
print(json.dumps(rows,sort_keys=True,indent=2))
