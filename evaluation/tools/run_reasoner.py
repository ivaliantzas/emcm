#!/usr/bin/env python3
"""Consistency check of EMCM with HermiT (owlready2) against CIDOC CRM 7.1.3
(+PC) and LRMoo 1.1.1. The CRM is published as RDFS only, so its classes and
properties are declared as owl:Class / owl:ObjectProperty / owl:DatatypeProperty
(literal-ranged) before reasoning. The only axiom added is the
disjointness that the scope note of E2 Temporal Entity states: E2 ⊥ E77.
Usage: run_reasoner.py REFDIR [extra.ttl ...]"""
import os, sys, glob, time, tempfile, json
from rdflib import Graph, RDF, RDFS, OWL, URIRef, Namespace
EV=os.path.abspath(os.path.join(os.path.dirname(__file__),'..')); ROOT=os.path.abspath(os.path.join(EV,'..'))
os.makedirs(os.path.join(EV,'reasoner'),exist_ok=True)
ref=sys.argv[1]; extra=sys.argv[2:]
G=Graph()
for f in ['CIDOC_CRM_v7.1.3.rdfs','CIDOC_CRM_v7.1.3_PC.rdfs','LRMoo_v1.1.1.rdf']: G.parse(os.path.join(ref,f),format='xml')
for c in set(G.subjects(RDF.type,RDFS.Class)): G.add((c,RDF.type,OWL.Class))
LIT={RDFS.Literal}|{URIRef('http://www.w3.org/2001/XMLSchema#'+x) for x in ('string','dateTime','date','decimal','integer','double','anyURI')}
for p in set(G.subjects(RDF.type,RDF.Property)):
    rng=set(G.objects(p,RDFS.range))
    if (p,RDF.type,OWL.DatatypeProperty) in G or (p,RDF.type,OWL.ObjectProperty) in G: continue
    G.add((p,RDF.type,OWL.DatatypeProperty if rng & LIT else OWL.ObjectProperty))
# disjointness stated in the CRM 7.1.3 scope note of E2 (not in its RDFS)
CRM=Namespace('http://www.cidoc-crm.org/cidoc-crm/')
G.add((CRM.E2_Temporal_Entity,OWL.disjointWith,CRM.E77_Persistent_Item))
nref=len(G)
G.parse(os.path.join(ROOT,'ontology','emcm.ttl'))
for f in extra: G.parse(f)
G.remove((None,OWL.imports,None))
tmp=os.path.join(tempfile.gettempdir(),'emcm_reasoner_input.owl'); G.serialize(tmp,format='xml')
import owlready2 as o2
o2.JAVA_MEMORY=3000
w=o2.World(); onto=w.get_ontology('file://'+tmp).load()
t=time.time(); res={'input_triples':len(G),'reference_triples':nref,'extra':[os.path.basename(x) for x in extra]}
try:
    with onto: o2.sync_reasoner_hermit(w,infer_property_values=False,debug=0)
    res['consistent']=True
    unsat=[str(c.iri) for c in w.inconsistent_classes()]
    res['unsatisfiable_classes']=unsat
except o2.OwlReadyInconsistentOntologyError as e:
    res['consistent']=False; res['error']=str(e)[:2000]
res['sec']=round(time.time()-t,1)
emcm=[c for c in w.classes() if c.iri.startswith('https://w3id.org/emcm/')]
res['emcm_classes']=len(emcm)
res['emcm_inferred_superclass_links']=sum(len([a for a in c.ancestors() if a is not c]) for c in emcm)
print(json.dumps(res,ensure_ascii=False,indent=1))
tag='_'.join(res['extra']) or 'ontology'
json.dump(res,open(os.path.join(EV,'reasoner','reasoner_%s.json'%tag.replace('.ttl','')),'w'),ensure_ascii=False,indent=1)
