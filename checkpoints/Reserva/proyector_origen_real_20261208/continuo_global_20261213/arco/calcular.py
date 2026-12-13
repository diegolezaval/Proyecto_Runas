"""Puente FV nativo. Filas en orden m, signo, pulso, modelo, cara, (real,imag,radio)."""
from pathlib import Path
import sys,os,hashlib
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here/'base'))
import nodos
from nodos import *
from verificar import rad,center,check,scale,dct,bigger,interp
from discos import error
def shared(path):
    so=Path(path)/'unico.so'
    subprocess.run(['gcc','-O3','-I',here/'base','-std=gnu11','-fPIC','-shared','-ffp-contract=off','-fwrapv',here/'motor.c','-lquadmath','-lm','-o',so],check=True)
    a=ct.CDLL(str(so));k=ct.c_int;u=ct.c_char_p;A=coeffs()
    for name,args in [('init',[k,A,A,A]),('prep',[k,k,k,A,A,A,A,A,u]),('table',[k,u]),('start',[u,u]),('prepare',[]),('site',[k,u,A])]:
        f=getattr(a,name);f.restype=None;f.argtypes=args
    return a
class Calculator(Prueba):
    def __init__(self,repo,raw,tmp):
        old=nodos.load
        nodos.load=lambda d,*args:shared(d)
        try:super().__init__(repo,raw,tmp)
        finally:nodos.load=old
        arr=[*self.faces,self.pole]
        for name in labs:arr.extend(map(G3,self.m3['pulsos'][name]['proyecciones_firmadas_q_v']))
        arg=[item for q in arr for item in (I(pt(q)),I((hi(q)-lo(q))*M('.50001'))+I('1e-36'))]
        for data in self.init:arg.extend(data)
        self.f.start(payload(arg),payload([I('.00165'),I('.1000525')]))
        self.f.prepare()
        self.grid=[]
    def patch(self,l,r):
        # Radio de Laplace del cociente, no del Green completo.
        H=(r-l)/2;x=(r+l)/2;s=I(lo(iv.sin(l)))
        z0=I('.124')*s/H;rho=z0+iv.sqrt(1+z0**2)
        d=int(mp.ceil(hi(iv.ln(12*I('1e28')/(rho-1))/iv.ln(rho))))
        assert d<=195
        mu=(I('4.04')/6+I('.72')/self.J)/(I('1.74')*s*self.J)
        n=mu/(1-mu);small(n,'.002')
        tails=[I(0),I(0)]
        for v,nn,cl,cr,vl,vr,L,R in self.obs:
            y=(cr*vr*v/(I('2479.5')*nn)-cl*vl*v**4721/(I('2240.5')*nn))*v**(self.J-2480)
            for k,vv in enumerate((L,R)):tails[k]+=abs(vv*y)*I('1.4')/s
        for t in tails:small(t,1)
        vals=[[] for _ in range(3)]
        for j in range(d+1):
            p=x+H*iv.cos(iv.pi*j/d)
            for k,c0 in enumerate(borde(unit(p),4*iv.sin(p/2)**2,self.J,self.obs,15)[0]):vals[k].append(c0)
        a=[x,H];weights=scale(d)
        rem=error(I(2),rho,d)[0]
        ee=[]
        for v in vals:
            t=dct([center(u) for u in v],weights)
            small(sum(abs(u) for u in t),3)
            delta=rem+2*d*bigger(*[rad(u) for u in v])
            small(delta,'1e-27')
            ee.append(snap(delta))
            a.append(I(snap(delta)))
            a.extend(vv for q in t for vv in (q.real,q.imag))
        self.f.table(d,payload(a))
        self.grid.append((l,r))
        return dict(inicio=box(l),fin=box(r),grado=d,restos=ee)
    def site(self,p):
        ptr=next(j for j,(l,r) in enumerate(self.grid) if hi(p)>=lo(l) and lo(p)<=hi(r))
        row=np.empty(99,dtype='d')
        self.f.site(ptr,payload([p]),row)
        assert np.isfinite(row).all()
        return row
def make_plan():
    # Conjunto cerrado de paneles contiguos. No se duplican las piezas que ya evaluó Dot.
    m=I('.02');H=I('.000012');p0=I('.01');p1=I('.05')
    prod=[]
    for sign in (-1,1):
        a=m+sign*H;end=p0 if sign<0 else p1
        edge=m+sign*H*I('.75')
        first=True
        while hi(abs(end-a))>M('1e-44'):
            gap=abs(a-edge)
            limit=I('.019788') if sign<0 else I('.020212')
            to=limit if sign*hi(pt2(a-limit))<0 else end
            if hi(abs(a-limit))<M('1e-45'):to=end
            step=I(min(hi(abs(a-end)),hi(abs(a-to)),hi(I('3.2')*gap),M('.003')))
            b=a+sign*step
            if hi(abs(to-b))<M('1e-45'):b=to
            l,r=(b,a) if sign<0 else (a,b)
            assert lo(r-l)>0
            s=I(lo(iv.sin(l)))
            R=I(min(M('.00054'),lo(I('.0177')*s),lo(I('.70')*gap)))
            big(R,'1e-6')
            H0=(r-l)/2;v=R/H0;rho=v+iv.sqrt(1+v*v)
            M0=I('1e15')*iv.exp(154000*R)/s**2
            Mf=M0*iv.exp(I(900002)*I('.043')*R)
            d=int(mp.ceil(hi(iv.ln(4*Mf*I('1e32')/(rho-1))/iv.ln(rho))))
            if d%2:d+=1
            u,u1=error(M0,rho,d);e=error(Mf,rho,d)[0]
            small(e,'1.1e-32')
            side=('debajo' if sign<0 else 'encima')+('_vecino' if sign*pt(b-limit)<=M('1e-40') else '_resto')
            prod.append(dict(l=box(l,44),r=box(r,44),grado=d,R=snap(R,30,False),rho=snap(rho,30,False),lado=side,
                     error_cara=snap(u),error_cara_t=snap(u1),error_con_fase=snap(e)))
            a=b;first=False
            assert len(prod)<80
    prod.sort(key=lambda p:float(p['l'][0]))
    return prod
def pt2(t):return I(pt(t))
def points(panel):
    a,b=I(panel['l']),I(panel['r']);d=panel['grado']
    for i0 in range(d+1):
        yield (a+b)/2+(b-a)/2*iv.cos(iv.pi*i0/d)
def main():
    repo,raw,out=map(Path,sys.argv[1:4])
    t=perf_counter();g=make_plan()
    print(len(g),sum(p['grado']+1 for p in g),'sitios',flush=True)
    test=len(sys.argv)>4
    with tempfile.TemporaryDirectory() as tmp:
        s=Calculator(repo,raw,tmp)
        print('Preparado',perf_counter()-t,flush=True)
        iv.dps=74
        q=[I('.0197'),I('.0203')] if test else [I('.01')*iv.exp(iv.ln(I(5))*j/5) for j in range(6)]
        q[0]=I('.0197' if test else '.01');q[-1]=I('.0203' if test else '.05')
        data=[]
        for a,b in zip(q,q[1:]):
            data.append(s.patch(a,b))
            print('Weyl',data[-1]['grado'],perf_counter()-t,flush=True)
        if test:
            v=[s.site(I('.02')+j*I('.000001')) for j in range(-6,7)]
            print('muestra',perf_counter()-t)
            np.save(out/'prueba.npy',v);return
        # Muestras independientes de la ventana y de los veinte controles originales.
        Y=[]
        for left,right in [(-1,1),(-.75,-.5),(-.5,.5),(.5,.75)]:
            n=64 if left==-1 else 208
            r=dict(l=box(I('.02')+I('.000012')*left,44),r=box(I('.02')+I('.000012')*right,44),grado=n)
            np.save(out/f'y{len(Y)}.npy',np.array([s.site(v) for v in points(r)]))
            Y.append(r)
        save(out/'MALLA.json',dict(paneles=g,ventana=Y,tablas=data,n_sitios=sum(p['grado']+1 for p in g)))
        for j,p in enumerate(g):
            a=np.array([s.site(ti) for ti in points(p)])
            np.save(out/f'c{j:02}.npy',a)
            print(j,p['lado'],p['grado'],round(perf_counter()-t,1),a[:,:3].max(axis=0),flush=True)
if __name__=='__main__':main()
