"""Cota por bloques del Jacobiano medio aplicado al mismo error."""
import numpy as np


def gain(ext,centre,width,cap,units):
    d=ext.d
    box=np.broadcast_to(cap[:,None],centre.shape)
    q=[ext.mixed_radius(centre,width+s*box) for s in [0.,.5,1.]]
    M=d.blocks((q[0]+4*q[1]+q[2])/6)
    # Remove no reference width: it remains both in the mixed radius and
    # directly in the two canonical blocks of the trilinear term.
    amp=M[:,:2,:2]
    a=(amp[:,0,0]+amp[:,1,1]+np.hypot(amp[:,0,0]-amp[:,1,1],2*amp[:,0,1]))/2
    c=np.linalg.norm(M[:,:2,2],axis=1)
    h=M[:,2,2]
    g=abs(d.p.m.trilinear)
    P=np.linalg.norm(width[:,:2]*units[:2],axis=1)
    Y=width[:,2]
    upper=np.zeros_like(cap)
    A=a+g*Y
    C=c+g*P
    B=g*cap
    edges=np.linspace(0.,1.,65)
    for l,u in zip(edges[:-1],edges[1:]):
        t=(l+u)/2
        f,k=np.sqrt(t),np.sqrt(1-t)
        cross=f*k
        x=A*f+C*k+B*cross
        z=C*f+h*k+.5*B*t
        dx=.5*(A/f-C/k+B*(1-2*t)/cross)
        dz=.5*(C/f-h/k+B)
        # Concavity of both nonnegative block majorants: tangent bounds
        # hold throughout, and the norm of the affine pair is convex.
        for v in (l,u):
            xx=x+(v-t)*dx
            zz=z+(v-t)*dz
            assert np.all(xx>=0) and np.all(zz>=0)
            upper=np.maximum(upper,np.hypot(xx,zz))
    return upper*(1+5e-11)


def tests(ext,units):
    d=ext.d
    rng=np.random.default_rng(28625)
    n=d.g.n
    centre=rng.normal(0,2e-5,(n,3))
    width=rng.uniform(0,2e-5,(n,3))
    width[:n//2,2]*=.01
    cap=rng.uniform(1e-6,1e-4,n)
    limit=gain(ext,centre,width,cap,units)
    base=d.columnas.jac_box(centre,np.zeros_like(width))[0]
    worst=0.
    for j in range(16):
        e=rng.normal(size=(n,3))
        radius=cap*rng.uniform(.001,1,n)
        e*= (radius/np.linalg.norm(e,axis=1))[:,None]
        z=centre+rng.uniform(-1,1,(n,3))*width
        ev=[d.columnas.jac_box(z+s*e/units,np.zeros_like(width))[0] for s in
            (.5-1/np.sqrt(12),.5+1/np.sqrt(12))]
        res=d.blocks((ev[0]+ev[1])/2-base)
        val=np.linalg.norm(np.einsum("nij,nj->ni",res,e),axis=1)/radius
        assert np.all(val<=limit)
        worst=max(worst,float(max(val/limit)))
    return dict(muestras=16*n,max_ratio=worst)
