#!/usr/bin/env python3
"""Scalable companion to run_reasoner.py: RDFS type propagation (domains,
ranges, sub-properties, sub-classes of CRM 7.1.3 + LRMoo 1.1.1 + EMCM) over a
data graph, reporting individuals that fall into the two classes the CRM scope
note of E2 declares disjoint (E2 and E77), with the properties responsible."""
import os, sys, json, collections as C
from rdflib import Graph, RDF, RDFS, URIRef, Namespace, Literal, BNode
import owlrl
EV=os.path.abspath(os.path.join(os.path.dirname(__file__),'..')); ROOT=os.path.abspath(os.path.join(EV,'..'))
os.makedirs(os.path.join(EV,'reasoner'),exist_ok=True)
CRM=Namespace('http://www.cidoc-crm.org/cidoc-crm/')
T=Graph()
for f in ['CIDOC_CRM_v7.1.3.rdfs','CIDOC_CRM_v7.1.3_PC.rdfs','LRMoo_v1.1.1.rdf']: T.parse(os.path.join(sys.argv[1],f),format='xml')
T.parse(os.path.join(ROOT,'ontology','emcm.ttl')); owlrl.DeductiveClosure(owlrl.RDFS_Semantics).expand(T)
sup=lambda c:{c}|set(T.objects(c,RDFS.subClassOf))
dom=C.defaultdict(set); rng=C.defaultdict(set)
for p in set(T.subjects(RDF.type,RDF.Property)):
    for q in {p}|set(T.objects(p,RDFS.subPropertyOf)):
        for d in T.objects(q,RDFS.domain): dom[p]|=sup(d)
        for r in T.objects(q,RDFS.range): rng[p]|=sup(r)
PAIRS=[(CRM.E2_Temporal_Entity,CRM.E77_Persistent_Item)]
D=Graph()
for f in sys.argv[2:]: D.parse(f)
types=C.defaultdict(set); why=C.defaultdict(lambda:C.defaultdict(set))
for s,p,o in D:
    if p==RDF.type:
        for c in sup(o): types[s].add(c); why[s][c].add('rdf:type '+o.split('/')[-1])
        continue
    for c in dom.get(p,()): types[s].add(c); why[s][c].add('domain of '+p.split('/')[-1])
    if not isinstance(o,Literal):
        for c in rng.get(p,()): types[o].add(c); why[o][c].add('range of '+p.split('/')[-1])
out=C.Counter(); ex={}
for x,ts in types.items():
    for a,b in PAIRS:
        if a in ts and b in ts:
            key='%s ⊥ %s: [%s] vs [%s]'%(a.split('/')[-1],b.split('/')[-1],'; '.join(sorted(why[x][a]))[:140],'; '.join(sorted(why[x][b]))[:140])
            out[key]+=1; ex.setdefault(key,str(x))
res=[(k,v,ex[k]) for k,v in out.most_common()]
for k,v,e in res: print(v,k,'\n   e.g.',e)
tag=os.path.basename(sys.argv[2]).replace('.ttl','')
json.dump(res,open(os.path.join(EV,'reasoner','type_clash_%s.json'%tag),'w'),ensure_ascii=False,indent=1)
print('individuals typed:',len(types))
