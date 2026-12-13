"""Auditoría breve con la biblioteca estándar. No invoca M2 ni el resolvente."""
import sys,hashlib,json
from pathlib import Path
from decimal import Decimal as D,getcontext
getcontext().prec=75
T=Path(__file__).resolve().parents[1]
E=T/'evidencia'
R=Path(sys.argv[1]).resolve()
B=R/'checkpoints/Reserva/proyector_origen_real_20261208'
read=lambda p:json.loads(p.read_text(),parse_float=D)
def verify(name,root):
    matched=0
    for line in (T/name).read_text().splitlines():
        f,path=line.split('  ',1)
        p=root/path
        assert p.resolve().is_relative_to(root.resolve())
        assert hashlib.sha256(p.read_bytes()).hexdigest()==f,path
        matched+=1
    print(name,matched)
def main():
    if not __debug__:raise RuntimeError('Ejecutar con las aserciones activas')
    for file,folder in [('HUELLAS.sha256',T),('EVIDENCIA.sha256',E),('BASE.sha256',R)]:verify(file,folder)
    tags=['original','adelantada']
    rep=read(E/'REPLICA.json');ref=read(B/'separacion_ligado_real/correccion_fuerza/FUERZAS.json')
    n=0
    for tag in tags:
        assert rep[tag]['pasos']==300000 and rep['trabajadores']==1
        for cut in ('600','700','800','900'):
            for x in ('q','v'):
                v='sha256_'+x
                assert rep[tag]['cortes'][cut][v]==ref[tag]['retomas'][cut][v]
                n+=1
    assert n==16
    pre=read(E/'PREFIJO.json')['datos'];par=read(B/'PAR_RESULTADO.json')['abierto']
    join=[]
    for tag in tags:
        for order in ('18','21'):
            p=pre[tag][order];a,b=p['muestras']
            for f,g,h in zip(a,b,p['ultimo_trapecio']):
                assert abs((f+g)/2000-h)<D('1e-29')
        join.append([x+y for x,y in zip(par[tag]['21']['900-0.001'][:3],pre[tag]['21']['ultimo_trapecio'])])
    book=read(E/'BALANCE.json')
    for k in (1,2):
        d=read(E/('CUENTA_%d.json'%k))
        assert d['B_retirada'] and d['inicio']==900000
        fields=d['datos']
        for f,z in fields.items():
            for i in range(3):
                for j in range(3):
                    a=z['conjunto'][i][j]
                    total=sum(z[name][i][j] for name in ['base','incremento_con_base','base_con_incremento','propio_incremento'])
                    assert abs(total-a)<D('1e-15')
                    assert abs(a-z['final_128'][i][j]-z['directo_128'][i][j])<D('1e-13')
                    assert abs(z['conjunto'][i][1]-z['conjunto'][i][0]-z['conjunto'][i][2])<D('1e-15')
                    if f=='suma':
                        assert abs(a-sum(fields[x]['conjunto'][i][j] for x in ['Phi','chi']))<D('1e-15')
        s=fields['suma']['conjunto']
        print('malla',k,'ΔM',s[2][2])
    norm=[]
    for j,tag in enumerate(tags):
        e,q,m=[join[j][i]+s[i][j] for i in range(3)]
        norm.append((e,q,m,m/e))
    row=book['escenarios']['conjunto']['contraste']
    for a,b,key in zip(norm[0],norm[1],['E','Q','M','centroide']):
        assert abs(b-a-D(row[key]))<D('1e-50')
        print('Δ'+key,'%.10e'%float(b-a))
    h=read(E/'SENSIBILIDAD.json')['datos']['suma']
    assert h['base']==s
    assert abs(h['base'][2][2]+h['propio_incremento'][2][2]+h['interferencia'][2][2]-h['conjunto'][2][2])<D('1e-15')
    assert read(E/'VENTANA.json')['control']['pruebas_racionales']==96
    z=read(E/'CORTES.json')
    assert sorted(z['tabla'])==['600','700','800','900']
    for k in ('libre','con_frontera'):
        for j in ('0','4'):
            vec=[t[k]['M'][j] for t in z['tabla'].values()]
            assert abs(max(vec)-min(vec)-z['amplitud_entre_cortes'][k][j])<D('1e-20')
    box=read(E/'UMBRAL.json')
    ctrl=read(E/'CONTRASTE.json')
    for j in ('0','4'):
        lo,hi=map(D,box['envolvente_M'][j]['resta'])
        for grid in ('1','2'):
            val=ctrl['mallas'][grid]['umbral'][j]['240'][2]
            assert lo<=val<=hi,(j,grid,val)
    assert book['cargo_nuevo_linea_3']==0 and book['estado'].startswith('Indeterminado')
    print('16 huellas, unión, cuentas, dos mallas, divisores de centroides y controles de masa conformes.')
    print('Esta comprobación no acredita la fuerza posterior ni decide el vacío.')
if __name__=='__main__':main()
