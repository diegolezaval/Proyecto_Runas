"""El libro separa escenarios y evaluaciones de sensibilidad. Los radios físicos no se infieren."""
from pathlib import Path
from decimal import Decimal as D,getcontext
import sys,json
getcontext().prec=60
rd=lambda p:json.loads(p.read_text(),parse_float=D)
def dump(p,x):
    p.write_text(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,default=lambda z:str(z),allow_nan=False)+'\n')
def main():
    R,ev=map(Path,sys.argv[1:3])
    b=R/'checkpoints/Reserva/proyector_origen_real_20261208'
    pair=rd(b/'PAR_RESULTADO.json')['abierto']
    pre=rd(ev/'PREFIJO.json')['datos']
    tags=['original','adelantada']
    scale=D(rd(b/'balance_B_corregido_20261212/evidencia/BALANCE.json')['referencia_tras_sustituir_partidas_de_B'])
    c=D('63.209155810178025')
    tol=list(map(D,['2e-8','2e-8','2e-5']))
    cols=['E','Q','centroide']
    base=[pair[n]['21']['900-0.001'][:3] for n in tags]
    inc=[pre[n]['21']['ultimo_trapecio'] for n in tags]
    change=[inc[1][i]-inc[0][i] for i in range(3)]
    def case(z,union=True):
        pulses={};m=[]
        for j,t in enumerate(tags):
            x=[base[j][i]+(inc[j][i] if union else 0)+(z[i][j] if z else 0) for i in range(3)]
            E,Q,M=x;assert E>0
            pulses[t]=dict(E=E,Q=Q,M=M,centroide=c+M/E);m.append(M/E)
        contrast={k:pulses[tags[1]][k]-pulses[tags[0]][k] for k in pulses[tags[0]]}
        margin={k:lim-abs(contrast[k]) for k,lim in zip(cols,tol)}
        return dict(pulsos=pulses,contraste=contrast,margen_nominal=margin,
                    error_conjunto_M_suficiente_si_E_exacta=margin['centroide']*min(pulses[t]['E'] for t in tags))
    estimates={}
    for j in [1,2]:
        s=rd(ev/('CUENTA_%d.json'%j))['datos']['suma']
        estimates[j]=s
        for key in ['base','conjunto']:
            previous=s['base_interpolada' if key=='base' else 'conjunto_interpolado']
            ref=rd(b/('continuo_global_20261213/evidencia/LIBRE_%d.json'%j))['datos']
            for i in range(3):
                for a in range(3):
                    if key=='base':
                        v=sum(ref[k]['total'][i][a] for k in ['Phi','chi'])
                        assert abs(previous[i][a]-v)<D('1e-16')
                    else:
                        terms=['base','propio_incremento','base_con_incremento','incremento_con_base']
                        err=s[key][i][a]-sum(s[k][i][a] for k in terms)
                        assert abs(err)<D('1e-15')
        for k in ('cierre','desvio_128'):
            assert max(abs(v) for row in s[k] for v in row)<D('1e-13')
    S=estimates[2];t=rd(ev/'TRANSPUESTA.json')['datos']['suma']
    scenarios={'prefijo_899999':case(None,False),'prefijo_900':case(None)}
    for key in ['base','conjunto','base_interpolada','conjunto_interpolado']:
        scenarios[key]=case(S[key])
    for key in ['cerrada','traspuesta']:scenarios[key]=case(t[key])
    exp=rd(ev/'SENSIBILIDAD.json')['datos']['suma']
    assert exp['base']==S['conjunto']
    for name in ('propio_incremento','interferencia','cambio_total'):
        assert name in exp
    assert rd(ev/'VENTANA.json')['control']['pruebas_racionales']==96
    scenarios['prueba_de_fuerza']=case(exp['conjunto'])
    def dc(a,b):
        return scenarios[a]['contraste']['centroide']-scenarios[b]['contraste']['centroide']
    sensitivity={k:dc(a,b0) for k,a,b0 in [
       ('regla_600','base','base_interpolada'),('regla_900','conjunto','conjunto_interpolado'),
       ('herencia','conjunto','base'),('union','prefijo_900','prefijo_899999'),
       ('incluir_B_y_cerrar','cerrada','conjunto'),('transponer','traspuesta','cerrada'),('ventana','prueba_de_fuerza','conjunto')]}
    fronts=rd(b/'continuo_global_20261213/evidencia/FRONTERA_2.json')['datos']['suma']['juntos'][2][2]
    diag=dict(orden_filas=['E','Q','M'],orden_columnas=tags+['adelantada-original'],
         desviacion_fina_menos_primera=[[x-y for x,y in zip(v,w)] for v,w in zip(S['conjunto'],estimates[1]['conjunto'])],
         contraste_ultimo_trapecio=change,diferencias_de_centroide=sensitivity,
         contraste_momento_de_cola={k:a[2][2] for k,a in S.items()},
         prueba_fuerza_M={k:a[2][2] for k,a in exp.items()},
         contraste_M_frontera_600_interpolada=fronts,
         diferencia_misma_regla_vs_frontera_600=S['conjunto_interpolado'][2][2]-fronts,
         referencia_compartida_tras_B=scale,referencia_menos_modulo_nominal=scale-abs(S['conjunto'][2][2]),
         limites=dict(zip(cols,tol)),escenarios=scenarios,
         estado='Indeterminado. No hay envolvente física de todos los términos. Los escenarios se sustituyen entre sí. No incorporar otra vez el perfil, la primitiva, la frontera ni B.',
         cargo_nuevo_linea_3=0)
    print(scenarios['conjunto']['contraste'],sensitivity)
    dump(ev/'BALANCE.json',diag)
if __name__=='__main__':main()
