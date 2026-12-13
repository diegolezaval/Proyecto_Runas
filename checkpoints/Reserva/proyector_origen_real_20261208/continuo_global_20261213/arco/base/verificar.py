"""Envolvente continua por DCT-I, cruce con las trazas y contraste de los dos pulsos."""
from nodos import punto
from discos import error
from cotas import *
def overlap(x,y):
    assert lo(x)<=hi(y) and lo(y)<=hi(x),(x,y)
def check(x,y):
    overlap(x.real,y.real);overlap(x.imag,y.imag)
def bigger(*args):return I(max(hi(abs(v)) for v in args))
def smaller(*args):return I(min(hi(abs(v)) for v in args))
def center(x):return Z(pt(x.real),pt(x.imag))
def rad(x):return abs(x-center(x))
def scale(n):
    cos=[iv.cos(iv.pi*j/n) for j in range(2*n)]
    return [[cos[j*k%(2*n)]*2/(n*(1+(k in (0,n)))*(1+(j in (0,n)))) for j in range(n+1)] for k in range(n+1)]
def dct(X,A):
    def prod(a,b):
        return sum((x*y for x,y in zip(a,b)),Z(0,0))
    return [prod(X,r) for r in A]
def interp(a,v):
    b=d=Z(0)
    for j in range(len(a)-1,0,-1):b,d=a[j]+2*v*b-d,b
    return a[0]+v*b-d
def span(A):
    return sum(abs(t) for t in A),sum(j*j*abs(t) for j,t in enumerate(A))
def get_samples(out,edge,J,n):
    raw=read(out/f'NODOS_{edge}_{J}_{n}.json')
    assert (raw['J'],raw['grado'],raw['union'])==(J,n,edge)
    assert len(raw['nodos'])==n+1
    data={}
    for k,row in enumerate(raw['nodos']):
        overlap(I(row['p']),punto(edge,k,n))
        for field in ['chi','Phi']:
            for sign in [-1,1]:
                row1=row['caras'][f'{field}/{sign}']
                for f in ['R','L','d']:
                    u,v=[cx(x[f]) for x in row1]
                    for tag,x in zip(labs+['diferencia'],(u,v,v-u)):
                        data.setdefault((field,sign,f,tag),[]).append(x)
                        if field=='chi' and sign==1:check(i*x,conj(i*data[(field,-1,f,tag)][-1]))
                for x in row1:
                    check(cx(x['L'])-kappa()*cx(x['R']),cx(x['d']))
    return data
def phase_test(a,values,der,dr):
    lb=I('1e60');seen=0;ratio=I(0)
    def part(t,nt,v,depth):
        nonlocal lb,seen,ratio
        d=rad(v)+der*abs(nt-t)
        m=abs(center(v))
        if hi(d)>lo(m)/3:
            assert depth<20,'subdividir cerca de un cero'
            u=(t+nt)/2
            part(t,u,v,depth+1)
            part(u,nt,ball(interp(a,u),dr),depth+1)
        else:
            lb=I(min(lo(lb),lo(m-d)));seen+=1
            ratio=bigger(ratio,d/m)
    for j in range(64):
        part(iv.cos(iv.pi*j/64),iv.cos(iv.pi*(j+1)/64),values[j],0)
    big(lb,hi(dr))
    def angle(r):return snap(iv.atan2(r,iv.sqrt(1-r*r)))
    return dict(modulo_minimo=snap(lb,upper=False),trozos=seen,
        excursion_local_max_rad=angle(ratio),incertidumbre_de_fase_rad=angle(dr/lb))
def bounds(out,edge,A):
    x=get_samples(out,edge,64000,64)
    y=get_samples(out,edge,80000,7)
    u,u1=error(I('1e60'),48,64)
    estimates={};envelopes={}
    for key,values in x.items():
        a=dct(list(map(center,values)),A)
        height,der=span(a)
        ep=bigger(*(rad(t) for t in values))
        # Perturbación de Lobatto a partir del máximo del radio euclídeo.
        dr=I(128)*ep+u
        d1=2*sum(k**2 for k in range(1,65))*ep+u1
        trial=[]
        for j,t in enumerate(y[key]):
            v=iv.cos(iv.pi*j/7)
            value=interp(a,v)
            check(ball(value,dr),t)
            trial.append(abs(value-center(t)))
            if j in (0,7):check(values[0 if j==0 else -1],t)
        # En ambos lados y para todo t. Test de fase relativo al centro de cada cara.
        delta=der+d1+rad(values[32])
        mod=abs(center(values[32]))
        phase=None
        if lo(mod)>hi(delta):
            phase=snap(iv.atan2(delta,iv.sqrt(mod**2-delta**2)))
        ub=height+dr;ud=der+d1
        estimates[key]=(ub,ud,ep,dr,d1)
        envelopes['/'.join(map(str,key))]=dict(
            maximo=snap(ub),derivada_t=snap(ud),error_nodos=snap(ep),
            error_total_valor=snap(dr),error_total_derivada_t=snap(d1),
            test_intermedio=snap(bigger(*trial[1:-1])),fase_max_desde_centro_rad=phase,**phase_test(a,values,ud,dr))
    save(out/f'ENVOLVENTE_{edge}.json',dict(intervalos=envelopes,
        radio_fisico_incluye_nodos=True,centro='p=0.02' if edge=='masa' else 'p=pi-0.02',semiancho='0.000012',
        comunes=2,interiores_fuera_de_malla=6,grado=64,unidades='t=(p-p_c)/0.000012'))
    return estimates
def terminal(B):
    v=B/'balance_B_corregido_20261212/evidencia'
    ctr=read(v/'BANDA_COTAS.json')['controles_terminal']
    tm=read(B/'extremo_weyl_20261208/TERMINAL.json')
    near=read(v/'VECINOS.json')
    prop=read(v/'PROPIO.json')['maximos']
    src=read(v/'FUENTES_LEJANAS.json')['datos']
    # Suma L1 en 0<=k<=1e-4. Incluye la porción del complemento de B.
    xt=I('5.99e-15')
    big(I(tm['x_igual_a_uno_hasta']),hi(xt))
    small(I(ctr['sup_inv_D']),34710)
    for tag in labs:
        for field in ('Phi','chi'):
            key=tag+'/'+field
            q,v=map(I,src[key]['modo'])
            H=q/2+1000*(130*q+v)/I('7e-7')
            small(H,'.001')
            for sign in ('1','-1'):
                w=tm['pulsos'][tag][field][sign]
                small(I(w['X_amplitud_sup'])+H*I(ctr['sup_Im_R_modo'])/iv.pi,'5e-6')
                small(I(w['d_sobre_raiz_x'])+H*I('1.037')*I(ctr['sup_R_modo'])/(iv.pi*iv.sqrt(I('.006'))),'.02')
                for t in prop[tag][field+'_'+str('%+d'%int(sign))]:small(I(t),'1e-6')
            for side in ('izquierda','derecha'):
                w=near[side]['puente_por_campo'][key]
                for typ in ('L_X','L_d','L_U','L_V'):small(I(w[typ]),'5e-15')
    # cota también para la cara izquierda con kappa del borde alto, en módulo <1.001
    # L^2 sobre los vecinos, X y d sobre la banda completa y el terminal.
    ang=I('2.1e-10')
    small(2*(theta(iv.pi,1)-theta(iv.pi-I('1e-4'),1)),lo(ang))
    mass=2*I('5e-15')*iv.sqrt(ang/(2*iv.pi*h))+ang*I('5e-6')+2*xt*I('.02')*iv.sqrt(xt)
    small(400*mass,'1e-12')
    return I('1e-12')
def geometry(edge,field):
    m=1 if field=='Phi' else 100
    H=I('.000012')
    mid=I('.02') if edge=='masa' else iv.pi-I('.02')
    pp=mid+err(H)
    w=iv.sin(theta(pp,m))/h
    s=iv.sin(pp)
    # A,B limitan d theta /dt, t=(p-p_c)/H
    slope=H*I('1.6')*s/w;A=I(lo(slope));B=I(hi(slope))
    big(A,'2.9e-9')
    big(2*iv.sin(A/8),lo(I('.249')*A))
    margin=I('.249')*A
    beta=theta(iv.pi-I('5e-5'),m)-theta(mid-H,m)
    dist=2*iv.sin((theta(iv.pi-I('1e-4'),m)-theta(mid+H,m))/2)
    big(dist,'2e-6')
    return A,B,1+beta/margin,dist,I(hi(w))
def nx(ep,A,B):
    # Error nodal de un signo en R o L. Ortogonalidad discreta con los extremos a mitad.
    u,u1=error(I('1e60'),48,64)
    n=iv.sqrt(iv.pi*B)*(ep+u)
    d=iv.sqrt(iv.pi/A)*((6+I('1.1')*64)*ep+6*u+u1)
    return n,d
def norms(p,q,omega):
    r,rp=p;l,lp=q
    return dict(R=p,L=q,U=(r+l,rp+lp),V=(omega*(r+l),omega*(rp+lp)+1000*(r+l)))
def budget(repo,out,measurements):
    B=repo/'checkpoints/Reserva/proyector_origen_real_20261208'
    tail=terminal(B)
    initial=read(B/'balance_B_corregido_20261212/evidencia/LEJANO_4.json')['filas']
    rows={};sums={};pilot={}
    pairs=[('E','U','V'),('M','U','V'),('Q','L','R')]
    for pulse in labs:
        sums[pulse]={}
        for field,m in [('Phi',1),('chi',100)]:
            key=pulse+'/'+field
            V,U,X=map(I,initial[key]['J_V_U_X'])
            J=dict(U=U,V=V,R=X,L=I('1.001')*X)
            gamma=descomp(m)[1]
            zero=lambda:{q:I(0) for q in ('E','Q','M')}
            quad=zero();autos=zero();extra=zero()
            epsilon={};signal={}
            for edge,T in measurements.items():
                A,Bi,k,dist,w=geometry(edge,field)
                # Soporte de la costura, 1 en |t|<=1/2, nulo a partir de 3/4.
                jfar={s:k*j+tail/dist for s,j in J.items()}
                err1=[];exact=[];tapered=[]
                for tt in ('R','L'):
                    data=[T[(field,s,tt,pulse)] for s in (1,-1)]
                    ep=bigger(*[x[2] for x in data])
                    amp=bigger(*[x[0] for x in data])
                    der=bigger(*[x[1] for x in data])
                    er=nx(ep,A,Bi)
                    err1.append(tuple(iv.sqrt(I(2))*x for x in er))
                    exact.append((2*iv.sqrt(Bi)*amp,I(0)))
                    tapered.append((2*iv.sqrt(Bi)*amp,2*(der+6*amp)/iv.sqrt(A)))
                epsilon[edge]=N=norms(*err1,w)
                signal[edge]=norms(*tapered,w)
                actual=norms(*exact,w)
                local=zero();remote=zero()
                # El peso entra entero en el error. El otro factor admite corte duro.
                for kind,F,G in pairs:
                    if kind=='Q' and field=='chi':continue
                    factor=h*C*(2 if kind=='Q' else gamma)
                    for f,g in [(F,G),(G,F)]:
                        q,q1=N[f]
                        cost=(c+2*h)*q+h*q1 if kind=='M' else q
                        local[kind]+=2*iv.pi*factor*cost*actual[g][0]
                        remote[kind]+=2*factor*iv.sqrt(4*Bi)*cost*jfar[g]
                    extra[kind]+=local[kind]+remote[kind]
                convert=lambda d:{t:snap(z) for t,z in d.items()}
                rows[f'{key}/{edge}']=dict(cercano=convert(local),exterior=convert(remote),
                    factor_separacion=snap(k),derivada_angular_por_t=[snap(A,upper=False),snap(Bi)],
                    distancia_al_extremo=snap(dist,upper=False),
                    error_norma_y_derivada={f:list(map(snap,zz)) for f,zz in N.items()})
            # Acumular en cuadratura las dos zonas, de soportes disjuntos.
            for obj,dest in [(epsilon,quad),(signal,autos)]:
                norm=lambda key,ix:iv.sqrt(sum(u[key][ix]**2 for u in obj.values()))
                W=lambda a:(c+2*h)*norm(a,0)+h*norm(a,1)
                for kind,F,G in pairs:
                    if kind=='Q' and field=='chi':continue
                    factor=2*iv.pi*h*C*(2 if kind=='Q' else gamma)
                    val=norm(F,0)*norm(G,0)
                    if kind=='M':val=smaller(W(F)*norm(G,0),norm(F,0)*W(G))
                    dest[kind]=factor*val
            sums[pulse][field]=convert({q:extra[q]+quad[q] for q in extra})
            pilot[key]=dict(autoaporte_de_ambas_ventanas=convert(autos),error_cuadratico=convert(quad))
    total=convert({q:sum(I(col[q]) for t in sums.values() for col in t.values()) for q in ('E','Q','M')})
    masked=convert({q:sum(I(s['autoaporte_de_ambas_ventanas'][q]) for s in pilot.values()) for q in total})
    print('Variación del balance del complemento por sustituir los dos centros',total)
    print('Control de las dos ventanas juntas',masked)
    save(out/'EFECTO.json',dict(casos=rows,por_pulso_y_campo=sums,controles=pilot,
        cambio_del_contraste_por_interpolar=total,autoaporte_absoluto_conjunto_solo_ventanas=masked,
        alcance='Solo cambio al interpolar las dos uniones con transición, frente a todo el complemento libre de B. El autoaporte de las ventanas es un control aparte.',
        particion=dict(plano_hasta='1/2',nulo_desde='3/4',transicion='1-3v²+2v³'),
        igualdad_vacio='indeterminada',pasos_M2=0,cargo_nuevo_linea_3=0))
def main():
    repo,out=map(Path,sys.argv[1:3])
    A=scale(64)
    results={edge:bounds(out,edge,A) for edge in ('masa','alto')}
    budget(repo,out,results)
if __name__=='__main__':main()

