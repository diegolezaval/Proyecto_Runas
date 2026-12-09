"""Allocate only the newly certified near-mode crossing."""
import json,sys
from pathlib import Path
from larga import I,lo,hi
from curvatura import up
import mpmath as mp
mp.mp.dps=90
q,e,t,w=[json.loads(Path(p).read_text()) for p in sys.argv[1:5]]
assert w['D2_m_menor_3800_ambas_hojas']
out={}; sums=[I(0),I(0),I(0)]
for name,p in q['pulsos'].items():
    rows={}; xc=xc_ob=xc_B=old_partial=I(0)
    for field,d in p.items():
        L=e['pulsos'][name][field]
        disk=I(d['F_suma_hojas_signos'])
        assert hi(disk)<mp.mpf('.006')
        before=t['pulsos'][name][field]
        agg=lambda key:sum(I(before[s][key]) for s in ['-1','1'])
        F=agg('X_salto_de_Weyl')/I('.04')
        DmF=agg('D_X_Weyl')
        DF=DmF/I('.04')
        A20=I('.501')**2*(3800*F+24*DF+I('.04')*36*disk)+2*DmF
        A2=A20+I(L['coste_segunda_derivada_solo_corte'])
        assert hi(A2)<mp.mpf('.01')
        ob=I(L['oblicuo_sin_extremos_N'])+I(L['extremos_N_constante'])+I(L['extremos_N_coeficiente_de_A2'])*A2
        B=I(L['borde_y_suma_B_constante'])+I(L['borde_B_coeficiente_de_A2'])*A2
        old_partial+=I(L['oblicuo_sin_extremos_N'])
        rows[field]={'A2_antes_corte':up(A20),'A2_con_corte':up(A2),'cruce_nuevo':up(ob+B),
               'oblicuo_con_ambos_extremos':up(ob),'primitiva_con_ambos_extremos':up(B)}
        xc+=ob+B; xc_ob+=ob; xc_B+=B
    old=I(e['pulsos'][name]['reservado_acreditado'])
    # This is the upper bound for the same "core" already in old.
    # Subtract the printed quantity used in the earlier ledger once.
    allocation=old-old_partial+xc
    rows.update(cruce_nuevo_Weyl=up(xc),cruce_nuevo_oblicuo=up(xc_ob),cruce_nuevo_primitiva=up(xc_B),presupuesto_asignado_total=up(allocation))
    out[name]=rows
    for j,s in enumerate((xc,xc_ob,allocation)):sums[j]+=s
assert hi(sums[1])<mp.mpf('3.34e-7')
result={'pulsos':out,'cruce_nuevo_conjunto':up(sums[0]),'cruce_nuevo_oblicuo_conjunto':up(sums[1]),
   'asignado_total':up(sums[2]),'presupuesto_no_asignado':mp.nstr(lo(I('6.74e-6')-sums[2]),14),
   'cruce_terminal_Weyl_modos_proximos_acreditado':True,
   'presupuesto_completo_acreditado':False}
Path(sys.argv[5]).write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
