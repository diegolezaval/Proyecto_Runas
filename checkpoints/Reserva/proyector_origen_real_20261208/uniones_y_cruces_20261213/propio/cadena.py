"""Prueba conjunta de la vía con Weyl, historia y sustitución Q256."""
from gmp256 import *
from historia_rapida import Momentos
from weyl_tabla import Carta
class Todo(GMP):
    fijar=Momentos.fijar
    hist=Momentos.hist
    def __init__(self,*args):
        super().__init__(*args,archivo='bloques.c')
        self.f.history_mom.argtypes=[ct.c_int,ct.c_int,ct.c_uint64,ct.c_uint64,ct.c_char_p]
        self.f.history_mom.restype=None
    def node(self,p,grad=18):
        self.puesto=p
        return super().node(p,grad)
def main():
    repo,raw,out=map(Path,sys.argv[1:4])
    tab=read(out/'CARTAS_EXTERIORES.json')
    x=partition();k=len(x)//2
    spans=dict(masa=(x[0],x[1]),centro=(x[k]-I('.0002'),x[k]),alto=(x[-2],x[-1]))
    cas={};cost={}
    with tempfile.TemporaryDirectory() as a,tempfile.TemporaryDirectory() as b:
        g=Todo(repo,raw,a);f=Reloj(repo,raw,b)
        g._faces=g.faces;g.faces=[I(0),I(0)]
        for key,(l,r) in spans.items():
            ct1=Carta.__new__(Carta);ct1.l=l;ct1.r=r;ct1.mid=(l+r)/2;ct1.H=(r-l)/2
            ct1.poly=[list(map(cx,co)) for co in tab[key]['coef']]
            ct1.rad=list(map(I,tab[key]['rad']));g.chart=ct1
            if key!='centro':g.fijar((l+r)/2,9)
            parts=[];times=[]
            for weight in ('.096','.386','.782'):
                p=l+(r-l)*I(weight)
                if key=='centro':g.fijar(p,0)
                A=g.node(p);B=f.node(p)
                z=audit(g,p,A,B)
                full=max(hi(I(t[f1]['radio_independiente'])) for t in z.values() for f1 in ('R','L','d'))
                parts.append(dict(p=box(p),radio_independiente_max=snap(I(full)),residuos=A['control'],
                    dependencias_restituidas=True))
                times.append(dict(cadena=g.time.copy(),referencia=f.time.copy()))
            cas[key]=parts;cost[key]=times
            print(key,parts,times,flush=True)
    save(out/'CADENA_CONTROL.json',dict(filas=cas,modo3_comun=True,no_certifica_todos_los_nodos=True))
    save(out/'CADENA_TIEMPO.json',cost)
if __name__=='__main__':main()
