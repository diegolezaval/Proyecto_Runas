"""Independent pointwise check at the expanded low-mass support."""
from rampa_refinada import *
import inspect,tempfile
import independiente
body=inspect.getsource(independiente.native)
body=body.replace('np.array([1.e-9,3.7e-9])','np.array([4.e-9,2.1e-8,4.7e-8,7.95e-8])')
old="rr=read(dest/'COLA.json')['rampas'][0]['versiones']['constante']['pulsos'][name]['salto']"
assert body.count(old)==1
body=body.replace(old,"rr=prueba_ampliada()(read(dest/'ESTATICO_2600000.json'),name,I('8e-8'),'constante')[-1]")
ns=vars(independiente).copy();ns['prueba_ampliada']=prueba_ampliada
exec(body,ns)
with tempfile.TemporaryDirectory() as t:
    rows=ns['native'](Path(sys.argv[3]),Path(t))
save(dest/'MASA_REFINADA.json',dict(cierre_plano_solo_contraste=True,casos=rows,cantidad=len(rows),M2=0))
