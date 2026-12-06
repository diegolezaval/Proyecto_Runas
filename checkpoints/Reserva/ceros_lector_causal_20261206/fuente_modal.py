"""Adjoint of the unilateral continuation, and the known nonlinear half-kick at tau900."""
from pathlib import Path
import sys,json
import numpy as np
from scipy.linalg import solve_banded
from adquirir import ensayo
def pairs(s):
    return [float(s.real),float(s.imag)]
def run(d,p):
    ensayo.RADIUS=1024;g=ensayo.Grid(.025)
    out={}
    for name in ('original','adelantada'):
        with np.load(d/f'{name}_s900.npz') as v:q=v['q'][:,1:-1]
        ph=q[0]+1j*q[1];z=q[2];rho=abs(ph)**2
        t=g.theta
        force={'Phi':-(2*t[2]*rho+t[3]*z+.5*t[4]*z*z)*ph,'chi':-(t[3]+t[4]*z)*rho}
        u={}
        for field,rows in p['pulso'][name].items():
            ans=[]
            for j in range(0,len(rows['polos']),2):
                b=rows['polos'][j];s=float(b['s']);K2=float(b['k2'])
                arr=np.zeros((3,g.n));arr[1]=g.lo+g.hi+s
                arr[0,1:]=-g.lo[1:];arr[2,:-1]=-g.hi[:-1]
                rhs=np.zeros(g.n);rhs[g.port-1]=-K2;rhs[g.port]=1.
                x=solve_banded((1,1),arr,rhs,check_finite=False)
                chk=arr[1]*x-rhs;chk[:-1]+=arr[0,1:]*x[1:];chk[1:]+=arr[2,:-1]*x[:-1]
                f=force[field]
                seeds=[.5*np.sum(x[:g.port]*f[:g.port]),.5*np.sum(x[g.port:]*f[g.port:])]
                K=complex(*b['amplificador'])
                known=complex(*b['numerador_historia'])+complex(*b['numerador_libre_R1024'])+sum(seeds)
                ans.append(dict(numerador_900_interior=pairs(seeds[0]),numerador_900_exterior=pairs(seeds[1]),
                    numerador_historia_libre_semipatada=pairs(known),modo_historia_libre_semipatada=pairs(K*known),
                    norma_FV_dual_exterior=float(np.sqrt(np.sum(x[g.port:]**2/g.w[g.port:]))),
                    norma_FV_dual_interior=float(np.sqrt(np.sum(x[:g.port]**2/g.w[:g.port]))),
                    multiplicador_para_q_ghost_mas_q_ultima=float(.5*g.hi[-1]*x[-1]),residuo_Linf=float(np.max(abs(chk)))))
            u[field]=ans
        out[name]=u
    return out
if __name__=='__main__':
    print(json.dumps(run(Path(sys.argv[1]),json.loads(Path(sys.argv[2]).read_text())),indent=2,sort_keys=True,allow_nan=False))
