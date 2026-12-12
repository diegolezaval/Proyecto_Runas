"""Sustracción explícita para todo n >= 900000. No se supone que sea el flujo real."""
from balance import *
P0=Z(I('-2.73098e-10'),I('3.2548e-11'))
F=2*C*gamma*h*h*iv.pi*w0
N=I(n0)
def full():
    n=1000
    euler=sum(1/I(i) for i in range(1,n+1))-iv.ln(I(n))-1/I(2*n)+1/I(12*n*n)+disk(1/I(120*n**4))
    # Valor exacto del modelo, suma discreta comparada con su integral.
    main=Z(-euler-2*iv.ln(I(2))-iv.ln(delta*N),-iv.pi/2)
    err=(3*iv.pi+2)*iv.sqrt(delta*N/iv.pi)+I(63210)*2*iv.sqrt(2*iv.pi*delta/N)+4/N
    lt(err,'5e-6')
    return main,err
def control(q,L):
    # Variación del sumando con W, centro y primer índice. Ver RESTA.md.
    v=L/(q-1)
    err=5*v+2*I(63210)*(v+L**2/((q-1)*(q-2)))+2*(L*N)**q/fac(q-1)
    lt(err,'1e-14')
    return logint(q,L),err
def ref(K,err,f):
    return -F*f*(P0*K).real+disk(F*abs(P0)*err)
def main():
    data=read(dest/'COLA.json')
    late=read(dest/'BALANCE.json')
    a,ea=full()
    out=[]
    for i,part in enumerate(late['particiones']):
        q=part['q'];L=I(part['Lambda'])
        b0,eb=control(q,L)
        fund={}
        for key,f,s in [('muestra',I(1),I(0)),('integrada',I(1)-I('.005')/3,I('.5')),('cualquier_fraccion',I(['.9975',1]),I([0,1]))]:
            alpha=I('63209.155810178025')-s
            total=ref(a-alpha/N,ea,f);partW=ref(b0,eb,f);other=ref(a-alpha/N-b0,ea+eb,f)
            fund[key]=dict(referencia_total=box(total),referencia_W=box(partW),referencia_uno_menos_W=box(other))
        cap=[]
        for group in part['por_radio']:
            row=next(g for g in data['rampas'] if g['M']==group['M'] and g['q']==q)
            d=row['versiones']['constante']['diferencia']
            pd=cx(d['coef_cruce'])
            radius=(sum(I(x) for x in d['resguardos'].values())+2*I(group['radio_M_sin_interferencia_por_pulso'])
                +F*(abs(pd-P0)*abs(b0)+abs(P0)*eb))
            env=I(fund['cualquier_fraccion']['referencia_total'])+disk(radius)
            cap.append(dict(M=group['M'],resto_W_max=bound(radius),referencia_total_mas_resto_W=box(env)))
        out.append(dict(q=q,Lambda=box(L),modelo=fund,por_radio=cap))
    save(dest/'RESTA.json',dict(coeficiente_fijo=cbox(P0),resultados=out,es_flujo_fisico=False,
         identidad='Delta M = referencia total + resto W + resto (1-W)',resto_uno_menos_W='pendiente',
         descuento_de_saldo=0))
    print(out[0])
if __name__=='__main__':main()
