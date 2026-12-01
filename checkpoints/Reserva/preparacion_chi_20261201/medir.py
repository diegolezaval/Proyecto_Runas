"""Inventario y chorros de arranque de χ preparado, sin evolución de M2."""
import csv,json,sys
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
import numpy as np
from scipy.interpolate import RectBivariateSpline
from scipy.special import roots_legendre
HERE=Path(__file__).resolve().parent
RES=HERE.parent
SRC=RES/"respuesta_chi_contacto_20261126"
s=spec_from_file_location("respuesta_previa",SRC/"respuesta.py");by=module_from_spec(s);s.loader.exec_module(by)
m=by.m
RADIUS=60.
THRESHOLDS=[1.66414371e-6,1.84762579e-6]
MESH=(("gruesa",160,224,1.),("fina",160,224,.5),("amplia",192,256,.5))

def volume(grid,chi,w,wt,V,density,rd):
    W=grid.weight
    # Exact discrete difference with linear, elastic and kinetic terms kept separate.
    mass=W*((V*chi[0]+m.trilinear*density)*w+.5*V*w*w+chi[1]*wt+.5*wt*wt)
    h=grid.dx
    a,b=np.diff(chi[0],axis=0),np.diff(w,axis=0)
    rad=2*np.pi*(grid.r[:-1]+h/2)*(a*b+.5*b*b)
    a,b=np.diff(chi[0],axis=1),np.diff(w,axis=1)
    axi=W/h**2*(a*b+.5*b*b)
    mass[1:]+=.5*rad;mass[:-1]+=.5*rad
    mass[:,1:]+=.5*axi;mass[:,:-1]+=.5*axi
    mass[-1]+=4*np.pi*(grid.r[-1,0]+h/2)*(chi[0][-1]*w[-1]+.5*w[-1]**2)
    for k in (0,-1):
        mass[:,k]+=2*W[:,0]/h**2*(chi[0][:,k]*w[:,k]+.5*w[:,k]**2)
    # Ambiguity when assigning discrete cell entries crossing the sphere.
    # This only encloses the mass entries with the declared split of face terms.
    pad=h/np.sqrt(2)
    ext=rd>=RADIUS
    sure=rd-pad>=RADIUS
    cut=(rd+pad>=RADIUS)&~sure
    rnd=2e-13*float(np.abs(mass).sum())
    return float(mass.sum()),float(mass[ext].sum()),[
        float(mass[sure].sum()+np.minimum(mass[cut],0.).sum()-rnd),
        float(mass[sure].sum()+np.maximum(mass[cut],0.).sum()+rnd)]

def traces(grid,d,donor,rec,w,wt,phase,n):
    mu,q=roots_legendre(n)
    u=np.sqrt(1-mu**2)
    r=RADIUS*u; z=RADIUS*mu-d/2
    rr=np.sqrt(RADIUS**2+d*d-2*RADIUS*d*mu)
    cos=(RADIUS-d*mu)/rr
    fd,_,dd,zd,vd=donor.sample(np.full_like(r,RADIUS))
    fr,_,dr,zr,vr=rec.sample(rr)
    chi=zd+zr; vel=vd+vr
    der=donor.neutral(RADIUS,1)[0]+np.where(rr<rec.edge,rec.neutral(np.minimum(rr,rec.edge),1)[0]*cos,0.)
    rot=1j*phase
    phi=fd+rot*fr; pd=dd+rot*dr*cos
    # Even parity in cylindrical r enforces a regular axis for traces.
    frad=grid.r[:,0]; rad=np.r_[-frad[2::-1],frad]
    def spline(a):return RectBivariateSpline(rad,grid.z,np.concatenate((a[2::-1,:],a),axis=0))
    sw=spline(w); sv=spline(wt)
    a=sw.ev(r,z); at=sv.ev(r,z)
    ar=u*sw.ev(r,z,dx=1)+mu*sw.ev(r,z,dy=1)
    nder=-m.mixed*der*a-(m.trilinear+m.mixed*chi+m.mixed*a)*ar
    k=-(m.trilinear+m.mixed*chi+.5*m.mixed*a)*a
    j=-2*np.imag(phi.conj()*pd)
    # Φ and Φdot unchanged: same j_Q and j_Qdot at the common initial state.
    # The first affected derivative is j_Qddot, not the second-order change in integral.
    ddq=-2*np.imag((k*phi).conj()*pd+phi.conj()*(k*pd+nder*phi))
    np.testing.assert_allclose(ddq,2*k*j,rtol=1e-11,atol=2e-33)
    base=-vel*der
    full=-(vel+at)*(der+ar)
    delta=-vel*ar-at*der-at*ar
    assert np.all(abs(full-base-delta)<=2e-14*(abs(full)+abs(base)+abs(delta))+1e-35)
    area=2*np.pi*RADIUS**2*q
    return [float(area@j),0.,0.,float(area@delta),float(area@ddq)]

def main():
    deps=json.loads((RES/"contacto_interno_20261126/resultado.json").read_text())["insumos"]
    def state(p):return by.State(by.ROOT/p,deps[p])
    rec=state("checkpoints/Reserva/paso2_20261117/datos/preparacion.npz")
    pin=json.loads((SRC/"resultado.json").read_text())
    assert by.digest(SRC/"medidas.csv")==pin["sha256_csv"]
    old={(z["dt"],z["donante"],int(z["d"]),z["malla"],int(z["fase"])):z
         for z in csv.DictReader((SRC/"medidas.csv").open())}
    rows=[]
    for dt in ("dt0005","dt001"):
      for who in ("gota_a010","gemelo"):
        donor=state(f"checkpoints/Reserva/paso3_20261118/datos/{dt}/{who}/tau300.npz")
        for sep in (80,100,120):
          for name,R,L,h in MESH:
            grid=by.Cylinder(R,L,h)
            dr=np.hypot(grid.r,grid.z+sep/2); rr=np.hypot(grid.r,grid.z-sep/2)
            D,Z=by.isolated(donor,dr); A,Y=by.isolated(rec,rr)
            sd,sr=by.density_jet(*D),by.density_jet(*A)
            chi=tuple(a+b for a,b in zip(Z,Y))
            for phase in (-1,1):
                B=tuple(1j*phase*a for a in A); phi=tuple(a+b for a,b in zip(D,B))
                I=tuple(2*a.real for a in by.product(tuple(x.conj() for x in D),B))
                dens=by.density_jet(*phi)
                src=tuple(-m.trilinear*i-m.mixed*(a+b+c)
                          for i,a,b,c in zip(I,by.product(sd,Y),by.product(sr,Z),by.product(I,chi)))
                V=m.mediator**2+m.mixed*dens[0]
                w,e0=grid.solve(V,src[0])
                wt,e1=grid.solve(V,src[1]-m.mixed*dens[1]*w)
                E,ext,interval=volume(grid,chi,w,wt,V,dens[0],dr)
                ref=float(old[dt,who,sep,name,phase]["energia_montaje_incremental"])
                np.testing.assert_allclose(E,ref,rtol=3e-10,atol=3e-19)
                assert interval[0]<=ext<=interval[1]
                a=traces(grid,sep,donor,rec,w,wt,phase,512)
                b=traces(grid,sep,donor,rec,w,wt,phase,1024)
                rows.append(dict(dt=dt,donante=who,d=sep,malla=name,fase=phase,
                  energia_montaje=E,energia_archivada=ref,exterior_r60=ext,intervalo_celdas=interval,
                  gasto_reversible_positivo=max(E,0.),retiro_modelado=max(-E,0.),rel_eliptico=max(e0,e1),
                  chorro=b,error_cuadratura=[abs(x-y) for x,y in zip(a,b)]))
    index={(r["dt"],r["donante"],r["d"],r["malla"],r["fase"]):r for r in rows}
    contrasts=[]
    for dt in ("dt0005","dt001"):
     for sep in (80,100,120):
      for name,*_ in MESH:
        z=[index[dt,c,sep,name,p] for c,p in (("gota_a010",1),("gota_a010",-1),("gemelo",1),("gemelo",-1))]
        coeff=np.array([.5,-.5,-.5,.5])
        f=lambda k: np.asarray([q[k] for q in z])
        contrasts.append(dict(dt=dt,d=sep,malla=name,energia_montaje=float(coeff@f("energia_montaje")),
          exterior_r60=float(coeff@f("exterior_r60")),chorro=(coeff@f("chorro")).tolist(),
          error_cuadratura=(abs(coeff)@f("error_cuadratura")).tolist()))
    assert len(rows)==72 and len(contrasts)==18
    out=dict(umbral=THRESHOLDS,r=RADIUS,phi_y_velocidad_inalteradas=True,
      delta_exterior_carga_inicial=0.,orden_chorro=["j_Q_control","delta_j_Q","delta_derivada_j_Q",
        "delta_j_E","delta_segunda_derivada_j_Q"],rows=rows,contrastes=contrasts,
      energia_montaje_error_abs=max(abs(x["energia_montaje"]-x["energia_archivada"]) for x in rows),
      evolucion=False,piloto=False,prediccion_entrega="indeterminada")
    (HERE/"resultado.json").write_text(json.dumps(out,separators=(",",":"),allow_nan=False)+"\n")
if __name__=="__main__":main()
