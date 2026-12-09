import json,sys
from pathlib import Path
import mpmath as mp
from mpmath import iv
from larga import I,lo,hi
mp.mp.dps=115;iv.dps=100
def up(v):return mp.nstr(hi(v)*(1+mp.mpf('1e-12')),18)

def exterior():
    rows={}
    k=I('5e-7'); j=32000001
    for sig in [-1,1]:
        def lv(t):return iv.sqrt(1-t*t/3+t**4/9)
        z=iv.mpc(iv.cos(k),sig*iv.sin(k)); t=1/I(j)
        l=lv(t);n=lv(1/I(j+1));ck=iv.cos(k)
        b=2*ck*(n-1)-n*t*t/(3+3*t+t*t);c=1-n/l
        b2=-(1+ck)/3;b3=(1+2*ck)/3;c3=-I(1)/3
        alpha=(1+ck)/iv.mpc(0,6*sig*iv.sin(k))
        beta=((2*ck-b2)*alpha-b3-c3/z)/iv.mpc(0,4*sig*iv.sin(k))
        h=lambda x:1+alpha/x+beta/x**2
        R=z*h(j+1)+h(j-1)/z-(2*ck+b)*h(j)-c*h(j-1)/z
        v=k*k*j**4*abs(R)
        assert lo(v)>mp.mpf('1.481481476851884') and hi(v)<mp.mpf('1.481481476851886')
        rows[str(sig)]=[mp.nstr(lo(v)-mp.mpf('1e-48'),50),mp.nstr(hi(v)+mp.mpf('1e-48'),50)]
    # Strip the spatial phases before applying Cauchy, then restore at real k.
    t=I('1e-6')/16; k=I('1e-6'); a=I('.445'); b=I('.398')
    h0=1+a/(16-k)+b/(16-k)**2
    dh=a/(16*(16-k))+b*(32+k)/(16**2*(16-k)**2)
    assert hi(h0)<mp.mpf('1.030') and hi(dh)<mp.mpf('.002')
    det=2*I('.749999')*I('.970')**2-2*I('1.000001')*I('1.030')*I('.002')
    assert lo(det)>mp.mpf('1.40')
    rr=I('1.000001')*(2*a*k/(1-t)+2*(3+2*t)*b/(1-t)**2)+(2*I('1.030')*k**2+I('1.000001')*a*k+((2+I('1e-6'))/3+t*I('1.000001'))*b)+I('1.000001')*(I('1.030')*k**2+(a*k/(1-t)+t*b/(1-t)**2)/3)
    assert hi(rr)<mp.mpf('2.654')
    W=I('4.25'); s0=W/(3*16**3);s1=4*s0+W/16**2;s2=36*s0+9*W/16**2+4*W/16
    M=1/(1-s0)
    v1=M**2*s1;v2=M**2*s2+2*M**3*s1**2
    G=I('.035')
    j2=(1+G)*v2+8*G*v1+36*G*M
    assert hi(G*M+s0*M)<mp.mpf('.044') and hi((1+G)*v1+4*G*M)<1
    assert hi(v2)<mp.mpf('1.226') and hi(j2)<mp.mpf('2.54')
    # Constants used on the already proved real transfers; each rounded up.
    Y2=I('2.2')**2*(I('.1')+2*I('1.561')*I('.01')+I('3.121')+I('1.561')**2)
    i1=I('7.62')*I('.0037')/I('.0016')+I('1.02')
    i2=28*I('.0037')/I('.0016')+2*I('7.62')*I('1.02')*I('.0037')/I('.0016')+I('1.02')
    J1=I('1.954')**2*(19+I('5.13'))
    J2=I('1.954')**2*(105+2*I('5.13')*19+62+I('5.13')**2)
    assert hi(Y2)<28 and hi(i1)<19 and hi(i2)<105 and hi(J1)<93 and hi(J2)<1483
    A2=I(1483)+32*93+272+2*109+2
    assert hi(A2)<5000
    AB2=((1+2*I('.044'))*5000+4*110+6)/(1-2*I('.044'))
    assert hi(AB2)<7000
    m2=I('.04')*14000+2*12*132
    assert hi(m2)<3800
    return {'R_control_ambas_hojas':rows,'R_coeficiente_Disco':up(rr),'det_inferior_estricto_1_40':True,
        'sumas_Volterra':[up(v) for v in (s0,s1,s2)],'D2_c_base_corregida':up(v2),'D2_c_base_plana':up(j2),
        'cota_cociente_D2_m':up(m2),'D2_m_menor_3800_ambas_hojas':True,
        'transferencias_Y2_i1_i2_J1_J2_A2_AB2':[up(v) for v in (Y2,i1,i2,J1,J2,A2,AB2)]}
if __name__=='__main__':
    Path(sys.argv[1]).write_text(json.dumps(exterior(),sort_keys=True,indent=2)+'\n')
