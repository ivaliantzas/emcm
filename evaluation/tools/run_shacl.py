#!/usr/bin/env python3
"""Validate the worked example and the negative test file
against shapes.ttl with pySHACL (no inference). Vocabularies and HFI are
added to the data graph so that skos:inScheme constraints can be checked."""
import glob, json, os, sys, time, collections as C
from rdflib import Graph, Namespace
from pyshacl import validate
SH=Namespace('http://www.w3.org/ns/shacl#')
EV=os.path.abspath(os.path.join(os.path.dirname(__file__),'..')); ROOT=os.path.abspath(os.path.join(EV,'..'))
M=os.path.join(ROOT,'ontology')
VOC=sorted(glob.glob(os.path.join(M,'vocab','*.ttl')))+[os.path.join(EV,'ref','hfi.ttl')]
SETS={'example':[os.path.join(M,'emcm-example.ttl')],'negative':[os.path.join(EV,'tests','negative.ttl')]}
shapes=Graph().parse(os.path.join(EV,'shapes.ttl'))
out={}
for name in (sys.argv[1:] or list(SETS)):
    g=Graph()
    for f in VOC+SETS[name]: g.parse(f)
    t=time.time(); conforms,rep,_=validate(g,shacl_graph=shapes,inference='none',advanced=True,allow_warnings=True)
    by=C.Counter(); ex={}
    for r in rep.objects(None,SH.result):
        src=rep.value(r,SH.sourceShape); path=rep.value(r,SH.resultPath); msg=rep.value(r,SH.resultMessage)
        comp=str(rep.value(r,SH.sourceConstraintComponent)).split('#')[-1]
        key='%s | %s'%(str(path).split('/')[-1] if path else '-',comp)
        # name the node shape owning a property shape
        owner=shapes.value(None,SH.property,src) or src
        key=str(owner).split('/')[-1]+' | '+key; by[key]+=1
        ex.setdefault(key,(str(rep.value(r,SH.focusNode)),str(rep.value(r,SH.value)),str(msg)[:160] if msg else ''))
    out[name]={'conforms':conforms,'results':sum(by.values()),'sec':round(time.time()-t,1),
               'by_constraint':[(k,v,ex[k]) for k,v in by.most_common()]}
    print(name,conforms,sum(by.values()),'%.0fs'%(time.time()-t))
    for k,v in by.most_common(): print('   %6d  %s'%(v,k))
p=os.path.join(EV,'shacl_report.json'); old=json.load(open(p)) if os.path.exists(p) else {}
old.update(out); json.dump(old,open(p,'w'),ensure_ascii=False,indent=1)
