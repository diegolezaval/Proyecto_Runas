"""Tabla intervalar sólo del cociente saliente y de sus dos sufijos.
No interpola la contracción de las retomas con Green."""
from prueba_bloques import *
from verificar import dct,scale,interp
from discos import error
from laplace import ray
from contextlib import contextmanager
import laplace,nodos
class Carta:
    def __init__(self,l,r,obs,J):
        self.l=l;self.r=r;self.mid=(l+r)/2;self.H=(r-l)/2
        s=I(min(lo(iv.sin(l)),lo(iv.sin(r))))
        radius=I('.124')*s
        rho=radius/self.H+iv.sqrt(1+(radius/self.H)**2)
        b=I('4.04')/6+I('.72')/J
        mu=b/(I('1.74')*s*J)
        norm=mu/(1-mu);small(norm,'.12')
        # En el tubo complejo, |1-q exp(-t)| >= s - (exp(.125s)-1).
        # Este último incremento es <= .134s por convexidad.
        small(iv.exp(I('.125'))-1,'.134')
        cf=I('1.134')/I('.866')*(1+norm)/(1-norm)
        ampl=[I('1.134')*(1+norm)/(1-norm)]
        tails=[I(0),I(0)]
        for rs,nn,cL,cR,vL,vR,L,R in obs:
            amp=(cR*vR*rs/(I('2479.5')*nn)-cL*vL*rs**4721/(I('2240.5')*nn))*rs**(J-2480)
            for k,v in enumerate((L,R)):
                tails[k]+=abs(v*amp)*cf/s
        ampl+=tails
        n=max(16,int(mp.ceil(hi(iv.ln(4*ampl[0]*I('1e35')/(rho-1))/iv.ln(rho)))))
        assert n<=180
        X=[[],[],[]];start=perf_counter()
        for j in range(n+1):
            p=self.mid+self.H*iv.cos(iv.pi*j/n)
            z=unit(p);e=4*iv.sin(p/2)**2
            data,_,_=(ray(z,e,J,obs) if hi(z.imag)<M('.019') else borde(z,e,J,obs,18))
            for a,v in zip(X,data):a.append(v)
        self.tempo=perf_counter()-start
        A=scale(n)
        self.poly=[];self.rad=[];self.der=[]
        for a,b in zip(X,ampl):
            v,d=error(b,rho,n)
            nod=bigger(*(rad(z) for z in a))
            self.poly.append(dct(list(map(center,a)),A))
            self.rad.append(2*n*nod+v)
            self.der.append((2*sum(j*j for j in range(1,n+1))*nod+d)/self.H)
        for u in self.rad:small(u,'1e-31')
        self.stats=dict(grado=n,rho_min=snap(rho,upper=False),radios=list(map(snap,self.rad)),
            error_derivadas_p=list(map(snap,self.der)),majorantes=list(map(snap,ampl)))
    def eval(self,p):
        t=(p-self.mid)/self.H
        assert hi(abs(t))<M('1.00000000000000001')
        return [ball(interp(a,t),r) for a,r in zip(self.poly,self.rad)]
    @contextmanager
    def substitute(self,p):
        fn=lambda *a: (self.eval(p),bigger(*self.rad),bigger(*self.rad))
        ray0,borde0=laplace.ray,nodos.borde
        laplace.ray=nodos.borde=fn
        try:yield
        finally:laplace.ray,nodos.borde=ray0,borde0
def main():
    repo,raw,out=map(Path,sys.argv[1:4]);x=partition();k=len(x)//2
    spans=dict(masa=(x[0],x[1]),centro=(x[k]-I('.0002'),x[k]),alto=(x[-2],x[-1]))
    cases={};cost={};archive={}
    with tempfile.TemporaryDirectory() as d:
        s=Reloj(repo,raw,d)
        for tag,(l,r) in spans.items():
            chart=Carta(l,r,s.obs,s.J)
            rows=[];tt=[]
            for weight in ('0.091','0.345','0.721','0.933'):
                p=l+(r-l)*I(weight)
                st=perf_counter(); ref=s.node(p);dc=s.time.copy()
                with chart.substitute(p):est=s.node(p);tc=s.time.copy()
                count=0;h=[]
                for key,vals in est['caras'].items():
                    old=ref['caras'][key]
                    for f in ('R','L','d'):
                        aa,bb=[cx(u[f]) for u in old],[cx(u[f]) for u in vals]
                        for a,b in [*zip(aa,bb),(aa[1]-aa[0],bb[1]-bb[0])]:
                            check(a,b);count+=1;h.append(abs(center(a)-center(b)))
                rows.append(dict(p=box(p),solapamientos=count,diferencia_max_centros=snap(bigger(*h))))
                tt.append(dict(referencia=dc,con_tabla=tc))
            cases[tag]=dict(p0=box(l),p1=box(r),controles=rows,**chart.stats)
            archive[tag]=dict(coef=[[pair(a,110) for a in coef] for coef in chart.poly],rad=[snap(a,80) for a in chart.rad])
            cost[tag]=dict(preparar_s=chart.tempo,detalles=tt)
            print(tag,chart.stats,chart.tempo,tt,flush=True)
    save(out/'WEYL_CONTROL.json',dict(filas=cases,evalua_todo_el_panel=True,no_interpola_cara_interior=True))
    save(out/'WEYL_TIEMPO.json',cost)
    save(out/'CARTAS_EXTERIORES.json',archive)
if __name__=='__main__':main()
