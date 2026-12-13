"""Control puntual en los dos tramos que dominan el mayorante. No integra."""
from cadena import *
from discos import error
from math import ceil
def main():
    repo,raw,out=map(Path,sys.argv[1:4])
    result={}; cost={}
    with tempfile.TemporaryDirectory() as a,tempfile.TemporaryDirectory() as b:
        g=Todo(repo,raw,a);f=Reloj(repo,raw,b)
        g._faces=g.faces;g.faces=[I(0),I(0)]
        for label,ls,rs in [('debajo','.019788','.019988'),('encima','.020012','.020212')]:
            l,r=I(ls),I(rs)
            t=perf_counter(); g.chart=Carta(l,r,g.obs,g.J)
            prep_w=perf_counter()-t
            t=perf_counter();g.fijar((l+r)/2,48);prep_h=perf_counter()-t
            H=(r-l)/2; R=I('.00025')
            small(R,lo(I('.018')*iv.sin(l)))
            b0=R/H
            rho=b0+iv.sqrt(1+b0*b0)
            peak=I('1e15')*iv.exp(154000*R)/iv.sin(l)**2
            d=max(24,ceil(hi(iv.ln(4*peak*I('1e24')/(rho-1))/iv.ln(rho))))
            small(error(peak,rho,d)[0],'1e-23')
            rows=[]; times=[]
            for j in range(d+1):
                p=(l+r)/2+(r-l)/2*iv.cos(iv.pi*j/d)
                A=g.node(p);B=f.node(p) if j in (0,d//4,d//2,3*d//4,d) else None
                rows.append(dict(p=box(p),residuo=A['control']['residuos'],caras=A['caras'],audit=audit(g,p,A,B) if B else None))
                times.append(dict(cadena=g.time.copy(),referencia=f.time.copy() if B else None))
            result[label]=dict(carta=g.chart.stats,filas=rows,grado=d,radio_elipse=snap(R),rho_min=snap(rho,upper=False))
            cost[label]=dict(tabla_s=prep_w,historia_s=prep_h,sitios=times)
            save(out/'ANCHOS.json',result)
            save(out/'ANCHOS_TIEMPO.json',cost)
            print(label,cost[label],flush=True)
if __name__=='__main__':main()
