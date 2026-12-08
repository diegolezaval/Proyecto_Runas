"""Partial physical mixed-mode certificate; keep the ordinary endpoint."""
import json
import sys
from fractions import Fraction as Q
import mpmath as mp
from mpmath import iv
from larga import I,hi,lo,mag
from pathlib import Path
mp.mp.dps=85;iv.dps=78
def f(x):return mp.nstr(hi(x)*(1+mp.mpf("1e-8")),13)
def proof_gram():
 b=iv.sqrt(I(5)/12);u=iv.ln(2)
 E=iv.exp(-2*u); a0=(1-E)/2
 z=(1-E*iv.mpc(iv.cos(2*b*u),-iv.sin(2*b*u)))/iv.mpc(2,2*b)
 c=(a0+z.real)/2;s=(a0-z.real)/2;h=z.imag/2
 J=[c+h/b+s/(4*b*b),h/b+s/(2*b*b),s/(b*b)]
 G=[I(2)/3,I('.5'),I(1)]
 A,Bv,Cv=[x-I('.013')*y for x,y in zip(J,G)]
 dec=A*Cv-Bv*Bv
 assert lo(A)>0 and lo(dec)>0
 return [f(v) for v in J],mp.nstr(lo(dec),12)
def geometric():
 # Four arbitrary, non-cycle cuts; exact continuation kernel with endpoint.
 add=lambda a,b:(a[0]+b[0],a[1]+b[1])
 sub=lambda a,b:(a[0]-b[0],a[1]-b[1])
 mul=lambda a,b:(a[0]*b[0]-a[1]*b[1],a[0]*b[1]+a[1]*b[0])
 sc=lambda a,s:(a[0]*s,a[1]*s)
 inv=lambda a:(a[0]/(a[0]**2+a[1]**2),-a[1]/(a[0]**2+a[1]**2))
 ps=[(Q(1),Q(0))];z=(Q(3,5),Q(4,5))
 for i in range(240):ps.append(mul(z,ps[-1]))
 ri=inv(sub(ps[0],z));r2=mul(ri,ri)
 cuts=[]
 for a,b in ((1,7),(2,14),(17,90),(33,222)):
  # n-weighted kernel in the ordinary interval [a,b], no Abel substitution.
  lhs=add(mul(sub(sc(ps[a],a),sc(ps[b+1],b+1)),ri),mul(sub(ps[a+1],ps[b+2]),r2))
  lhs=sub(lhs,sc(add(sc(ps[a],a),sc(ps[b],b)),Q(1,2)))
  rhs=(Q(0),Q(0))
  for n in range(a,b+1):rhs=add(rhs,sc(ps[n],Q(n,2) if n in [a,b] else Q(n)))
  assert lhs==rhs
  cuts.append([a,b])
 return cuts
def decision(d):
 gram,det=proof_gram()
 # All negative-energy dyadic intervals eta∈(e/2,e], η <=1e-6.
 # Bessel bound on ∑|psi(0)|² from localized p0 reference.
 m=I(64000)
 eta=I('1e-6')
 eps=I('1.000001e-12')
 Glo=I('.006') # angle gap >=0.006 eta²
 # Actual compact-source and projected-edge estimates carry with either
 # sign of e. The near-mode transfer bound includes an enlarged outer tail.
 caps={'Phi':(I('1e-7'),I('6.4e-6'),I(81)),'chi':(I('1e-11'),I('4e-6'),I(129))}
 T=I(200);C=4*iv.pi*3600*40;dt=I('.001');w=I(448);b=I('6.2e-15')
 out={}
 for n,pul in d['pulsos'].items():
  here={}
  for k,(v,factor,vel) in caps.items():
   h=max(mp.mpf(pul[k][sg]['fuente_sobre_regular_S']) for sg in ['1','-1'])
   assert all(mp.mpf(pul[k][sg]["DV_sup"]) <2*mp.mpf(pul[k][sg]["V_sup"]) for sg in ["1","-1"])
   assert h<mp.mpf('.4')*lo(v)
   # two temporal signs: per sign regular source * normalization factor.
   # sum h over all dyadic upper ends equals 2 eta; 1/sqrt(g) <= 2/(sqrt(Glo) h).
   modal_weighted=2*T*v*factor*m*(2/iv.sqrt(Glo))*(2*eta)
   modal_unweighted=2*T*v*factor*m*(I(4)/3)*eta**2
   Ap=sum(I(pul[k][sg]['d_sobre_raiz_x']) for sg in ['1','-1'])
   Bp=I('.501')*sum(I(pul[k][sg]['D_d_sobre_raiz_x']) for sg in ['1','-1'])
   # d radiation and modal X: both velocity-placement terms.
   stat=C*(2*vel+1)*(dt**2*64*(Ap+Bp)+w*dt*4*Ap*b)*modal_weighted
   # X analytic/history is also O(sqrt x). d_mode <=13.3 sqrt(g) X_mode,
   # so this part is controlled by the unweighted sum instead.
   Ana=sum(I(pul[k][sg]['X_historia_y_analitico']) for sg in ['1','-1'])/eta/iv.sqrt(Glo)
   AnaD=I('.501')*I(3)*Ana
   XA=C*(2*vel+1)*I('13.3')*(dt**2*64*(Ana+AnaD)+w*dt*4*Ana*b)*modal_unweighted
   here[k]={"masa_modal_ponderada_sobre_raiz_g":f(modal_weighted),
            "masa_modal_X":f(modal_unweighted),
            "momento_d_continuo_X_modal_cortes_arbitrarios":f(stat),
            "momento_X_comun_d_modal_cortes_arbitrarios":f(XA)}
  out[n]=here
 return {"Gram_log":[*gram],"determinante_G_en_0_013_min":det,"Bessel_por_banda_sobre_eta2":64000,
   "cortes_finito_controlado":geometric(),"eta_max_modosingular":"1e-6","pulsos":out,
   "sin_cota_uniforme":["extremo N del Weyl continuo en X con d modal","extremo cruzado B con X modal",
                       "modos fuera del paquete eta hasta 1e-6 y cruces con continuo complementario",
                       "fuerza futura e interferencia"],
   "presupuesto_cruce_completo_certificado":False}
if __name__=='__main__':
 A=json.load(open(sys.argv[1]))
 Path(sys.argv[2]).write_text(json.dumps(decision(A),indent=2,sort_keys=True)+'\n')
