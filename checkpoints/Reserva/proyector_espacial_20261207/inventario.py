"""Geometry-only support diagnostic, not a physical truncation bound."""
import json,math
from modos import all_modes
if __name__=='__main__':
    ans=[]
    for b in all_modes():
        left,right=(2240,38480) # physical overlap of leads [0,56] and [62,1024]
        log2=2*math.log(abs(b['rho']))
        outside=[n/b['norm']*math.exp(k*log2) for n,k in zip(b['tails'],[left,right])]
        inside=b['frac']+sum(n/b['norm']*(-math.expm1(k*log2)) for n,k in zip(b['tails'],[left,right]))
        ans.append(dict(rho=b['rho'],fraccion_norma2_tramo_auxiliar_solapado_R1024=inside,
        fracciones_omitidas_izquierda_derecha=outside,solapamiento_celdas_izquierda_derecha=[left,right]))
    print(json.dumps({'geometria_auxiliar':ans,'pasos_par_integral_de_lanzamiento_a_900':2184000,
    'canales_reales_minimos_dos_modos_tres_componentes':6,'bytes_serie_f64':2184000*6*8},indent=2))
