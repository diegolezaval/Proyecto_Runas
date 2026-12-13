"""Misma ecuación, incertidumbre espacial Q256 y coeficientes del modo 3 aparte."""
from precision import *
from prueba_bloques import Reloj
from acelerar import partition
from contextlib import nullcontext
nb=73
def enc(z):return bytes([z<0])+abs(z).to_bytes(nb-1,'big')
def decode(o):
    b=o.raw
    return iter((-1 if b[k] else 1)*int.from_bytes(b[k+1:k+nb],'big') for k in range(0,len(b),nb))
class GMP(Reloj):
    def __init__(self,repo,raw,tmp,J=64000,archivo='abierto.c'):
        super().__init__(repo,raw,tmp,J,archivo=archivo)
        self.pre=precompute(self,raw)
        A,D,MU,O,cols=self.pre
        path=Path(tmp)/'q256.so'
        subprocess.run(['cc','-std=c11','-O3','-shared','-fPIC',Path(__file__).with_name('espacio256.c'),'-o',path,'-lgmp'],check=True)
        F=self.qfun=ct.CDLL(str(path))
        for fn,types in [('inicia',[ct.c_int,ct.POINTER(ct.c_int),ct.c_char_p]),
            ('candidatos',[ct.c_char_p]*2),('productos',[ct.c_char_p]*2)]:
            f=getattr(F,fn);f.argtypes=types;f.restype=None
        data=b''.join(enc(j) for fila in (A,D,MU,*O,*cols) for j in fila)
        F.inicia(J,(ct.c_int*12)(*[len(x) for x in cols]),data)
    def green(self,z,e,grad):
        start=perf_counter();A,D,MU,O,cols=self.pre;J=self.J
        if self.chart is not None:
            assert self.puesto is not None
            data=self.chart.eval(self.puesto)
        else:
            data,_,_=ray(z,e,J,self.obs) if hi(z.imag)<mp.mpf('.019') else borde(z,e,J,self.obs,grad)
        q=data[0]
        out=ct.create_string_buffer(nb*6)
        self.qfun.candidatos(enc(fixed(e)),out)
        u0,u1,f0,f1,g0,g1=list(decode(out))
        last=wfixed(D[J])-e*wfixed(MU[J])-wfixed(A[J+1])*q
        end=lambda old,new:last*wfixed(new)-wfixed(A[J])*wfixed(old)
        W=end(u0,u1)
        big(abs(W),'1e-12')
        a=[(wfixed(O[k][J])+data[k+1]-end(*fg))/W for k,fg in enumerate(((f0,f1),(g0,g1)))]
        buf=b''.join(enc(fixed(v)) for z0 in a for v in (z0.real,z0.imag))
        out=ct.create_string_buffer(nb*82);self.qfun.productos(buf,out)
        g=decode(out);res=[];traces=[]
        for k in range(2):
            r0=wfixed(next(g))/Q
            a,b=[Z(wfixed(next(g)),wfixed(next(g))) for _ in range(2)]
            res0=r0+abs(last*b-wfixed(A[J])*a-wfixed(O[k][J])-data[k+1])+I('1e-57')
            small(res0,'1e-28')
            row=[]
            for j in range(12):
                z0=Z(wfixed(next(g)),wfixed(next(g)))/Q
                s=wfixed(next(g))+I('1e-64')
                row.append(ball(z0,37*res0*s/z.imag+I('1e-55')))
            traces.append(row);res.append(snap(res0))
        self.time['exterior_y_espacio']+=perf_counter()-start
        return traces,dict(residuos=res)
    chart=None
    puesto=None
def main():
    repo,raw,out=map(Path,sys.argv[1:4])
    base=read(out/'replica/LIMITES.json')['nodos_64000']
    source=read(out/'replica/DEPENDENCIA.json')['controles']
    cases={};cost={}
    with tempfile.TemporaryDirectory() as t:
        g=GMP(repo,raw,t)
        g._faces=g.faces;g.faces=[I(0),I(0)]
        for lab,p in [('inicio',I('1e-4')),('medio',iv.pi/2),('fin',iv.pi-I('1e-4'))]:
            v=g.node(p)
            expected=source[lab]['base_sin_termino_regular']['caras']
            for k,row in v['caras'].items():
                for a,b in zip(row,expected[k]):
                    for fld in a:check(cx(a[fld]),cx(b[fld]))
            z=audit(g,p,v,base[lab]);cases[lab]=dict(residuos=v['control'],comparacion=z)
            cost[lab]=g.time.copy()
            print(lab,v['control'],cost[lab],flush=True)
    save(out/'GMP_CONTROL.json',dict(filas=cases,dependencia_modo3_restituida=True))
    save(out/'GMP_TIEMPO.json',cost)
if __name__=='__main__':main()
