# EMCM – EthnoMusic Conceptual Model

EMCM is an OWL 2 ontology for ethnomusicological collections, built on CIDOC CRM 7.1.3 and LRMoo 1.1.1. It models music and dance performances, their occasions and recordings, ethnographic interviews, musicological observations, persons and kinship, and access and consent.

- Namespace: https://w3id.org/emcm/ (content negotiation for Turtle, RDF/XML, JSON-LD and HTML)
- Documentation: https://data.tropos.org.gr/emcm/
- Current release: 1.0.0-beta.4 (30 classes, 14 properties with 13 named inverses, 25 SKOS concept schemes)
- Instrument thesaurus: Hellenic Folk Instruments (HFI), https://w3id.org/hfi/
- Licence: CC BY 4.0 (ontology and vocabularies), MIT (code); see LICENSE

The concept schemes in `ontology/vocab/` are published as working drafts. Their content and structure are under revision and may change between releases.

## Contents

| Folder | Content |
| --- | --- |
| `ontology/` | `emcm.ttl` (source), `emcm.rdf`, `emcm.jsonld`, the worked example `emcm-example.ttl`, and the concept schemes in `vocab/` |
| `evaluation/cq/` | Competency questions CQ1–CQ10 in SPARQL |
| `evaluation/shapes.ttl` | SHACL shapes for the patterns of the competency questions |
| `evaluation/tests/negative.ttl` | Negative tests: data that must raise eight known violations |
| `evaluation/tools/` | Scripts that run the evaluation |
| `evaluation/ref/` | CIDOC CRM 7.1.3, LRMoo 1.1.1 and HFI, as used by the reasoner and the shapes |
| `site/` | Script that builds the documentation site, and the Apache rules (`htaccess`) for content negotiation |

## Running the evaluation

Requirements: Python 3.10 or later.

```
pip install rdflib pyshacl pyoxigraph owlready2 owlrl requests
```

From the `evaluation/` folder:

```
python3 tools/run_cq.py example
```

```
python3 tools/run_shacl.py example negative
```

```
python3 tools/run_oops.py
```

```
python3 tools/run_reasoner.py ref
```

```
python3 tools/run_reasoner.py ref ../ontology/emcm-example.ttl
```

The reasoner needs Java (HermiT is bundled with owlready2).

The first reasoner command checks the ontology together with CIDOC CRM 7.1.3 and LRMoo 1.1.1 and reports it as consistent, with no unsatisfiable classes. CIDOC CRM is published as RDFS, so the script declares its classes and properties as OWL and adds a single axiom: the disjointness of E2 Temporal Entity and E77 Persistent Item, which the scope note of E2 states.

The second command adds the worked example and reports an inconsistency. Its cause lies in LRMoo 1.1.1, not in EMCM. R80 performed is declared a sub-property of P130 shows features of, whose domain is E70 Thing, a persistent item. The domain of R80 itself, F31 Performance, is a sub-class of E7 Activity, a temporal entity. Any performance linked to a work by R80 is therefore inferred to be both. Without the R80 statement the example is consistent. `tools/type_clash.py` lists the properties responsible:

```
python3 tools/type_clash.py ref ../ontology/emcm-example.ttl
```

## Citation

Valiantzas, I. (2026). EMCM – EthnoMusic Conceptual Model (version 1.0.0-beta.4). https://w3id.org/emcm/
