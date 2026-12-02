"""Stability and a decision for the prepared-contact error refinement, without a new march."""
import gzip,hashlib,importlib.util,json
from pathlib import Path
import numpy as np
from numpy.polynomial import polynomial as P
from scipy.linalg import expm,eigh
HERE=Path(__file__).resolve().parent
PRE=HERE.parent/"oscilador_signado_chi_20261202"
s=importlib.util.spec_from_file_location("signo",PRE/"comparar.py")
p0=importlib.util.module_from_spec(s);s.loader.exec_module(p0)
q,p,a,r,m,z=p0.q,p0.p,p0.a,p0.r,p0.m,p0.z
MASS=np.array([m.mass2,m.mass2,m.mediator**2])
SHA="7d4003c57fa5501785edf5746790572db260f81e8ad30a3639fdca73a4c9a9bc"
LIMIT=[1.66414371e-6,1.84762579e-6]

def hk(vals):
    u,v,b=np.moveaxis(vals,-1,0)
    C=m.trilinear+m.mixed*b
    K=m.quartic*(u*u+v*v)+m.trilinear*b+.5*m.mixed*b*b
    return K+2*m.quartic*u*u,K+2*m.quartic*v*v,.5*m.mixed*(u*u+v*v),2*m.quartic*u*v,C*u,C*v

def hvec(H,x):
    d,e,f,b,c,g=H
    u,v,w=np.moveaxis(x,-1,0)
    return np.stack((d*u+b*v+c*w,b*u+e*v+g*w,c*u+g*v+f*w),axis=-1)

def control():
    g=p.by.Cylinder(3,4,1.)
    shape=(len(g.r),len(g.z));n=np.prod(shape)
    w=np.sqrt(np.broadcast_to(g.weight,shape)).ravel()
    L=np.column_stack([g.lap(e.reshape(shape)).ravel() for e in np.eye(n)])
    L=w[:,None]*L/w[None,:]
    np.testing.assert_allclose(L,L.T,atol=1e-14)
    vals,S=eigh(-L)
    assert vals.min()>0
    rng=np.random.default_rng(8903);pvec,v=rng.normal(size=(2,n))
    er=[]
    for ms in MASS[[0,2]]:
        om=np.sqrt(vals+ms);a,b=S.T@pvec,S.T@v
        en=np.sum((om*a)**2+b*b)
        for t in (.02,.04,4.,40.):
            pos=np.cos(t*om)*a+np.sin(t*om)/om*b
            vel=-om*np.sin(t*om)*a+np.cos(t*om)*b
            er.append(abs(np.sum((om*pos)**2+vel*vel)/en-1))
        K=-L+ms*np.eye(n)
        block=np.block([[np.zeros_like(K),np.eye(n)],[-K,np.zeros_like(K)]])
        ref=expm(.04*block)@np.r_[pvec,v]
        cu=np.r_[S@(np.cos(.04*om)*a+np.sin(.04*om)/om*b),S@(-om*np.sin(.04*om)*a+np.cos(.04*om)*b)]
        np.testing.assert_allclose(cu,ref,rtol=1e-11,atol=1e-11)
    return dict(celdas=int(n),lambda_laplaciano=[float(vals.min()),float(vals.max())],deriva_energia_max=float(max(er)))

def checks(g,D,R,d,ph):
    x,v,H,base,rd,rr,_=p.setup(g,d,D,R,ph)
    ac=a.Accounting(g,H,base,rd,rr)
    b,xp=q.jet(g,ac.B,ac.U,x,v)
    b2,_=q.jet(g,*q.evalu(b,xp,.02))
    result=[]
    for poly in (b,b2):
        # Path tube contains the segment joining the measured reference and actual base.
        B=P.polyval(.02/r.T,abs(poly))+z.EPS
        Hwork=hk(B)
        aa,bb,cc,ab,az,bz=Hwork
        rate=np.sqrt((aa*aa+ab*ab+az*az)/MASS[0]+(bb*bb+ab*ab+bz*bz)/MASS[1]+(cc*cc+az*az+bz*bz)/MASS[2])/2
        regimes=[np.ones_like(rd,dtype=bool),((rd>12)&(rr>12)),abs(rd-60)<=2,abs(rr-40)<=2]
        sup=[float(np.max(rate[w])) for w in regimes]
        # Smooth supported trial directions bound the instantaneous norm from below at segment start.
        lower=0.
        Hz=hk(poly[0])
        for rad in (rd,rr):
            for sigma in (.7,1.4,2.8):
                shape=np.exp(-(rad/sigma)**2)[...,None]
                for unit in np.eye(3):
                    y=shape*unit
                    Dy=hvec(Hz,y)
                    normK=sum(g.inner(y[...,i],MASS[i]*y[...,i]-g.lap(y[...,i])) for i in range(3))
                    num=sum(g.inner(Dy[...,i],Dy[...,i]) for i in range(3))
                    lower=max(lower,.5*np.sqrt(num/normK))
        assert 0<lower<=sup[0]
        result.append(dict(lognorm_global_superior=sup[0],testigo_instantaneo_inferior=lower,
                        lognorm_regiones_diagnostico=sup[1:],
                        factor_local_por_tasa_uniforme=float(np.exp(.02*sup[0]))))
    return result

def main():
    ctr=control()
    assert hashlib.sha256((PRE/"resultado.json.gz").read_bytes()).hexdigest()==SHA
    prev=json.loads(gzip.decompress((PRE/"resultado.json.gz").read_bytes()))
    dep=json.loads((HERE.parent/"contacto_interno_20261126/resultado.json").read_text())["insumos"]
    def state(rel):return p.by.State(p.by.ROOT/rel,dep[rel])
    R=state("checkpoints/Reserva/paso2_20261117/datos/preparacion.npz")
    g=p.by.Cylinder(160,224,.5)
    cases=[]
    for c in ("gota_a010","gemelo"):
        D=state(f"checkpoints/Reserva/paso3_20261118/datos/dt0005/{c}/tau300.npz")
        for ph in (1,-1):
            cases.append(dict(caso=c,fase=ph,segmentos=checks(g,D,R,80,ph)))
            print(c,ph,flush=True)
    total=np.array(prev["cota_primero"])+np.asarray(prev["segundo_signado"]["cota"])
    out=dict(antecedente_sha256_gzip=SHA,control=ctr,casos=cases,d=80,malla=.5,
        alcance_signado_previo=.04,ventana_de_mision=[0,40],n_tramos_a_002=2000,
        minimos=LIMIT,presupuesto_temporal_relativo=(total/np.asarray(LIMIT)).tolist(),
        presupuesto_cribado=(.1*np.asarray(LIMIT)).tolist(),extiende_ventana=False,
        cierra_refinamiento=True,piloto=False)
    (HERE/"resultado.json").write_text(json.dumps(out,separators=(",",":"),allow_nan=False)+"\n")
if __name__=="__main__":main()
