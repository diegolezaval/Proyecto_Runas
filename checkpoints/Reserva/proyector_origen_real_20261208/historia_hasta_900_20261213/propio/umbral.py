"""Intervalos del cruce de masa de χ por franjas en y. Regla del trapecio sobre los flujos."""
import json,sys
from pathlib import Path
import mpmath as mp
mp.mp.dps=120
iv=mp.iv;iv.dps=95;I=iv.mpf
def read(p):return json.loads(p.read_text())
def lower(x):return mp.mpf(x.a)
def upper(x):return mp.mpf(x.b)
def below(x,y):
    assert upper(x)<lower(I(y)),(x,y)
def box(v):
    # Margen decimal para los números de salida. Los datos internos son intervalos.
    e=mp.mpf('1e-42')*max(abs(upper(v)),abs(lower(v)),mp.mpf('1e-60'))
    a=mp.nstr(lower(v)-e,48);b=mp.nstr(upper(v)+e,48)
    assert upper(I(a))<=lower(v) and lower(I(b))>=upper(v)
    return [a,b]
def plusminus(d):return I([-1,1])*d
def comp(b):return iv.mpc(I(b[0]),I(b[1]))
def conj(v):return iv.mpc(v.real,-v.imag)
def overlap(x,y):
    assert max(lower(x),lower(y))<=min(upper(x),upper(y))
def main():
    base=Path(sys.argv[1])/'checkpoints/Reserva/proyector_origen_real_20261208'
    ev=Path(sys.argv[2])
    rho=I(read(base/'residuos_abiertos_20261208/RESULTADO.json')['intervalos']['inferior']['rho'])+plusminus(I('1e-64'))
    h=I('.001');w0=100*iv.sqrt(1-I('.0025'));beta=I('.8')/w0
    d=beta*(1-rho)**2/rho
    C=4*iv.pi*60**2*40;gamma=I('.5')
    U=I('1e-10');Y=I('1e-6');N=900000
    scale=4*C*gamma*h*h*w0/rho
    def J(L):
        t=iv.sqrt(L/d)
        u=iv.ln(1+L/d)/2;v=iv.atan2(t,I(1))-t/(1+t*t)
        return iv.mpc(L/(L+d)-u,v),u+v
    def errors(L):
        s=I(2)*L**I('1.5')/3
        e0=1000*L+20*(N+10)*iv.sqrt(Y)*s
        e1=(I('1e9')*L+10*(L/U)**I('1.5')+40*(N*N+200)*iv.sqrt(Y)*s+64000*e0)
        return e0,e1
    def col(b,k,L):
        r=b[k]
        z=comp(r['Z']);A=comp(r['A']);ez=I(r['radio_Z'])+I('1e-10')
        below(L,I(r['y_minimo_del_exterior']))
        return z,A,ez,(abs(z)+ez)*abs(A)
    keys=['original','adelantada','resta']
    check=[];ranges={}
    for obj in read(ev/'SALTO.json'):
        panels=[];last=I(0)
        accumulated=[I(0),I(0),I(0)]
        for b in obj['franjas']:
            hi=I('1.28e-19')*I(4)**b['j']
            below(last,hi);below(hi,'4e-17')
            jt,at=J(hi);jo,ao=J(last);D=jt-jo;ab=at-ao
            E0,E1=errors(hi)
            cols=[col(b,k,hi) for k in keys]
            z0,A0,e0,l0=cols[0];z1,A1,e1,l1=cols[1];zd,Ad,ed,ld=cols[2]
            below(abs(zd-z1+z0),'1e-17')
            overlap(Ad.real,(A1-A0).real);overlap(Ad.imag,(A1-A0).imag)
            rows={}
            for j,k in enumerate(keys):
                if j==2:
                    P=conj(zd)*A1+conj(z0)*Ad
                    err=ed*abs(A1)+e0*abs(Ad);loss=l0+l1
                else:
                    z,A,ez,loss=cols[j]
                    P=conj(z)*A;err=ez*abs(A)
                a=scale*iv.pi*(D*P).real
                eZ=scale*iv.pi*ab*err
                em=scale*loss*E1
                r=a+plusminus(eZ+em)
                accumulated[j]+=r
                ranges.setdefault((b['j'],k),[]).append(accumulated[j])
                rows[k]=dict(M=box(r),principal=box(a),radio_salto=box(eZ),radio_nucleo=box(em),
                             E_max=box(scale*loss*E0/h),M_acumulado=box(accumulated[j]))
            panels.append(dict(j=b['j'],desde=box(last),hasta=box(hi),resultados=rows))
            last=hi
        check.append(dict(M_estatico=obj['M'],franjas=panels))
    assert len(check)==2
    band={}
    for (jj,k),v in ranges.items():
        overlap(*v)
        band.setdefault(str(jj),{})[k]=box(I([min(map(lower,v)),max(map(upper,v))]))
    out=dict(alcance='Cruce firmado de −2 d de χ con la velocidad del perfil completo en ambas hojas, sin primitiva. Ya está dentro del continuo. Sin fuerza posterior al corte.',
             inicio=N,desde='0',umbral='1.28e-19 * 4^j',regla='trapecio de los flujos y de su momento',d=box(d),envolvente_M=band,comprobaciones=check)
    for j in ('0',str(panels[-1]['j'])): print(j,band[j]['resta'])
    (ev/'UMBRAL.json').write_text(json.dumps(out,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
