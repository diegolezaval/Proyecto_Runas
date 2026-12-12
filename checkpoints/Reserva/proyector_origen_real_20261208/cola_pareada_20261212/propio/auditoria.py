"""Independent non-FV checks: Jost transform identity, exact chart of the
upper derivative, finite γ decisions, and the first failed remaining guard."""
import mpmath as mp,json,sys,math
from pathlib import Path
from fractions import Fraction as F
mp.mp.dps=85
iv=mp.iv;iv.dps=70
x=lambda s:iv.mpf(s)
def term(m,k):
    h=x('.001');K=x(k)
    top=x('.0005')*iv.sqrt(m*m+6400)
    end=x('.0005')*iv.sqrt(m*m+6400*iv.cos(K/2)**2)
    theta=lambda v:2*iv.atan2(v,iv.sqrt(1-v*v))
    Δ=theta(top)-theta(end)
    slope=(1600*h*h)*iv.sin(K)/iv.sin(theta(end))
    ratio=Δ/(K*slope)
    assert ratio.b < x('.501') and ratio.a>x('.499')
    assert Δ.b<x('6e-15')
    return [float(Δ.a),float(Δ.b),float(ratio.b)]
def jost():
    err=[]
    for p in (mp.mpc('7.2e-9','-3.1e-9'),mp.mpc('.73','-5e-8'),mp.pi-mp.mpc('8.8e-7','6e-10')):
        t=mp.mpf('5e-7')
        for s in [-1,1]:
            z=mp.exp(mp.j*s*p)
            D=mp.exp(t)/z-z-1/z+z*mp.exp(-t)
            H=z*mp.exp(-t)/(-mp.expm1(-t)*(-mp.expm1(2*mp.j*s*p-t)))
            e=abs(D*H-1)
            assert e<mp.mpf('1e-66')
            assert abs(H)<=1/(2*abs(mp.sin(mp.re(p)))*t)
            err.append(float(e))
    return max(err)
def compute(replica,output):
    d=json.loads((replica/'ANILLO.json').read_text())
    q=32; w=mp.mpf('6.53662e-6');L=mp.mpf('5e-18')
    chosen=[a for a in d['filas'] if mp.mpf(a['nu'][0])<=L<=mp.mpf(a['nu'][1])]
    assert len(chosen)==2
    a=min(mp.mpf(t['momento_fisico_en_anillo'][0]) for t in chosen)
    b=max(mp.mpf(t['momento_fisico_en_anillo'][1]) for t in chosen)
    radius=max(abs(mp.mpf(v)) for t in chosen for v in t['resto_anillo_integrado'])
    fail=max(mp.mpf(t['perdidas']['fuga']) for t in d['filas'] if mp.mpf(t['nu'][0])<=mp.mpf('6e-18')<=mp.mpf(t['nu'][1]))
    n=mp.mpf('.2')/L;n0=mp.mpf('1e20')
    # Compare the candidate central error 10^21 exp(−κ n) against
    # n^-3/2 1e−8, the guard certified for n0 only. No extrapolation.
    κ=mp.mpf('1.4e-18')
    log_ratio=(mp.log(mp.mpf('1e29'))+mp.mpf('1.5')*mp.log(n)-κ*n)/mp.log(10)
    minκ=(mp.log(mp.mpf('1e29'))+mp.mpf('1.5')*mp.log(n))/n
    assert mp.log(mp.mpf('1e29'))+mp.mpf('1.5')*mp.log(n0)-κ*n0<0
    assert log_ratio>50
    rr=json.loads((replica/'RESTA.json').read_text())['resultados'][0]['por_radio']
    s0=min(mp.mpf(v['referencia_total_mas_resto_W'][0]) for v in rr)-radius
    s1=max(mp.mpf(v['referencia_total_mas_resto_W'][1]) for v in rr)+radius
    hist=(384000,600000)
    assert hist[0]+hist[1]==984000
    out=dict(q=q,formula_denominadores='(M_a-M_o)/V_a - M_o (V_a-V_o)/(V_a V_o)',
       correccion_de_denominador_condicionada=mp.nstr(mp.mpf('.002')*mp.mpf('2e-8')/mp.mpf('.337')**2,12),
       reloj=hist,centro='63.209155810178025',
       identidad_multiplicador_Jost_error_max=jost(),
       borde_superior_x_y_cadena={'Phi':term(1,'7e-7'),'chi':term(100,'9e-7')},
       control_parcial_no_aplica_a_todo_W=True,
       subtotal_condicionado=[mp.nstr(s0,18),mp.nstr(s1,18)],
       definicion_subtotal='referencia integral + residuo W1 candidato + residuo de interferencia de masa chi en W2-W1, sin las otras filas de W2-W1 ni residuo 1-W2',
       anillo_chi={'Lambda2':mp.nstr(L,6),'p_max':'7e-8','intervalo_E_tau':[mp.nstr(a,20),mp.nstr(b,20)],
         'radio_tras_sustraer_referencia':mp.nstr(radius,20),'escala_referencia_compartida':mp.nstr(radius/w,10)},
       primera_fuga_que_cruza_presupuesto={'Lambda2':'6e-18','E_tau':mp.nstr(fail,20),'sobre_margen':mp.nstr(fail/w,10)},
       guardia_central_para_extender_resto={'n_para_Lambda_n_igual_0p2':mp.nstr(n,10),'log10_exceso_mayorante':mp.nstr(log_ratio,12),
         'amortiguamiento_min_si_constante_igual':mp.nstr(minκ,14),'amortiguamiento_actual':'1.4e-18','factor_mejora':mp.nstr(minκ/κ,12)},
       complemento_certificado=False,nuevas_evoluciones_M2=0,cargo_nuevo_linea_3=0)
    output.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':compute(*map(Path,sys.argv[1:]))
