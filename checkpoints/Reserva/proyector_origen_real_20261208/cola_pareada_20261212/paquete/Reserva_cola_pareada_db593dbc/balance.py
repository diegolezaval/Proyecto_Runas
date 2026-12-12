"""Combinar una sola partición a la vez, con los denominadores correspondientes."""
from phi import *
def main():
    baseinfo=read(B/'PAR_RESULTADO.json')['abierto']
    E0,E1=[I(baseinfo[p]['21']['900-0.001'][0]) for p in ('original','adelantada')]
    gt(E0,'.338');gt(E1,'.338')
    info=read(dest/'COLA.json')
    phi=read(dest/'PHI.json')['pruebas'];chi=read(dest/'RESTO.json')['resultados']
    umbral=read(dest/'PRUEBA_2200000.json')['filas']
    aux0,aux1=[I(umbral[p+'/chi']['perfil']['M_firmado']) for p in ('original','adelantada')]
    out=[]
    for i,(q,L) in enumerate([(32,I('2e-21')),(46,I('1e-20'))]):
        R=I(chi[i]['por_pulso']['suma_max']);P=I(phi[i]['maximo_M_por_pulso'])
        both=R+P
        # |d_kappa| <= (12 + 0.01 log(n/N0))/n. El logaritmo se suma sin la rampa.
        sm=2*iv.sqrt(L/(q-1))+(L**2/((q-1)*(q-2)))**I('.75')
        ds=12*sm+I('.01')*6/iv.sqrt(N0)
        energy=I('1.5')*2*C*h*I('.0015')*ds+I('1e-19')
        charge=2*C*h*I('1e-5')*ds+I('1e-19')
        assert phi[i]['maximo_M_por_pulso'] and chi[i]['q']==q
        pairs=[]
        for ramp in info['rampas']:
            if ramp['q']!=q:continue
            row=ramp['versiones']['constante']
            lo1,lo2=[I(row['pulsos'][p]['rampa']['intervalo_E_tau']) for p in ('original','adelantada')]
            diff=I(row['diferencia']['intervalo_E_tau'])
            a0=lo1+disk(both+aux0);a1=lo2+disk(both+aux1)
            delta_m=diff+disk(2*both+aux0+aux1)
            gt(a0,'.001');gt(a1,'.001');lt(abs(delta_m),'6.53662e-6')
            # Aplicado SOLO al escenario parcial corte más esta parte, como prueba de escala.
            denom0=E0+disk(energy);denom1=E1+disk(energy)
            C0,C1=[I(baseinfo[p]['21']['900-0.001'][3])-I('63.209155810178025') for p in ('original','adelantada')]
            scale=delta_m/denom1+a0*((E0-E1)+disk(2*energy))/(denom0*denom1)
            scale+=disk(energy*(abs(C1)/denom1+abs(C0)/denom0))
            pairs.append(dict(M_original=box(a0),M_adelantada=box(a1),Delta_M=box(delta_m),
                efecto_parcial_con_denominador_propio=box(scale),M_en_algun_prefijo_original_min=down(a0/2),
                M_en_algun_prefijo_adelantada_min=down(a1/2),radio_M_sin_interferencia_por_pulso=bound(both+aux0+aux1),M=ramp['M']))
        assert len(pairs)==2
        out.append(dict(q=q,Lambda=box(L),transicion_tau=box(h*q/L),
            Delta_E_max=bound(2*energy),Delta_Q_max=bound(2*charge),por_radio=pairs))
        print(q,pairs[0],bound(2*energy),bound(2*charge))
    save(dest/'BALANCE.json',dict(alcance='Parte W del autoaporte del continuo libre proyectado complementario de B. Dos particiones alternativas.',
       particiones=out,sumar_particiones=False,resta_uno_menos_W=True,autoriza_descontar_margen=False,
       cargo_nuevo_linea_3=0,igualdad_presupuesto='indeterminada',M2=0))
if __name__=='__main__':main()
