"""Coeficientes para el cruce firmado con espectro separado. No da la norma desconocida."""
from puente import *
def main(repo,dest):
    assert __debug__
    sys.path.insert(0,str(repo/C))
    from auditar import th
    mp.mp.dps=125;iv.dps=105
    ref=read(repo/C/'RESULTADO.json')['interior']
    grid=['0.0001','0.001','0.01','0.1','0.5','1','2','3','pi']
    def cot(x):return iv.cos(x)/iv.sin(x)
    result={}
    for f,m in [('Phi',1),('chi',100)]:
        t=lambda k: th(iv.pi if k=='pi' else I(k),m)
        B=t('5e-5');W=t('2.5e-5')-B
        # Positive angular gap, equal for the reflected arc. The opposite arc is farther.
        assert lo(W)>0 and hi(2*t('0'))<lo(iv.pi)
        rows=[]
        for a,b in zip(grid,grid[1:]):
            x,y=B-t(a),B-t(b)
            assert lo(x)>0 and lo(y-x)>0
            G=cot(x/2)-cot(y/2)
            assert lo(G)>0
            # Same integral, evaluated without subtracting close cotangents.
            alt=iv.sin((y-x)/2)/(iv.sin(x/2)*iv.sin(y/2))
            assert lo(G)<=hi(alt) and lo(alt)<=hi(G)
            factor=I(min(1,hi(iv.sqrt(2*W*G)/iv.pi)))
            coef={p:[out(I(c)*factor) for c in ref[p+'/'+f]['coef_temporal']] for p in ('original','adelantada')}
            rows.append(dict(k=[a,b],multiplicador_cota=out(factor),coef_L_V_L_U=coef))
        result[f]=dict(ancho_angular_I=out(W),tramos=rows,coef_integral_L1_ponderada={p:[out(2*iv.sqrt(I('.001')*W/iv.pi)*I(c)) for c in ref[p+'/'+f]['coef_temporal']] for p in ('original','adelantada')})
    save(dest/'SEPARACION.json',dict(factores=result,normas_exteriores_medidas=False,cierre_exterior=False,usa_norma_de_todo_el_reloj=True))
if __name__=='__main__':main(*[Path(x).resolve() for x in sys.argv[1:]])
