"""La envolvente de dos cálculos no se promueve a radio certificado."""
from espectro import *
from fractions import Fraction as F
def flo(x):return float(np.nextafter(float(x),-np.inf))
def cei(x):return float(np.nextafter(float(x),np.inf))
def box(x,y):
    a,b=min(x,y),max(x,y)
    return dict(extremos=[flo(a),cei(b)],centro=float((a+b)/2),semiancho=cei((b-a)/2))
def val(q):return F(str(q))
def quads(r,s,t):
    vals=[r,r+s+t]
    if t and 0<-s/(2*t)<1:vals.append(r-s*s/(4*t))
    return [flo(min(vals)),cei(max(vals))]
def main():
    repo,ev=map(Path,sys.argv[1:3])
    base=repo/path
    prev=data(base/'balance_B_corregido_20261212/evidencia/BALANCE.json')
    ref=val(prev['referencia_tras_sustituir_partidas_de_B'])
    par=data(base/'PAR_RESULTADO.json')['abierto']
    pre=[[val(x) for x in par[k]['21']['900-0.001'][:3]] for k in tags]
    free=[data(ev/('LIBRE_%s.json'%v))['datos'] for v in (1,2)]
    both=[data(ev/('FRONTERA_%s.json'%v))['datos'] for v in (1,2)]
    A=data(Path(__file__).resolve().parent.parent/'arco/evidencia/CONTINUO.json')
    ref0=data(base/'cola_pareada_20261212/paquete/Reserva_cola_pareada_db593dbc/evidencia/RESTA.json')['resultados'][0]['modelo']['integrada']['referencia_total']
    center=val('63.209155810178025')
    tol=list(map(val,['2e-8','2e-8','2e-5']))
    eqm=['E','Q','M'];outcomes=['E','Q','centroide']
    res={}
    for mode in ('libre','juntos'):
        case={}
        for j,key in enumerate(tags+['adelantada-original']):
            case[key]={u:box(*[val(t['suma'][mode][i][j]) for t in both]) for i,u in enumerate(eqm)}
        res[mode]=case
    def scenario(M):
        rows=[];V=[]
        for j,key in enumerate(tags):
            e,q,m=[pre[j][i]+val(M[i][j]) for i in range(3)]
            assert e>0
            c=m/e
            rows.append(dict(E=float(e),Q=float(q),M=float(m),centroide=float(center+c),centroide_menos_c=float(c)))
            V.append([e,q,c])
        diff=[a-b for a,b in zip(V[1],V[0])]
        margin=[t-abs(v) for t,v in zip(tol,diff)]
        budget=margin[-1]*min(x[0] for x in V)
        # Cota suficiente condicionada a |errores E| por pulso <= 1e-9.
        r=val('1e-9')
        left=(margin[-1]-sum(abs(x[2])*r/(x[0]-r) for x in V))*min(x[0]-r for x in V)
        return dict(pulsos=rows,diferencia=dict(zip(outcomes,map(float,diff))),holgura_nominal=dict(zip(outcomes,map(float,margin))),
                    escala_M_solo_si_E_exacta=flo(budget),escala_M_si_error_E_por_pulso_hasta_1e_9=flo(left),
                    holgura_referencia_tras_B_menos_abs_deltaM_sin_otras_partidas=flo(ref-abs(val(M[2][2]))))
    scenarios={'prefijo':scenario([[0]*3]*3)}
    for i,b in enumerate(both):
        for mode in ('libre','juntos'):scenarios[mode+'_'+str(i+1)]=scenario(b['suma'][mode])
    checks=[]
    for fi,f in enumerate(free):
        assert f['suma']['total']==both[fi]['suma']['libre']
        vals=[]
        for col,k in enumerate(('original','adelantada','contraste')):
            for q,u in enumerate(eqm):
                for piece,new in [('WW','WW'),('WZ','WZ'),('ZW','ZW'),('bloque','bloque_interior')]:
                    x=f['suma'][new][q][col]
                    m,n=map(float,A['totales'][piece][u][k])
                    vals.append(dict(caso=piece+'/'+k+'/'+u,valor=x,dentro=m<=x<=n,
                                     desvio_al_centro=abs(x-(m+n)/2),distancia_al_intervalo=max(0,m-x,x-n)))
        tot=f['suma']
        def read(k):return np.array(tot[k],ld)
        err=abs(read('bloque_interior')+read('WD')+read('DW')+read('propio_Z_mas_D')-read('total'))
        assert err.max()<1e-16
        s=val(tot['total'][2][2])
        checks.append(dict(pruebas=len(vals),fuera=[x for x in vals if not x['dentro']],
            mayor_desvio=max(x['desvio_al_centro'] for x in vals),
            error_recomposicion=float(err.max()),M_WD_DW=float(read('WD')[2,2]+read('DW')[2,2]),
            M_menos_referencia_analitica=[flo(s-val(ref0[1])),cei(s-val(ref0[0]))],
            desvio_maximo_WW=float(abs(read('WW')-read('WW_inverso')).max()),
            desvio_cortes_por_fila=abs(read('desvio_cortes')).max(axis=1).astype(float).tolist()))
    test=[]
    for b in both:
        s=b['suma']
        params=[val(s[k][2][2]) for k in ('libre','cruces','frontera')]
        test.append(dict(familia_cuadratica=list(map(float,params)),rango_0_1=quads(*params),
                         cambio_en_uno=s['incremento'][2][2],derivada_en_uno=float(params[1]+2*params[2])))
    save(ev/'BALANCE.json',dict(tolerancias=dict(zip(outcomes,map(float,tol))),
        caracter='Centros y semianchos descriptivos de las dos mallas. Error físico de la aproximación global sin acotar.',
        orden_pulsos=tags,referencia_compartida_tras_B=float(ref),envolventes_numericas=res,
        escenarios_incompletos=scenarios,control_bloque_y_128=checks,
        sensibilidad_diagnostica_frontera=test,cobertura='Prefijo físico hasta 899.999 y cola propuesta desde 900. El empalme temporal queda pendiente.',
        igualdad_en_vacio='indeterminada',cargo_nuevo_linea_3=0,cambios_umbrales=False,
        radio_fisico_global=None,pasos_M2_nuevos=0))
    print('Escenarios',[(k,v['diferencia']) for k,v in scenarios.items()])
    print('Controles de bloque fuera',*[len(x['fuera']) for x in checks])
if __name__=='__main__':main()
