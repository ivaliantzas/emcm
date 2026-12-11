#!/usr/bin/env python3
"""Build the bilingual (English first, Greek beside) documentation site of EMCM
from a source folder that holds emcm.ttl, emcm-example.ttl and vocab/*.ttl.
The Apache rules for content negotiation are read from the file `htaccess`
next to this script. Only the current version is packaged.
Usage: python3 build_site.py <source folder> <output zip>"""
import sys,os,glob,re,shutil,zipfile,html,io,tempfile
import rdflib
from rdflib.namespace import RDF,RDFS,OWL,SKOS,DCTERMS
SRC,OUT=sys.argv[1:3]
HERE=os.path.dirname(os.path.abspath(__file__))
CSS=open(os.path.join(HERE,'site_style.css'),encoding='utf-8').read()
E=html.escape
EMCM='https://w3id.org/emcm/'
tmp=tempfile.mkdtemp(); R=os.path.join(tmp,'emcm'); os.makedirs(R+'/vocab')
shutil.copy(os.path.join(HERE,'htaccess'),R+'/.htaccess')
ont=rdflib.Graph().parse(SRC+'/emcm.ttl')
ver=str(ont.value(rdflib.URIRef(EMCM),OWL.versionIRI)).rstrip('/').split('/')[-1]
for f in ['emcm.ttl','emcm-example.ttl']: shutil.copy(SRC+'/'+f,R+'/'+f)
ont.serialize(R+'/emcm.rdf',format='xml'); ont.serialize(R+'/emcm.jsonld',format='json-ld')
snap=R+'/'+ver; os.makedirs(snap,exist_ok=True)
for f in ['emcm.ttl','emcm-example.ttl','emcm.rdf','emcm.jsonld']: shutil.copy(R+'/'+f,snap+'/'+f)
def lab(g,s,l):
    for o in g.objects(s,RDFS.label):
        if o.language==l: return str(o)
    for o in g.objects(s,SKOS.prefLabel):
        if o.language==l: return str(o)
    return ''
def txt(g,s,p,l):
    v=[str(o) for o in g.objects(s,p) if o.language==l]
    return v[0] if v else ''
def com(g,s,p=RDFS.comment):
    return txt(g,s,p,'en') or txt(g,s,p,'el')
def local(u):
    u=str(u); return u.split('/')[-1].split('#')[-1]
def head(title):
    return '<!doctype html><html lang="en"><head><meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>%s</title><style>%s</style></head>\n<body><div class="wrap">'%(E(title),CSS)
def num(u):
    m=re.match(r'EMP?(\d+)',local(u)); return int(m.group(1)) if m else 9999
def both(en,el):
    """English first, Greek beside it (lang-tagged), either may be missing."""
    if en and el and en!=el: return '%s <span class="en" lang="el">/ %s</span>'%(E(en),E(el))
    return E(en or el)
def para(g,s,p):
    en=txt(g,s,p,'en'); el=txt(g,s,p,'el'); out=''
    if en: out+='<p>%s</p>'%E(en)
    if el: out+='<p class="alt" lang="el">%s</p>'%E(el)
    return out
# vocab pages
vocabs=[]
for f in sorted(glob.glob(SRC+'/vocab/*.ttl')):
    k=os.path.basename(f)[:-4]; g=rdflib.Graph().parse(f)
    sch=rdflib.URIRef(EMCM+'vocab/'+k+'/')
    shutil.copy(f,R+'/vocab/'+k+'.ttl'); g.serialize(R+'/vocab/%s.rdf'%k,format='xml'); g.serialize(R+'/vocab/%s.jsonld'%k,format='json-ld')
    concepts=[c for c in g.subjects(RDF.type,SKOS.Concept) if str(c).startswith(str(sch))]
    members=list(g.objects(None,SKOS.member)) if not concepts else []
    t_en=txt(g,sch,DCTERMS.title,'en'); t_el=txt(g,sch,DCTERMS.title,'el')
    vi=str(g.value(sch,OWL.versionInfo) or '')
    n=len(concepts) or len(set(members))
    n_en=sum(1 for c in concepts if lab(g,c,'en'))
    vocabs.append((k,t_en,t_el,n,(n_en if concepts else n),vi))   # a picklist collection has no labels of its own
    def key(x): return (lab(g,x,'el') or lab(g,x,'en') or local(x))
    def li(c,seen):
        if c in seen: return ''
        seen=seen|{c}
        el=lab(g,c,'el'); en=lab(g,c,'en')
        alts=', '.join(sorted(str(o) for o in g.objects(c,SKOS.altLabel) if o.language in ('el','en',None)))
        nar=sorted(set(g.subjects(SKOS.broader,c))|set(g.objects(c,SKOS.narrower)),key=key)
        s='<li id="%s"><b>%s</b> <code class="alt">%s</code>%s'%(E(local(c)),both(en,el) if en else '<span lang="el">%s</span>'%E(el or local(c)),E(local(c)),(' <span class="alt">(also: %s)</span>'%E(alts)) if alts else '')
        d_en=txt(g,c,SKOS.definition,'en'); d_el=txt(g,c,SKOS.definition,'el')
        if d_en: s+='<br><span class="alt">%s</span>'%E(d_en)
        if d_el: s+='<br><span class="alt" lang="el">%s</span>'%E(d_el)
        if nar: s+='<ul class="tree">'+''.join(li(x,seen) for x in nar)+'</ul>'
        return s+'</li>'
    tops=[c for c in concepts if not list(g.objects(c,SKOS.broader)) and not list(g.subjects(SKOS.narrower,c))]
    body=''.join(li(c,frozenset()) for c in sorted(tops,key=key))
    if not concepts:
        body=''.join('<li><a href="%s">%s</a></li>'%(E(str(m)),E(local(m))) for m in sorted(set(members),key=str))
    colls=list(g.subjects(RDF.type,SKOS.Collection))
    cs=''
    if colls and concepts:
        cs='<h2>Collections</h2>'+''.join('<div class="term"><h3>%s</h3><p>%s</p></div>'%(both(lab(g,c,'en'),lab(g,c,'el')),E(', '.join(sorted(lab(g,m,'en') or lab(g,m,'el') for m in g.objects(c,SKOS.member))))) for c in sorted(colls,key=key))
    draft=' – <b>DRAFT</b>' if re.search('draft|ΠΡΟΣΧΕΔΙΟ|ΠΡΟΤΑΣΗ',vi) else ''
    langnote='' if (not concepts or n_en==n) else '<p class="alt">Labels in Greek%s: these are the terms of the source tradition; identifiers are transliterated.</p>'%(' (%d of %d concepts also in English)'%(n_en,n) if n_en else '')
    page=(head('EMCM – '+(t_en or t_el or k))+'<h1>%s</h1>\n<div class="meta">SKOS concept scheme: <code>%s</code> – %d concepts – version %s%s – '
          '<a href="%s.ttl">Turtle</a> – <a href="%s.rdf">RDF/XML</a> – <a href="%s.jsonld">JSON-LD</a> – <a href="../index.html">↩ EMCM</a></div>\n%s%s<ul class="tree root">%s</ul>%s</div></body></html>')%(
          both(t_en,t_el),sch,n,E(vi),draft,k,k,k,para(g,sch,DCTERMS.description),langnote,body,cs)
    open(R+'/vocab/%s.html'%k,'w',encoding='utf-8').write(page)
# index
classes=sorted([c for c in ont.subjects(RDF.type,OWL.Class) if str(c).startswith(EMCM) and (c,OWL.deprecated,rdflib.Literal(True)) not in ont],key=num)
props=sorted([p for p in ont.subjects(RDF.type,OWL.ObjectProperty) if str(p).startswith(EMCM)],key=lambda p:(num(p),local(p)))
def card(t,kind):
    sup=[local(o) for o in ont.objects(t,RDFS.subClassOf if kind=='c' else RDFS.subPropertyOf)]
    extra=''
    if kind=='p':
        d=ont.value(t,RDFS.domain); r=ont.value(t,RDFS.range)
        extra=' – %s → %s'%(local(d) if d else '–',local(r) if r else '–')
        inv=ont.value(t,OWL.inverseOf) or ont.value(None,OWL.inverseOf,t)
        if inv is not None: extra+=' – inverse: %s'%local(inv)
        if (t,RDF.type,OWL.SymmetricProperty) in ont: extra+=' – symmetric'
    return '<div class="term" id="%s"><h3><code>%s</code> – %s</h3><div class="sup">%s%s</div>%s</div>'%(E(local(t)),E(local(t)),both(lab(ont,t,'en'),lab(ont,t,'el')),('⊂ '+', '.join(sup)) if sup else '',extra,para(ont,t,RDFS.comment))
vi=str(ont.value(rdflib.URIRef(EMCM),OWL.versionInfo))
idx=(head('EMCM – EthnoMusic Conceptual Model')+'<h1>EMCM – EthnoMusic Conceptual Model</h1>\n'
     '<p class="sub">An ontology for ethnomusicological collections: performances, recordings, interviews and thematic attribution, instruments, persons and kinship, musicological observations, rights. Version %s, an extension of CIDOC CRM 7.1.3 and LRMoo 1.1.1.</p>\n'
     '<p class="sub" lang="el">Εννοιολογικό μοντέλο για εθνομουσικολογικές συλλογές: επιτελέσεις, καταγραφές, συνεντεύξεις και αποδόσεις θεματικών, όργανα, πρόσωπα και συγγένεια, μουσικολογικές παρατηρήσεις, δικαιώματα.</p>\n'
     '<div class="meta">Namespace: <code>https://w3id.org/emcm/</code> – Serialisations: <a href="emcm.ttl">Turtle</a> – <a href="emcm.rdf">RDF/XML</a> – <a href="emcm.jsonld">JSON-LD</a> – <a href="emcm-example.ttl">Worked example</a> – Instrument thesaurus: <a href="https://w3id.org/hfi/">HFI</a> – Licence: CC BY 4.0</div>\n'
     '<p class="sub">%s</p><p class="alt">Every class and property has an English and a Greek label and definition. Vocabularies with administrative or analytical content are bilingual; the larger ethnographic vocabularies keep the Greek terms of the source tradition.</p>')%(E(ver),E(vi))
idx+='<h2>Classes (%d)</h2>'%len(classes)+''.join(card(c,'c') for c in classes)
idx+='<h2>Properties (%d, including inverses)</h2>'%len(props)+''.join(card(p,'p') for p in props)
idx+='<h2>Vocabularies (%d)</h2>'%len(vocabs)+''.join('<div class="term"><h3><a href="vocab/%s.html">%s</a> <code class="alt">vocab/%s/</code></h3><p>%d concepts%s – version %s</p></div>'%(k,both(te,tl),k,n,('' if not n or ne==n else (' (Greek labels only)' if not ne else ' (%d with English labels)'%ne)),E(v)) for k,te,tl,n,ne,v in vocabs)
idx+='</div></body></html>'
open(R+'/index.html','w',encoding='utf-8').write(idx)
with zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED) as z:
    for root,_,files in os.walk(R):
        for fn in files:
            p=os.path.join(root,fn); z.write(p,os.path.relpath(p,tmp))
print('version',ver,'classes',len(classes),'props',len(props),'vocabs',len(vocabs),'->',OUT)
for k,te,tl,n,ne,v in vocabs: print(' ',k,n,ne,v)
