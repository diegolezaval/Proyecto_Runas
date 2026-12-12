"""Recompute section 5 with directed angular widths; no pulse spectrum is generated."""
from pathlib import Path
from decimal import Decimal
import sys,json
import mpmath as mp
from mpmath import iv
assert __debug__
iv.dps=95;mp.mp.dps=115
I=iv.mpf
h=I('.001')
lo=lambda x:mp.mpf(x._mpi_[0])
hi=lambda x:mp.mpf(x._mpi_[1])
up=lambda x:mp.nstr(hi(x)*(1+mp.mpf('1e-22')),27)
down=lambda x:mp.nstr(lo(x)*(1-mp.mpf('1e-22')),27)
def th(k,m):
    s=h*iv.sqrt(m*m+6400*iv.cos(k/2)**2)/2
    return 2*iv.atan2(s,iv.sqrt(1-s*s))
def val(k):
    return iv.pi if k=='pi' else I(k)
def check_upper(x,fileval):
    # Check the numerical enclosure against the exact reported decimal.
    assert hi(x)<lo(I(fileval)), (x,fileval)
def main(ref,sep,near,out):
    ref=json.loads(ref.read_text())['interior']
    sep=json.loads(sep.read_text())['factores']
    near=json.loads(near.read_text())
    new=near['suma_solo_dos_tramos']['ambos']['M_total']
    check_upper(I(new),'1.598e-12')
    historical_upper=I('6.58154e-6')
    # Use only the rounded historical unassigned figure, and subtract the
    # three new/existing compact-band items separately from it.
    reserve=historical_upper-I('1.598e-12')-I('1.143e-14')-I('1.365e-14')-I('6.684e-14')
    grid=['0.0001','0.001','0.01','0.1','0.5','1','2','3','pi']
    result={}; weights_total=[I(0),I(0)]
    for f,m in [('Phi',1),('chi',100)]:
        theta_b=th(I('5e-5'),m)
        width=th(I('2.5e-5'),m)-theta_b
        assert lo(width)>0 and hi(2*th(I(0),m))<lo(iv.pi)
        check_upper(width,sep[f]['ancho_angular_I'])
        result[f]=rows=[]
        # Two reflected arcs: ∫ g^-1 = 2 log(tan(y/4)/tan(x/4)).
        x0=theta_b-th(I(grid[0]),m)
        y0=theta_b-th(iv.pi,m)
        tg=lambda q:iv.sin(q)/iv.cos(q)
        lint=2*iv.log(tg(y0/4)/tg(x0/4))
        for p in ('original','adelantada'):
            for i,beta in enumerate(ref[p+'/'+f]['coef_temporal']):
                weights_total[i]+=2*iv.sqrt(h*width/iv.pi)*I(beta)*lint
        for a,b,d in zip(grid,grid[1:],sep[f]['tramos']):
            assert d['k']==[a,b]
            x=theta_b-th(val(a),m)
            y=theta_b-th(val(b),m)
            assert lo(x)>0 and lo(y-x)>0
            # Stable identity for G=cot(x/2)-cot(y/2).
            G=iv.sin((y-x)/2)/(iv.sin(x/2)*iv.sin(y/2))
            r=iv.sqrt(2*width*G)/iv.pi
            assert hi(r)<1
            check_upper(r,d['multiplicador_cota'])
            c={}
            for p in ('original','adelantada'):
                q=d['coef_L_V_L_U'][p]
                l1=sep[f]['coef_integral_L1_ponderada'][p]
                for v,w,refc in zip(q,l1,ref[p+'/'+f]['coef_temporal']):
                    check_upper(r*I(refc),v)
                    check_upper(2*iv.sqrt(h*width/iv.pi)*I(refc),w)
                c[p]=dict(coef_por_norma_reloj_entero_V_U=q,
                          norma_si_una_fila_usara_todo_el_saldo_V_U=[down(reserve/I(o)) for o in q])
            rows.append(dict(k=[a,b],separacion_angular_min=down(x),
                             factor_cota=d['multiplicador_cota'],por_pulso=c))
    limits={}
    for p,n in [('original',600000),('adelantada',984000)]:
        limits[p]=dict(variacion_lag_k_0_001=up(n*(th(I(0),1)-th(I('.001'),1))),
                       variacion_lag_k_pi=up(n*(th(I(0),1)-th(iv.pi,1))))
        assert lo(n*(th(I(0),1)-th(I('.001'),1)))>mp.mpf('.001')
    result.update(coef_envolvente_uniforme_V_U=[up(o) for o in weights_total],
                  envolvente_comun_V_y_U_para_referencia=down(reserve/sum(weights_total)),
                  tolerancia_lag_jet='.001',ejemplo_lag_Phi=limits,
                  radio_analitico_brazo_largo='4e-8',dominio_certificado_resto_jet_e='<=1e-8',
                  potencia_des_filtro_en_k_3=up((6400/(6400*iv.cos(I(3)/2)**2))**24),
                  saldo_de_referencia_no_asignado=down(reserve),
                  momento_dos_tramos=new,espectro_lejano_reconstruido=False,
                  cierre_lejano=False,cargo_nuevo_linea_3=0,pasos_M2=0)
    out.write_text(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
