"""Autoaporte del perfil de χ con las dos muestras de borde y la primitiva interior.
El peso de los trapecios se aplica a los productos ya formados."""
from umbral import *
from math import factorial,comb
i=iv.mpc(0,1)
def cis(t):return iv.mpc(iv.cos(t),iv.sin(t))
def shift(beta,k):
    # Coeficientes del polinomio Q(n+1), con Q(n) de grado k.
    return [sum(beta[j]*comb(j,s) for j in range(s,k+1)) for s in range(k+1)]
def power_sums(n,k):
    # Σ j^r para 0≤j<n, r=0..k, sin aproximación
    z=[]
    for r in range(k+1):
        u=n**(r+1)-sum(comb(r+1,a)*z[a] for a in range(r))
        x,rem=divmod(u,r+1);assert not rem
        z.append(x)
    return z
def polynomial(Y,k):
    co=[-4,24,-36,16]
    c2=[sum(co[a]*co[b] for a in range(4) for b in range(4) if a+b==j) for j in range(7)]
    t=I('.5')
    def m(a):return (1-t**a)/a
    def mu(j):
        s=j+t
        return t**s/s+sum(v*m(s+l) for l,v in enumerate(co))
    beta=[iv.sqrt(Y)*(-i*Y)**j*mu(j)/factorial(j) for j in range(k+1)]
    return beta,c2[0]*iv.ln(2)+sum(c2[l]*m(l) for l in range(1,7))
def norms(Y,d,k):
    beta,ramp=polynomial(Y,k)
    # Módulo puntual de g−1 ≤ 80x en el soporte.
    rem=I('1.285')**(k+1)/factorial(k+1)
    err=iv.pi*iv.sqrt(d)+160*Y**I('1.5')/3+2*iv.sqrt(Y)*rem
    l1=2*iv.sqrt(Y)*(1+80*Y)
    e2=161*Y+4*d/Y
    l2=iv.ln(1+Y/(2*d))-Y/(Y+2*d)+ramp+plusminus(e2)
    return beta,err,l1,l2
def main():
    R,ev=map(Path,sys.argv[1:3])
    data=read(R/'checkpoints/Reserva/proyector_origen_real_20261208/residuos_abiertos_20261208/RESULTADO.json')['intervalos']['inferior']
    rho=I(data['rho'])+plusminus(I('1e-64'))
    kappa=I(data['K1'])+plusminus(I('1e-37'))
    h=I('.001');N=900000;c=I('63.209155810178025')
    w0=100*iv.sqrt(1-I('.0025'))
    theta=2*iv.atan2(I('.05'),iv.sqrt(1-I('.0025')))
    d=I('.8')*(1-rho)**2/(w0*rho)
    Y=I('1e-6');k=24
    beta,err,l1,l2=norms(Y,d,k)
    bb=shift(beta,k)
    def approx(n):return sum(b*n**j for j,b in enumerate(beta))
    F=-4*iv.pi*60**2*40*I('.5')*(1-kappa*kappa)/4
    def make(dly):
        m=N+dly
        p=power_sums(m,2*k)
        pol=cis(-theta)*sum(conj(b)*a*p[j+l] for j,b in enumerate(beta) for l,a in enumerate(bb))
        assert (m+1)*1e-6<1.285
        pre=pol.real+plusminus(m*err*(2*l1+err))
        edge=(cis(-theta)*conj(approx(m))*approx(m+1)).real+plusminus(err*(2*l1+err))
        assert lower(iv.sin(theta))>0
        # La parte con signos iguales usa Parseval en toda la recta y simetría de n y −n−1.
        core=iv.pi*I([lower(iv.cos(theta+Y)),upper(iv.cos(theta))])*l2-pre-edge/2
        both=core+plusminus((I('.5')+1/iv.sin(theta))*l1*l1)
        def one(t):
            A=comp(t['A'])/rho
            def X(n):
                return -2*((A*cis(-theta*n)*approx(n+dly)).imag+plusminus(abs(A)*err))
            b0=X(N-1)*X(N);b1=X(N)*X(N+1)
            z=2*abs(A)**2*both
            E=F*(b0+b1)
            M=F*((h*N-c)*b0+(h*(N+1)-c)*b1+2*h*z)
            return E,M,dict(E=box(E),M=box(M),Q='0',B_izquierda=box(b0),B_derecha=box(b1),
                       suma_pesada=box(z),prefijo_real=box(pre),suma_regular=box(core))
        return one
    funcs=[make(o) for o in (0,384000)];checked=[];hulls={}
    keys=['original','adelantada']
    for stat in read(ev/'SALTO.json'):
        z=stat['franjas'][0]
        vals=[f(z[t]) for t,f in zip(keys,funcs)]
        record={s:v[2] for s,v in zip(keys,vals)}
        for label,idx in [('E',0),('M',1)]:
            delta=vals[1][idx]-vals[0][idx]
            record['delta_'+label]=box(delta);hulls.setdefault(label,[]).append(delta)
        checked.append(dict(radio=stat['M'],datos=record))
    for v in hulls.values():overlap(*v)
    limits={k:box(I([min(map(lower,x)),max(map(upper,x))])) for k,x in hulls.items()}
    print('Primitiva perfil',limits)
    out=dict(modelo='Perfil de masa de χ en las dos caras (κA,A), desde N hasta infinito. Incluido una vez en el modelo global.',
             N=N,grado=k,Y=box(Y),d=box(d),error_de_envolvente=box(err),L1_max=box(l1),L2_cuadrado=box(l2),
             contraste=limits,verificaciones=checked)
    (ev/'PRIMITIVA.json').write_text(json.dumps(out,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
