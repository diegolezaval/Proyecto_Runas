"""Prueba de aplicabilidad de una cota ponderada. No evoluciona M2."""
import hashlib
import json
import sys
from pathlib import Path
from decimal import Decimal, localcontext

# API exacta del lector publicado (carga coeficientes de la malla).
import coeficientes as m
mp = m.mp

MARGIN = list(map(Decimal, ('1.965128e-8', '1.893499e-8','1.994431e-5')))
CENTER = Decimal('63.209155810178025')
ROOT = Path(sys.argv[1])
S = Path(__file__).resolve().parent

def read(path):
    return json.loads(path.read_text(), parse_float=Decimal)

def f(x): return float(x)
def logscale(x): return mp.nstr(x, 31)

def model():
    # Los coeficientes registrados se reconstruyen en ambos contextos.
    # Probar ambos signos, no confiar en la salida de una búsqueda sola.
    a=[]
    for precision in (65,95):
        mp.mp.dps=precision
        h=mp.mpf('0.025'); dt=mp.mpf('0.001')
        xx=[mp.mpf(60)+(j-160+mp.mpf('.5'))*h for j in range(241)]
        m.h=h; m.dt=dt; m.a=(dt/h)**2
        m.x=xx
        m.l=[(x-h/2)**2/(h*h*(x*x+h*h/12)) for x in xx]
        m.r=[(x+h/2)**2/(h*h*(x*x+h*h/12)) for x in xx]
        vals={}
        for lab,start,end,units in (('superior','-.9999857','-.9999855',-1),
                ('inferior','.999999999997','.999999999999',1)):
            lo,hi=mp.mpf(start),mp.mpf(end)
            d1=m.transfer(lo)[2];d2=m.transfer(hi)[2]
            rho=m.zero(lo,hi)
            s=(rho+1/rho-2)/h**2
            row={}
            for mass in (1,100):
                k=m.data(rho,mass,1)
                edge_s=(2*units-2)/h**2
                edge=2*mp.asin(dt/2*mp.sqrt(mass**2-edge_s))
                delta=abs(k['theta']-edge)
                row[str(mass)]={'theta_borde':logscale(edge),'theta_polo':logscale(k['theta']),
                    'separacion_fase_por_paso':logscale(delta), 'tau_inversa_desfase':logscale(dt/delta),
                    'ganancia_residuo_tabla':logscale(k['amplificador'].real),
                    'K2':logscale(k['k2'])}
                # El amplificador suele ser imaginario; conservar fase.
                row[str(mass)]['ganancia_residuo_tabla_im']=logscale(k['amplificador'].imag)
            vals[lab]={'rho':logscale(rho), 'desplazamiento_lambda':logscale(-s-(2-2*units)/h**2),
                'D_extremos': [logscale(d1),logscale(d2)], 'por_masa':row,
                'D_en_borde':logscale(m.transfer(mp.mpf(units))[2])}
        a.append(vals)
    for k in a[0]:
        for d in a[0][k]['por_masa']:
            for key in ('separacion_fase_por_paso','tau_inversa_desfase','K2'):
                x=mp.mpf(a[0][k]['por_masa'][d][key]); y=mp.mpf(a[1][k]['por_masa'][d][key])
                assert abs(x-y)<=abs(y)*mp.mpf('2e-28'), (k,d,key)
    return a[1]

def calculate(par):
    with localcontext() as ctx:
        ctx.prec=60
        r=Decimal(60); h=Decimal('.025'); t=Decimal(900)-CENTER
        C=4*Decimal('3.1415926535897932384626433832795028841971693993751')*r*r/h
        histories={n:list(map(Decimal,par['abierto'][n]['21']['900-0.001']))
                   for n in ('original','adelantada')}
        # Envolventes absolutas alrededor de los nominales; toma el peor
        # denominador si se permite gastar todo el margen de E en una rama.
        cmax=max(abs(a[3]-CENTER) for a in histories.values())
        E_min=min(a[0] for a in histories.values())-MARGIN[0]
        total_m=(MARGIN[2]*E_min-cmax*MARGIN[0])
        product=min(total_m, MARGIN[0]*t)/(2*C)
        q_squared=MARGIN[1]*t/C
        return {'nominal_por_pulso_EQMC':histories, 'wmin':t,'C_geom':C,'suma_M_disponible':total_m,
          'suma_productos_XV_max_si_no_hay_otros_restos':product,
          'suma_cuadrados_X_phi_max_si_no_hay_otros_restos':q_squared,
          'E_max_implicado_por_solo_M':total_m/t,'margen_EQC':MARGIN}

def check_controls(data):
    ans={}
    keys=('libre','fuerza_reconstruida_por_diferencia','interferencia')
    for n,d in data.items():
        rows={}
        for label,z in d['bloques'].items():
            total=z['total']
            diff=[total['EQM'][k]-sum(z[j]['EQM'][k] for j in keys) for k in range(3)]
            margin=[sum(z[j]['L1'][k] for j in keys)-total['L1'][k] for k in range(3)]
            assert max(map(abs,diff))<Decimal('1e-24')
            assert min(margin)>=-Decimal('2e-24')
            rows[label]={'L1_fisica_EQM':total['L1'],'L1_libre_EQM':z['libre']['L1'],
                         'L1_cruce_EQM':z['interferencia']['L1'],
                         'cierre_con_signo':diff, 'holgura_triangulo':margin,
                         'prueba_de_norma_infinita':False}
        ans[n]=rows
    return ans

def force_table(data):
    ans={}
    for name in ('original','adelantada'):
        data_n=data[name]; rr=data_n.get('retomas',data_n)
        late=[v for tau,v in rr.items() if tau.lstrip('-').isdigit() and int(tau)>=600]
        ans[name]={'retomas_tardias':len(late),'no_es_una_envolvente':True}
    return ans

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

result={'polos': model()}
from signos import check
result["corchetes_intervalares"]=check()
# fijar constantes y sólo después abrir controles.
result['presupuesto']=calculate(read(ROOT/'PAR_RESULTADO.json'))
result['controles_reservados']=check_controls(read(ROOT/'RESULTADO_COLA.json'))
result['fuerza_correccion']=force_table(read(ROOT/'FUERZAS.json'))
result['sha256_entradas']={n:digest(ROOT/n) for n in ('PAR_RESULTADO.json','RESULTADO_COLA.json','FUERZAS.json','PAR_RECIBO.json')}
result['sha256_coeficientes']=digest(Path(m.__file__))
result['dictamen']='indeterminado: no hay cota de la norma ponderada posproyección ni de la fuerza futura'
result['M2_pasos_nuevos']=0
print(json.dumps(result,indent=2,sort_keys=True,default=lambda x:float(x),allow_nan=False))
