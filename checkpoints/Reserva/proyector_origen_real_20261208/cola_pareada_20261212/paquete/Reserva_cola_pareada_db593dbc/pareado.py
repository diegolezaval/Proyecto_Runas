"""Suma temporal para una regla angular sobre nodos comunes de las dos preparaciones.
Cada fila contiene theta y las cuatro amplitudes complejas, pesos de arco y fases ya incluidos.
Los controles usan espectros sintéticos. Los errores de cuadratura angular son independientes.
"""
import mpmath as mp
from complementaria import par
M=mp.mpf
def temporal(mu,q,l,N,fin=None,sector='complementaria',h='0.001',c='63.209155810178025'):
    """Devuelve K y M a fracción cero. fin es entero y excluido.
    'todo' en infinito solo para Im(mu)>0. En finito admite diferencias exactamente nulas.
    """
    t=M(h);c=M(c)
    assert N>=0 and (fin is None or fin>N)
    if sector=='complementaria':
        x=par(q,l,mu,N,0,t,c)
        if fin is None:return x
        y=par(q,l,mu,fin,0,t,c)
        return tuple(a-b for a,b in zip(x,y))
    assert sector in ('todo','W')
    if mu==0:
        if fin is None:raise ValueError('En la diagonal real se requiere un corte finito.')
        k=t*(fin-N);m=k*(t*(N+fin-1)/2-c)
    else:
        if fin is None and mp.im(mu)<=0:raise ValueError('En infinito se necesita decaimiento o la partición complementaria.')
        z=mp.exp(mp.j*mu);d=-mp.expm1(mp.j*mu)
        def geom(i):
            z0=t*mp.exp(mp.j*mu*i)/d
            return z0,z0*(t*(i+z/d)-c)
        k,m=geom(N)
        if fin is not None:
            a,b=geom(fin);k-=a;m-=b
    if sector=='W':
        a,b=temporal(mu,q,l,N,fin,'complementaria',t,c)
        k-=a;m-=b
    return k,m
def formas(i,j,fraccion=None):
    """Fracción fija o intervalo [a,b] integrado sin normalizar. None integra [0,1]."""
    x=mp.expm1(mp.j*mp.conj(i));y=mp.expm1(-mp.j*j)
    p=[1,x+y,x*y]
    if fraccion is None:fraccion=(0,1)
    if isinstance(fraccion,(tuple,list)):
        a,b=map(M,fraccion);assert 0<=a<b<=1
        return tuple(mp.fsum(r*(b**(k+g+1)-a**(k+g+1))/(k+g+1) for k,r in enumerate(p)) for g in (0,1))
    s=M(fraccion);assert 0<=s<=1
    v=(1+s*x)*(1+s*y)
    return v,s*v
def producto(x,y):
    # x e y contienen (original, adelantada).
    return mp.conj(x[1]-x[0])*y[1]+mp.conj(x[0])*(y[1]-y[0])
def bloque(filas,q,l,N=900000,fin=None,sector='complementaria',fraccion=None,campo='chi'):
    """Adelantada menos original. Devuelve Delta E, Delta Q, Delta M. Coste cuadrático en nodos."""
    assert campo in ('chi','Phi')
    C=4*mp.pi*60**2*40;g=M('.5') if campo=='chi' else M(1);h=M('.001')
    ed=[];cd=[];md=[]
    for ti,L0,R0,L1,R1 in filas:
        ui=(R0-L0,R1-L1)
        for tj,l0,r0,l1,r1 in filas:
            w=-mp.j*mp.sin(tj)/h
            vj=(w*(r0+l0),w*(r1+l1))
            p=producto(ui,vj)
            a,b=temporal(mp.conj(ti)-tj,q,l,N,fin,sector)
            f,m=formas(ti,tj,fraccion)
            ed.append(mp.re(p*a*f))
            md.append(mp.re(p*(b*f+h*a*m)))
            if campo=='Phi':cd.append(mp.im(producto((L0,L1),(r0,r1))*a*f))
    return C*g*mp.fsum(ed),2*C*mp.fsum(cd),C*g*mp.fsum(md)
def control():
    mp.mp.dps=100
    h=M('0.001');c=M('63.209155810178025')
    C=4*mp.pi*60**2*40
    cases=0;maxerr=0
    for field in ('chi','Phi'):
        real=field=='chi';g=M('.5') if real else M(1)
        for q,l,N,cap,imag in [(5,M('.17'),8,26,M('.001')),(32,M('2e-21'),900000,900013,M(0)),(32,M('2e-21'),10**22,10**22+13,M('4e-24'))]:
            base=M('.1') if real else M('.001')
            th=[mp.mpc(base,-imag),mp.mpc(base+M('3e-25'),-2*imag),mp.mpc('.124',-imag)]
            tab=[]
            for i,t in enumerate(th,1):
                L=mp.mpc(i,-2)/11;R=mp.mpc(1,i)/9
                w=[t,L,R,L+M('1e-10')*i,R+mp.j*M('2e-11')/i]
                tab.append(w)
                if real:tab.append([-mp.conj(t)]+[mp.conj(k) for k in w[1:]])
            def direct(a,b,s):
                phi=mp.exp
                def faces(branch,n):
                    l,r=1+2*branch,2+2*branch
                    return tuple(mp.fsum(f[j]*phi(-mp.j*f[0]*n) for f in tab) for j in (l,r))
                vals=[]
                for n in range(a,b):
                    e=0;z=0
                    for pulse,sign in ((0,-1),(1,1)):
                        def tr(i):
                            u,v=faces(pulse,i),faces(pulse,i+1)
                            return tuple((1-s)*x+s*y for x,y in zip(u,v))
                        L,R=tr(n)
                        dv=(sum(tr(n+1))-sum(tr(n-1)))/(2*h)
                        e+=sign*C*g*mp.re(mp.conj(R-L)*dv)
                        if not real:z+=sign*2*C*mp.im(mp.conj(L)*R)
                    w=mp.exp(-l*n)*mp.fsum((n*l)**j/mp.factorial(j) for j in range(q))
                    vals.append((h*e,h*z,h*e*(h*(n+s)-c),w))
                return vals
            for s in (M('.4375'),(M('.125'),M('.875'))):
                if isinstance(s,tuple):
                    mid=sum(s)/2;tau=(s[1]-s[0])/2
                    comb=[(tau,direct(N,cap,mid+u*tau/mp.sqrt(3))) for u in (-1,1)]
                else:comb=[(1,direct(N,cap,s))]
                for sector in ('complementaria','todo','W'):
                    def peso(w):return w if sector=='complementaria' else 1 if sector=='todo' else 1-w
                    vals=[mp.fsum(a*f[j]*peso(f[3]) for a,v in comb for f in v) for j in range(3)]
                    ref=bloque(tab,q,l,N,cap,sector,s,field)
                    err=max(abs(x-y)/(1+abs(y)) for x,y in zip(ref,vals))
                    maxerr=max(err,maxerr)
                    assert err<M('1e-33'),(q,sector,err)
                    cases+=1
    return dict(pruebas=cases,campos=['chi','Phi'],error_normalizado_menor_que='1e-33')
if __name__=='__main__':
    import json
    from pathlib import Path
    import sys
    results=control()
    print(results)
    if len(sys.argv)>1:(Path(sys.argv[1])/'PARES.json').write_text(json.dumps(results,sort_keys=True,indent=2)+'\n')
