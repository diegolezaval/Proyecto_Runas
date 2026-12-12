"""Cota de una parte infinita con partición suave del tiempo. No extrapola ventanas finitas."""
from ventana import *
def logint(q,L):
    # Integral del término de masa t/(t+i delta) una vez contratada la rampa.
    H=sum(1/I(j) for j in range(1,q))
    z=Z(iv.ln(L/delta)-2*iv.ln(I(2))-H,-iv.pi/2)
    scale=iv.sqrt(delta/L)/bint(q)
    # log(1+i delta/(L u)): parte real e imaginaria positivas.
    re=2*iv.pi*scale;im=(iv.pi+2)*scale
    return z+Z(I([0,hi(re)]),I([0,hi(im)]))
def cont(q,L,P,loss,amp,Gj,ret):
    # P = Z* A o su diferencia. El coeficiente temporal de la rampa se integra exactamente.
    F=2*C*gamma*h*h*iv.pi*w0
    R=1+iv.ln(L/delta)
    J=logint(q,L)
    main=-F*(P*J).real*I(['.9975',1])
    # El radio del salto está multiplicado por min(1,t/delta) bajo la integral.
    terms={
        'radio_del_salto':F*loss*I('1.001')*abs_factor(q+1)*R,
        'forma_del_perfil':F*abs(P)*(3*a*R+(I(120)+2/T)*L/(2*(q-1))),
        'desfase_reloj':F*amp*I('1.001')*L/(2*(q-1)),
        'primitiva':ret,
        'fuga_y_contorno':I(0),'peso_centrado':I(0),'prefijo_excluido':I(0)}
    for row in Gj:
        Zc,err,A,y,shift,_=row
        ne=costs(row,q+1,L)
        terms['fuga_y_contorno']+=F*(ne['ext']+ne['contorno'])
        t=costs(row,q,L)
        terms['peso_centrado']+=F*wm*L/(q-1)*(abs(A*conj(Zc))+sum(t.values()))
        terms['prefijo_excluido']+=I('1e18')*I(n0+2)**(q+4)*L**q/fac(q-1)
    result=main+disk(sum(terms.values()))
    return dict(nucleo_integrado=cbox(J),coef_cruce=cbox(P),termino_principal=box(main),
        resguardos={k:bound(v) for k,v in terms.items()},intervalo_E_tau=box(result),
        algun_prefijo_en_modulo_al_menos=down(result/2)),result
def runinf(M,P,q,L):
    z=read(dest/f'ESTATICO_{M}.json')
    R=1+iv.ln(L/delta)
    norm=L**q/fac(q-1)
    res={'M':M,'p_max':box(P),'q':q,'Lambda':box(L),'centro_de_la_transicion_tau':box(h*q/L),'versiones':{}}
    for version in ('constante','tres_muestras'):
        rows=[prueba_d(z,pulse,P,version) for pulse in ('original','adelantada','resta')]
        tab={};ret=I(0)
        for pulse,row in zip(['original','adelantada'],rows):
            Zc,e,A,y,shift,rep=row
            gate=primitive(row,q,L,norm)*R if version=='constante' else I(0)
            ret+=gate
            cc,val=cont(q,L,conj(Zc)*A,e*abs(A),(shift+1)*abs(A*conj(Zc)),[row],gate)
            gt(val,'.0005')
            tab[pulse]=dict(salto=rep,rampa=cc)
        zo,eo,ao=rows[0][:3];za,ea,aa=rows[1][:3];zd,ed,ad=rows[2][:3]
        # Diferencia lineal en el reloj común antes del producto.
        assert hi(abs(za-zo-zd))<mp.mpf('1e-22')
        dd=conj(zd)*aa+conj(zo)*ad
        eps=ed*abs(aa)+eo*abs(ad)
        clk=2*(384001*abs(aa*conj(za))+abs(ao*conj(zo)))
        ct,val=cont(q,L,dd,eps,clk,rows[:2],ret)
        print(M,version,q,tab['original']['rampa']['intervalo_E_tau'],tab['adelantada']['rampa']['intervalo_E_tau'],ct['intervalo_E_tau'])
        gt(val,0);lt(val,'6.53662e-6')
        res['versiones'][version]=dict(pulsos=tab,diferencia=ct,salto_de_la_diferencia=rows[2][-1])
    return res
if __name__=='__main__':
    # Es indispensable comprobar las sumas absolutas de la diferencia antes del cálculo.
    facts=checkdata(Path(sys.argv[3]))
    res=[]
    for M in (2200000,2600000):
        for p,q,l in [('4e-9',32,'2e-21'),('4e-9',46,'1e-20')]:
            res.append(runinf(M,I(p),q,I(l)))
    save(dest/'COLA.json',dict(retomas=facts,rampas=res,solo_cruce_perfil_resto_chi=True,
        autoaporte_completo_del_complemento_acotado=False,igualdad_en_vacio='indeterminada',cargo_linea_tres=0,
        margen_nuevo_asignado=0,corridas_M2=0))
