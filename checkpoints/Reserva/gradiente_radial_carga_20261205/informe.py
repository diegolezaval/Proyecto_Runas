"""Render a compact Spanish report from the completed acquisition and gate."""
from pathlib import Path
import sys,json
r=json.loads(Path(sys.argv[1]).read_text()); c=json.loads(Path(sys.argv[2]).read_text())
a=r['cribado'];d=r['base']; v=r['verificacion']
def sign(x):return format(x,'+.8e')
def num(x):return format(x,'.8e')
def mx(x):return max(abs(z) for row in x for z in row)
def line(name,i):
    return '| '+name+' | '+' | '.join([sign(d['D'][i]),num(a['aumento_relajado'][i]),num(a['techo'][i]),num(a['margen'][i])])+' |'
if a['cerrar']:
    verdict='**Cerrado: el techo lineal no justifica una prueba a amplitud finita.**'
    prediction='No se seleccionó una forma admisible común: ni siquiera se necesita resolver esa optimización cuando el techo individual, deliberadamente relajado, falla. No hubo una nueva evolución con una forma de carga modificada.'
else:
    j=a['conjunto']
    verdict=('**Cerrado: los techos separados pasan, pero ninguna forma suave común alcanza el objetivo.**' if a['cerrar_despues_conjunto'] else '**Los techos separados pasan.**')
    z=j['solo_r60']; n=j['con_nucleo']
    prediction=f"""Con la suavidad y el límite del 5 % restablecidos, el mejor perfil conjunto en r60 llega a {100*z['fraction']:.6g} % como mínimo entre los canales y la salida propia; el techo dual con margen es **{100*z['techo_dual_con_margen']:.6g} %**. El óptimo lineal da D60 = {sign(z['D'][2])} E / {sign(z['D'][3])} Q, y mantiene la salida propia por encima de ambos mínimos (Yc = {sign(z['Y'][2])} E / {sign(z['Y'][3])} Q). En ese perfil, D40 = {sign(z['D'][0])} E / {sign(z['D'][1])} Q y el cambio de corona inferido por balance es {sign(z['corona'][0])} E / {sign(z['corona'][1])} Q. Si adicionalmente se exige que el diferencial que sale del núcleo alcance los mínimos por sí mismo, la fracción conjunta baja a {100*n['fraction']:.6g} %. El soporte de la cota dual corrige el residuo en los coeficientes usando el límite del 5 %. No se interpreta el perfil óptimo subumbral como propuesta de ensayo. No se ejecutó ninguna forma nueva.""" 
s=c['adquisicion']['total']
print(f"""# Paso 3 · gradiente radial completo del pulso de carga

[Prerregistro](PRERREGISTRO.md) · [Resultado estructurado](RESULTADO.json) · [Recibo](RECIBO.json)

{verdict} Se estudia la envolvente incidente real alrededor de 0,010 en el soporte original; la lectura lenta en χ queda fija.

| Observable | Nominal cargada−gemela | Mejora máxima relajada | Techo afín | Margen numérico |
|---|---:|---:|---:|---:|
{line('E en r=40',0)}
{line('Q en r=40',1)}
{line('E en r=60',2)}
{line('Q en r=60',3)}

En r=60, **incluyendo** el margen numérico, los techos representan **{100*a['r60_fraccion'][0]:.4g} %** y **{100*a['r60_fraccion'][1]:.4g} %** de sus mínimos. Se calculó un techo diferente para cada observable y se relajó incluso la suavidad del prerregistro. No se está atribuyendo a una misma forma la suma de los dos óptimos.

La salida propia nominal de la cargada en r=60 es {sign(d['Yc'][2])} E / {sign(d['Yc'][3])} Q. En el diferencial nominal, la corona cambia {sign(d['corona'][0])} E / {sign(d['corona'][1])} Q; el flujo diferencial por r40 es {sign(d['D'][0])} E / {sign(d['D'][1])} Q. El máximo cierre de D40−D60 con el cambio de inventario de la corona es {max(d['cierre_corona']):.3e}. Este cierre verifica la contabilidad, no el error de propagación ni el origen de una descarga nueva.

## Cotejo y método

- Cargada encendida y apagada: 241 observaciones originales por rama de flujos, inventarios y trabajo reproducidas exactamente. Empalmes de carga y espera a τ240, 260, 280 y 300 idénticos a sus estados R512 guardados. Cada bloque reconstituido verifica los seis arreglos en el punto siguiente. Se conservan los controles on/off publicados de la gemela histórica, que no depende de la forma de carga. Se descuenta el trabajo firmado de cada rama en E, nunca en Q.
- Se resta el adjunto on−off en τ300 y se propaga el saldo una sola vez por la espera y la carga. Máxima diferencia de las dos sensibilidades previas en el empalme: {mx([[z-y for z,y in zip(p,q)] for p,q in zip(v['d_r_tau300'],v['publicada'])]):.3e}. Al retroceder hasta el pulso: {mx(v['residuo']):.3e}, comparando las direcciones continuas de la publicación. La representación centrada de la pendiente de una forma tabulada difiere a lo sumo en {mx(v['error_derivada_centrada']):.3e} sobre esas dos direcciones.
- El adjunto en vacío conserva los tres observables: E={r['presupuesto'][0]:.15g}, Q={r['presupuesto'][1]:.15g}, llegada={r['presupuesto'][2]:.15g}. Máximo desacuerdo del jacobiano publicado: {mx(v['error_jacobiano']):.3e}. Los ajustes compensatorios (log-amplitud, log-frecuencia, centro) también cierran: {mx(v['error_ajustes']):.3e} máximo. La proyección se hace en todo el soporte FV, no solo en las direcciones x² y x³.

{prediction} Se trata de un techo de primer orden, no un límite de la respuesta no lineal, de otras familias de pulsos ni una validación con 3U. La receptora, el piloto y la automatización siguen en pausa.

## Coste y reproducción

Adquisición: **{s/60:.2f} min** con un solo trabajador. Las fases medidas (incluidas relecturas de los bloques) constan en el recibo. Postprocesado desde copia limpia: **{c['copia_limpia_segundos']:.2f} s**, con resultado y gradiente byte a byte; no se repitió la adquisición. Los campos y checkpoints crudos quedan locales. El recibo fija las huellas de los covectores y los productos.

`computar.py RAIZ_REPO FUENTES_FORMA DATOS_EXPLORACION DATOS_FORMA DATOS_ESPACIAL ADQUISICION` documenta la adquisición única; `analizar.py ADQUISICION/COVECTORES.npz SALIDA` reproduce el cribado sin nuevas evoluciones.
""")
