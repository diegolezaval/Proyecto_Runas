"""Independent audit of the two band orientations; no temporal evolution."""
import argparse,csv,gzip,hashlib,json
from pathlib import Path
from fractions import Fraction
from decimal import Decimal,localcontext,ROUND_CEILING
import mpmath as mp
from mpmath import iv
I=iv.mpf
CLK='63.209155810178025'
def lo(a):return mp.mpf(a._mpi_[0])
def hi(a):return mp.mpf(a._mpi_[1])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def out(a):
    s,m,e,_=a._mpi_[1]
    assert not s
    with localcontext() as c:
        c.prec=25;c.rounding=ROUND_CEILING
        return f'{Decimal(m<<max(e,0))/Decimal(1<<max(-e,0)):.24e}' if m else '0'
def kap():
    t=Fraction(1,40)
    for j in range(160):
        x=Fraction(4481+2*j,80)
        den=t*t*(x*x+t*t/12)
        l,r=(x-t/2)**2/den,(x+t/2)**2/den
        a=l+r-6400+l*x/(x-t) if j==0 else l+r-6400-l*rprev/a
        rprev=r
    return r/a
def th(k,m):
    x=I('.0005')*iv.sqrt(m*m+6400*iv.cos(k/2)**2)
    return 2*iv.atan2(x,iv.sqrt(1-x*x))
def prim(t,g):
    # Angular antiderivatives of eta^2, (1-eta)^2, eta_y^2.
    if t>mp.mpf('.75'):return (I(24)/35,I(13)/70,I(48)/5)[g]-prim(1-t,g)
    x=I(t)
    if t>=mp.mpf('.25'):return (x-I('.25')+I(13)/140,I(13)/140,I(24)/5)[g]
    z=4*x
    if g==0:return (I(9)*z**5/5-2*z**6+I(4)*z**7/7)/4
    if g==1:return (z-2*z**3+z**4+I(9)*z**5/5-2*z**6+I(4)*z**7/7)/4
    return 4*(12*z**3-18*z**4+I(36)*z**5/5)
def integrals(a,b):
    lower=max(mp.mpf(0),lo(a));upper=min(mp.mpf(1),hi(b))
    return [I(0) if upper<=lower else I(hi(prim(upper,g)-prim(lower,g)))+I('1e-66') for g in range(3)]
def load_tsv(p):
    assert sha(p)=='1dcac792d9b02132911ef8bc545a074afac726f2a3ec5986d408bdc0245b9af1'
    table={};edges={}
    with gzip.open(p,'rt') as f:
        for z in csv.DictReader(f,delimiter='\t'):
            i=int(z['celda']);label=(z['pulso'],z['campo_signo'])
            assert (i,label) not in table
            table[i,label]=list(map(I,[z[x] for x in ('X','DX','d','Dd')]))
            pair=[Fraction(z[j]) for j in ('k_min','k_max')]
            assert i not in edges or edges[i]==pair
            edges[i]=pair
    assert len(table)==4096 and set(edges)==set(range(512))
    assert all(edges[i][0]<edges[i][1] for i in edges)
    assert all(edges[i][1]==edges[i+1][0] for i in range(511)) and edges[0][0]==Fraction('2.5e-5') and edges[511][1]==Fraction('5e-5')
    return table,edges
def rows(p):
    data,ed=load_tsv(p)
    h=I('.001');C=4*iv.pi*3600*40
    k=kap();assert abs(1+k)<Fraction('0.000436625') and abs(1-k)<Fraction('2.000436625')
    a,b=I('2.000436625'),I('.000436625')
    rows={}
    for f,m,g in [('Phi',1,1),('chi',100,I('.5'))]:
        def c(fr):return I(fr.numerator)/fr.denominator
        first=th(c(ed[0][0]),m)
        W=first-th(c(ed[511][1]),m)
        for pulse,t0 in [('original',0),('adelantada',-384)]:
            sums=[[I(0) for _ in range(4)] for i in range(2)]
            for j in range(512):
                k0,k1=map(c,ed[j]);y0=(first-th(k0,m))/W;y1=(first-th(k1,m))/W
                w0,w1,wp=integrals(y0,y1)
                omega=iv.sin(th(k0,m))/h
                J=W*omega*h/(I('.0016')*k0*iv.sin(k0))
                for sign in ('+1','-1'):
                    x,dx,d,dd=data[j,(pulse,f+'_'+sign)]
                    pair=[(a*x+d,J*(a*dx+dd)),(omega*(b*x+d),omega*J*(b*dx+dd)+W/h*(b*x+d))]
                    for acc,(u,du) in zip(sums,pair):
                        for i,z in enumerate((w0*u*u,w1*u*u,wp*u*u,w0*du*du)):acc[i]+=z
            N0=[];Nr=[];A=[]
            for e,r,ep,dp in sums:
                n=iv.sqrt(W*e);N0.append(n);Nr.append(iv.sqrt(W*r))
                A.append((abs(I(t0)-I(CLK))+2*h)*n+h*(iv.sqrt(ep)+iv.sqrt(dp))/iv.sqrt(W))
            weight=2*iv.pi*h*C*g
            rows[pulse,f]={'orientaciones':[weight*A[0]*Nr[1],weight*A[1]*Nr[0]],'coef_temporal':[weight*v/iv.sqrt(2*iv.pi*h) for v in A]}
    return rows
def edge(rows,terminal,mode,faces):
    from lector_banda import Reader
    rd=Reader()
    # Retain k <= 1e-6; use x <= 6e-15, strictly inside the published plateau.
    x=I('5.99e-15'); flat=I(terminal['x_igual_a_uno_hasta']);assert hi(x)<hi(flat)
    g=I(mode['delta_lambda']);assert lo(g)>0
    kpub=I('1e-6')
    K2=mp.mpf(0); inv=mp.mpf(0); rr=mp.mpf(0); ri=mp.mpf(0)
    eL,eR=faces
    for i in range(64):
        k=kpub*I([i,i+1])/64
        a,b=rd.gains(k);D=1-a.v*b.v
        assert lo(abs(D))>0
        K2=max(K2,hi(abs(b.v)));inv=max(inv,hi(1/abs(D)))
        Z=(eR-b.v*eL)/D
        rr=max(rr,hi(abs(Z)));ri=max(ri,hi(abs(Z.imag)))
    # The real face projections permit opposite-sheet conjugation.
    # The mode pole is outside the continuous arc.
    inv=I(inv);K2=I(K2)
    a=I('2.000436625');b=I('.000436625')
    ans={}
    for (pulse,field),r in rows.items():
        m=1 if field=='Phi' else 100
        ang=th(I(0),m)
        assert lo(ang-th(kpub,m))>hi(x)
        omega=iv.sin(ang)/I('.001')
        dat=[I(t) for t in mode['pulsos'][pulse]['proyecciones_firmadas_q_v']]
        def mod(a,b):return iv.sqrt(abs(a)**2+abs(b)**2)
        q,v=(mod(dat[0],dat[1]),mod(dat[3],dat[4])) if m==1 else (abs(dat[2]),abs(dat[5]))
        # Unit clock phase, no removal of past history. Factor x/ k² via
        # sin(k/2) to preserve the small-d cancellation in both sheets.
        H=q/2+(omega*q+v)/(I('.001')*g)
        modeX=H*I(ri)/iv.pi
        # x>=.006 k² for both fields at k <= 1e-6.
        # From cos theta(k)-cos theta(0)=3.2e-3 sin²(k/2)
        # and sin theta <= sin theta(0), using sin(k/2)>=.499999999999 k:
        assert lo(I('.0032')*I('.499999999999')**2/iv.sin(ang))>mp.mpf('.006')
        modeD=I('1.037')/iv.sqrt(I('.006'))*H*I(rr)/iv.pi
        coeff=terminal['pulsos'][pulse][field];un=vn=I(0)
        for sg in ('-1','1'):
            rs=coeff[sg];X=I(rs['X_amplitud_sup'])+modeX
            d=I(rs['d_sobre_raiz_x'])+modeD
            # Exact integrals of (A+B sqrt(x))² on the terminal arc.
            def sq(A,B):return A*A*x+I(4)/3*A*B*x**I('1.5')+B*B*x*x/2
            un+=sq(a*X,d);vn+=omega**2*sq(b*X,d)
        u,v=map(lambda z:iv.sqrt(2*iv.pi*I('.001')*z),(un,vn))
        c,d=r['coef_temporal']
        ans[pulse,field]={'normas_temporales_U_V':[u,v], 'orientaciones':[c*v,d*u], 'correccion_modal_X_d_sobre_raiz_x':[modeX,modeD]}
    return ans,{'sup_K2':out(K2),'sup_inv_D':out(inv),'sup_R_modo':out(I(rr)),'sup_Im_R_modo':out(I(ri)),'x_max':'5.99e-15'}
def report(rows,key):
    return {n:[out(sum(r[key][i] for (p,f),r in rows.items() if n=='ambos' or n==p)) for i in (0,1)] + [out(sum(sum(r[key]) for (p,f),r in rows.items() if n=='ambos' or n==p))] for n in ('original','adelantada','ambos')}
def main():
    ap=argparse.ArgumentParser();ap.add_argument('repo',type=Path);ap.add_argument('tsv',type=Path);ns=ap.parse_args()
    mp.mp.dps=142;iv.dps=125
    rr=rows(ns.tsv)
    base=ns.repo/'checkpoints/Reserva/proyector_origen_real_20261208'
    term=base/'extremo_weyl_20261208/TERMINAL.json'
    modefile=base/'tercer_modo_fisico_20261210/RESULTADO.json'
    from banda import faces
    mo=json.loads(modefile.read_text());e=faces(ns.repo,mo);mp.mp.dps=142;iv.dps=125
    tail,guard=edge(rr,json.loads(term.read_text()),mo,e)
    def table(t):return {f'{p}/{field}':{k:list(map(out,v)) for k,v in r.items()} for (p,field),r in t.items()}
    a=report(rr,'orientaciones')
    assert Decimal(a['ambos'][2])<=Decimal('1.365e-14')
    print(json.dumps(dict(interior=table(rr),interior_totales=a,exterior_terminal_parcial=table(tail),exterior_terminal_totales=report(tail,'orientaciones'),controles_terminal=guard,sha256_terminal=sha(term),sha256_modo=sha(modefile),exterior_completo_certificado=False,cargo_nuevo_linea_3=0),sort_keys=True,indent=2))
if __name__=='__main__':main()
