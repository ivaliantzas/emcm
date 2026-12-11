#!/usr/bin/env python3
"""Run the EMCM competency questions (cq/*.rq) with Oxigraph on
the worked example, together with
the ontology, the EMCM SKOS concept schemes and HFI. Writes cq_results.json."""
import glob, json, sys, time, os
import pyoxigraph as ox
EV=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))
ROOT=os.path.abspath(os.path.join(EV,'..'))
M=os.path.join(ROOT,'ontology'); HFI=os.path.join(EV,'ref','hfi.ttl')
BASE=[os.path.join(M,'emcm.ttl')]+sorted(glob.glob(os.path.join(M,'vocab','*.ttl')))+[HFI]
SETS={'example':[os.path.join(M,'emcm-example.ttl')]}
def load(name):
    s=ox.Store()
    for f in BASE+SETS[name]: s.bulk_load(path=f,format=ox.RdfFormat.TURTLE)
    return s
def val(t):
    return None if t is None else t.value
res={}
for name in (sys.argv[1:] or list(SETS)):
    t=time.time(); s=load(name); res[name]={'quads':len(s),'load_sec':round(time.time()-t,1)}
    for q in sorted(glob.glob(os.path.join(EV,'cq','*.rq'))):
        t=time.time(); r=s.query(open(q).read()); vs=[v.value for v in r.variables]
        rows=[[val(sol[v]) for v in vs] for sol in r]; dt=time.time()-t
        res[name][os.path.basename(q)]={'vars':vs,'rows':len(rows),'sec':round(dt,2),'all':rows if len(rows)<=60 else None,'sample':rows[:15]}
        print(name,os.path.basename(q),len(rows),'%.2fs'%dt,flush=True)
out=os.path.join(EV,'cq_results.json')
old=json.load(open(out)) if os.path.exists(out) else {}
old.update(res); json.dump(old,open(out,'w'),ensure_ascii=False,indent=1)
