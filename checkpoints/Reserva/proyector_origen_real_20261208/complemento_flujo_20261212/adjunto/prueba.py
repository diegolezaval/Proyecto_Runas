"""Sonda causal dual y flujo firmado del perfil polar continuo. No evoluciona estados."""
from masa import *
import math
def Bhalf(i,j):
    # B(i+1/2,j+1/2)
    return iv.pi*math.factorial(2*i)*math.factorial(2*j)/(4**(i+j)*math.factorial(i)*math.factorial(j)*math.factorial(i+j))
def global_check(B,key):
    ev=B/'balance_B_corregido_20261212/evidencia'
    name,f=key.split('/')
    dat=read(ev/'LEJANO_4.json')['filas'][key]['J_V_U_X']
    # g <= 2. En las otras cuatro regiones se usan L2 y máximos dirigidos.
    assert max(hi(I(t)) for t in dat)<10
    n=read(ev/'VECINOS.json')
    for s in ('izquierda','derecha'):
        v=n[s]['puente_por_campo'][key]
        assert max(hi(I(v[t])) for t in ('L_U','L_V'))<mp.mpf('1e-10')
    # Tramo terminal con controles corregidos y la zona plana de Weyl.
    t=read(B/'extremo_weyl_20261208/TERMINAL.json')
    controls=read(ev/'BANDA_COTAS.json')['controles_terminal']
    x=I(controls['x_max'])
    assert hi(x)<lo(I(t['x_igual_a_uno_hasta'])) and hi(x)<mp.mpf('6e-15')
    mode=read(B/'tercer_modo_fisico_20261210/RESULTADO.json')
    gap=I(mode['delta_lambda']);assert lo(gap)>0
    q,v=map(I,read(ev/'FUENTES_LEJANAS.json')['datos'][key]['modo'])
    H=q/2+1000*(130*q+v)/gap
    for sg in ('-1','1'):
        row=t['pulsos'][name][f][sg]
        X=I(row['X_amplitud_sup'])+H*I(controls['sup_Im_R_modo'])/iv.pi
        dr=I(row['d_sobre_raiz_x'])+I('1.037')*H*I(controls['sup_R_modo'])/(iv.pi*iv.sqrt(I('.006')))
        assert hi(2*x*130*(3*X+dr*iv.sqrt(x)))<1
    maxima=read(ev/'PROPIO.json')['maximos'][name]
    for label,row in maxima.items():
        if label.startswith(f+'_'):assert max(hi(I(t)) for t in row)<mp.mpf('1e-6')
    assert hi(iv.sqrt(2*iv.pi)/iv.sqrt(2*iv.pi*I('.001')))<32
    return I(100)
def weights(beta):
    # l=12. Bound the error from using x^2 instead of x^2/(1+x^2).
    L=beta**I('1.5')/2*Bhalf(1,10)
    width=I(8)
    E4=beta**I('2.5')/2*(I(1)/20+Bhalf(1,4)/4)
    E1=beta*Bhalf(0,5)/4
    cutoff=beta**12/(21*width**21)
    assert lo(L-E4-cutoff)>0
    return L,E4,E1,cutoff
def dual(B,readers,rows,key,sg,beta):
    f=key.split('/')[1];m=1 if f=='Phi' else 100
    a,dp,k,b,dk,db,ed=readers
    N=abs(cx(rows[str(sg)]['N0']));err=I(rows[str(sg)]['radio_N'])
    C=4*iv.pi*60**2*40;gamma=I(1) if m==1 else I('.5')
    h=I('.001');w=iv.sqrt(m*m*(1-I(m*m)/4000000));omega=I('.8')/w
    delta=omega*a*a;d=beta*delta
    # Check the Taylor margins on p<=8a.
    P=8*a;rel=P*P/6+I(1600)*P*P/(w*w)
    assert hi(rel)<mp.mpf('1e-18') and hi(1284000*delta*64*I('1.01'))<mp.mpf('1e-14')
    assert hi(d)<mp.mpf('1e-23') and hi(I('.801')*P*P/(w*h))<mp.mpf('1e-14')
    # Leakage from ALL the other frequencies, including the opposite sign.
    raw=global_check(B,key)
    ratio=beta/(64*I('.99999'))
    leak=raw*ratio**12
    L,e4,e1,cut=weights(beta)
    # Unit-magnitude carrier and the distant causal shift are included.
    normerror=(err/N+ed)/(1-ed); gainerror=dk*(1+err/N)/(1-ed)
    common=I('1.6')*a*N/(iv.pi*abs(dp)*w)
    entries={}
    for sym,F,E in [('U',abs(1-k),abs(1-k)*normerror+gainerror),
                    ('V',w*abs(1+k),w*(abs(1+k)*normerror+gainerror)+I('1e-14')*3*(1+normerror))]:
        ideal=common*F*L
        loss=common*(F*(e4+cut)+e1*(E+(E+F)*I('1e-11')))+leak
        val=ideal-loss
        assert lo(val)>0,(key,sg,sym,val)
        # w_{n0+j} >= h^2(j+1). Exact negative-binomial series, no finite FFT.
        lower=h*iv.sqrt(11*(1-d))/d*val
        entries[sym]=dict(principal_min=down(ideal),perdida_max=bound(loss),sonda_min=down(val),norma_min=down(lower))
    prod=I(entries['U']['norma_min'])*I(entries['V']['norma_min'])
    return dict(factores=entries,producto_min=down(prod),con_gamma_min=down(prod*gamma),cota_CS_al_menos_E_tau=down(C*gamma*prod),escala_angular=box(d),fuga_max=bound(leak))
def firma(B,op,key,inf,src):
    a,dp,k,b,_,_,_=op
    name,f=key.split('/');m=1 if f=='Phi' else 100
    C=4*iv.pi*60**2*40;gamma=I(1) if m==1 else I('.5')
    h=I('.001');w=iv.sqrt(m*m*(1-I(m*m)/4000000));b0=I('.8')/w
    delta=b0*a*a;Y=I('1e-6');A=[];a3,v3=map(I,src[key]['modo'])
    # Exact coefficient at the root uses the old numerator minus the
    # new regular correction of the isolated line 3 at the root.
    third=I('.02001')*(a3/2+1000*((w+I('1e-10'))*a3+v3)/6399)
    for s in ('-1','1'):
        num=cx(inf['ramas'][name]['canales'][str(m)][s]['numerador'])
        A.append((abs(num)+third+I('1e-32'))/(iv.pi*abs(dp)))
    pp=I('.012')
    assert lo(I('.8')*(1-pp**2/6)*pp**2/iv.sqrt(m*m+1600*pp**2))>hi(Y)
    assert lo((1-pp**2/6)*w/(w+Y/h))>mp.mpf('.998')
    assert lo((1-a)*(1-pp**2/12))>mp.mpf('.999')
    # sup sqrt(n)|x_n|, full sum |x_n|^2 and both temporal boundaries.
    T=[I('1.02')*v*iv.sqrt(b0) for v in A]
    L2=2*iv.pi*sum(t*t for t in T)*iv.ln(1+Y/delta)
    Linf2=16*sum(T)**2
    factor=C*gamma*abs(1-k*k)/2
    bordes=factor*2*I('1.00001')*h*Linf2
    interior=factor*h*L2
    energy=factor*2*Linf2/899998
    return dict(coef_sup=list(map(bound,A)),horizonte_tau=box(h/delta),
      max_n_X2=bound(Linf2),suma_X2=bound(L2),ambos_bordes=bound(bordes),
      interior=bound(interior),M_firmado=bound(interior+bordes),E_firmada=bound(energy),Q=0)
def main(repo,out,M):
    mp.mp.dps=140;iv.dps=112
    B=repo/base;N=B/'balance_B_corregido_20261212'
    d=read(out/f'MASA_{M}.json')
    inf=read(B/'residuos_abiertos_20261208/RESULTADO.json')['intervalos']['inferior']
    src=read(N/'evidencia/FUENTES_LEJANAS.json')['datos']
    op,L=lector(inf,I('1.57e-11'));assert L==d['lector']
    tab={}
    for key,rows in d['filas'].items():
        r=tab[key]={'sondas':{},'perfil':firma(B,op,key,inf,src)}
        best=I(0)
        for beta in ('.1','.05'):
            for s in (-1,1):
                t=dual(B,op,rows,key,s,I(beta));r['sondas'][beta+'/'+str(s)]=t
                if lo(I(t['con_gamma_min']))>hi(best):best=I(t['con_gamma_min'])
        r['mejor_min_gamma_U_V']=down(best)
        print(key,down(best),r['perfil']['M_firmado'])
    money=I('6.53662e-6');C=4*iv.pi*60**2*40
    mincs=C*sum(I(r['mejor_min_gamma_U_V']) for r in tab.values())
    signed={k:bound(sum(I(r['perfil'][k]) for r in tab.values())) for k in ('M_firmado','E_firmada','ambos_bordes','interior')}
    balance=dict(producto_CS_maximo_de_referencia=bound(money/C),cota_CS_al_menos_E_tau=down(mincs),factor_sobre_referencia_min=down(mincs/money),
       perfil=signed,cargo_nuevo_linea_3=0,igualdad_vacio='indeterminada',cruces_perfil_resto_incluidos=False,autoaporte_del_complemento_acotado=False,simulaciones=0)
    print(balance)
    save(out/f'PRUEBA_{M}.json',dict(filas=tab,balance=balance))
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]),int(sys.argv[3]))
