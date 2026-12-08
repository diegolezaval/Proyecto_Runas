"""Asymptotic threshold audit, held-out finite blocks, and norm budgets."""
import json,sys
from pathlib import Path
import mpmath as mp
mp.mp.dps=75
a=json.loads(Path(sys.argv[1]).read_text())
old=json.loads(Path(sys.argv[2]).read_text())
md=lambda v:mp.nstr(v,32)
def ratio(i):
    # Symmetric FV, m=1/h^2=1600. d_i/m and a_i/m on bond i--i+1.
    q=mp.mpf(i)
    dia=2+1/(3*q*q+3*q+1)
    a=lambda j:1/mp.sqrt(1-1/(3*j*j)+1/(9*j**4))
    return dia,a(q),a(q+1)
diagnostic={}
for k in (1024,4096,16384,65536):
    d,L,R=ratio(k)
    diagnostic[str(k)]={'i2_defecto_borde_inferior':md(k*k*(d-L-R)),
                       'i2_exceso_borde_superior':md(k*k*(d+L+R-4))}
# At the lower end, q=1 is the unique regular solution at the origin
# and u=sqrt(w)q grows linearly. At the upper end the asymptotic
# inverse-square coefficient is 2/3 > 1/4.
checks={}
for n,b in old.items():
    checks[n]={}
    for label,x in b['bloques'].items():
        vals=[mp.mpf(v) for v in x['total']['EQM']]
        rest=['libre','fuerza_reconstruida_por_diferencia','interferencia']
        e=max(abs(z-sum(mp.mpf(x[k]['EQM'][i]) for k in rest)) for i,z in enumerate(vals))
        assert e<mp.mpf('1e-24')
        checks[n][label]={'defecto_maximo_EQM':md(e),'son_integrales_no_normas':True}
status=[]
for pol,x in a['intervalos'].items():
    for b,y in x['ramas'].items():
        for m,v in y['canales'].items():
            for sg,k in v.items():status.append((b,pol,m,sg,k['excluye_cero']))
out={'muestra_espacial_dos_bordes':diagnostic,
    'coeficiente_inverso_cuadrado_superior_exacto':'2/3',
    'exponente_umbral_superior':['1/2',md(mp.sqrt(mp.mpf(5)/3)/2)],
    'coeficiente_inverso_cuadrado_inferior_exacto':'0',
    'residuos_excluyen_cero':sum(w[-1] for w in status),
    'residuos_contienen_cero':[w[:4] for w in status if not w[-1]],
    'bloques_reservados':checks,
    'alcance':'Los coeficientes de borde no son una cota de densidad espectral ponderada para estos estados.',
    'continuo_tras_deflacion_acotado':False,'fuerza_futura_acotada':False}
Path(sys.argv[3]).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
