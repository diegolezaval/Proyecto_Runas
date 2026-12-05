"""Cotejo final del corte de entrada: misma forma ya calibrada, sólo en vacío."""
import sys
from pathlib import Path
p=Path(__file__).resolve().parent/'medir.py'
ns={'__file__':str(p)}
exec(compile(p.read_text().split('output.mkdir(exist_ok=resuming,parents=True)')[0],str(p),'exec'),ns)
np=ns['np']; data=ns['output']; t=ns['json'].loads((data/'DIAGNOSTICO.json').read_text())
remaining=1800-t['total']
assert remaining>40 and len(t['presupuestos'])<4
ns['deadline']=ns['time'].monotonic()+remaining
g=ns['grid'](256)
q,v=map(ns['pad'],ns['packet'](g.r,np.asarray(t['parametros'])))
T=ns['blank'](g);I=np.zeros(7);L=np.zeros((0,6))
mid=np.zeros(7); tick=ns['time'].monotonic()
with ns['TemporaryDirectory']() as tmp:
    l=ns['build'](tmp)
    for k in range(105):
        if k==104:
            ns['step'](l,g,q,v,T,False,.001,k*1000,500,I,L)
            mid[:]=I
            ns['step'](l,g,q,v,T,False,.001,k*1000+500,500,I,L)
        else:ns['step'](l,g,q,v,T,False,.001,k*1000,1000,I,L)
    f=np.array([-I[2],-I[3],I[5]/I[2]])
    ref=np.asarray(t['presupuestos'][-1]['presupuesto'])
    assert np.max(abs(f-ref))<1.e-10
    ns['dump'](data/'CORTE_ENTRADA.json',dict(ventana_control=[104.5,105.],delta_flujo=(I-mid)[2:4].tolist(),
          presupuesto=f.tolist(),delta_presupuesto_repetido=(f-ref).tolist(),
          mediciones_del_diagnostico=len(t['presupuestos'])+1,segundos=ns['time'].monotonic()-tick))
