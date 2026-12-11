"""Upper propagating band preflight after projecting the free retoma (not a tail bound)."""
from batido import *
def transfer(rho):
    dr=I(1)/40
    x=[60+(I(j)-I('159.5'))*dr for j in range(241)]
    l=[(zz-dr/2)**2/(dr*dr*(zz*zz+dr*dr/12)) for zz in x]
    r=[(zz+dr/2)**2/(dr*dr*(zz*zz+dr*dr/12)) for zz in x]
    shift=-6400+1600*(rho+1)**2/rho
    p=shift+l[0]+r[0]-l[0]*rho*x[0]/(x[0]-dr)
    for j in range(1,160):p=shift+l[j]+r[j]-l[j]*r[j-1]/p
    k1=r[159]/p
    p=shift+l[239]+r[239]-r[239]*rho*x[239]/x[240]
    for j in range(238,159,-1):p=shift+l[j]+r[j]-r[j]*l[j+1]/p
    k2=l[160]/p
    return k1,k2
def faces(repo,data):
    for s in ['proyector_espacial_20261207','calibracion_ciega_lector_20261207']:
        sys.path.insert(0,str(repo/B.parent/s))
    from modos import all_modes
    mp.mp.dps=65
    modes=all_modes()
    mp.mp.dps=95
    with tempfile.TemporaryDirectory() as t:
        lib=shared_lib(repo,Path(t))
        p=np.empty(6)
        assert lib.eigen(400000,*(l.encode() for l in data['delta_lambda']),p)==1
        norm,l,r=[I(x.tolist()) for x in p.reshape(3,2)]
        out=[l,r]
        for b in modes:
            s=np.empty(2)
            lib.collar(b['rho'],b['norm'],b['vec'],b['weights'],b['tip'],s)
            z=I(s.tolist())
            for j in (0,1):out[j]-=I(float(b['vec'][159+j]))*z
        return [z/norm for z in out]
def signed_R(obs,k):
    a,b=k
    R=(obs[1]-b*obs[0])/(1-a*b)
    return a*R,R
def loadings(p,field):
    v=list(map(I,p['proyecciones_firmadas_q_v']))
    return (iv.mpc(v[0],v[1]),iv.mpc(v[3],v[4])) if field=='Phi' else (iv.mpc(v[2]),iv.mpc(v[5]))
def checked_local_gain(kbox):
    # Absolute perturbation of each scalar continued-fraction pivot, rather
    # than iterating a rectangular complex reciprocal over an entire band.
    a,b=low(kbox),high(kbox)
    k=I((a+b)/2)
    dr=I(1)/40
    x=[60+(I(j)-I('159.5'))*dr for j in range(241)]
    l=[(z-dr/2)**2/(dr*dr*(z*z+dr*dr/12)) for z in x]
    r=[(z+dr/2)**2/(dr*dr*(z*z+dr*dr/12)) for z in x]
    radius=I((b-a)/2)*I('1.000000000001')
    rho=-expi(-k)
    shift=-6400+1600*(rho+1)**2/rho
    err=3200*iv.sin(I(b))*radius
    out=[]
    for steps, L, R, g in [(range(160),l,r,x[0]/(x[0]-dr)),(range(239,159,-1),r,l,x[239]/x[240])]:
        i=steps[0]; P=shift+L[i]+R[i]-L[i]*rho*g
        dP=err+L[i]*g*radius
        for i,j in zip(steps,steps[1:]):
            p0=I(low(abs(P))); margin=p0-dP
            assert low(margin)>0
            c=L[j]*R[i]
            dP=err+c*dP/(p0*margin)
            P=shift+L[j]+R[j]-c/P
        p0=I(low(abs(P))); assert low(p0-dP)>0
        H=R[steps[-1]]/P
        errK=high(R[steps[-1]]*dP/(p0*(p0-dP)))
        disk=I([-errK,errK])
        out.append(iv.mpc(H.real+disk,H.imag+disk))
    return out
def jump_of_transfer(k,e,kappa):
    rho=-expi(-k)
    a,b=checked_local_gain(k) if high(k)>low(k)+mp.mpf("1e-60") else transfer(rho)
    D=1-a*b
    if low(abs(D))<=0:raise ArithmeticError("D sin separación")
    X=(e[1]-b*e[0])/D
    d=(a-kappa)*X
    # e is real and coefficients of the negative sheet conjugate the
    # positive sheet. Keep the signed face numerator before division.
    return [2*ii*d.imag,2*ii*X.imag]
def do(repo,raw):
    deps(repo)
    archive=read(repo/B/'borde_superior_flujo_20261208/RESULTADO.json')
    mode=read(repo/B/'tercer_modo_fisico_20261210/RESULTADO.json')
    rec=read(raw/'HUELLAS.json')
    for file,digest in rec['sha256_miembros'].items():
        if sha(raw/file)!=digest:raise ValueError(file)
    e=faces(repo,mode)
    d=I(mode['delta_lambda'])
    kappa=I(archive['geometria']['kappa'])
    u=1+d/3200
    b=signed_R(e,transfer(-1/(u+iv.sqrt((u-1)*(u+1)))))[1].real
    expected=I(mode['ganancia_lector'])
    assert max(low(b),low(expected))<=min(high(b),high(expected))
    def corr(k,jump,p,f,m,s,N):
        dl=-6400*iv.sin(k/2)**2; z=s*theta(dl,m)
        q,v=loadings(p,f)
        H=expi(z*N)*(q/2+(-ii*iv.sin(z)/h**2*q+v/h)/(d-dl))
        return [s*H*x/(2*ii*iv.pi) for x in jump]
    names=[(f,m,s) for f,m in [('Phi',1),('chi',100)] for s in (-1,1)]
    # Cover the whole band for the rank-one reader correction, not the
    # unprojected resolvent, whose data below are finite-boundary probes.
    tab={n:{f'{f}_{s:+d}':0 for f,m,s in names} for n in mode['pulsos']}
    pieces=32
    for j in range(pieces):
        box=I('2.5e-5')+I('2.5e-5')*I([j,j+1])/pieces
        jump=jump_of_transfer(box,e,kappa)
        for n,p in mode['pulsos'].items():
            for f,m,s in names:
                X=corr(box,jump,p,f,m,s,rec['ramas'][n]['filas']-1)[1]
                ky=f'{f}_{s:+d}'
                tab[n][ky]=max(tab[n][ky],bounds(abs(X))[1])

    out={}
    for point in ('2.5e-05','5e-05'):
        k=I(point)
        jump=jump_of_transfer(k,e,kappa)
        row={}
        for n,p in mode['pulsos'].items():
            rounds=rec['ramas'][n]['filas']-1
            row[n]={}
            for f,m,s in names:
                    correction=corr(k,jump,p,f,m,s,rounds)
                    rows={}
                    key=f'{f}_{s:+d}'
                    for radius in ('360000','480000'):
                        base=archive['espectro_exploratorio_dos_cierres'][radius][point][n][key]
                        rr=iv.mpc(*base['salto_q_sobre_2pi_i_LR'][1])-correction[1]
                        dd=iv.mpc(*base['d_q'])-correction[0]
                        rows[radius]=dict(X=span(rr),d=span(dd))
                    modular=[rows[i]['X']['modulo'][0] for i in rows]
                    no_resuelto=min(modular)<=0
                    rawmax=max(abs(complex(*archive["espectro_exploratorio_dos_cierres"][nn][point][n][key]["salto_q_sobre_2pi_i_LR"][1])) for nn in rows)
                    row[n][key]=dict(correccion_retirada_X=span(correction[1]),correccion_retirada_d=span(correction[0]),
                        max_correccion_relativa_X=None if no_resuelto else bounds(abs(correction[1])/min(modular))[1],
                        min_correccion_relativa_X_bruto=bounds(abs(correction[1])/rawmax)[0],
                        lecturas_condicionadas_al_cierre_archivado=rows)
        out[point]=row
    return dict(intervalo_k_propuesto=[2.5e-5,5e-5],correccion_analitica_en_los_dos_puntos=True,
                recintos_no_incluyen_error_de_frontera_ni_una_cota_en_toda_la_banda=True,
                certificacion_momento_y_presupuesto=False,puntos=out,
                cota_uniforme_correccion_X=tab,subintervalos_correccion=pieces,
                ganancia_de_cara_modal_compatible=bounds(b))
if __name__=='__main__':
    assert not sys.flags.optimize
    print(json.dumps(do(*map(Path,sys.argv[1:3])),sort_keys=True,indent=2))
