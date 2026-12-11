"""Auditoría estática de la primitiva propia del tercer modo, en caras físicas."""
import sys, hashlib, json, math
from pathlib import Path
from fractions import Fraction as Q
import mpmath as mp
from mpmath import iv
mp.mp.dps=90
iv.dps=82
I=iv.mpf
dt=Q(1,1000)
origin=Q('536.790844189821975')
ROOT=Path('checkpoints/Reserva/proyector_origen_real_20261208')
D=ROOT/'tercer_modo_fisico_20261210'
BASE='964a46f9ef4add6f397668e47c9c88d54012c9fb'
HASH={
 'RESULTADO.json':'88f65630541cf15ad9a7e85bce88d270956e3fb0fff04f93b2827e0e940c9665',
 'ALTERNATIVO.json':'d9194c74a06ba200b89018a3e5446addb2cc9dff3cf2a3b747b9e90dcf024b88',
 'PRESUPUESTO.json':'f95bae6344f2b0ae11f5272125df430b05fae91ebe5f57d0666d22dbd6e5964a'}
def rat(a):
    a=Q(a);return I(a.numerator)/a.denominator
def lo(a):return mp.mpf(a._mpi_[0])
def hi(a):return mp.mpf(a._mpi_[1])
def up(a):return math.nextafter(float(hi(a)),math.inf)
def dn(a):return math.nextafter(float(lo(a)),-math.inf)
def pair(a):return [dn(a),up(a)]
def load(repo,name):
    a=(repo/D/name).read_bytes()
    if hashlib.sha256(a).hexdigest()!=HASH[name]:raise ValueError(name)
    return json.loads(a)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def phased(th,n):
    return (iv.cos(th*n),iv.sin(th*n))
def spectral(d,m):
    h=rat(dt); mu=6400+m*m+I(d); x=h*iv.sqrt(mu)/2
    s=2*x*iv.sqrt(1-x*x); c=1-2*x*x
    th=2*iv.atan2(x,iv.sqrt(1-x*x))
    return th,s,c
def gaps(data):
    trials=data['semieje_pruebas_inercia']
    top=max(Q(u) for _,l,u,count in trials if count==3 and Q(u)<Q('2e-9'))
    assert all(any(N==nk and Q(u)==top and count==3 for N,l,u,count in trials) for nk in (1600000,2000000))
    assert any(l=='.01236' and k==2 for _,l,u,k in trials)
    assert any(l=='194.21' and k==0 for _,l,u,k in trials)
    dlo,dhi=map(Q,data['delta_lambda'])
    assert 0<top<dlo<dhi<Q('.01236')
    out={}
    for f,m in [('Phi',1),('chi',100)]:
        h=rat(dt); slo=spectral(data['delta_lambda'],m)[1]
        gapbelow=h*h*rat(dlo-top)/(2*slo)
        # Since lambda_max < 6594.21, all angles < pi/2.
        assert dt**2*(Q('6594.21')+m*m)<2
        assert lo(h*h*rat(Q('.01236')-dhi)/2)>hi(gapbelow)
        assert lo(h*80)>hi(gapbelow)
        out[f]=dn(gapbelow)
    return out
def spline_endpoint(x, nat, L, J, cast):
    n=x.numerator//x.denominator
    w=cast(origin+x*dt)
    if nat:return w*(L(n-1)+L(n))/2,-J(n)
    t=cast(x-n)
    A=((1-t)**2*L(n-1)+(1+2*t-2*t**2)*L(n)+t**2*L(n+1))/2
    spline=((1-t)**3*J(n-1)+(4-6*t**2+3*t**3)*J(n)+(1+3*t+3*t**2-3*t**3)*J(n+1)+t**3*J(n+2))/6
    return w*A,-spline
def direct(a,b,F,cast):
    if a.denominator==b.denominator==1:
        u,v=int(a),int(b)
        return cast(dt)*sum(cast(origin+n*dt)*F(n)/(2 if n in (u,v) else 1) for n in range(u,v+1))
    # Exactly integrate the product of two affine functions, independently
    # of the antiderivative used for the decomposition.
    s=cast(0)
    for n in range(a.__floor__(), b.__ceil__()):
        left=max(a,Q(n)); right=min(b,Q(n+1))
        if left>=right:continue
        F0,F1=F(n),F(n+1)
        f=lambda j:F0+cast(j-n)*(F1-F0)
        w0,w1=cast(origin+left*dt),cast(origin+right*dt)
        f0,f1=f(left),f(right)
        s+=cast((right-left)*dt)*(2*w0*f0+w0*f1+w1*f0+2*w1*f1)/6
    return s
def faces(l,r,q,factor,cast):
    def flux(n):
        v=[(b-a)/(2*cast(dt)) for a,b in zip(q(n-1),q(n+1))]
        # Normalized FV mode evaluated on both physical cells.
        ql,qr=[l*a for a in q(n)],[r*a for a in q(n)]
        vl,vr=[l*a for a in v],[r*a for a in v]
        return factor*(dot(vr,qr)-dot(vl,ql))
    return flux
def rational_checks():
    def mul(a,b):return (a[0]*b[0]-a[1]*b[1],a[0]*b[1]+a[1]*b[0])
    x,y=Q(3,5),Q(4,5)
    def trig(n):
        a,b=(Q(1),Q(0)),(x,y if n>=0 else -y)
        for i in range(abs(n)):a=mul(a,b)
        return a
    count=0
    for Q0,V0 in [([Q(2,9)],[Q(-1,7)]),([Q(-1,8),Q(5,11)],[Q(1,4),Q(1,3)]),([Q(1),Q(0)],[Q(0),Q(1)])]:
        k=Q(17,23); l,r=Q(-4,13),Q(3,7)
        b0=k*(r*r-l*l)/2
        freq=Q0,V0
        br=b0*(dot(Q0,Q0)-dot(V0,V0))/4
        bi=-b0*dot(Q0,V0)/2
        def L(n):
            c,s=trig(2*n+1);return 2*(br*c-bi*s)
        def J(n):
            c,s=trig(2*n);return dt*(br*s+bi*c)/y
        def q(n):
            c,s=trig(n);return [a*c+b*s for a,b in zip(*freq)]
        for a,b in [(Q(0),Q(1)),(Q(1),Q(7)),(Q(4),Q(15)),(Q(3,8),Q(7,8)),
                    (Q(1,4),Q(17,4)),(Q(3),Q(31,4)),(Q(21,4),Q(8))]:
            F=faces(l,r,q,k,Q)
            assert dt*F(a.__floor__())==L(a.__floor__())-L(a.__floor__()-1)
            native=a.denominator==b.denominator==1
            fa=spline_endpoint(a,native,L,J,Q); fb=spline_endpoint(b,native,L,J,Q)
            assert sum(fb)-sum(fa)==direct(a,b,F,Q)
            count+=1
    return count
def calculate(data,check):
    out={}; total=I(0)
    for n,p in data['pulsos'].items():
        subtotal=I(0); row={}
        left,right=map(I,data['caras_fisicas_por_unidad_de_proyeccion'])
        for field,m,g,i in [('Phi',1,I(1),0),('chi',100,I('.5'),2)]:
            arr=list(map(I,p['proyecciones_firmadas_q_v']))
            q=arr[:2] if i==0 else [arr[i]]
            v=arr[3:5] if i==0 else [arr[i+3]]
            th,sn,cs=spectral(data['delta_lambda'],m)
            t=[a*rat(dt)/sn for a in v]
            Cg=4*iv.pi*3600*40*g
            dk=Cg*(right**2-left**2)/2
            br=dk*(sum(a**2 for a in q)-sum(a**2 for a in t))/4
            bi=-dk*dot(q,t)/2
            rebuild=iv.sqrt(br**2+bi**2)
            prior=I(p[field]['modulo_armonico_2theta_primitiva_fisica'])
            assert max(lo(rebuild),lo(prior))<=min(hi(rebuild),hi(prior))
            cert=2*rat(dt)*I(math.nextafter(float(hi(prior)),math.inf))/sn
            subtotal+=cert
            rt=dict(beta_firmada=[pair(br),pair(bi)],modulo_reconstruido=pair(rebuild),
                    cota_diferencia_J=up(cert))
            if check:
                def hist(j):
                    c,s=phased(th,j);return [a*c+b*s for a,b in zip(q,t)]
                def L(j):
                    c,s=phased(th,2*j+1);return 2*(br*c-bi*s)
                def J(j):
                    c,s=phased(th,2*j);return rat(dt)*(br*s+bi*c)/sn
                checks=[]
                for a,b in [(Q(300000),Q(300013)),(Q('300002.25'),Q('300009.75')),(Q('300000.25'),Q('300000.75'))]:
                    nat=a.denominator==b.denominator==1
                    e0,r0=spline_endpoint(a,nat,L,J,rat)
                    e1,r1=spline_endpoint(b,nat,L,J,rat)
                    val=e1-e0+r1-r0
                    F=faces(left,right,hist,Cg,rat)
                    comp=direct(a,b,F,rat)
                    assert lo(val-comp)<=0<=hi(val-comp),(n,field,a,b)
                    assert hi(abs(r1-r0))<hi(cert)
                    checks.append(dict(cortes_indices=[str(a),str(b)],borde_a=pair(e0),borde_b=pair(e1),
                        diferencia_resto=pair(r1-r0),momento_por_extremos=pair(val),momento_directo=pair(comp)))
                rt['controles_directos']=checks
            row[field]=rt
        row['cota_por_pulso']=up(subtotal)
        total+=subtotal;out[n]=row
    return dict(pulsos=out,cota_conjunta=up(total))
if __name__=='__main__':
    assert not sys.flags.optimize
    repo=Path(sys.argv[1])
    data=load(repo,'RESULTADO.json')
    alt=load(repo,'ALTERNATIVO.json')
    p=load(repo,'PRESUPUESTO.json')
    assert p['nueva_cota_unica_conjunta_Etau']=='7.21e-12' and not p['nueva_partida_cubre_automodo']
    direct1=calculate(data,True); direct2=calculate(alt,False)
    assert direct1['cota_conjunta']<=3.173e-42
    print(json.dumps(dict(base=BASE,principal=direct1,alternativo=direct2,controles_racionales=rational_checks(),
        separacion_cuerda_inferior=gaps(data),aporte_incidente=0,partida_cruce_continuo_ya_registrada='7.21e-12',
        nuevo_cargo_presupuestario=0),indent=2,sort_keys=True))
