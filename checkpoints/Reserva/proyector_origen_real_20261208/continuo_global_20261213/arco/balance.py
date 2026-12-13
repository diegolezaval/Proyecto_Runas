"""Control en todo intervalo temporal y prueba del máximo real para firmado.py."""
from firmado import *
from verificar import terminal,geometry,span
from discos import parametros
from collections import defaultdict
import types
def menor(*a):return I(min(hi(x) for x in a))
def agrupar(*vals):
    return [sum(u) for u in zip(*vals)]
def arco(m):
    return theta(I('.019991'),m),theta(I('.020009'),m)
def partes(F):
    # Cuatro funciones por pulso. V todavía sin el multiplicador de velocidad.
    R,L=F[0],F[1]
    return dict(R=R,L=L,U=R-L,V=R+L)
def getv(a):
    x=a[:,3:].reshape(-1,2,2,2,2,2,3)[:,:,:,:,0,:,:]
    return x[...,0]+1j*x[...,1],x[...,2]
def ventana(root):
    P=scale(64);u,u1=error(I('1e60'),48,64)
    X,r=getv(cargar(root/'y0.npy'))
    Q=defaultdict(list)
    for ix,m in enumerate((1,100)):
        f=descomp(m)[0]
        A,B,_,_,w=geometry('masa',f)
        for sy in [0,1]:
            D=[]
            for j in range(65):
                def cara(t,k):return Z(float(X[j,ix,sy,t,k].real),float(X[j,ix,sy,t,k].imag))
                D.append([partes([cara(t,0),cara(t,1)]) for t in (0,1)])
            for t in range(3):
                for F in ('R','L','U','V'):
                    v=[z[t][F] if t<2 else z[1][F]-z[0][F] for z in D]
                    fac=(1 if F in ('L','R') else 2)*(2 if t==2 else 1)
                    ep=I(float(r[:,ix,sy].max()))*fac
                    val,der=span(dct(v,P))
                    x=val+128*ep+fac*u
                    dx=der+2*sum(k*k for k in range(1,65))*ep+fac*u1
                    n1=I('1.5')*B*x;d1=I('1.5')*dx+2*x
                    n2=iv.sqrt(2*B)*x;d2=iv.sqrt(2/A)*(dx+6*x)
                    # Exactamente un factor w en el término propio Y·Y.
                    if F=='V':
                        d1=w*d1+1000*n1;d2=w*d2+1000*n2
                        n1*=w;n2*=w
                    Q[f,t,F].append((n1,d1,n2,d2))
    return {k:(sum(v[0] for v in x),sum(v[1] for v in x),
        iv.sqrt(sum(v[2]**2 for v in x)),iv.sqrt(sum(v[3]**2 for v in x))) for k,x in Q.items()}
def local(root):
    p=read(root/'MALLA.json')
    # J, J con el segundo denominador y norma de Parseval.
    ret=defaultdict(lambda:[I(0),I(0),I(0)])
    maxreal=I(0)
    for j,g in enumerate(p['paneles']):
        n=g['grado']
        xp,r=getv(cargar(root/f'c{j:02}.npy'))
        l,b=I(g['l']),I(g['r'])
        assert len(xp)==n+1
        def checkreal(z):
            nonlocal maxreal
            small(z,100);maxreal=bigger(maxreal,z)
        for ix,m in enumerate((1,100)):
            f=descomp(m)[0]
            vl,vr=arco(m)
            D=vl-theta(b,m) if hi(b)<M('.02') else theta(l,m)-vr
            big(D,0)
            W=theta(b,m)-theta(l,m)
            small(D+W,'.003')
            # g>=distancia angular/1.001. La rama opuesta queda más lejos.
            L2inv=I('1.001')*iv.sqrt(W/(D*(D+W)))
            B=(b-l)*I('.8')*iv.sin(b)/(iv.sin(theta(l,m))/h)
            w=iv.sin(theta(b,m))/h
            for sy in range(2):
                for t in range(3):
                    def cols(tt):return xp[:,ix,sy,tt,:].T
                    val=cols(t) if t<2 else cols(1)-cols(0)
                    for typ,v in partes(val).items():
                        fac=(2 if t==2 else 1)*(2 if typ in ('U','V') else 1)
                        ep=I(float(r[:,ix,sy].max()))*fac
                        # Guarda absoluta para la aritmética de las restas y la suma de cuadrados.
                        ep+=I('3e-14')*I(float(abs(xp[:,ix,sy]).max()))+I('1e-32')
                        er=I(g['error_cara'])*fac
                        m0=I('1.000000001')*I(float(abs(v).max()))+ep
                        wf=w if typ=='V' else I(1)
                        if t<2:
                            # ||interpolante||∞ <= sqrt(2n) max |valores nodales|
                            checkreal((iv.sqrt(2*n)*m0+er)*wf)
                        d=abs(v.astype(np.clongdouble))**2
                        d[0]/=2;d[-1]/=2
                        rms=I('1.000000001')*iv.sqrt(I(float(d.sum()))/n)+ep+er
                        K=iv.sqrt(iv.pi*B)*rms*wf
                        J=L2inv*K
                        terms=[J,J*I('1.001')/D,K*K]
                        for k in (g['lado'],'vecinos' if 'vecino' in g['lado'] else 'resto','todo'):
                            key=(k,f,t,typ)
                            ret[key]=agrupar(ret[key],terms)
    return {key:(J,J2,iv.sqrt(N2)) for key,(J,J2,N2) in ret.items()},snap(maxreal)
def exterior(B):
    # Mismos datos y mayorante de integral.py fuera del soporte evaluado aquí.
    r=B/'balance_B_corregido_20261212'
    s=(r/'integral.py').read_text()
    old='ig=I(1000)*(iv.sqrt(m*m+6400)+freq)/gap'
    assert s.count(old)==1
    s=s.replace('def item(g,con,data,m):','def item(g,con,data,m,local):').replace(old,'ig=local')
    z=types.ModuleType('exterior');exec(compile(s,'integral.py','exec'),z.__dict__)
    mp.mp.dps=160;iv.dps=138
    v=read(r/'evidencia/FUENTES_LEJANAS.json')
    z.IVOBS=v['observadores']
    final=terminal(B)
    tab=defaultdict(lambda:[I(0),I(0)])
    cortes=['0','.01','.05','.5','2.5',iv.pi-I('1e-4')]
    for g,l,r in z.grid(4):
        for j in [0,2,3,4]:
            a,b=map(I,cortes[j:j+2])
            if hi(l)>=hi(b) or lo(r)<=lo(a):continue
            x=l if lo(l)>=lo(a) else a
            y=r if hi(r)<=hi(b) else b
            if hi(y-x)<M('1e-124'):continue
            par=z.param(g,x,y)
            for k,d in v['datos'].items():
                t,f=k.split('/');m=1 if f=='Phi' else 100
                vl,vr=arco(m)
                dist=vl-theta(y,m) if j==0 else theta(x,m)-vr
                big(dist,0)
                inv=1/(2*iv.sin(dist/2))
                terms=z.item(g,par,d,m,inv)
                V,U,R=[sum(a[i] for a in terms) for i in range(3)]
                for typ,val in dict(V=V,U=U,R=R,L=I('1.001')*R).items():
                    idx=(j,f,labs.index(t),typ)
                    tab[idx]=agrupar(tab[idx],(val,val*inv))
    for f in ['Phi','chi']:
        A,b,c1,dist,w=geometry('masa',f)
        for t in [0,1]:
            for k in 'UVLR':tab[5,f,t,k]=[final/dist,final/dist**2]
    return tab
def main():
    repo,root,dest=map(Path,sys.argv[1:4])
    B=repo/'checkpoints/Reserva/proyector_origen_real_20261208'
    parametros()
    Y=ventana(root)
    L,supremo=local(root)
    T=exterior(B)
    def term(f,t,z,ori,met,region):
        u,v=('U','V') if met!='Q' else ('L','R')
        if ori:u,v=v,u
        n1,d1,n2,d2=Y[f,t,u]
        coef=C*h*(I(2) if met=='Q' else I(1) if f=='Phi' else I('.5'))
        moment=met=='M'
        t1=(c+2*h)*n1+h*d1 if moment else n1
        t2=(c+2*h)*n2+h*d2 if moment else n2
        if region in ('propio','solape'):
            n=Y[f,z,v][2]
            return [coef*2*iv.pi*t2*n]*2
        if isinstance(region,int):
            J,J2=T[region,f,z,v]
            norm=None
        else:
            J,J2,n=L[region,f,z,v]
            norm=coef*2*iv.pi*t2*n
        geom=coef*2*t1*J
        inf=coef*n1*(((900-c+2*h)*J+h*J2) if moment else J)
        bound=menor(geom,norm) if norm is not None else geom
        return [bound,menor(inf,bound)]
    def one(region):
        out={}
        for label in ['E','Q','M']:
            for t,name in enumerate(labels):
                def entry(f,ori):
                    if t<2:return term(f,t,t,ori,label,region)
                    if isinstance(region,int):pairs=[(0,0),(1,1)]
                    else:pairs=[(2,1),(0,2)]
                    return agrupar(*(term(f,a,b,ori,label,region) for a,b in pairs))
                both=agrupar(*(entry(f,ori) for f in (['Phi'] if label=='Q' else ['Phi','chi'])
                    for ori in range(1 if region=='propio' else 2)))
                out[label+'/'+name]=dict(uniforme=snap(both[0]),infinito_mayorante=snap(both[1]))
        return out
    result={name:one(name) for name in groups+['vecinos','resto','todo','propio','solape']}
    names=['p_0_001','p_005_05','p_05_25','p_25_extremo','extremo']
    for j,name in zip([0,2,3,4,5],names):result[name]=one(j)
    def combine(filas):
        return {k:{w:snap(sum(I(result[name][k][w]) for name in filas)) for w in v}
            for k,v in result['todo'].items()}
    result['lejano']=combine(names)
    result['ventana_completa']=combine(['todo','propio','solape','lejano'])
    result['central']=combine(['todo','propio','solape'])
    for k,v in result.items():print(k,v['M/contraste'],flush=True)
    save(dest/'BALANCE.json',dict(partidas=result,
        maximo_continuo_exterior=supremo,unidades=['E','Q','E tau centrado'],cortes='uniforme para intervalos, incluso fraccionarios. Mayorante infinito desde 900.',
        lejano='p [0,.01], [.05,.5], [.5,2.5], [2.5,pi−1e−4], remate. Complemento de B.',
        alcance='Y de masa frente al complemento, incluido Y una vez. No incluye Z con Z. No sumar subtotales a sus componentes.'))
if __name__=='__main__':main()
