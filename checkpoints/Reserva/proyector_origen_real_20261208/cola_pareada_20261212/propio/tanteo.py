from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'paquete'/'Reserva_cola_pareada_db593dbc'))
from cola import *
z=read(dest/'ESTATICO_2600000.json')
for p in ('4e-9','1e-8','2e-8','4e-8','6e-8','7.5e-8'):
 try:
  data=[prueba_d(z,k,I(p),'constante') for k in ('original','adelantada','resta')]
  print(p,[(d[5]['radio_Z'], d[5]['y_minimo_del_exterior']) for d in data])
 except AssertionError as e:
  print('falla',p,e)
