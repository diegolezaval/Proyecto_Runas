"""Núcleo de pares separado, con ambos cortes y cota uniforme del truncamiento."""
from cuerda_local import *
def kernel(phi,psi,N,T=None):
    u=mp.exp(mp.j*(phi-psi))
    return (u**N-(u**T if T is not None else 0))/(1-u)
def separated(phi,psi,phi0,N,T=None,k=96):
    z=mp.exp(mp.j*(phi0-psi))
    a=mp.expm1(mp.j*(phi-phi0));g=a*z/(1-z)
    # Límite de Abel sólo en frecuencia separada.
    # Los dos extremos corresponden a dos productos de transformadas unidimensionales.
    left=mp.exp(mp.j*N*(phi-phi0));right=z**N
    if T is not None:left2=mp.exp(mp.j*T*(phi-phi0));right2=z**T
    q=mp.mpc(1);res=mp.mpc(0)
    for _ in range(k):
        res+=q*(left*right-(left2*right2 if T is not None else 0))/(1-z)
        q*=g
    return res,abs(g)
def signed_test():
    # Control con datos continuos artificiales separados, dos arcos.
    # Y(phi)=(1-u²)^2 en un tramo, Z(psi)=1+iu, vértices no puntuales.
    U=mp.mpf('0.00128');a=mp.mpf('2.245e-7')
    V=U+mp.mpf('7.4e-7');b=mp.mpf('1.02e-7')
    N=900000;T=900031
    points,weights=mp.gauss_quadrature(18,'legendre')
    mid=mp.mpf('.875');anc=mp.mpf('63.209155810178025');h=mp.mpf('.001')
    fx=[(U+a*x,(1-x*x)**2,-4*x*(1-x*x)/a,ww*a) for x,ww in zip(points,weights)]
    fy=[(V+b*x,1+mp.j*x,ww*b) for x,ww in zip(points,weights)]
    rankerr=mp.mpf(0);C=[]
    for n,Tn in [(N,T),(N,10**18),(N,None)]:
        g0=g1=0
        for ph,y,dy,w in fx:
            for q,z,v in fy:
                base=kernel(ph,q,n,Tn);kk,r=separated(ph,q,U,n,Tn)
                assert abs(kk-base)<2*r**96/(1-r)/abs(1-mp.exp(mp.j*(U-q)))+mp.mpf('1e-115')
                hY=mp.j*h*dy+(mid*h-anc)*y
                g0+=w*v*base*z*hY;g1+=w*v*kk*z*hY
        rankerr=max(rankerr,abs(g0-g1))
        C.append([n,Tn,mp.nstr(abs(g0-g1),12)])
    # Traslado del índice al peso de la ventana, integración angular continua.
    def phat(n,der):
        return mp.quad(lambda x:((-4*x*(1-x*x)/a) if der else (1-x*x)**2)*mp.exp(mp.j*n*(U+a*x))*a,[-1,0,1])
    dif=max(abs(mp.j*phat(n,True)-n*phat(n,False)) for n in [N,N+5,N+30])
    assert dif<mp.mpf('1e-115')
    return dict(errores_modelo=C,mover_n_al_error=mp.nstr(dif,12),diferencia_max=mp.nstr(rankerr,12))
def main():
    dest=Path(sys.argv[1]);old=read(dest/'CUERDA_LOCAL.json')
    caps={}
    for edge in ('masa','alto'):
        H=I('.000012');u=I('.02') if edge=='masa' else iv.pi-I('.02')
        for m in (1,100):
            v=theta(u,m)
            dist=lambda a:2*iv.sin(abs(theta(u+I(a)*H,m)-v)/2)
            full=max(hi(dist('.75')),hi(dist('-.75')))
            exterior=min(lo(dist(1)),lo(dist(-1)))
            rr=I(full)/exterior
            small(rr,'.752')
            caps[f'{edge}/{m}']=snap(rr)
    q=96
    r=I('.752')
    # J con separación mínima en la ventana también domina J desde su centro.
    # La cota original ya incorpora ambos extremos de la geométrica finita.
    now={k:snap(sum(I(v[k]) for v in old['total'].values())*r**q/(1-r)) for k in ('E','Q','M')}
    save(dest/'SEPARABLE.json',dict(orden=q,razones=caps,resto_kernel_exterior=now,control=signed_test(),
          validez='Cruces exteriores separados; no incluye los pares con frecuencias del mismo panel.',
          parcial_y_limite=True,corte_arbitrario_peso_movido_a_Y=True,modo3_sin_cargo_nuevo=True,
          faltante='Transformadas exteriores firmadas que multiplican las 96 potencias, mas los cruces locales.'))
if __name__=='__main__':main()
