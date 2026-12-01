"""Descomposición discreta del residuo archivado, no simulación M2."""
import ctypes, gzip, hashlib, importlib.util, json, subprocess, tempfile
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/"tangente_chi_preparado_20261201"
s=importlib.util.spec_from_file_location("pantalla",OLD/"probar.py")
p=importlib.util.module_from_spec(s);s.loader.exec_module(p)
OLD_HASH="caaa0a4c89ba49f3355951038ea0dbc596c8e6a805c9d109c7b18662536c6e48"
m=p.m
S=p.S2

def stack(a,b):
    return np.stack((S*a.real,S*a.imag,b),axis=-1)

def dot(a,b):
    return np.einsum("...i,...i->...",a,b)

def complex_phi(x):
    return (x[...,0]+1j*x[...,1])/S

def wedge(a,b):
    return (complex_phi(a).conj()*complex_phi(b)).imag*2

class Accounting:
    def __init__(self,g,H,base,rd,rr):
        self.g=g; self.H=H
        self.B=B=stack(base[0],base[2]);self.U=U=stack(base[1],base[3])
        A,Ad,Z,Zd=base
        s=abs(A)**2;sd=2*(A.conj()*Ad).real
        C=m.trilinear+m.mixed*Z
        K=m.mass2+2*m.quartic*s+m.trilinear*Z+.5*m.mixed*Z**2
        self.G=stack(K*A,(m.mediator**2+m.mixed*s)*Z+m.trilinear*s)
        self.LB=self.lap(B); self.LU=self.lap(U)
        self.F=self.LB-self.G
        self.w=g.weight
        self.h=g.dx
        self.gr=2*np.pi*(g.r[:-1]+g.dx/2)
        self.gz=g.weight/g.dx**2
        D,R=rd<60.,rr<40.
        self.masks=np.stack((D,R))
        self.select=self.masks.reshape(2,-1).astype(float)
        self.dr=np.diff(self.masks.astype(np.int8),axis=1)
        self.dz=np.diff(self.masks.astype(np.int8),axis=2)
        self.DBr,self.DBz=self.diff(B)
        self.DUr,self.DUz=self.diff(U)
        self.Bavg=self.avg(B); self.Uavg=self.avg(U)
        Fr,Fi=A.real,A.imag; Vr,Vi=Ad.real,Ad.imag
        kd=2*m.quartic*sd+C*Zd
        cd=m.mixed*Zd
        self.Hd=np.stack((kd+8*m.quartic*Fr*Vr,kd+8*m.quartic*Fi*Vi,m.mixed*sd,
            4*m.quartic*(Vr*Fi+Fr*Vi),S*(cd*Fr+C*Vr),S*(cd*Fi+C*Vi)),axis=-1)

    def lap(self,x):
        return np.stack([self.g.lap(x[...,i]) for i in range(3)],axis=-1)

    @staticmethod
    def diff(x):
        return np.diff(x,axis=0),np.diff(x,axis=1)

    @staticmethod
    def avg(x):
        return ((x[:-1]+x[1:])*.5,(x[:,:-1]+x[:,1:])*.5)

    def sum_(self,arr):
        return (self.select@arr.reshape(-1,arr.shape[-1]))

    def edge(self,X,Y,Dx,Dy):
        cr=self.gr*dot(Dx[0],Dy[0]);cz=self.gz*dot(Dx[1],Dy[1])
        out=np.zeros_like(cr,shape=X.shape[:2])
        out[:-1]+=.5*cr;out[1:]+=.5*cr
        out[:,:-1]+=.5*cz;out[:,1:]+=.5*cz
        out[-1]+=4*np.pi*(self.g.r[-1,0]+self.h/2)*dot(X[-1],Y[-1])
        for k in (0,-1):out[:,k]+=2*self.gz[:,0]*dot(X[:,k],Y[:,k])
        return out

    def measure(self,x,v,a):
        B,U,G,LB=self.B,self.U,self.G,self.LB
        Lx=self.lap(x)
        Dx=self.diff(x);Dv=self.diff(v);xa=self.avg(x);va=self.avg(v)
        DB=(self.DBr,self.DBz);DU=(self.DUr,self.DUz)
        def faces(i,g):
            return np.stack((-g*(dot(va[i],DB[i])+dot(self.Uavg[i],Dx[i])),
                             -g*(wedge(xa[i],DB[i])+wedge(self.Bavg[i],Dx[i]))),axis=-1)
        fr,fz=faces(0,self.gr),faces(1,self.gz)
        # Forward face flux exits low-index cell and enters high-index cell.
        j=-np.einsum("ijk,jkl->il",self.dr,fr)-np.einsum("ijk,jkl->il",self.dz,fz)
        deriv=self.sum_(np.stack(((dot(U,a)+dot(G,v))*self.w+self.edge(B,v,DB,Dv),
                                  (wedge(v,U)+wedge(B,a))*self.w),axis=-1))
        ag=a-Lx
        se=(dot(U,ag)+dot(G-LB,v))*self.w-self.edge(U,x,DU,Dx)
        sq=(wedge(v,U)-wedge(x,LB)+wedge(B,ag))*self.w
        source=self.sum_(np.stack((se,sq),axis=-1))
        # Terms added to the derivative if B'=U and U'=LB-G at this snapshot.
        added_e=(dot(self.F,v)-dot(U,ag))*self.w+self.edge(U,x,DU,Dx)
        added_q=(wedge(U,v)+wedge(x,self.F))*self.w
        added=self.sum_(np.stack((added_e,added_q),axis=-1))
        return j,source,deriv+j-source,source+added

def load_integral(path):
    subprocess.run(["cc","-O3","-std=c11","-ffp-contract=off","-shared","-fPIC",str(HERE/"marchar_integral.c"),"-o",str(path)],check=True)
    f=ctypes.CDLL(str(path)).march_integral
    ptr=np.ctypeslib.ndpointer(dtype=np.float64,flags="C_CONTIGUOUS")
    f.argtypes=[ctypes.c_int]*3+[ctypes.c_double]*2+[ptr]*5
    f.restype=None
    return f

def replay(f,g,D,R,old,stride):
    d,phase,dt=old["d"],old["fase"],old["dt"]
    x,v,H,base,rd,rr,el=p.setup(g,d,D,R,phase)
    account=Accounting(g,H,base,rd,rr)
    a=p.action(g,H,x)
    initial=p.inventory(g,H,base,x,v,rd,rr)
    x0=x.copy();v0=v.copy();intx=np.zeros_like(x)
    final_time=round(4/dt)
    curr=np.stack(account.measure(x,v,a))
    total=np.zeros_like(curr);inst=np.max(abs(curr[2:]),axis=0)
    for it in range(4,final_time+1,4):
        f(*x.shape[:2],4,dt,g.dx,H,x,v,a,intx)
        if it%stride==0 or it==final_time:
            nxt=np.stack(account.measure(x,v,a))
            interval=(it-(it-1)//stride*stride)*dt
            total+=.5*(curr+nxt)*interval
            curr=nxt
            inst=np.maximum(inst,np.max(abs(curr[2:]),axis=0))
    final=p.inventory(g,H,base,x,v,rd,rr)
    np.testing.assert_array_equal(initial,old["inventario0"])
    np.testing.assert_array_equal(final,old["inventario4"])
    hd=np.max(np.abs(account.Hd),axis=(0,1))
    peak_delta=np.max(abs(account.F),axis=(0,1))
    delta=final-initial
    delta=np.stack((delta[:2].sum(axis=0),delta[1:3].sum(axis=0)))
    smooth=np.asarray(old["registros"][-1]["integrado"])
    fint,sint,lint,cint=account.measure(intx,x-x0,v-v0)
    exact=delta+fint-sint
    np.testing.assert_allclose(exact,0,rtol=0,atol=1e-16)
    closure=delta+total[0]-total[1]
    return dict(d=d,donante=old["donante"],fase=phase,malla=g.dx,dt=dt,paso_balance=dt*stride,
                delta=delta.tolist(),esfera=smooth.tolist(),caras=total[0].tolist(),fuente=total[1].tolist(),
                esfera_menos_caras=(smooth-total[0]).tolist(),residuo_trapecio=closure.tolist(),
                caras_momento=fint.tolist(),fuente_momento=sint.tolist(),
                esfera_menos_caras_momento=(smooth-fint).tolist(),residuo_momento=exact.tolist(),
                residuo_identidad_inst=inst.tolist(),max_dH0_dt=hd.tolist(),max_abs_acel_base=peak_delta.tolist())

def main():
    raw=gzip.decompress((OLD/"resultado.json.gz").read_bytes())
    assert hashlib.sha256(raw).hexdigest()==OLD_HASH
    receipt=json.loads(raw)
    dep=json.loads((HERE.parent/"contacto_interno_20261126/resultado.json").read_text())["insumos"]
    def state(rel):return p.by.State(p.by.ROOT/rel,dep[rel])
    R=state("checkpoints/Reserva/paso2_20261117/datos/preparacion.npz")
    ds={c:state(f"checkpoints/Reserva/paso3_20261118/datos/dt0005/{c}/tau300.npz") for c in ("gota_a010","gemelo")}
    rows=[]
    with tempfile.TemporaryDirectory() as t:
        f=load_integral(Path(t)/"marchar_integral.so")
        for old in receipt["casos"]:
            d,c,ph,mesh,step=(old[k] for k in ("d","donante","fase","malla","dt"))
            if ph==0 or step!=.005 or (mesh==1. and d!=80):continue
            g=p.by.Cylinder(160,224,mesh)
            rows.append(replay(f,g,ds[c],R,old,16))
            if d==80 and mesh==.5:
                rows.append(replay(f,g,ds[c],R,old,8))
            print(d,c,ph,mesh,flush=True)
    keys=["delta","esfera","caras","fuente","esfera_menos_caras","residuo_trapecio","caras_momento","fuente_momento","esfera_menos_caras_momento","residuo_momento"]
    groups={}
    for r in rows:groups.setdefault(tuple(r[k] for k in ("d","malla","dt","paso_balance")),[]).append(r)
    out=[]
    for (d,mesh,step,span),rs in groups.items():
        assert len(rs)==4
        weights=[.5*r["fase"]*(1 if r["donante"]=="gota_a010" else -1) for r in rs]
        out.append(dict(d=d,malla=mesh,dt=step,paso_balance=span,**{k:np.einsum("i,i...->...",weights,[r[k] for r in rs]).tolist() for k in keys}))
    assert max(np.max(r["residuo_identidad_inst"]) for r in rows)<2e-16
    result=dict(archivo_anterior_sha256=OLD_HASH,alcance="diagnóstico del balance semidiscreto congelado s<=4; no acota M2",m2_completo=False,piloto=False,canales=["E","Q"],superficies=["donante_r60","receptora_r40"],casos=rows,contrastes=out)
    (HERE/"resultado.json").write_text(json.dumps(result,separators=(",",":"),allow_nan=False)+"\n")
if __name__=="__main__":main()
