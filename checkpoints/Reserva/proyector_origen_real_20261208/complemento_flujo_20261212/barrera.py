"""Independent arithmetic checks and sufficient remaining tail targets.

Do not translate these screens into a physical error or an allocation.
"""
import json,math,sys
from pathlib import Path
from fractions import Fraction as F
import mpmath as mp
p=Path(sys.argv[1]); out=Path(sys.argv[2])
d=[json.loads((p/f"PRUEBA_{n}.json").read_text()) for n in (2200000,2600000)]
mp.mp.dps=75
cap=mp.mpf("6.53662e-6");h=mp.mpf(".001"); C=4*mp.pi*60**2*40
ap=min(F(x['filas']['adelantada/Phi']['mejor_min_gamma_U_V']) for x in d)
reference=mp.mpf(ap.numerator)/ap.denominator*C
assert reference>cap*33_000_000
M=max(F(x['balance']['perfil']['M_firmado']) for x in d)
assert M<F('5.382e-10')
# For a continuum density ~ y^1/2 at mass, d/dy has unweighted L2
# divergence if the leading coefficient is nonzero. This is a counterexample
# to the implication |gain| <= const. => H^1; it is not pulse evidence.
# The negative binomial contraction exact Abel control (power = 12).
for r in (mp.mpf('.001'),mp.mpf('.5'),mp.mpf('.9')):
 a=mp.quad(lambda x:(1-r)**12/(1-r*x)**12,[0,1])
 b=((1-r)-(1-r)**12)/(11*r)
 assert abs(a-b)<mp.mpf('1e-70')
# For 3 components and arbitrary cuts, if P vanishes in the weighted endpoint
# as N->infty, |moment| <= Cγ(2 S_bound + L_P + 2 L_dv), where
# S_bound=sup_n |(τ_n-c) P_n|, L_P=h sum|P|, L_dv=h sum|(τ-c)d δR|.
# The budgets are shared, and each denominator is a sufficient single-term
# ceiling with all other contributions assumed zero.
omega=mp.mpf('1')*mp.sqrt(1-h**2/4)
a=mp.mpf('1.95096858037809e-12')
y=mp.mpf('.8')*a*a/omega
q={
 "Phi_adelantada_min_producto": str(float(ap)),
 "Phi_adelantada_min_estimador_E_tau":mp.nstr(reference,14),
 "Phi_adelantada_min_factor":mp.nstr(reference/cap,14),
 "perfil_de_control_M_max":str(float(M)),
 "paso_angular_tipico_fino":mp.nstr(2*mp.pi/2**22,14),
 "escala_angular_de_masa_Phi":mp.nstr(y,14),
 "razon_malla_uniforme_a_escala_masa":mp.nstr((2*mp.pi/2**22)/y,14),
 "escala_temporal_de_masa_Phi":mp.nstr(h/y,14),
 "d_por_v_ponderado_maximo_suficiente_Phi_si_todo_lo_demas_fuera_cero":mp.nstr(cap/(2*C),14),
 "P_borde_maximo_suficiente_por_extremo_Phi_si_todo_lo_demas_fuera_cero":mp.nstr(cap/(2*C),14),
 "P_interior_maximo_suficiente_Phi_si_todo_lo_demas_fuera_cero":mp.nstr(cap/C,14),
 "cota_uniforme_del_autoaporte":False,
 "reserva_compartida_E_tau":str(cap)
}
out.write_text(json.dumps(q,sort_keys=True,indent=2)+'\n')
