#!/usr/bin/env python3
"""Submit emcm.ttl (as RDF/XML) to the OOPS! REST service and save the raw
response plus a per-pitfall summary (oops/oops_response.rdf, oops/oops_summary.json)."""
import os, sys, json, requests
from rdflib import Graph, Namespace, RDF
EV=os.path.abspath(os.path.join(os.path.dirname(__file__),'..')); ROOT=os.path.abspath(os.path.join(EV,'..'))
os.makedirs(os.path.join(EV,'oops'),exist_ok=True)
src=sys.argv[1] if len(sys.argv)>1 else os.path.join(ROOT,'ontology','emcm.ttl'); tag=sys.argv[2] if len(sys.argv)>2 else 'current'
xml=Graph().parse(src).serialize(format='xml')
body=('<?xml version="1.0" encoding="UTF-8"?><OOPSRequest><OntologyURI></OntologyURI>'
      '<OntologyContent><![CDATA['+xml+']]></OntologyContent><Pitfalls></Pitfalls>'
      '<OutputFormat>RDF/XML</OutputFormat></OOPSRequest>')
r=requests.post('https://oops.linkeddata.es/rest',data=body.encode('utf-8'),headers={'Content-Type':'application/xml'},timeout=170)
r.raise_for_status()
open(os.path.join(EV,'oops','oops_response_%s.rdf'%tag),'wb').write(r.content)
O=Namespace('http://oops.linkeddata.es/def#'); g=Graph().parse(data=r.content,format='xml')
out=[]
for p in g.subjects(RDF.type,O.pitfall):
    d={str(k).split('#')[-1]:[str(v) for v in g.objects(p,k)] for k in set(g.predicates(p,None))}
    out.append({'code':d.get('hasCode',[''])[0],'name':d.get('hasName',[''])[0],'importance':d.get('hasImportanceLevel',[''])[0],
                'cases':int(d.get('hasNumberAffectedElements',['0'])[0] or 0),'affects':sorted(d.get('hasAffectedElement',[]))[:40]})
for kind in ('warning','suggestion'):
    for p in g.subjects(RDF.type,O[kind]):
        out.append({'code':kind,'name':str(g.value(p,O.hasName)),'importance':kind,'affects':sorted(str(x) for x in g.objects(p,O.hasAffectedElement))[:40]})
out.sort(key=lambda x:({'Critical':0,'Important':1,'Minor':2}.get(x['importance'],3),x['code']))
json.dump(out,open(os.path.join(EV,'oops','oops_summary_%s.json'%tag),'w'),ensure_ascii=False,indent=1)
for x in out: print(x['importance'],x['code'],x['name'],x.get('cases'),'|',' '.join(a.split('/')[-1] for a in x['affects'][:12]))
