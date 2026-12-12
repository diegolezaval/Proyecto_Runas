"""Diagnóstico reproducible de escala de las uniones, no cota del resolvente."""
import json,math as m,sys
h=.001;N=4194304;u=.02
theta=lambda mass,p:2*m.asin(.0005*m.hypot(mass,80*m.sin(p/2)))
def dtheta(mass,p,q):
    # Evitar cancelación en cos(p+q)-cos(p) y en theta(p+q)-theta(p).
    a,b=theta(mass,p),theta(mass,p+q)
    return 2*m.asin((h*h*1600*m.sin(p+q/2)*m.sin(q/2))/m.sin((a+b)/2))
rows=[]
for mass in (1,100):
    for edge,p in [('masa',u),('alto',m.pi-u)]:
        r=.004*m.sin(p)
        rt=min(dtheta(mass,p,r),-dtheta(mass,p,-r))
        step=2*m.pi/N
        rows.append(dict(masa=mass,extremo=edge,p=p,radio_p=r,radio_theta_real=rt,
              paso_uniforme=step,cociente_semi_paso_radio=step/(2*rt)))
length=lambda p:m.log(m.tan(p/2))
est=m.ceil((length(m.pi-.0001)-length(.0001))/.0012)
with open(sys.argv[1],'w') as o:
    json.dump(dict(filas=rows,N=N,paneles_orientativos_con_p_geometrico=est,
                   paso_log_tan_p_sobre_2=.0012,cota_fisica=False),o,indent=2);o.write('\n')
