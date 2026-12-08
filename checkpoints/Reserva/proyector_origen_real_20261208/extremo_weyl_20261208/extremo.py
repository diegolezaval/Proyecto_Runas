"""Ordinary endpoint bounds; unverified derivative remains an explicit parameter."""
import json,sys
from pathlib import Path
import mpmath as mp
from mpmath import iv
from larga import I, lo, hi
mp.mp.dps=72
iv.dps=85

def fmt(v):
    return mp.nstr(hi(v)*(1+mp.mpf('1e-10')), 16)

def controls():
    # Dimensionless t=x/b avoids near-coincident subtraction. Nb need not
    # be an integer; the native N is. Test both temporal signs and both H.
    b=mp.mpf('6.2e-15')
    t0=mp.mpf(30)/31
    rows=[]
    for n in (161290322580646, 322580645161291, 967741935483871, 1935483870967742):
        w=n*b
        for ng in (mp.mpf('.88'),mp.mpf('1.04')):
            g=ng/n
            for sign in (-1,1):
                for ob in (False,True):
                    def A(t):
                        u=(t-t0)/(1-t0)
                        p=1 if t<=t0 else (1-u)**2*(1+2*u)
                        return p*(1+mp.j*sign*t/3+t*t/7)
                    def H(t):
                        return A(t)*(g/(-mp.expm1(mp.j*sign*(g+b*t))) if ob else 1)
                    # With both arbitrary cuts a,N (and not an Abel sum).
                    err=0
                    for start in (n//3,n):
                        z=sign*start*b; s=min(mp.mpf(1),1/abs(z))
                        ph=lambda t:mp.exp(mp.j*z*t)
                        grid=sorted(set((s,max(s,t0),mp.mpf(1))))
                        ht=lambda t:mp.diff(H,t)
                        h2=lambda t:mp.diff(H,t,2)
                        direct=mp.quad(lambda t:ph(t)*H(t),[0,t0,1])
                        split=mp.quad(lambda t:ph(t)*H(t),[0,min(t0,s),s])
                        if s<1:
                            iz=1/(mp.j*z)
                            split-=iz*ph(s)*H(s)
                            split+=iz**2*(ph(s)*ht(s)+mp.quad(lambda t:ph(t)*h2(t),grid))
                        err=max(err,abs(start*b*(direct-split)))
                    assert err<mp.mpf('1e-61')
                    rows.append({'N':n,'Nb':mp.nstr(w,10),'Ng':str(ng),'signo':sign,
                                 'oblicuo':ob,'discrepancia_escalada':mp.nstr(err,4)})
    return rows

def run(t,mods):
    b=I('6.2e-15'); w=I(448); dt=I('.001')
    C=4*iv.pi*3600*40
    ic=I('1.01') # inverse chord bound also for opposite temporal signs
    taper1=I('46.5')
    taper2=I(5766)
    goal=I('.01')
    r={}
    acc0=acc1=pend=I(0)
    for name,p in t['pulsos'].items():
        row={}
        ss0=ss1=sl=I(0)
        for field,vel,gamma in [('Phi',81,I(1)),('chi',129,I('.5'))]:
            pf=p[field]; pfm=mods['pulsos'][name][field]
            sumsg=lambda key:sum(I(pf[s][key]) for s in ('-1','1'))
            a=sumsg('X_salto_de_Weyl')
            rawd=I('.501')*sumsg('D_X_Weyl')
            a1=rawd+taper1*a
            # unknown is the post-taper second derivative of the entire sum,
            # interpreted as sum of separate suprema (no sign cancellation).
            modal=I(pfm['masa_modal_ponderada_sobre_raiz_g'])
            m0=I(pfm['masa_modal_X'])
            diff=I('13.3')*modal
            # |v| <= vel. For the continuum velocity multiplier, allow
            # an additional 1 in prefactor; x derivatives of sin(theta)
            # get their explicit negligibly small cost here.
            VV=I(2*vel+1)
            a1v=a1+b*a
            a2v_const=b*(2*a1+2*a)
            # For V=1/(1-exp(i(g+x))), with absolute derivative of angle=1,
            # x^j|V^(j)| <= c_j/(g+x), with c0=1.01,c1=1.0201,
            # c2=2*1.01^3+1.01^2*b.
            c0=ic;c1=ic**2;c2=2*ic**3+b*c1
            # Centered native weighted kernel: both ordinary endpoint
            # factors, both denominator-squared terms and trapezoid end
            # correction. Sum over signs, no equality of signed moments.
            e0=(2*c0+c1+c2)*a+(c0+2*c1)*a1v+c0*a2v_const
            K2=2*ic**2*a
            # The native clock starts at 0 or -384; the corresponding centered offset is at most 448.
            # primitive and w account for both centered clock offsets.
            # For the non-N remainder, bound absolute integrals and endpoint
            # samples independent of T: log(1+b/g)<= b/g.
            core=C*gamma*VV*diff*(dt**2*(K2+2*b*a)+w*dt*2*ic*b*a)
            gmax=I('1.1e-14') # eta<=1e-6 and angular gap <=0.011 eta^2
            edge_known=C*gamma*VV*diff*dt**2*(2*e0+gmax*(2*a+a1v))
            sensitivity=C*gamma*VV*diff*dt**2*(2*c0+gmax)
            # Primitive cross: q_L=kap X + d. X_common and d are sqrt(x);
            # integration once gives n|F_n|<= ∫|A'| (A endpoints zero).
            # x-normalized cap slopes below are before taper. Include shift
            # by one row and use |kap| retained inside the 1.01 guard.
            sq=iv.sqrt(b)
            ana=sumsg('X_historia_y_analitico')/I('1e-6')/iv.sqrt(I('.006'))
            ds=sumsg('d_sobre_raiz_x')
            ds1=I('.501')*sumsg('D_d_sobre_raiz_x')
            # derivative of x^.5-type bound already included in ds1;
            # use each |eta'| term integrated to at most sq.
            qr0=a*b+ana*b*sq
            ql0=ic*qr0+ds*b*sq
            qrN=2*a+a1+ana*sq*I('4.1')
            qlN=ic*qrN+sq*(2*ds1+ds)
            qsum=qr0+ic*ql0
            qN=qrN+ic*qlN
            # B=C*gamma/2*(cross two time placements); two cuts. For
            # unweighted sum of B use geometric chord once (no n).
            prim0=C*gamma*m0*(2*(w+dt)*qsum+2*dt*qN)
            Vq=I(1)+ic**2
            prim0+=C*gamma*dt*(modal*4*ic*sq*(Vq*(a+ana*sq)+ic*ds*sq)+m0*qsum)
            prim1=C*gamma*m0*2*dt*Vq
            row[field]={
                'A0_dos_signos':fmt(a),'A1_con_corte_dos_signos':fmt(a1),
                'coste_segunda_derivada_solo_corte':fmt(taper2*a+2*taper1*rawd),
                'A2_antes_del_corte_suficiente':mp.nstr(lo(goal-taper2*a-2*taper1*rawd),14),
                'oblicuo_sin_extremos_N':fmt(core),'extremos_N_constante':fmt(edge_known),
                'extremos_N_coeficiente_de_A2':fmt(sensitivity),
                'borde_y_suma_B_constante':fmt(prim0),'borde_B_coeficiente_de_A2':fmt(prim1),
                'cruce_nuevo_si_A2_menor_001':fmt(core+edge_known+prim0+(sensitivity+prim1)*goal),
                'A2_acreditada':None}
            ss0+=core;ss1+=edge_known+prim0;sl+=sensitivity+prim1
        conditional=ss0+ss1+sl*goal
        partial=sum(I(pfm[k]) for pfm in mods['pulsos'][name].values()
                    for k in ('momento_d_continuo_X_modal_cortes_arbitrarios','momento_X_comun_d_modal_cortes_arbitrarios'))
        base=partial+I(p['momento_total_por_pulso'])
        row.update({'nuevo_acreditado_solo_sin_extremos_N_y_sin_B':fmt(ss0),
                    'cruce_nuevo_condicional':fmt(conditional),
                    'reservado_acreditado':fmt(base+ss0),
                    'reservado_si_cierra_A2':fmt(base+conditional)})
        r[name]=row
        acc0+=base+ss0
        acc1+=base+conditional
        pend+=ss0
    return {'pulsos':r,'nuevo_sin_extremos_N_y_sin_B_conjunto':fmt(pend),
            'reservado_acreditado_conjunto':fmt(acc0),
            'no_asignado_hoy':mp.nstr(lo(I('6.74e-6')-acc0),14),
            'reservado_condicional_conjunto':fmt(acc1),
            'no_asignado_si_cierra_A2':mp.nstr(lo(I('6.74e-6')-acc1),14),
            'A2_objetivo_por_pulso_y_campo':str(float(hi(goal))),
            'extremos_Weyl_certificados':False,'pruebas_finitas_modelo':controls()}

if __name__=='__main__':
    t,md=[json.loads(Path(x).read_text()) for x in sys.argv[1:3]]
    Path(sys.argv[3]).write_text(json.dumps(run(t,md),indent=2,sort_keys=True)+'\n')
