"""Segunda vía para los puntos en que el residuo de binary128 resulta demasiado ancho.
Q256 para las filas espaciales. La suma del residuo se verifica sin usar los pivotes.
Se conserva la dependencia de las variables compartidas de la proyección 3.
"""
from nodos import *
from laplace import ray
from verificar import check,rad,bigger,center
P=256;Q=1<<P
def fixed(a):return int(mp.nint(pt(a)*Q))
def binary(a):
    n,d=float(a).as_integer_ratio()
    return (n*Q)//d
def cf1(a,b):return (a*b)>>P
def cdiv(a,b):return (a<<P)//b
def wfixed(x):return I(x)/Q
def precompute(s,raw):
    J=s.J
    # En enteros: a_j=4j²/(4j²-1), mu=1+1/(3(2j+1)^2), b=2+2/(2j+1)^2.
    A=[0]+[Q+Q//(4*j*j-1) for j in range(1,J+2)]
    D=[2*Q+(2*Q)//(2*j+1)**2 for j in range(J+1)]
    MU=[Q+Q//(3*(2*j+1)**2) for j in range(J+1)]
    O=[[0]*(J+1) for _ in range(2)]
    for b in range(2):O[b][2399+b]=2*Q//(4799+2*b)
    for j0,col in enumerate(s.obs):
        rho,n,cL,cR,l,r,L,R=col
        z=fixed(rho)
        a=fixed(cL*l/(I('2240.5')*n));b=fixed(cR*r/(I('2479.5')*n))
        f=[0]*(J+1)
        g=a
        for j in range(2239,-1,-1):
            g=cf1(g,z);f[j]=g
        for j in range(2240,2480):
            u=j-2240
            f[j]=fixed(I(float(s.row[j0,u]))*I(float(s.weights[j0,u]))/((I(j)+I('.5'))*n))
        g=b
        for j in range(2480,J+1):
            g=cf1(g,z);f[j]=g
        g=fixed(rho**2241)*a>>P
        for j in range(J+1):
            f[j]-=g;g=cf1(g,z)
        assert max(map(abs,f))<Q
        for row,w in zip(O,(fixed(L),fixed(R))):
            for j in range(J+1):row[j]-=cf1(w,f[j])
    cols=[]
    for tag in labs:
        with np.load(Path(raw)/tag/'tau600.npz') as d:
            for u in np.vstack((d['q'][:,1:],d['v'][:,1:])):
                row=[cf1(binary(x),MU[j])*(2*j+1)//3200 for j,x in enumerate(u)]
                assert sum(map(abs,row))<5*Q
                cols.append(row)
    return A,D,MU,O,cols
def spatial(s,z,e,pre):
    A,D,MU,O,cols=pre;J=s.J
    data,er,_=ray(z,e,J,s.obs)
    q=data[0]
    a=fixed(e)
    diag=[x-cf1(y,a) for x,y in zip(D,MU)]
    traces=[];info=[]
    # Tres columnas reales normalizadas, del origen hacia la derecha.
    def particular(u0,obs):
        u=[u0];prev=0
        for j in range(J):
            y=((diag[j]*u[j]-A[j]*prev)>>P)-obs[j]
            u.append(cdiv(y,A[j+1]));prev=u[j]
        assert max(map(abs,u))<10**20*Q
        return u
    zero=[0]*(J+1)
    u=particular(Q,zero)
    last=I(D[-1])/Q-e*I(MU[-1])/Q-I(A[J+1])/Q*q
    def end(v):return last*wfixed(v[-1])-wfixed(A[J])*wfixed(v[-2])
    W=end(u)
    big(abs(W),'1e-12')
    for k,row in enumerate(O):
        f=particular(0,row)
        # Fijada cualquier aproximación, es la sustitución la que califica el resultado.
        alpha=(wfixed(row[J])+data[k+1]-end(f))/W
        ar,ai=fixed(alpha.real),fixed(alpha.imag)
        yr=[cf1(ar,a)+b for a,b in zip(u,f)]
        yi=[cf1(ai,a) for a in u]
        assert max(map(abs,yr+yi))<10**10*Q
        r=0
        for j in range(J):
            x=A[j];b=diag[j];d=A[j+1]
            r+=abs(b*yr[j]-x*yr[j-1]-d*yr[j+1]-(row[j]<<P))
            r+=abs(b*yi[j]-x*yi[j-1]-d*yi[j+1])
        last_err=last*Z(wfixed(yr[-1]),wfixed(yi[-1]))-wfixed(A[J])*Z(wfixed(yr[-2]),wfixed(yi[-2]))-wfixed(row[J])-data[k+1]
        res=I(r)/Q**2+abs(last_err)+I('1e-57')
        small(res,'1e-36')
        entries=[]
        for col in cols:
            val=Z(I(sum(a*b for a,b in zip(yr,col)))/Q**2,I(sum(a*b for a,b in zip(yi,col)))/Q**2)
            sc=I(sum(map(abs,col)))/Q+I('1e-64')
            entries.append(ball(val,37*res*sc/z.imag+I('1e-55')))
        info.append(snap(res))
        traces.append(entries)
    return traces,dict(residuos=info)
class Comunes(Prueba):
    def green(self,z,e,grad):return spatial(self,z,e,self.pre)
def audit(s,p,y0,y1):
    z=unit(p);e=4*iv.sin(p/2)**2
    k,b,D=lector(z,e);delta=s.pole;d0=I(pt(delta))
    B=6400-1600*e+d0;ratio=(d0-delta)/B
    small(ratio,'2e-12')
    rep={}
    for key,rows in y0['caras'].items():
        field,sig=key.split('/');sig=int(sig)
        m=1 if field=='Phi' else 100
        ang=theta(p,m)
        w=iv.sin(ang)/h;phase=unit(sig*600000*ang)
        for j,tag in enumerate(labs):
            data=list(map(G3,s.m3['pulsos'][tag]['proyecciones_firmadas_q_v']))
            cmb=lambda x:x[2] if m==100 else x[0]+i*x[1]
            u=cmb(data);v=cmb(data[3:])
            forced=1000*(v-i*sig*w*u)/B
            row={}
            for name,base in [('R',Z(1)),('L',k),('d',k-kappa())]:
                # Se expresa la parte compartida con el producto de cantidades reales o complejas
                # f_c q_3, f_c v_3 y los mismos productos por delta_0-delta.
                fL,fR=s._faces
                G=sig*phase*(fL*(base*b/D).imag-fR*(base/D).imag)/iv.pi
                main=G*(u/2+forced*(1+ratio))
                tail=abs(G*forced)*abs(ratio)**2/(1-abs(ratio))
                x0=cx(rows[j][name])
                x=cx(y1['caras'][key][j][name])
                check(x0+main+Z(err(tail),err(tail)),x)
                row[name]=dict(radio_directo=snap(rad(x)),radio_independiente=snap(rad(x0)+tail),
                       resto_segundo_orden=snap(tail),restituido=pair(x0+main+Z(err(tail),err(tail))))
            rep[key+'/'+tag]=row
    return rep
def main():
    repo,raw,out=map(Path,sys.argv[1:4])
    control=read(out/'LIMITES.json')['nodos_64000']
    log={}
    with tempfile.TemporaryDirectory() as d:
        test=Comunes(repo,raw,d)
        test.pre=precompute(test,raw)
        test._faces=test.faces
        test.faces=[I(0),I(0)]
        for label,p in [('inicio',I('1e-4')),('medio',iv.pi/2),('fin',iv.pi-I('1e-4'))]:
            a=test.node(p)
            comp=audit(test,p,a,control[label])
            log[label]=dict(comparacion=comp,base_sin_termino_regular=a)
            print(label,a['control'],max(float(r['R']['radio_independiente']) for r in comp.values()),flush=True)
    save(out/'DEPENDENCIA.json',dict(controles=log,
        alcance='Tres puntos. La parte común debe restituirse antes de integrar. Los radios independientes excluyen esa incertidumbre compartida.',
        cargo_nuevo_linea_3=0))
if __name__=='__main__':main()
