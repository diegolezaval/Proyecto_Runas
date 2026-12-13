"""Polo inferior de χ en el reloj de la portadora. La cuenta de Abel es un diagnóstico separado."""
from umbral import *
def cbox(z):return [box(z.real),box(z.imag)]
def main():
    R,ev=map(Path,sys.argv[1:3])
    d=read(R/'checkpoints/Reserva/proyector_origen_real_20261208/residuos_abiertos_20261208/RESULTADO.json')['intervalos']['inferior']
    rho=I(d['rho'])+plusminus(I('1e-64'))
    kap=I(d['K1'])+plusminus(I('1e-37'))
    deriv=I(d['D_derivada'])+plusminus(I('1e-37'))
    h=I('.001');N=900000;c=I('63.209155810178025')
    mass=100;w0=100*iv.sqrt(1-I('.0025'));beta=I('.8')/w0
    C=4*iv.pi*60**2*40;gamma=I('.5')
    def ang(x):return 2*iv.atan2(x,iv.sqrt(1-x*x))
    lam=-1600*(1-rho)**2/rho
    lp=1600*(1/rho**2-1)
    t=ang(h*iv.sqrt(mass*mass+lam)/2)
    gap=ang(I('.05'))-t
    below(I('3e-26'),gap);below(gap,'3.1e-26');below(I('.099'),iv.sin(t))
    om=iv.sin(t)/h
    factor=iv.mpc(0,1)*iv.pi*lp/(iv.sqrt(beta)*2*om/h)
    K=C*gamma*(1-kap*kap)/2
    def surface(L):
        x=iv.sqrt(L/gap)
        return (iv.atan2(x,I(1))-x/(1+x*x))/iv.sqrt(gap)
    def pole(row):
        q=factor*comp(row['A'])
        er=I(row['radio_polo'])
        n=comp(row['N'])+iv.mpc(plusminus(er),plusminus(er))
        q2=-iv.mpc(0,1)*n*lp/(deriv*2*om/h)
        overlap(q.real,q2.real);overlap(q.imag,q2.imag)
        return q
    def own(u):
        v=abs(K)*abs(u)
        coef=2*v*iv.cos(t)
        below(I(0),coef)
        return dict(coeficiente_oscilatorio_de_t_menos_c=box(coef),
                    resto_M_max=box(v*(2*abs(N*h-c)+h*(4+2/iv.sin(t)))),
                    E_max_cualquier_corte_nativo=box(4*v),Q='0')
    keys=['original','adelantada','resta']
    S=4*C*gamma*h*om
    checks=[];hull={};own_limits=[]
    for obj in read(ev/'SALTO.json'):
        rows=obj['franjas'][0]
        P=[pole(rows[nam]) for nam in keys]
        Po,Pa,Pd=P
        overlap(Pd.real,(Pa-Po).real);overlap(Pd.imag,(Pa-Po).imag)
        own_map={key:own(u) for key,u in zip(keys,[Po*Po,Pa*Pa,Pd*(Po+Pa)])}
        own_limits.append(own_map['resta']['coeficiente_oscilatorio_de_t_menos_c'])
        total=[I(0),I(0),I(0)]
        last=I(0);bands=[]
        for b in obj['franjas']:
            L=I('1.28e-19')*I(4)**b['j']
            below(last,L);below(L+gap,'4e-17')
            coeff=surface(L)-surface(last)
            Z=[comp(b[n]['Z']) for n in keys]
            e=[I(b[n]['radio_Z'])+I('1e-10') for n in keys]
            loss=[(abs(z)+err)*abs(p) for z,err,p in zip(Z,e,P)]
            results={}
            for j,nam in enumerate(keys):
                if j<2:
                    prod=conj(Z[j])*P[j];err=e[j]*abs(P[j]);l=loss[j]
                else:
                    prod=conj(Z[2])*Pa+conj(Z[0])*Pd
                    err=e[2]*abs(Pa)+e[0]*abs(Pd);l=loss[0]+loss[1]
                main=-h*S*prod.real*coeff
                rad=S*(h*err*coeff+4000*iv.sqrt(L)*l)
                total[j]+=main+plusminus(rad)
                results[nam]=dict(M_Abel_acumulado=box(total[j]),E_max_franja_Abel=box(4*S*iv.sqrt(L)*l))
                if j==2:hull.setdefault(str(b['j']),[]).append(total[j])
            bands.append(dict(j=b['j'],resultados=results))
            last=L
        checks.append(dict(M_estatico=obj['M'],coeficientes_R={n:cbox(val) for n,val in zip(keys,P)},
                 modulos_R={n:box(abs(val)) for n,val in zip(keys,P)},propio=own_map,franjas=bands))
    overlap(*[I(x) for x in own_limits])
    for v in hull.values():overlap(*v)
    limits={k:box(I([min(map(lower,x)),max(map(upper,x))])) for k,x in hull.items()}
    print('Polo',checks[0]['modulos_R'],'cruce Abel',limits[str(bands[-1]['j'])])
    out=dict(alcance='Polo inferior libre de χ desde 900. Corte nativo para el borde propio. Sólo regularización de Abel para −2d por la velocidad del polo. No se suma al continuo ni acredita límite ordinario.',
             N=N,brecha_angular=box(gap),contraste_cruce_Abel=limits,comprobaciones=checks)
    (ev/'POLO.json').write_text(json.dumps(out,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
