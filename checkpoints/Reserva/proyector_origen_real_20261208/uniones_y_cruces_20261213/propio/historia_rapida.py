"""Aproximación controlada en θ sólo para el polinomio del prefijo."""
from prueba_bloques import *
from math import factorial
class Momentos(Reloj):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs,archivo='bloques.c')
        self.f.history_mom.argtypes=[ct.c_int,ct.c_int,ct.c_uint64,ct.c_uint64,ct.c_char_p]
        self.f.history_mom.restype=None
        self.moms={}
    def fijar(self,p,M):
        self.moms={}
        e=4*iv.sin(p/2)**2
        assert 0<=M<=48
        for m in [1,100]:
            t=theta(p,m)
            c=(m*m+1600*e)*h*h*2**126
            n=int(mp.nint(pt(c)));small(c-n,1)
            buf=outbuf(48*(M+1))
            self.f.history_mom(m,M,n%(2**64),n>>64,buf)
            num=values(buf)
            def one():
                x,y=next(num),next(num)
                X=int(mp.nint(pt(x)));Y=int(mp.nint(pt(y)))
                small(x-X,'1e-4');small(y-Y,'1e-4')
                return I(X*2**64+Y)/2**110
            z=unit(-t)
            # El peso archivado j/n se aproxima a escala 2^-126. Por
            # producto hasta M, el error acumulado en cada momento no
            # excede (M+2)*984000*2^-110 + el redondeo del peso y preparación.
            radius=I(M+3)*I(984000)*I(2)**(-110)+I('5e-28')
            self.moms[m]=(t,[[[ball(one()-z*one(),radius) for k in range(6)] for _ in range(M+1)] for _ in (0,1)])
    def hist(self,m,e,th):
        start=perf_counter()
        t,a=self.moms[m];out=[]
        for Y,n in zip(a,(600000,984000)):
            M=len(Y)-1
            x=(th-t)*n;u=abs(x)
            term=I(20)*iv.exp(u)*u**(M+1)/factorial(M+1)
            small(term,'1e-24')
            coeff=[Z(1)]
            for j in range(1,M+1):coeff.append(coeff[-1]*i*x/j)
            out.append([ball(sum((zz*y[j] for zz,y in zip(coeff,Y)),Z(0)),term) for j in range(6)])
        self.time['prefijo']+=perf_counter()-start
        return out
def main():
    repo,raw,out=map(Path,sys.argv[1:4])
    x=partition(); k=len(x)//2
    pairs=dict(masa=(x[0],x[1]),centro=(x[k]-I('4e-6'),x[k]),alto=(x[-2],x[-1]))
    with tempfile.TemporaryDirectory() as t:
        v=Momentos(repo,raw,t)
        arts={};cost={}
        for tag,(l,r) in pairs.items():
            u=perf_counter();M=12 if tag=='centro' else 9
            if tag=='centro':M=24
            v.fijar((l+r)/2,M);prep=perf_counter()-u
            data=[];cp=ci=0
            for p in (l,(l+r)/2,r):
                e=4*iv.sin(p/2)**2
                v.time={'prefijo':0}
                rads=[];changes=[]
                for m in (1,100):
                    th=theta(p,m)
                    a=v.hist(m,e,th);ci+=v.time['prefijo'];v.time={'prefijo':0}
                    b=Reloj.hist(v,m,e,th);cp+=v.time['prefijo'];v.time={'prefijo':0}
                    for row,ref in zip(a,b):
                        for zz,rr in zip(row,ref):
                            check(zz,rr);rads.append(rad(zz));changes.append(abs(center(zz)-center(rr)))
                data.append(dict(p=box(p),radio=snap(bigger(*rads)),diferencia=snap(bigger(*changes))))
            arts[tag]=dict(orden=M,controles=data)
            cost[tag]=dict(preparacion=prep,reuso_tres=ci,referencia_tres=cp)
            print(tag,cost[tag],arts[tag],flush=True)
    save(out/'HISTORIA_CONTROL.json',dict(filas=arts,mismo_indice_de_lanzamiento=True,retoma_no_modificada=True))
    save(out/'HISTORIA_TIEMPO.json',cost)
if __name__=='__main__':main()
