"""Postprocess archived covectors; no integration. Output is deterministic."""
import sys,json,math,hashlib
from pathlib import Path
import numpy as np
inp,out=map(Path,sys.argv[1:3])
out.mkdir(exist_ok=False)
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
x=np.load(inp,allow_pickle=False)
r=x['r'];u=r-120.;xi=u/24.;m2=float(x['m2']);h=.025
nu=3.2;k=np.sqrt(nu*nu-m2);B=np.cos(np.pi*u/48)**4
Bp=-np.pi/12*np.sin(np.pi*u/48)*np.cos(np.pi*u/48)**3
phase=.010*np.exp(1j*k*u)/r
def channels(q,v):
    dq=phase*B
    dv=phase*(1j*nu*B+(k/nu)*Bp)
    df=phase*(k/nu)*B
    def pair(a,p):return a[:,0,:]*p.real+a[:,1,:]*p.imag
    return pair(q,dq)+pair(v,dv),pair(v,df)
def derivative_transpose(z):
    z=z/h
    o=np.zeros_like(z)
    o[:,2:]+=z[:,1:-1]*.5;o[:,:-2]-=z[:,1:-1]*.5
    o[:,0]-=z[:,0];o[:,1]+=z[:,0]
    o[:,-1]+=z[:,-1];o[:,-2]-=z[:,-1]
    return o
a,b=channels(x['ca'],x['cv']);c,d=channels(x['va'],x['vv'])
f=np.array([xi**2,xi**3]);fp=np.array([2*xi/24,3*xi**2/24])
Hvac=x['contract_vac'][:,:3]
Hdon=x['contract_donor'][:,:3]
analytic_v=c@f.T+d@fp.T
analytic_d=a@f.T+b@fp.T
Pv=-np.linalg.solve(Hvac,analytic_v)
Yd=analytic_d+Hdon@Pv
residual=Yd-x['tangent']
assert np.max(abs(Pv-x['refbase'][:3]))<2e-7
assert np.max(abs(Yd-x['tangent']))<5e-12
assert np.max(abs(analytic_v-x['refjac'][:,3:]))<2e-8
assert np.max(abs(analytic_d-x['contract_donor'][:,3:]))<5e-12
V=c+derivative_transpose(d)
G=a+derivative_transpose(b)
# As stated, nuisance corrections are fully determined by the incident gates.
P=-np.linalg.solve(Hvac,V)
g=G+Hdon@P
incident_res=np.max(abs(V+Hvac@P),axis=1)
assert max(incident_res)<5e-14
def signed(on,off):
    F=(on-off)[:,6:10].copy()
    F[:,::2]-=(on-off)[:,10,None]
    stock=(on-off)[:,2:6].copy()
    stock-=stock[0].copy()
    return F,stock
def avg(q):return np.trapezoid(q[200:241],axis=0)/40.
Y,C=signed(x['on'],x['off']);Yg,Cg=signed(x['gem_on'],x['gem_off'])
D=Y-Yg; stock=C-Cg;y=avg(Y);nom=avg(D)
corona=avg(stock[:,2:]-stock[:,:2])
budget=.05
upper=nom+budget*np.array([math.fsum(abs(q)) for q in g])
margin=np.maximum(1e-10,10*np.maximum(abs(residual).max(axis=1),abs(x['punto300']-x['tangent']).max(axis=1)))
minimum=np.array([1.66414371e-6,1.84762579e-6])
sub=upper[2:]+margin[2:]<minimum
joint=None
if not np.any(sub):
    # Common linear shape with the registered point and slope constraints.
    from scipy.optimize import linprog
    from scipy.sparse import csr_matrix,diags,hstack,vstack
    n=len(r)
    delta=diags([-1.,1.],[0,1],shape=(n-1,n),format='csr')
    mono=csr_matrix((n-1,1))
    # Optimize the minimum fraction of the gate simultaneously for total
    # loaded and differential signals, requiring nuclear contribution at
    # least at the gate. Check also unconstrained origin for interpretation.
    S=np.tile(minimum,2)
    seeds=[(g[2:],nom[2:],y[2:]),(g[:2],nom[:2],y[:2])]
    for incl in (False,True):
        gains=np.vstack([np.vstack([gx,gx])/S[:,None] for gx,_,_ in seeds[:1+incl]])
        base=np.concatenate([np.r_[dx,yx]/S for _,dx,yx in seeds[:1+incl]])
        M=vstack([hstack([delta,mono]),hstack([-delta,mono]),
                   csr_matrix(np.c_[-gains,np.ones(len(base))])])
        ub=np.r_[np.full(2*(n-1),.15/24*h),base]
        fit=linprog(np.r_[np.zeros(n),-1.],A_ub=M,b_ub=ub,bounds=[(-.05,.05)]*n+[(None,None)],method='highs')
        assert fit.success,fit.message
        xx=fit.x[:-1]
        assert np.max(np.abs(xx))<=.05+1e-10
        assert np.max(np.abs(np.diff(xx)))<=.15/24*h+1e-10
        # Dual certificate independent of optimizer success claims. Force
        # nonnegativity and normalize t coefficients; bound any residual in
        # the x coefficients exactly by the support function of the box.
        mul=np.maximum(0.,-np.asarray(fit.ineqlin.marginals))
        norm=math.fsum(mul[2*(n-1):])
        assert norm>0.
        mul/=norm
        mismatch=np.asarray(M[:,:n].T@mul).ravel()
        dual=math.fsum(mul*ub)+.05*math.fsum(abs(mismatch))
        dual_err=1e-10+float(np.max(margin/np.tile(minimum,2)))
        assert dual+dual_err>=fit.x[-1]
        item=dict(fraction=float(fit.x[-1]),techo_dual=float(dual),margen_dual=dual_err,
            techo_dual_con_margen=float(dual+dual_err),D=(nom+g@xx).tolist(),Y=(y+g@xx).tolist(),
            corona=(corona+(g[:2]-g[2:])@xx).tolist(),presupuesto=(V@xx+Hvac@(P@xx)).tolist())
        if joint is None:joint={}
        joint['con_nucleo' if incl else 'solo_r60']=item
        if incl and fit.x[-1]>=1.:
            np.savetxt(out/'CANDIDATA_LINEAL.csv',np.c_[r,xx],delimiter=',',header='r,f',comments='',fmt='%.17g')
            item['ajustes']=(P@xx).tolist()
np.savetxt(out/'GRADIENTE.csv',np.c_[r,g.T,P.T],delimiter=',',
    header='r,g_D_E40,g_D_Q40,g_D_E60,g_D_Q60,d_logamplitud,d_logfrecuencia,d_centro',comments='',fmt='%.17g')
def pack(**v):
    return {k:z.tolist() if isinstance(z,np.ndarray) else z for k,z in v.items()}
result=dict(
    orden=['E40','Q40','E60','Q60'], presupuesto=x['budget'].tolist(),
    reproducido_on_off=pack(on=x['err_on'],off=x['err_off']),
    verificacion=pack(jacobiano_vacio=x['contract_vac'],error_jacobiano=x['contract_vac']-x['refjac'],
       ajustes=Pv,ajustes_publicados=x['refbase'][:3],error_ajustes=Pv-x['refbase'][:3],
       d_r_tau300=x['punto300'],d_r_pulso=Yd,publicada=x['tangent'],residuo=residual,
       residuo_restricciones_espacio=incident_res,error_derivada_centrada=g@f.T-Yd),
    base=pack(D=nom,Yc=y,Yg=avg(Yg),corona=corona,por_stock=-avg(stock),
              cierre_corona=np.max(abs(stock[:,2:]-stock[:,:2]-(D[:,:2]-D[:,2:])),axis=0),
              trabajo_firmado=np.array([x['on'][-1,10],x['gem_on'][-1,10]])),
    cribado=pack(aumento_relajado=upper-nom,techo=upper,margen=margin,r60_fraccion=(upper[2:]+margin[2:])/minimum,
                 r60_techo_con_margen=upper[2:]+margin[2:],r60_minimo=minimum,r60_subumbral=sub,
                 cerrar=bool(np.any(sub)),conjunto=joint,
                 cerrar_despues_conjunto=bool(joint and joint['solo_r60']['techo_dual_con_margen']<1.)),
    sha_covectores=sha(inp),sha_gradiente=sha(out/'GRADIENTE.csv'))
(out/'RESULTADO.json').write_text(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+'\n')
print(json.dumps(result['cribado'],ensure_ascii=False),flush=True)
