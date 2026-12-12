"""Integración angular de las normas sin peso y las dos orientaciones del cruce."""
from puente import *
from fractions import Fraction
import csv, gzip
def calcular(repo,target,der=False):
    assert __debug__
    sys.path.insert(0,str(repo/C))
    from auditar import kap,th
    mp.mp.dps=142;iv.dps=125
    for f,h in read(HERE/'FUENTES.json').items(): assert digest(repo/f)==h,f
    data=read(target/('DERECHA.json' if der else 'RECINTOS.json'))
    ref=read(target/'BANDA_COTAS.json')
    assert ref['controles_terminal']['x_max']=='5.99e-15'
    limits=['5e-5','1e-4'] if der else ['7.5e-7','2.5e-5']
    assert Decimal(data[0]['k'][0])==Decimal(limits[0]) and Decimal(data[-1]['k'][1])==Decimal(limits[1])
    assert all(Decimal(i['k'][1])==Decimal(j['k'][0]) for i,j in zip(data,data[1:]))
    assert all(Decimal(i['k'][0])<Decimal(i['k'][1]) and float(i['eta'])<.1 and i['discos']>0 for i in data)
    k=kap(); alpha=I('2.000436625');beta=I('.000436625')
    assert abs(1+k)<Fraction('.000436625') and abs(1-k)<Fraction('2.000436625')
    h=I('.001');cut=I('5.99e-15');cf=4*iv.pi*60**2*40
    # B is bounded by the full interval I in the two unweighted products.
    with gzip.open(target/'NUEVOS.tsv.gz','rt') as fp:
        t=list(csv.DictReader(fp,delimiter='\t'))
    assert len(t)==4096
    def factors(x,d,omega):return (alpha*x+d,omega*(beta*x+d),x,d)
    def norm(p,f,m,banda):
        total=[I(0) for j in range(4)]
        weight=I(0);top=th(I(0),m);count=0
        if not banda:assert hi(top-th(I('7.5e-7'),m))<lo(cut)
        def iterrows():
            if banda:
                for r in t:
                    if r['pulso']==p and r['campo_signo'].startswith(f+'_'):
                        yield I(r['k_min']),I(r['k_max']),I(r['X']),I(r['d'])
            else:
                for r in data:
                    for s in ('-1','+1'):
                        c=r['pulsos'][p][f+'_'+s]
                        x,d=map(I,c['caps'])
                        yield I(r['k'][0]),I(r['k'][1]),x,d
        for u,v,x,d in iterrows():
            begin,end=th(u,m),th(v,m)
            assert lo(begin-end)>0
            if banda or der:w=begin-end
            else:
                # Integrate only x > x_terminal. A single cell may straddle the cut.
                s=max(mp.mpf(0),hi(top-end)-max(lo(top-begin),lo(cut)))
                w=I(s)+I('1e-110') if s>0 else I(0)
            weight+=w
            for j,b in enumerate(factors(x,d,iv.sin(begin)/h)):
                total[j]+=w*b*b
            count+=1
        width=(th(I('2.5e-5'),m)-th(I('5e-5'),m) if banda else top-th(I('2.5e-5'),m)-cut)
        if der and not banda:width=th(I(limits[0]),m)-th(I(limits[1]),m)
        assert count==(1024 if banda else len(data)*2)
        assert hi(weight)>=lo(2*width) and hi(abs(weight-2*width))<mp.mpf('1e-95')
        return [iv.sqrt(2*iv.pi*h*z) for z in total]
    ret={};totals={};coef={}
    for p in ['original','adelantada']:
        sums=[I(0) for j in range(4)]
        for f,m,g in [('Phi',1,I(1)),('chi',100,I('.5'))]:
            u,v,x,d=norm(p,f,m,False)
            U,V,X,D=norm(p,f,m,True)
            q=p+'/'+f
            a,b=map(I,ref['filas'][q]['coef_temporal'])
            coef[q]=[a,b]
            vals=[a*v,b*u,cf*g*(U*v+u*V),2*cf*(D*x+d*X) if m==1 else I(0)]
            ret[q]=dict(L_U=out(u),L_V=out(v),L_X=out(x),L_d=out(d),
                        M_B_R=out(vals[0]),M_R_B=out(vals[1]),E=out(vals[2]),Q=out(vals[3]))
            for j,z in enumerate(vals):sums[j]+=z
        totals[p]=sums
    totals['ambos']=[a+b for a,b in zip(totals['original'],totals['adelantada'])]
    def report(v):
        a,b,e,q=v
        return dict(M_B_R=out(a),M_R_B=out(b),M_total=out(a+b),E=out(e),Q=out(q))
    det=dict(base="09f7c92c7a0c27944dcbdff633f5e84a7eb0b419",puente_por_campo=ret,puente_por_pulso={p:report(v) for p,v in totals.items()},
             tramo=({'desde_k':'5e-5','hasta_k':'1e-4'} if der else {'desde_x_exclusivo':'5.99e-15','hasta_k':'2.5e-5'}),recintos=len(data)*8,intervalos=len(data),
             discos_weyl=sum(z['discos'] for z in data),residuo_maximo_eta=max(float(z['eta']) for z in data),
             inicio_cola=900,empalmes_adelantada=1,cargo_nuevo_linea_3=0,
             incluye_autoaporte=False,incluye_interior=False,incluye_exterior_terminal=False,
             incluye_exterior_k_mayor_1e_4=False,incluye_fuerza_futura=False,igualdad_vacio='indeterminada')
    return det
def main(repo,target):
    a,b=[calcular(repo,target,s) for s in (False,True)]
    both={p:{k:out(I(v)+I(b['puente_por_pulso'][p][k])) for k,v in row.items()} for p,row in a['puente_por_pulso'].items()}
    save(target/'VECINOS.json',dict(izquierda=a,derecha=b,suma_solo_dos_tramos=both))
    print(json.dumps(both,indent=2))
if __name__=='__main__':main(*[Path(x).resolve() for x in sys.argv[1:]])
