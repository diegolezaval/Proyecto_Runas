"""Cotas de variación espectral del cruce físico del tercer modo con su complemento."""
from pathlib import Path
import hashlib,json,sys,math
import numpy as np
from propio import ROOT,dt,rat,I,load,gaps,spectral,up,dn,hi
from mpmath import iv
from fractions import Fraction as R
C=4*iv.pi*3600*40
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def norms(arr):
    # All contributions are nonnegative; bound sequential binary64
    # rounding (including mass products) with (N+32)u << 1e-9.
    assert arr.dtype==np.float64 and np.isfinite(arr).all() and arr.shape[1]<100000
    j=np.arange(arr.shape[1],dtype=np.float64)
    w=(3*j*j+3*j+1)/192000
    sq=np.sum(w*arr*arr,axis=1)
    # Allows subnormal loss separately, and expands the sqrt.
    return [I(math.nextafter(float(math.sqrt(z*(1+1e-9)+1e-290)),math.inf)) for z in sq]
def amplitudes(bounds,f):
    if f=='Phi':return iv.sqrt(bounds[0]**2+bounds[1]**2),iv.sqrt(bounds[3]**2+bounds[4]**2)
    return bounds[2],bounds[5]
def control_pair():
    def mul(a,b):return (a[0]*b[0]-a[1]*b[1],a[0]*b[1]+a[1]*b[0])
    def dotC(a,b):return mul((a[0],-a[1]),b)
    def add(a,b):return tuple(x+y for x,y in zip(a,b))
    def scale(a,s):return tuple(x*s for x in a)
    def sub(a,b):return add(a,scale(b,-1))
    def seq(c,s,a,b,n):
        p=(R(1),R(0));z=(c,s if n>=0 else -s)
        for j in range(abs(n)):p=mul(p,z)
        return add(mul(a,p),mul(b,(p[0],-p[1])))
    c1,c2=R(3,5),R(5,13)
    mu1,mu2=2*(1-c1)/dt**2,2*(1-c2)/dt**2
    C2=(mu2-mu1)/2  # e=(1,1), f=(1,-1), unit masses, omit 4pi.
    assert C2*(-2)==(mu1-mu2)
    def u(n):return seq(c1,R(4,5),(R(2,7),R(1,4)),(R(1,9),R(-3,8)),n)
    def v(n):return seq(c2,R(12,13),(R(1,6),R(1,5)),(R(-1,3),R(1,8)),n)
    left=lambda n:add(u(n),v(n))
    right=lambda n:sub(u(n),v(n))
    def E(l,r,n):
        vel=scale(add(sub(l(n+1),l(n-1)),sub(r(n+1),r(n-1))),1/(2*dt))
        return C2*dotC(vel,sub(r(n),l(n)))[0]
    def Charge(l,r,n):return 2*C2*dotC(l(n),r(n))[1]
    def mixed(E,n):return E(left,right,n)-E(u,u,n)-E(v,lambda n:scale(v(n),-1),n)
    def energy(n):
        B=-C2*(dotC(u(n),v(n+1))[0]+dotC(v(n),u(n+1))[0])
        K=dotC(sub(u(n+1),u(n)),sub(v(n+1),v(n)))[0]/dt**2
        K+=(mu1+mu2)*(dotC(u(n+1),v(n))[0]+dotC(u(n),v(n+1))[0])/4
        return B+2*K
    def charge(n):return 2*(dotC(u(n),v(n+1))[1]-dotC(u(n+1),v(n))[1])/dt
    for n in range(-5,13):
        assert dt*mixed(E,n)==energy(n)-energy(n-1)
        assert dt*mixed(Charge,n)==charge(n)-charge(n-1)
    return 36

def main(repo,raw):
    d=load(repo,'RESULTADO.json'); gs=gaps(d)
    p=repo/ROOT/'borde_superior_flujo_20261208/RESULTADO.json'
    assert sha(p)=='6e03d7ccf02d9366f7e5f69fcf070e6ca538249f07a057702723b231fb040ac8'
    ledger=json.loads(p.read_text())
    rec=json.loads((raw/'HUELLAS.json').read_text())
    result={}; combined=[[I(0) for i in range(3)] for j in range(2)]
    for name in ['original','adelantada']:
        path=raw/name/'tau600.npz'; assert sha(path)==rec['sha256_miembros'][name+'/tau600.npz']
        with np.load(path,allow_pickle=False) as z:
            assert int(z['tau'])==600
            inp=[]
            for k in ['q','v']:
                arr=z[k]
                assert hashlib.sha256(arr.tobytes()).hexdigest()==rec['ramas'][name]['sha256_campos_retoma'][k]
                inp.extend(arr[:,1:])
        nv=norms(np.array(inp))
        rows={}
        old=ledger['espectro_fisico_alto_antes_del_lector'][name]['por_grado_q_y_v_PhiRe_PhiIm_chi']['24']
        high=[I(math.nextafter(x,math.inf))*rat('16/15')**24 for x in old]
        for f,m,g,i in [('Phi',1,I(1),0),('chi',100,I('.5'),2)]:
            box=list(map(I,d['pulsos'][name]['proyecciones_firmadas_q_v']))
            qR,vR=box[i],box[i+3]
            qI,vI=(box[1],box[4]) if i==0 else (I(0),I(0))
            sn=spectral(d['delta_lambda'],m)[1]
            freq=sn/rat(dt)
            al=[abs(iv.mpc((qR+s*vI/freq)/2,(qI-s*vR/freq)/2)) for s in (-1,1)]
            A=sum(al)
            lowgap=rat(dt)**2*I('400')/(2*sn)
            out={}; eupper=[]
            for k,(NS,M,lower,gap) in enumerate([(nv,6000,0,lowgap),(high,6595,6000,I(gs[f]))]):
                nq,nv2=amplitudes(NS,f)
                d0,d1=map(I,d['caras_fisicas_por_unidad_de_proyeccion'])
                mass=lambda j:rat(f'{3*j*j+3*j+1}/192000')
                obs=(abs(d0)/iv.sqrt(mass(2399))+abs(d1)/iv.sqrt(mass(2400)))
                low=I(m*m+lower); sup=I(m*m+M)
                wmin=iv.sqrt(low*(1-rat(dt)**2*low/4))
                U=nq+nv2/wmin
                w3=iv.sqrt(I(m*m+6400)+I(d['delta_lambda']))
                V=iv.sqrt(sup)
                xi=(I(m*m+6400)+I(d['delta_lambda'])+sup)/2
                # P_E=B_cross+2 gamma K_S. S observer norm <=4 pi.
                energy=g*A*U*(C*obs+8*iv.pi*(w3*V+xi))
                # P_Q=2 J_S, with J written using forward differences.
                charge=8*iv.pi*A*U*(w3+V) if f=='Phi' else I(0)
                # The inverse forward difference, then range between two
                # endpoints. Both interpolation splines are convex.
                bounded=2*rat(dt)*energy/gap
                for ix,mv in enumerate((energy,charge,bounded)):combined[k][ix]+=mv
                out['lambda_menor_6000' if k==0 else 'lambda_mayor_igual_6000']=dict(
                   cota_TV_primitiva_E=up(energy),cota_TV_primitiva_Q=up(charge),
                   resto_primer_momento_sin_bordes=up(bounded),cuerda_inferior=dn(gap),norma_combinada_q_v=up(U))
            rows[f]=dict(amplitud_escalar_tercer_modo=up(A),bandas=out)
        result[name]=dict(normas_FV_q_v_retoma=list(map(up,nv)),bandas_por_campo=rows)
    E,Q,Z=[sum(combined[k][i] for k in (0,1)) for i in (0,1,2)]
    return dict(controles_racionales_cruce=control_pair(),pulsos=result,corte_espectral='6000',cota_conjunta_E_sin_peso=up(2*E),
        cota_conjunta_Q_sin_peso=up(2*Q),cota_conjunta_resto_Etau_sin_bordes=up(Z),
        coef_conjunto_cota_extremos_E=up(E),
        incluye_sector_fisico_terminal_sin_lector=True,cargo_nuevo=0,
        fuente_futura_incluida=False,lector_auxiliar_incluido=False,
        primer_momento_completo_uniforme_acreditado=False)
if __name__=='__main__':
    assert not sys.flags.optimize
    print(json.dumps(main(*map(Path,sys.argv[1:3])),indent=2,sort_keys=True))
