"""Native and fractional cut bounds; terminal kernels of the pinned proof."""
from mpmath import iv
iv.dps=82
I=iv.mpf
dt=I('.001')
b=I('6.2e-15')
R=I(448)
C=4*iv.pi*3600*40
ch=I('1.01')

def bound(lines,a2,amplitude,g,field):
    def col(k):return sum(I(lines[s][k]) for s in ('-1','1'))
    a=col('X_salto_de_Weyl')
    ap=I('.501')*col('D_X_Weyl')+I('46.5')*a
    d=col('d_sobre_raiz_x')
    dp=I('.501')*col('D_d_sobre_raiz_x')
    r=col('X_historia_y_analitico')/(I('1e-6')*iv.sqrt(I('.006')))
    vel,gamma=(81,I(1)) if field=='Phi' else (129,I('.5'))
    V=2*vel+1
    W=C*V
    f=iv.sqrt(b)
    mg=amplitude/iv.sqrt(g)
    native_d=W*mg*(64*dt**2*(d+dp)+4*R*dt*d*b)
    native_r=W*I('13.3')*amplitude*(64*dt**2*(r+I('1.503')*r)+4*R*dt*r*b)
    a1=ap+b*a
    c0,c1,c2=ch,ch**2,2*ch**3+b*ch**2
    e0=(2*c0+c1+c2)*a+(c0+2*c1)*a1+c0*b*(2*ap+2*a)
    ob=W*gamma*I('13.3')*mg*(dt**2*(2*c1*a+2*b*a+2*e0+g*(2*a+a1)+(2*c0+g)*a2)+2*R*dt*c0*b*a)
    qr=b*(a+r*f); ql=ch*qr+d*b*f
    Q=qr+ch*ql
    qrN=2*a+ap+I('4.1')*r*f
    qlN=ch*qrN+f*(2*dp+d)
    QN=qrN+ch*qlN
    Vq=1+ch**2
    B=C*gamma*(amplitude*(2*(R+dt)*Q+2*dt*QN+2*dt*Vq*a2)
        +dt*(mg*4*ch*f*(Vq*(a+r*f)+ch*d*f)+amplitude*Q))
    # Two fractional cells and the telescoping endpoint correction to trapz.
    fac=I('2.01')
    y0=fac*qr+d*b*f
    yn=fac*(qrN+a2)+(2*dp+d)*f
    F0=C*gamma*fac*amplitude*(1/dt+vel)*y0
    Fn=C*gamma*fac*amplitude*((1/dt+vel)*yn+y0/dt)
    frac=2*dt*((R+dt)*F0+dt*Fn)+dt**2*F0/3
    return dict(d_X=native_d,X_d=native_r,Weyl=ob,primitiva=B,fraccionario=frac)
