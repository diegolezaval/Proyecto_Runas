"""Cruce de d de masa con la velocidad de TODO el perfil de chi. Ver MASA.md."""
import json,sys
from pathlib import Path
import mpmath as mp
mp.mp.dps=120
iv=mp.iv;iv.dps=95;I=iv.mpf
def read(p):return json.loads(p.read_text())
def lower(x):return mp.mpf(x.a)
def upper(x):return mp.mpf(x.b)
def below(x,y):
    assert upper(x)<lower(I(y)),(x,y)
def box(v):
    # Margen decimal para los números de salida. Los datos internos son intervalos.
    e=mp.mpf('1e-42')*max(abs(upper(v)),abs(lower(v)),mp.mpf('1e-60'))
    a=mp.nstr(lower(v)-e,48);b=mp.nstr(upper(v)+e,48)
    assert upper(I(a))<=lower(v) and lower(I(b))>=upper(v)
    return [a,b]
def plusminus(d):return I([-1,1])*d
def comp(b):return iv.mpc(I(b[0]),I(b[1]))
def conj(v):return iv.mpc(v.real,-v.imag)
def overlap(x,y):
    assert max(lower(x),lower(y))<=min(upper(x),upper(y))
def main():
    base=Path(sys.argv[1])/'checkpoints/Reserva/proyector_origen_real_20261208'
    rows=read(base/'cola_pareada_20261212/paquete/Reserva_cola_pareada_db593dbc/evidencia/COLA.json')['rampas']
    rho=I(read(base/'residuos_abiertos_20261208/RESULTADO.json')['intervalos']['inferior']['rho'])+plusminus(I('1e-64'))
    h=I('.001');w0=100*iv.sqrt(1-I('.0025'));beta=I('.8')/w0
    C=4*iv.pi*60**2*40;gamma=I('.5')
    a=1-rho;d=beta*a*a/rho
    below(d,'3.1e-26');below(I('3e-26'),d)
    L=I('1.28e-19');U=I('1e-10');Y=I('1e-6');N=900000
    q0=1-I('.005')/3
    t=iv.sqrt(L/d)
    jr=L/(L+d)-iv.ln(1+L/d)/2
    ji=iv.atan2(t,I(1))-t/(1+t*t)
    J=iv.mpc(jr,ji)
    # f' y la derivada de la parte imaginaria se integran con valor absoluto por separado.
    Jabs=iv.ln(1+L/d)/2+iv.pi/2
    s=I(2)*L**I('1.5')/3
    # Constantes de MASA.md. Cada error está normalizado antes de pagar A, Z y el prefactor.
    # K0 incluye el prefijo restado, los dos signos fuente y el factor de interpolación normalizado.
    e0=1000*L+20*(N+10)*iv.sqrt(Y)*s
    e1=(I('1e9')*L+10*(L/U)**I('1.5')
        +40*(N*N+200)*iv.sqrt(Y)*s+64000*e0)
    below(e0,'1.3e-16');below(e1,'5e-10')
    scale=4*C*gamma*h*h*w0*q0/rho
    def fit(r):
        z=comp(r['Z']);A=comp(r['A']);ez=I(r['radio_Z'])+I('1e-10')
        below(L,I(r['y_minimo_del_exterior']));below(abs(z)+ez,'.61');below(abs(A),'1.1e-6')
        return z,A,ez
    def result(P,err,loss):
        z=scale*iv.pi*(P*J).real
        eZ=scale*iv.pi*Jabs*err
        em=scale*loss*e1
        v=z+plusminus(eZ+em)
        return v,dict(principal=box(z),radio_salto=box(eZ),radio_nucleo=box(em),M=box(v),
                      E_magnitud_maxima=box(scale*loss*e0/h),Q='0')
    checked=[];ranges={}
    for r in rows:
        if r['q']!=32:continue
        b=r['versiones']['constante'];cases={};cols=[]
        for tag in ['original','adelantada']:
            z,A,ez=fit(b['pulsos'][tag]['salto'])
            ez=ez+I('1e-10')
            loss=(abs(z)+ez)*abs(A);cols.append((z,A,ez,loss))
            v,cases[tag]=result(conj(z)*A,ez*abs(A),loss)
            ranges.setdefault(tag,[]).append(v)
        z0,A0,e0r,l0=cols[0];z1,A1,e1r,l1=cols[1]
        zd,Ad,ed=fit(b['salto_de_la_diferencia'])
        below(abs(zd-(z1-z0)),'1e-18')   # Intervalos decimales exportados a 20 cifras.
        overlap(Ad.real,(A1-A0).real);overlap(Ad.imag,(A1-A0).imag)
        P=conj(zd)*A1+conj(z0)*Ad
        prev=comp(b['diferencia']['coef_cruce'])
        overlap(P.real,prev.real);overlap(P.imag,prev.imag)
        v,cases['adelantada-original']=result(P,ed*abs(A1)+e0r*abs(Ad),l0+l1)
        ranges.setdefault('adelantada-original',[]).append(v)
        below(I('0'),v)
        checked.append(dict(M_estatico=r['M'],cotas=cases))
    assert len(checked)==2
    for w in ranges.values():overlap(*w)
    hull={k:box(I([min(map(lower,x)),max(map(upper,x))])) for k,x in ranges.items()}
    out=dict(alcance='Sólo −2 d de masa por la velocidad del perfil completo de χ. No se suma al cálculo global. Sin la parte de primitiva.',
         desde_N=N,L=box(L),d=box(d),J_real=box(jr),J_imag=box(ji),error_normalizado_E=box(e0),error_normalizado_M=box(e1),
         metodo='Límite ordinario al infinito. Insumos de salto, radio y diferencia de la rama constante de COLA.json.',
         envolvente_M=hull,radios_estaticos=checked)
    print(hull)
    Path(sys.argv[2]).write_text(json.dumps(out,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
