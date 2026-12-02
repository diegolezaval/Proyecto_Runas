"""Replay the published RK4 path with a signed low-degree residual envelope."""
import ctypes as ct
import gzip,hashlib,importlib.util,json,subprocess,tempfile
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/"rk4_hermite_chi_20261202"
spec=importlib.util.spec_from_file_location("rk_publicado",OLD/"ejecutar.py")
e=importlib.util.module_from_spec(spec);spec.loader.exec_module(e)
PROTO="3409b08b249289e831f86d4de5120a45e760d09a4086de9c7acb1cc54f55fd35"
ARCH="126d348776f6d9c744d150df2146d48f144c37e41c92c775871862f372db4ac2"
EPS=np.finfo(float).eps
GOAL=8.52e-4
GUARD=r'''
/* a0,a1,a2, total and tail describe the actual represented coefficient polynomial.
   For an interior vertex, |a1|<=2|a2| bounds the quotient by |a2|.
   64 eps times the sum of magnitudes protects the finite sequence of operations;
   the unchanged archive guard separately protects residual construction. */
static inline double better_bound(double a0,double a1,double a2,double tail,double total,
                                  double guard,double old) {
    long double a=a0,b=a1,c=a2;
    long double sup=fmaxl(fabsl(a),fabsl((a+b)+c));
    if(c!=0 && ((b>0 && c<0)||(b<0 && c>0)) && fabsl(b)<2*fabsl(c)){
        sup=fmaxl(sup,fabsl(a-b*b/(4*c)));
    }
    long double scale=fabsl(a)+fabsl(b)+fabsl(c)+(long double)tail;
    long double candidate=sup+(long double)tail+(long double)guard+
              64*DBL_EPSILON*(scale+(long double)total+(long double)guard);
    return fmin(old,nextafter((double)candidate,INFINITY));
}
'''
def derive():
    orig=(OLD/"residuo.c").read_text()
    replacements={
      "\nvoid residual(":"\n"+GUARD+"\nvoid residual(",
      "uint64_t *hash,double *all)":"uint64_t *hash,double *all,double *improved)",
      "double total=0,sc=0,xx=0;":"double total=0,sc=0,xx=0,low[3]={0},tail=0;",
      "total+=v;sc+=":"if(t<3)low[t]=val; else tail+=v;\n          total+=v;sc+=",
      "env[6*i+d]=total+128*DBL_EPSILON*(sc+xx*(dti+M2+fabs(c)+1.));":
      "double guard=128*DBL_EPSILON*(sc+xx*(dti+M2+fabs(c)+1.));\n"
      "        env[6*i+d]=total+guard;\n"
      "        improved[6*i+d]=better_bound(low[0],low[1],low[2],tail,total,guard,env[6*i+d]);"
    }
    for old,new in replacements.items():
        assert orig.count(old)==1,old
        orig=orig.replace(old,new)
    return orig+"\ndouble test_bound(double a,double b,double c){return better_bound(a,b,c,0,fabs(a)+fabs(b)+fabs(c),0,INFINITY);}\n"

class Kernel(e.Kernel):
    def __init__(self,lib,g):
        super().__init__(lib,g)
        lib.residual.argtypes=[ct.c_int]*2+[ct.c_double]*7+[ct.c_void_p]*6
    def bounds(self,h,all_=None):
        prev=np.empty_like(h[0]);new=np.empty_like(prev);stats=np.empty((10,6));words=np.empty(2,dtype=np.uint64)
        self.lib.residual(*self.args,e.DT,*self.par,h.ctypes.data,prev.ctypes.data,stats.ctypes.data,
          words.ctypes.data,all_.ctypes.data if all_ is not None else None,new.ctypes.data)
        return prev,new,stats,[f"{int(v):016x}" for v in words]

def control(lib):
    t=lib.test_bound;t.argtypes=[ct.c_double]*3;t.restype=ct.c_double
    expected=[((0.,1.,-1.),.25),((0.,-1.,1.),.25),((1.,-4.,4.),1.),((1.,2.,0.),3.),((-1.,0.,1.),1.)]
    ans=[t(*a) for a,b in expected]
    assert all(b<=c<=b+1e-12 for c,(_,b) in zip(ans,expected))
    # Entire signed tensors and published algorithm equivalence are checked here
    # on a manufactured grid, and real-step digests against the archive below.
    return ans

def propagate(g,hist,n,rmax,ymax,sp,nom):
    op,L,row=e.sg.operator(g,ymax[None,...,:3])
    w=e.sg.weights(0,e.W); rb,rx=np.split(rmax,2,axis=-1)
    br,vr=hist[0].sources(n)
    eb=e.close(op,row,br+w*rb);f=op(eb)+rb
    ub=vr+e.W*f
    mix=L[...,None]*np.linalg.norm(ymax[...,3:],axis=-1,keepdims=True)
    rt=rx+mix*eb.sum(axis=-1,keepdims=True)
    xr,xvr=hist[1].sources(n)
    ex=e.close(op,row,xr+w*rt);gnew=op(ex)+rt; ux=xvr+e.W*gnew
    hist[0].push(n,f);hist[1].push(n,gnew)
    c=np.array([o.bound(no,(eb,ub,ex,ux)) for o,no in zip(sp,nom)])
    pos=np.linalg.norm(eb,axis=-1)
    peak=np.unravel_index(np.argmax(pos),pos.shape)
    return float(pos[peak]),c,[int(i) for i in peak]

class Case(e.Case):
    def sample(self,n,pub,initial=False):
        r0=np.zeros_like(self.x);r1=np.zeros_like(self.x);ymax=np.zeros_like(self.x)
        stats=np.zeros((10,6));hashes=[];flux=np.zeros((2,2));nom=np.zeros((2,6,512,3))
        for j in range(e.STEPS):
            x,v=self.k.advance(self.x,self.v)
            h=e.hermite(self.x,self.v,x,v)
            a,b,cs,digest=self.k.bounds(h)
            np.maximum(stats,cs,out=stats)
            if initial:np.maximum(r0,a,out=r0)
            np.maximum(r1,b,out=r1);np.maximum(ymax,abs(h).sum(axis=0),out=ymax)
            hashes.append(digest)
            for i,s in enumerate(self.sp):
                fl,sc=s.step(h);flux[i]+=fl;np.maximum(nom[i],sc,out=nom[i])
            self.x,self.v=x,v
        assert hashes==pub["huellas_coeficientes_por_paso"],(self.name,self.ph,n,"hash")
        np.testing.assert_array_equal(stats,pub["max_por_grado_y_campo"])
        np.testing.assert_array_equal(flux,pub["flujo"])
        if initial:
            prev,u,loc=propagate(self.g,[e.History(self.x[...,:3].shape) for _ in (0,1)],n,r0,ymax,self.sp,nom)
            tolerance=max(1e-22,256*EPS*pub["tubo"])
            assert abs(prev-pub["tubo"])<=tolerance,(prev,pub["tubo"])
            np.testing.assert_allclose(u,pub["cota"],rtol=256*EPS,atol=1e-28)
        pos,c,where=propagate(self.g,self.hist,n,r1,ymax,self.sp,nom)
        before=np.asarray(pub["cota"])
        assert np.all(c<=before+np.maximum(1e-28,256*EPS*before)),(self.name,self.ph,n,c,before)
        assert pos<=pub["tubo"]+max(1e-22,256*EPS*pub["tubo"])
        self.total+=c;self.flow+=flux
        prefix=bool(np.all(abs(self.flow-self.old)<=self.total+1e-22)) if n==8 else None
        if n==8:assert prefix
        rec=dict(s=n*e.W,tubo_anterior=pub["tubo"],tubo_nuevo=pos,cota_anterior=pub["cota"],
            cota_nueva=c.tolist(),huellas=len(hashes),max_celda=where,prefijo_pasa=prefix,flujo=flux.tolist())
        self.rows.append(rec)
        if initial:
            return dict(reproducido=prev,publicado=pub["tubo"],nuevo=pos,margen=tolerance,
                descenso=prev-pos,mejora=bool(prev-pos>tolerance),max_celda_anterior=loc,
                max_fuente_base_anterior=np.max(r0[...,:3],axis=(0,1)).tolist(),
                max_fuente_base_nueva=np.max(r1[...,:3],axis=(0,1)).tolist())
        return rec

def main():
    assert hashlib.sha256((HERE/"PROTOCOLO.md").read_bytes()).hexdigest()==PROTO
    data=gzip.decompress((OLD/"resultado.json.gz").read_bytes())
    assert hashlib.sha256(data).hexdigest()==ARCH
    old=json.loads(data)
    dep=json.loads((HERE.parent/"contacto_interno_20261126/resultado.json").read_text())["insumos"]
    def state(rel):return e.p.by.State(e.p.by.ROOT/rel,dep[rel])
    R=state("checkpoints/Reserva/paso2_20261117/datos/preparacion.npz")
    g=e.p.by.Cylinder(160,224,.5)
    prev=old["casos"]
    with tempfile.TemporaryDirectory() as t:
        src=Path(t)/"residuo.c";lib=Path(t)/"residuo.so"
        src.write_text(derive())
        subprocess.run(["cc","-O3","-ffp-contract=off","-shared","-fPIC",str(src),"-o",str(lib),"-lm"],check=True)
        cd=ct.CDLL(str(lib));checks=control(cd); k=Kernel(cd,g)
        def make(v):
            name=v["caso"]; phase=v["fase"]
            D=state(f"checkpoints/Reserva/paso3_20261118/datos/dt0005/{name}/tau300.npz")
            return Case(g,k,D,R,name,phase,v["bloques"][7]["prefijo_rk_archivado"])
        assert (prev[0]["caso"],prev[0]["fase"])==("gota_a010",1)
        cases=[make(prev[0])]
        gate=cases[0].sample(1,prev[0]["bloques"][0],initial=True)
        print("PUERTA",gate,flush=True)
        summary=None
        if gate["mejora"]:
            cases.extend(make(v) for v in prev[1:])
            for n in range(1,81):
                for i,(c,v) in enumerate(zip(cases,prev)):
                    if n==1 and i==0:continue
                    c.sample(n,v["bloques"][n-1])
                bound=.5*sum(c.total for c in cases)
                assert np.all(bound<=.5*e.BUDGET)
                assert max(c.rows[-1]["tubo_nuevo"] for c in cases)<e.TUBE
                if n%5==0 or n in (1,8,80):print(n,max(c.rows[-1]["tubo_nuevo"] for c in cases),bound.tolist(),flush=True)
            signed=.5*sum(c.ph*(1 if c.name=="gota_a010" else -1)*c.flow for c in cases)
            np.testing.assert_array_equal(signed,old["flujo_firmado"])
            largest=max(c.rows[-1]["tubo_nuevo"] for c in cases if c.name=="gota_a010")
            summary=dict(s=.4,peor_cargada=largest,objetivo=GOAL,objetivo_logrado=bool(largest<=GOAL),
                 flujo_firmado=signed.tolist(),cota_temporal_nueva=bound.tolist(),cota_temporal_anterior=old["cota_temporal"],
                 huellas_cotejadas=sum(j["huellas"] for c in cases for j in c.rows)*2,
                 prefijos_superficies_aprobados=all(c.rows[7]["prefijo_pasa"] for c in cases))
        result=dict(base_datos_sha256=ARCH,protocolo_sha256=PROTO,controles=checks,primera_puerta=gate,
             final=summary,casos=[dict(caso=c.name,fase=c.ph,bloques=c.rows) for c in cases],piloto=False)
        (HERE/"resultado.json").write_text(json.dumps(result,separators=(",",":"),allow_nan=False)+"\n")
if __name__=="__main__":main()
