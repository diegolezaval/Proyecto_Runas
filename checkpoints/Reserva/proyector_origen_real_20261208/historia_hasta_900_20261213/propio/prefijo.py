"""Cierre del último trapecio por la velocidad sincronizada en las dos caras."""
from historia import *
from scipy.fft import next_fast_len
sys.path[:0]=[str(root/path)]+[str(root/path.parent/d) for d in
  ('calibracion_ciega_lector_20261207','proyector_espacial_20261207','separacion_causal_nativa_20261206','puerto_direccional_r60_20261206')]
from leer_par import calcroot,face,integ,center
def calcular(raw,hist):
    _,_,_,_,_,seq,vlast=load900(root,raw,hist,80000)
    ref=data(root/path/'PAR_RESULTADO.json')['abierto']
    report={}
    for j,tag in enumerate(tags):
        y=seq[j];v=vlast[j]
        n=len(y);assert n==900001+j*384000
        L=next_fast_len(int(2.45*n));results={}
        # El único valor de entrada adicional que se usa es el de la cara derecha.
        # La instantánea del inverso es diag(0,1) en el par L,R.
        T=np.arange(n+1)*.001-j*384
        for order in [18,21]:
            series=[]
            for m in [1,100]:
                def cv(x):return (x[...,0]+1j*x[...,1]).astype(complex) if m==1 else x[...,2].astype(float)
                q=cv(y)
                qextra=cv(y[-2]+ld('.002')*v)
                qextra[0]=0
                x=calcroot(np.vstack([q,qextra]),m,L,order)
                series.append(x)
            F=face(*series)
            A=integ(F,T,(T[0],899.999))
            prior=np.array(ref[tag][str(order)]['900-0.001'][:3])
            err=A-prior
            inc=integ(F,T,(899.999,900.))
            assert (np.abs(err)<np.array([2e-12,2e-12,3e-11])).all(),err
            F2=F[-2:];trip=np.column_stack([F2,F2[:,0]*(T[-3:-1]-center)])
            assert np.allclose(inc,.0005*trip.sum(axis=0),atol=1e-27,rtol=1e-14)
            cuts={}
            for a,b in [(600,700),(700,800),(800,899.999)]:
                val=integ(F,T,(a,b))
                cuts[str(a)]=val.tolist()
            results[str(order)]=dict(antes=A.tolist(),desvio=err.tolist(),ultimo_trapecio=inc.tolist(),
                  hasta_900=(A+inc).tolist(),muestras=trip.tolist(),reservados=cuts)
            print(tag,order,err,inc,flush=True)
        r=results['21']
        r['anclado_a_lectura_archivada']=(np.asarray(ref[tag]['21']['900-0.001'][:3])+r['ultimo_trapecio']).tolist()
        r['diferencia_de_trapecios']=(np.asarray(r['ultimo_trapecio'])-results['18']['ultimo_trapecio']).tolist()
        report[tag]=results
    return dict(orden=['E','Q','M'],reloj='τ físico, h=0.001, trapecio de flujos y de su momento',datos=report)
if __name__=='__main__':
    raw,hist,out=map(Path,sys.argv[2:5])
    save(out,calcular(raw,hist))
