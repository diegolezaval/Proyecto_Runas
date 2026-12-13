"""Ensayo por bloques en tres bandas de PLAN: ambos pulsos, campos y signos."""
from nodos import *
from verificar import check,rad,bigger,center
from acelerar import partition
from time import perf_counter
import statistics
class Reloj(Prueba):
    def node(self,p,grad=18):
        self.time=dict(exterior_y_espacio=0,prefijo=0);t=perf_counter()
        ans=super().node(p,grad)
        self.time['todo']=perf_counter()-t
        return ans
    def green(self,*args):
        t=perf_counter();row=super().green(*args);self.time['exterior_y_espacio']+=perf_counter()-t
        return row
    def hist(self,*args):
        t=perf_counter();row=super().hist(*args);self.time['prefijo']+=perf_counter()-t
        return row
def sample(p,left,right,j,ref,new):
    ar=ref.node(p);bl=new.node(p)
    comparisons=0;results={}
    for fld in ar['caras']:
        for thing in ('L','R','d'):
            x=[cx(q[thing]) for q in ar['caras'][fld]]
            z=[cx(q[thing]) for q in bl['caras'][fld]]
            for tag,a,b in [(labs[0],x[0],z[0]),(labs[1],x[1],z[1]),('Delta',x[1]-x[0],z[1]-z[0])]:
                check(a,b);comparisons+=1
                results[f'{fld}/{tag}/{thing}']=dict(centros=snap(abs(center(a)-center(b))),
                        radio_bloques=snap(rad(b)),radio_referencia=snap(rad(a)))
    return dict(p=box(p,34),p0=box(left),p1=box(right),punto=j,comparaciones=comparisons,
        detalle=results,radios_espaciales=dict(referencia=ar['control']['radio_espacial'],bloques=bl['control']['radio_espacial']),
        _cost=dict(referencia=ref.time.copy(),bloques=new.time.copy()))
def main():
    repo,raw,out=map(Path,sys.argv[1:4])
    x=partition(); k=len(x)//2
    pairs=dict(masa=(x[0],x[1]),centro=(x[k-1],x[k]),alto=(x[-2],x[-1]))
    seen={};cost={}
    with tempfile.TemporaryDirectory() as a,tempfile.TemporaryDirectory() as b:
        ref=Reloj(repo,raw,a)
        bl=Reloj(repo,raw,b,archivo='bloques.c')
        for tag,(l,r) in pairs.items():
            seen[tag]=[sample(t,l,r,j,ref,bl) for j,t in enumerate((l,(l+r)/2,r))]
            cost[tag]=[z.pop('_cost') for z in seen[tag]]
            print(tag,[(z['radios_espaciales'],c['referencia']['todo'],c['bloques']['todo'])
                       for z,c in zip(seen[tag],cost[tag])],flush=True)
    save(out/'BLOQUES_CONTROL.json',dict(sitios=seen,comparaciones=sum(t['comparaciones'] for rows in seen.values() for t in rows),
      truncamiento_exterior_sin_cambio=True,alcance='Nueve sitios; no uniforme sobre los paneles.',cargo_nuevo_linea_3=0))
    save(out/'BLOQUES_TIEMPO.json',dict(filas=cost,plan_nodos=351693,
         extrapolacion_solo_ilustrativa={col:351693*statistics.median(z[col]['todo'] for v in cost.values() for z in v)/3600 for col in ('referencia','bloques')}))
if __name__=='__main__':main()
