"""Dos rectángulos adyacentes a la unión de masa, sin solape espectral.

La salida de Gauss es diagnóstico. El techo de norma y el radio de
reconstrucción son intervalares y uniformes en cortes (también fraccionarios).
"""
from verificar import *
import numpy as np
from numpy.polynomial.chebyshev import chebval
from numpy.polynomial.legendre import leggauss
H=I('.000012')
def panel(rows,l,r,R0=None):
    half=(r-l)/2
    R=I('.00035') if R0 is None else I(R0)
    s0=I(lo(iv.sin(l-R)))
    small(R,lo(I('.018')*s0))
    rho=I(48) if R0 is None else R/half+iv.sqrt(1+(R/half)**2)
    small(half*(rho+1/rho)/2,lo(half+R))
    peak=I('1e15')*iv.exp(I(154000)*R)/s0**2
    small(peak,'1e60')
    d=len(rows)-1
    trunc,dt=error(peak,rho,d); matrix=scale(d); dat={}
    for field in ('Phi','chi'):
        for sign in (-1,1):
            for face in ('R','L'):
                a,b=[[cx(row['caras'][f'{field}/{sign}'][u][face]) for row in rows] for u in (0,1)]
                for tag,values in zip([*labs,'delta'],(a,b,[y-x for x,y in zip(a,b)])):
                    poly=dct(list(map(center,values)),matrix)
                    ep=bigger(*(rad(v) for v in values))
                    err0=2*d*ep+trunc
                    err1=2*sum(j*j for j in range(1,d+1))*ep+dt
                    v,dv=span(poly)
                    dat[field,sign,face,tag]=(poly,v+err0,dv+err1,err0,err1)
    return dat
def slope(l,r,m):
    A=(r-l)/2*I('1.6')*iv.sin(l)/I(hi(iv.sin(theta(r,m))/h))
    B=(r-l)/2*I('1.6')*iv.sin(r)/I(lo(iv.sin(theta(l,m))/h))
    return I(lo(A)),I(hi(B))
def norms(dat,field,tag,l,r,window):
    m=1 if field=='Phi' else 100
    A,B=slope(l,r,m);w=I(hi(iv.sin(theta(r,m))/h))
    result={}
    for f in ('U','V'):
        base=[I(0),I(0),I(0),I(0)]
        def one(x,dx):
            return x*iv.sqrt(B),(dx+(6*x if window else 0))/iv.sqrt(A)
        objects=[[] for _ in range(4)]
        for s in (-1,1):
            _,a,b,e,g=dat[field,s,'R',tag]
            _,c0,d,f0,g0=dat[field,s,'L',tag]
            P,Pd=one(a+c0,b+d);E,Ed=one(e+f0,g+g0)
            if f=='V': P,Pd,E,Ed=w*P,w*Pd+1000*P,w*E,w*Ed+1000*E
            for obj,x in zip(objects,(P,Pd,E,Ed)):obj.append(x*x)
        result[f]=[iv.sqrt(sum(row)) for row in objects]
    return result
def dense(dat,tag,field,l,r,window,n):
    u,w=leggauss(n)
    if window:
        folds=[(-.75,-.5),(-.5,.5),(.5,.75)]
        x=np.concatenate([(a+b)/2+(b-a)/2*u for a,b in folds])
        wt=np.concatenate([w*(b-a)/2 for a,b in folds])
        z=np.clip(4*(abs(x)-.5),0,1)
        wt*=1-3*z*z+2*z*z*z
    else:x,wt=u,w
    m=1 if field=='Phi' else 100
    half=float(pt((r-l)/2));p=float(pt((l+r)/2))+half*x
    phi=2*np.arcsin(.0005*np.hypot(m,80*np.sin(p/2)))
    w=wt*half*1.6*np.sin(p)/(np.sin(phi)/.001)
    def face(f,s):
        a=dat[field,s,f,tag][0]
        return chebval(x,[complex(float(pt(z.real)),float(pt(z.imag))) for z in a])
    L=np.concatenate([face('L',s) for s in (-1,1)])
    R=np.concatenate([face('R',s) for s in (-1,1)])
    phi=np.concatenate([-phi,phi])
    return phi,np.tile(w,2),{'U':R-L,'V':-1j*np.sin(phi)/.001*(R+L)}
def signed(win,ext,field,l,r,el,er,n):
    Y={t:dense(win,t,field,l,r,True,n) for t in ('original','adelantada','delta')}
    Zt={t:dense(ext,t,field,el,er,False,n) for t in ('original','adelantada','delta')}
    ang,w,_=Y['original'];p,v,_=Zt['original']
    a=np.exp(1j*ang[:,None]);b=np.exp(-1j*p[None,:])
    u=a*b;om=-np.expm1(1j*(ang[:,None]-p[None,:]))
    Q=(1+u)/3+(a+b)/6;J=1/12+(a+b)/12+u/4
    fac=float(pt(C*h))*(1 if field=='Phi' else .5)*w[:,None]*v[None,:]
    def edge(x):
        phase=np.exp(1j*x*(ang[:,None]-p[None,:]))
        return fac*phase*(((.001*x-float(pt(c)))*Q+.001*J)/om+.001*u*Q/om**2)
    N=900000; start=edge(N)
    mats={'abel':start,'hasta_900_128':start-edge(N+128)}
    out={}
    for k,f,g in (('Y_Z','U','V'),('Z_Y','V','U')):
        factors={}
        for t in labs:
            factors[t]=Y[t][2][f].conj()[:,None]*Zt[t][2][g][None,:]
        factors['delta']=Y['delta'][2][f].conj()[:,None]*Zt['adelantada'][2][g][None,:]+Y['original'][2][f].conj()[:,None]*Zt['delta'][2][g][None,:]
        out[k]={cut:{t:float(np.sum((mat*val).real)) for t,val in factors.items()} for cut,mat in mats.items()}
        for vv in out[k].values():
            assert abs(vv['delta']-(vv['adelantada']-vv['original']))<1e-12*(abs(vv['adelantada'])+abs(vv['original']))+1e-50
    # Comparación independiente de la contracción exterior en el primer
    # extremo de Abel, para el contraste (no intervalar). El segundo polo
    # simple del peso da una serie con factor j+1 para la cuerda al cuadrado.
    # Se mantiene un centro angular por signo de la ventana.
    mid=float(pt(theta((l+r)/2,1 if field=='Phi' else 100)))
    qmat=((1/3,1/6),(1/6,1/3));jmat=((1/12,1/12),(1/12,1/4))
    hor={}
    for k,f,g in (('Y_Z','U','V'),('Z_Y','V','U')):
        total=0j
        for sg in (-1,1):
            keep=(sg*ang>0)
            a0=np.exp(1j*(sg*mid-p))
            u0=-np.expm1(1j*(sg*mid-p))
            dstar=np.min(np.abs(u0))
            z=dstar*a0/u0
            t=np.expm1(1j*(ang[keep]-sg*mid))/dstar
            tj=t[:,None]**np.arange(96)
            phase=np.exp(1j*N*(ang[keep]-sg*mid))
            exterior=v*np.exp(1j*N*(sg*mid-p))
            for yt,zt in (('delta','adelantada'),('original','delta')):
                af=w[keep]*phase*Y[yt][2][f][keep].conj()
                bf=exterior*Zt[zt][2][g]
                for j in range(2):
                    for k0 in range(2):
                        hp=np.polynomial.polynomial.polyval(z,(af*np.exp(1j*j*ang[keep]))@tj)
                        hq=np.polynomial.polynomial.polyval(z, (np.arange(96)+1)*((af*np.exp(1j*(j+1)*ang[keep]))@tj))
                        aa=((.001*N-float(pt(c)))*qmat[j][k0]+.001*jmat[j][k0])*hp/u0
                        bb=.001*qmat[j][k0]*np.exp(-1j*p)*hq/u0**2
                        total+=np.sum(bf*np.exp(-1j*k0*p)*(aa+bb))
        total=total.real*float(pt(C*h))*(1 if field=='Phi' else .5)
        diff=abs(total-out[k]['abel']['delta'])
        assert diff < 1e-7*abs(out[k]['abel']['delta'])+1e-27,(total,out[k])
        hor[k]=dict(contraste=float(total),diferencia=float(diff))
    out['horner_96_control_abel']=hor
    return out
def main():
    rep,out=map(Path,sys.argv[1:3])
    l,r=I('.019988'),I('.020012')
    win=panel(read(rep/'NODOS_masa_64000_64.json')['nodos'],l,r)
    cases={}
    wide=len(sys.argv)>3 and sys.argv[3]=='ancho'
    for label,data in read(out/('ANCHOS.json' if wide else 'PANELES.json')).items():
        ends=[('.019788','.019988'),('.020012','.020212')] if wide else [('.019976','.019988'),('.020012','.020024')]
        el,er=map(I,ends[0 if label=='debajo' else 1])
        ext=panel(data['filas'],el,er,'.00025' if wide else None)
        result={}
        for field in ('Phi','chi'):
            Y={t:norms(win,field,t,l,r,True) for t in ('original','adelantada','delta')}
            Z0={t:norms(ext,field,t,el,er,False) for t in ('original','adelantada','delta')}
            rad0={}
            cost=2*iv.pi*C*h*(1 if field=='Phi' else I('.5'))
            for k,f,g in (('Y_Z','U','V'),('Z_Y','V','U')):
                T={};R={}
                for t,items in [('original',[('original','original')]),('adelantada',[('adelantada','adelantada')]),('delta',[('delta','adelantada'),('original','delta')])]:
                    tot=e0=I(0)
                    for a,b in items:
                        u,du,eu,de=Y[a][f];v,dv,ev,dve=Z0[b][g]
                        W=lambda x,dx:(c+2*h)*x+h*dx
                        tot+=cost*W(u,du)*v
                        # Both exact norms are upper bounds. Add Ewin*Eext
                        # to cover the reconstructed exterior in the first term.
                        e0+=cost*(W(eu,de)*(v+ev)+W(u,du)*ev)
                    T[t]=snap(tot);R[t]=snap(e0)
                rad0[k]=dict(techo_uniforme=T,radio_solo_reconstruccion=R)
            result[field]=dict(intervalar=rad0,diagnostico_24=signed(win,ext,field,l,r,el,er,24),
                               diagnostico_48=signed(win,ext,field,l,r,el,er,48))
        cases[label]=result
    save(out/('PRODUCTOS_ANCHOS.json' if wide else 'PRODUCTOS_LOCALES.json'),dict(filas=cases,alcance='Dos paneles locales; para Gauss no se acredita su error por diferencia de orden.',cargo_nuevo_linea_3=0))
if __name__=='__main__':main()
