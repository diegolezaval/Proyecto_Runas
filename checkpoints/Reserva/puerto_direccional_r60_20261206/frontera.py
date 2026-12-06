"""Check the actual weighted lead as a harmonic FV interface (separate from readout)."""
import json,numpy as np
h=.025;dt=.001
def sweep(face,k,anchor,weighted):
    j=int(round(face/h));n=int(round(anchor/h))
    x=(np.arange(j-1,n+2)+.5)*h
    k=np.array(k); W=(2*np.sin(.5*k*h)/h)**2
    y=(np.exp(1j*k*(x[-1]-face))/x[-1]); z=np.exp(1j*k*(x[-2]-face))/x[-2]
    for r in x[-2:0:-1]:
        a=(r+h/2)**2/h;b=(r-h/2)**2/h
        prev=((a+b-W*h*(r*r+h*h/12))*z-a*y)/b
        y,z=z,prev
    u=(np.exp(-1j*k*h)*(x[1]/x[0] if weighted else 1.))
    R=(z-u*y)/(np.conj(z)-u*np.conj(y))
    return float(np.max(abs(R)))
b={'lenta':(.155383,.782892),'carrier':(2.68006,3.40006),'chi_libre':(29.64,30.36)}
z={}
for name,(a,c) in b.items():
    z[name]={'ponderada':max(sweep(56.,np.linspace(a,c,501),r,True) for r in [128.,576.]),
             'sin_ponderar':max(sweep(56.,np.linspace(a,c,501),r,False) for r in [128.,576.])}
# Check the strictly delayed coefficients against an explicitly driven uniform Verlet lead.
for name,m in [('Phi',1.),('chi',100.)]:
    l=48;q=np.zeros(l);v=q.copy();a=q.copy();ys=[]
    for i in range(16):
        def a_at(drive):
            a[:]=(np.r_[0.,q[:-1]]+np.r_[q[1:],drive]-2*q)/h**2-m*m*q
        a_at(i==0);
        if i==0:v+=dt/2*a
        v+=dt/2*a;q+=dt*v;a_at(False);v+=dt/2*a;ys.append(float(q[-1]))
    eta=(dt/h)**2;a0=dt*dt*m*m+2*eta-2
    expect=np.array([eta,-a0*eta,(a0*a0-1)*eta+eta**3])
    z[name+'_impulso']={'medido':ys[:3],'exacto':expect.tolist(),'residuo':float(max(abs(ys[:3]-expect)))}
    assert np.max(abs(ys[:3]-expect))<2e-17
print(json.dumps(z,sort_keys=True,indent=2))
