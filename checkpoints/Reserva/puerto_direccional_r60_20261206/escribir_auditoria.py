import sys,json,hashlib
from pathlib import Path
p=Path(sys.argv[1]); r=json.loads((p/'RESULTADOS.json').read_text()); f=lambda x:hashlib.sha256(Path(x).read_bytes()).hexdigest()
def v(x):return " / ".join(f"{m:+.6e}" for m in x[:3])
base=r['referencial']['0']; nxt=r['referencial']['1']; c=r['comparacion_homogenea']
K=r['control_finito']; w=K['verdad']['incluye_fuente_exterior_propagante']
control=K['resultados']['(640000, 0)']['i']
ph=base['velocidades_misma_rejilla']['adelantada_0']['Phi']; ch=base['velocidades_misma_rejilla']['adelantada_0']['chi']
sub=[c[k]['adelantada_menos_referencia'] for k in ('(640000, 0)','(640000, 1)','(672000, 0)')]
span=[max(a[i] for a in sub)-min(a[i] for a in sub) for i in range(3)]
tab='\n'.join('| '+s+' | '+v(c[k]['adelantada_menos_referencia'])+' |' for k,s in [
 ('(640000, 0)','N=640000, ancho'),('(640000, 1)','N=640000, solo collar estrecho'),
 ('(672000, 0)','N=672000, solo rejilla'),('(624000, 0)','N=624000, sin relleno posterior')] if k in c)
cyc="" if '(624000, 0)' not in c else """Al quitar el relleno posterior (N=624000, mismo reloj y collar ancho), reaparecen el contraste energético cercano a 1,71×10⁻⁸ y el centroide fuera de la tolerancia nominal. La coincidencia de reloj no elimina esa diferencia, y el relleno no puede elegirse como buena representación física sólo porque produzca estimaciones más próximas."""
report=f"""# Auditoría del lector direccional de Reserva · τ ≤ 240

**Resultado: indeterminado para las preparaciones físicas. Se cierra esta vía de medición.** No hay nuevas evoluciones M2 ni recalibraciones. El reloj con prefijo nulo no explica la antigua dispersión. Los contrastes con relleno posterior concuerdan mejor, pero el lector completo falla el control finito de entrada conocida. [Método](METODO_RELOJ.md) · [Resultado y recibo](RECIBO_RELOJ.json)

## Referencia, relojes y rejillas

A N=640000 y collar ancho, anteponer ceros desde τ=−384 cambia el estimando de la referencia con retorno en **{v(base['efecto_reloj_en_referencia_misma_rejilla_y_collar'])}** (E / Q / centroide). Sin retorno el cambio es {v(nxt['efecto_reloj_en_referencia_misma_rejilla_y_collar'])}. Cambiar únicamente la rejilla de 256000 a 640000 en el reloj original, con retorno, da {v(base['efecto_rejilla_en_referencia_reloj_original'])}. No se cambia ni se vuelve a integrar el pulso.

Contraste firmado, adelantada menos referencia, con retorno, desde τ=−384 hasta 240. Todas las filas usan el mismo reloj y la misma rejilla/collar en los dos miembros:

| Ajuste | E / Q / centroide |
|---|---|
{tab}

Entre las tres filas con relleno posterior, la dispersión es {v(span)}. {cyc}
Los nueve contrastes anteriores por ventana y estimando se mantienen sin reemplazarlos (SHA-256 del contraste archivado en el recibo). Para el ajuste ancho N=640000 se obtuvo un contraste E/Q/centroide sin retorno de {v(c['(640000, 0)']['sin_retorno'])}; al reponer el retorno, su efecto diferencial (adelantada menos referencia) es {v(c['(640000, 0)']['diferencia_de_reponer'])}. Se combinan sin contar dos veces el retorno. Aquí se reporta el centroide de cada rama después de dividir por su propia energía; no se confunde con el primer momento.

## Control finito y velocidades

En la lectura fabricada se conoce un retorno de −0,338 E y, en τ=60…240, entrada **{w['firmado'][0]:.6e} E, {w['firmado'][1]:.6e} Q** y centroide **{w['centroide']:.7f}**, incluyendo coherentemente la fuerza Φ exterior propagante. La fuerza sola aporta 2,00×10⁻⁹ E antes de sus cruces; χ tiene respuesta forzada no propagante. La banda Φ incidente empieza en ω={K['verdad']['Phi_banda_entrada'][0]:.9f}. Se conservan valores no nulos en ambos extremos. Los sesgos del lector completo, sin sustituir por un estimando de onda libre, son:

| Collar en N=640000 | Sesgo E / Q / centroide |
|---|---|
| Ancho | {v(control['sesgo_firmado_frente_a_verdad'][:2]+[control['error_centroide']])} |
| Estrecho | {v(K['resultados']['(640000, 1)']['i']['sesgo_firmado_frente_a_verdad'][:2]+[K['resultados']['(640000, 1)']['i']['error_centroide']])} |

En el control ancho, la velocidad Φ reconstruida difiere de la nativa en hasta 6,93×10⁻⁴ en las sondas reservadas (el máximo ocurre en el extremo final) y 6,44×10⁻⁴ en las caras de r60. En la adelantada real, con retorno y el mismo lector, el máximo en las sondas reservadas es **{ph['v_max_reservadas']:.3e}** para Φ y **{ch['v_max_reservadas']:.3e}** para χ. En el borde final los máximos en el conjunto de sondas cotejadas son {ph['v_borde_velocidad_reconstruida'][1]:.3e} y {ch['v_borde_velocidad_reconstruida'][1]:.3e}. La velocidad nativa Φ obtenida con el stencil centrado y el vecino exacto de fuera del corte concuerda allí a {ph['v_borde_velocidad_centrada_nativa'][1]:.2e} en la adelantada y a 2,51×10⁻¹⁵ en el control. Esto distingue un problema de reconstrucción de un desacuerdo en cómo se guardó la velocidad. El residuo de flujo físico reconstruido tiene L¹ ≈2,1×10⁻⁵ E/Q en el ajuste ancho N=640000; no mide qué parte del residuo es entrante.

La falla del control finito no se cuantifica como error de las trazas reales: tiene extremos y mezcla conocidos, no es la misma trayectoria. Sí impide trasladar a éstas una garantía bajo **2×10⁻⁸ E/Q y 2×10⁻⁵ de centroide**. La dispersión entre configuraciones del lector no reemplaza esa garantía.

## Siguiente frente, no ejecutado

En vez de añadir relleno o variar otra vez el collar, probar una separación **causal en tiempo nativo** con el operador FV–Verlet: reconstruir el canal incidente con el núcleo discreto retardado y la historia de fuerzas del lado exterior, sin periodicidad ni ajuste por bins. Primero, exigir que recupere esta entrada finita con retorno y fuerza exterior, incluidos extremos y primer momento. Después, para trasladar la cota a las preparaciones, cerrar el resto de fuerza fuera del dominio observado y la reflexión de las terminaciones de forma independiente, y comparar con otra colocación de las sondas. Esto ataca el fallo verificado, en lugar de repetir la misma lectura. No se ha verificado aún que los archivos cubran toda esa historia exterior. No se cambia de frente con esta entrega.

Sin acreditar el prefijo, no se prueban las guardas de borde de la extensión, la cola posterior a τ600 y su primer momento, ni el efecto en lectura hasta τ540. No se abrieron retención ni donantes; piloto y automatización en pausa. Las trazas, tablas completas y controles detallados quedan locales.
"""
(p/'AUDITORIA_RELOJ.md').write_text(report)
receipt={
 'dictamen':'indeterminado','corte_tau':240,'trabajadores_calculo':1,'nuevas_evoluciones_M2':0,
 'orden_del_contraste':['E','Q','centroide','momento_centrado'],
 'reloj_solo_con_retorno':base['efecto_reloj_en_referencia_misma_rejilla_y_collar'],
 'reloj_solo_sin_retorno':nxt['efecto_reloj_en_referencia_misma_rejilla_y_collar'],
 'comun':{key:val['adelantada_menos_referencia'] for key,val in c.items()},
 'control_finito':{'verdad_E_Q_momento':w['firmado'],'centroide':w['centroide'],
  'sesgos':{k:{'E_Q_momento':u['i']['sesgo_firmado_frente_a_verdad'],'centroide':u['i']['error_centroide']} for k,u in K['resultados'].items()}},
 'anterior_commit':'a4e0a52d0a6ffe32ddf863a09a3c0ae4dcf6093d','anterior_nueve_contrastes_por_ventana_y_estimando_sha256':r['archivo_anterior_sha256'],
 'segundos_lecturas':r['duraciones_s'],'segundos_control_finito':K['segundos'],
 'verificacion_limpia':{'cotejo_sha256':f(p/'RESULTADOS.json'),'relectura_del_resumen_byte_a_byte':True,'segundos':float((p/'verificacion_s.txt').read_text()),'repite_lecturas_espectrales':False},
 'sha256':{k:f(k) for k in ('lector_reloj.py','control_finito.py','resumir_reloj.py','escribir_auditoria.py','reloj.sh','ciclico.sh','verificar_reloj.sh')},
 'sha256_informe':f(p/'AUDITORIA_RELOJ.md')}
if all((p/f'original_ciclico_{b}.json').exists() for b in (0,1)):
 receipt['segundos_solo_ciclico_referencia']=[json.loads((p/f'original_ciclico_{b}.json').read_text())['segundos'] for b in (0,1)]
(p/'RECIBO_RELOJ.json').write_text(json.dumps(receipt,indent=2,sort_keys=True,ensure_ascii=False)+'\n')
