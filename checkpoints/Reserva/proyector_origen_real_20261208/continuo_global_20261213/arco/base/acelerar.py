"""Malla alternativa de elipses largas. Conserva el prefijo y modula solo la representación."""
from cotas import *
from discos import error
def alternative():
    b=I('4.04')/6;b1=I('.72')
    m=(b+b1/16)/(I('1.74')*3)
    d=(b+2*b1/16)/(I('1.74')*9)
    slope=I('1.14')*(1+d/((1-2*m)*I('.1')))
    small(m,'.138');small(slope,2)
    # Para p >= .5, si c_j cruza 0 hay a lo sumo una transición de signo.
    small(iv.cos(I('.5'))+I(1)/14,'.95')
    small(1/(14*iv.sqrt(I(1)-I('.95')**2)),'.24')
    small(iv.sqrt(2)*iv.exp(I('.24')),'2.07')
    small(iv.sqrt(2)*iv.exp(iv.atan2(iv.sqrt(27),I(13))),'2.07')
    r=I('.002');v=I('.018')
    # c=max(16,ceil(3/s)), r_c*(c+1) <= 0.058.
    low=I(48)+I('1.04')*(iv.exp(I('2.172'))+iv.exp(I('1.086')))
    low=r*low+(3*v+2*r)*I('1.04')*iv.exp(I('.724'))
    high=(3*v+2*r)*5
    norm=I('2.04')*I(max(hi(low),hi(high)))+I('1.001')*2*v/(1-m)**2
    small(norm,'.66')
    sg=I(36)/(1-norm)
    ratio=1/(1-2*m)
    z=iv.exp(2*(3*v+2*r))
    inv=1/(1-2*m)*(1-m)
    amplitude=sg*inv**2*z+z*ratio/(2*I('.98'))
    # cota de A en G_ij=A F+_i F+_j + C F-_min F+_max.
    small(amplitude,190)
    small(amplitude/(1-m)**2+5,300)
    small(sg*ratio*z,300)
    small((1/(1-m))*iv.exp(r)/(1-I('1.003')*v),'1.3')
    # Suma del observador desde d+1, d=max(2479,c). Incluye ambas hojas.
    small(amplitude*I('1.3')/(1-m)+3*I('1.3')/(2*I('.98')*(1-m)),300)
    small(10*300*iv.exp(I('.058')),4000)
    coeff=I('.674')/2240**2
    loss=iv.exp(I('.004')*320)
    scale=iv.exp(coeff*160*161/2*loss)
    dev=I('1.006')*160*coeff*loss*scale/(2-scale)
    y0=dev+I('.000417')*I('1.005')
    small(y0,'.00051')
    deriv=I('1.003')+y0/(I('.004')-r)
    small(2*I('1.004')*deriv,'3.2')
    small(1/(1/I('.505')-I('3.2')*v),'.53')
    # e^{r d} con d=max(c,2479), más j<=63000, y prefijo con |n|<=984000.
    small(I(984000)*I('.043'),66000)
    small(3*2*(130000*2*4000*10+I('1e5'))*I('.53')/iv.pi,'1e15')
    return dict(m=snap(m),pendiente=snap(slope),contraccion_G=snap(norm),amplitud_A=snap(amplitude),
                collar=snap(y0),crecimiento_tras_modular=66000)
def partition():
    # Un listado de extremos matemáticos sucesivos, con simetría respecto a pi/2.
    t=[I('1e-4')]
    for b in (I('.019988'),I('.020012'),I('.12')):
        a=t[-1]
        n=int(mp.ceil(hi(iv.ln(b/a)/iv.ln(I('1.18')))))
        t+=[a*iv.exp(iv.ln(b/a)*j/n) for j in range(1,n)]+[b]
    s=t[-1]
    x=t+[s+(iv.pi-2*s)*j/144 for j in range(1,144)]+[iv.pi-r for r in t[::-1]]
    return x
def plan():
    x=partition()
    panels=[];nodes=1
    worst=[I(0),I(0)]
    for l,r in zip(x,x[1:]):
        H=(r-l)/2
        s=I(min(lo(iv.sin(l)),lo(iv.sin(r))))
        big(s,'9.99e-5');big(H,'5e-6')
        R=I('.999')*I(min(lo(I('.002')),lo(I('.018')*s)))
        b=R/H
        rho=b+iv.sqrt(1+b*b)
        # semieje menor R. La elipse entera está en el tubo cerrado de radio R.
        big(rho,'1.1')
        peak=I('1e15')*iv.exp(66000*R)/s**2
        # 1e-74 de error en la altura. Verificar a posteriori el resto y su derivada.
        d=int(mp.ceil(hi(iv.ln(4*peak*I('1e74')/(rho-1))/iv.ln(rho))))
        u,v=error(peak,rho,d)
        a=H*I('1.6')*s/130
        dif=v/a+600000*u
        small(u,'1.1e-74');small(dif,'1e-54')
        for k,Q in enumerate([u,dif]):worst[k]=I(max(hi(worst[k]),hi(Q)))
        # Lobatto, se comparte la evaluación del extremo real.
        nodes+=d
        panels.append(dict(p0=box(l,21),p1=box(r,21),grado=d,rho_min=snap(rho,19,False)))
    effect=I('1e11')*I('1e30')*sum(worst)
    small(effect,'1e-12')
    return dict(paneles=panels,cantidad=len(panels),nodos=nodes,grado_maximo=max(z['grado'] for z in panels),
        altura=snap(worst[0]),derivada_angular=snap(worst[1]),error_ideal_E_Q_M=snap(effect),
        solo_plan=True,incluye_errores_nodales=False)
def main():
    q=alternative()
    result=plan()
    print(q,{k:v for k,v in result.items() if k!='paneles'})
    save(Path(sys.argv[1])/'PLAN.json',dict(constantes=q,**result))
if __name__=='__main__':main()
