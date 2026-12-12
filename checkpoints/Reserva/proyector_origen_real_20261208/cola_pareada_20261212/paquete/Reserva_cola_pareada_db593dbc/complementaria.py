"""Núcleo de la partición temporal 1-W para un par de frecuencias. Evaluación con mpmath."""
import mpmath as mp
def par(q,L,mu,inicio=900000,fraccion=0,h='0.001',c='63.209155810178025'):
    """Devuelve h suma (1-W_n) exp(i mu n), sin peso y con (h(n+s)-c).
    Se acepta mu complejo si Im mu > -L. Evaluar por separado las dos ramas con su reloj.
    Este núcleo no contiene caras, fase del lanzamiento ni el prefactor de flujo.
    """
    l=mp.mpf(L);t=mp.mpf(h);A=mp.mpf(c);s=mp.mpf(fraccion)
    zeta=mp.j*mu-l
    assert q>=1 and inicio>=0 and zeta.real<0
    den=-mp.expm1(zeta);z=mp.exp(zeta)
    p=mp.exp(inicio*zeta);fac=[mp.mpf(1)]
    rows=[p/den]
    for j in range(1,q+1):
        p*=l*inicio/j
        fac.append(fac[-1]*l/j)
        rows.append((p+z*mp.fsum(fac[i]*rows[j-i] for i in range(1,j+1)))/den)
    K=t*mp.fsum(rows[:-1])
    M=(t*s-A)*K+t*t/l*mp.fsum(j*rows[j] for j in range(1,q+1))
    return K,M
def control():
    mp.mp.dps=90
    tests=0
    for q in (1,5,11):
        for mu in (mp.mpf(0),mp.mpf('.007'),mp.mpf('-.51'),mp.mpc('.09','.003')):
            x=mp.mpf('.19');s=mp.mpf('.375');h=mp.mpf('.001');c=mp.mpf('63.209155810178025')
            R=par(q,x,mu,8,s)
            z=mp.exp(mp.j*mu-x)
            w=[z**n*mp.fsum((n*x)**i/mp.factorial(i) for i in range(q))*h for n in range(8,1300)]
            assert abs(R[0]-mp.fsum(w))<mp.mpf('1e-80')
            assert abs(R[1]-mp.fsum(v*((j+8+s)*h-c) for j,v in enumerate(w)))<mp.mpf('1e-80')
            tests+=1
    for q,l in [(32,'2e-21'),(46,'1e-20')]:
        for mu in (mp.mpf(0),mp.mpf(l)*mp.mpf('.014'),mp.mpf('-.15')):
            a,b=par(q,l,mu)
            m=mp.mpf(l);n=900000
            # Identidad de cambio del primer índice sin diferencias numéricas de la fase.
            a1,b1=par(q,l,mu,n+1)
            x=mp.exp(n*(mp.j*mu-m))*mp.fsum((n*m)**i/mp.factorial(i) for i in range(q))/1000
            assert abs(a-a1-x)<mp.mpf('1e-61')
            assert abs(b-b1-x*(900-mp.mpf('63.209155810178025')))<mp.mpf('1e-40')
            tests+=1
    return tests
if __name__=='__main__':print(control())
