# EMCM – Evaluation

This folder holds the material that reproduces the evaluation of the ontology on the worked example.

| Item | Content |
| --- | --- |
| `cq/` | Competency questions CQ1–CQ10 in SPARQL |
| `shapes.ttl` | SHACL shapes for the patterns of the competency questions |
| `tests/negative.ttl` | Negative tests: data that must raise eight known violations |
| `tools/` | Scripts that run the evaluation |
| `ref/` | CIDOC CRM 7.1.3, LRMoo 1.1.1 and HFI, as used by the reasoner and the shapes |

## Running the evaluation

Requirements: Python 3.10 or later.

```
pip install rdflib pyshacl pyoxigraph owlready2 owlrl requests
```

From this folder:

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

## Expected results

| Command | Expected result |
| --- | --- |
| `run_cq.py example` | CQ1 to CQ10 return 2, 1, 1, 1, 1, 1, 1, 1, 3 and 1 rows |
| `run_shacl.py example negative` | the example conforms with no results, and the negative tests raise 8 violations |
| `run_oops.py` | one important pitfall (P10, missing disjointness) and three minor ones (P04, P08, P22) |
| `run_reasoner.py ref` | consistent, no unsatisfiable classes |
| `run_reasoner.py ref ../ontology/emcm-example.ttl` | inconsistent, because of R80 |
| `type_clash.py ref ../ontology/emcm-example.ttl` | one clash among 53 typed individuals |

The scripts print a summary and write their full results as JSON in this folder (`cq_results.json`, `shacl_report.json`, and the folders `reasoner/` and `oops/`). `run_oops.py` calls the OOPS! web service and needs network access. The results for the archive that the paper reports cannot be reproduced from this repository, because its knowledge graph is not public.
