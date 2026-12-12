"""Una partida de 1-W2 de masa chi, con referencias retiradas una vez."""
from cruce import *
def main():
    out=[]
    l2=I('6e-18');l3=I('1e-13')
    # M radio estático; misma integral física con ambos radios.
    for m in (2200000,2600000):
        row=evaluate(m,l2,l3,I('1.5e-5'))
        direct=evaluate(m,I(0),l3,I('1.5e-5'))
        prev=evaluate(m,I(0),l2,I('1e-6'))
        for tag in ('cruce_integrado','residuo_integrado'):
            a=I(row[tag]);b=I(direct[tag])-I(prev[tag])
            assert lo(a)<=hi(b) and lo(b)<=hi(a)
        # El espesor del anillo es numérico; no contiene otras partidas.
        out.append(row)
    save(dest/'ANILLO_MASA_1_MENOS_W2.json',dict(filas=out,aplicar_una_vez=True,
        parte='Cruce masa de chi con el resto de chi en W3-W2, no pendientes completos',
        Lambda3='1e-13',q=32,cargo_nuevo_linea_3=0))
if __name__=='__main__':main()
