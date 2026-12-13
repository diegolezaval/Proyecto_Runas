"""Control puntual en los dos tramos que dominan el mayorante. No integra."""
from cadena import *
def main():
    repo,raw,out=map(Path,sys.argv[1:4])
    result={}; cost={}
    with tempfile.TemporaryDirectory() as a,tempfile.TemporaryDirectory() as b:
        g=Todo(repo,raw,a);f=Reloj(repo,raw,b)
        g._faces=g.faces;g.faces=[I(0),I(0)]
        for label,ls,rs in [('debajo','.019976','.019988'),('encima','.020012','.020024')]:
            l,r=I(ls),I(rs)
            t=perf_counter(); g.chart=Carta(l,r,g.obs,g.J)
            prep_w=perf_counter()-t
            t=perf_counter();g.fijar((l+r)/2,24);prep_h=perf_counter()-t
            rows=[]; times=[]
            for j in range(65):
                p=(l+r)/2+(r-l)/2*iv.cos(iv.pi*j/64)
                A=g.node(p);B=f.node(p) if j in (0,17,32,49,64) else None
                rows.append(dict(p=box(p),residuo=A['control']['residuos'],caras=A['caras'],audit=audit(g,p,A,B) if B else None))
                times.append(dict(cadena=g.time.copy(),referencia=f.time.copy() if B else None))
            result[label]=dict(carta=g.chart.stats,filas=rows)
            cost[label]=dict(tabla_s=prep_w,historia_s=prep_h,sitios=times)
            save(out/'PANELES.json',result)
            save(out/'PANELES_TIEMPO.json',cost)
            print(label,cost[label],flush=True)
if __name__=='__main__':main()
