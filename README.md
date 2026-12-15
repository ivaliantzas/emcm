# EMCM – EthnoMusic Conceptual Model

EMCM is an OWL 2 ontology for ethnomusicological collections, built on CIDOC CRM 7.1.3 and LRMoo 1.1.1. It models music performances, their occasions and recordings, ethnographic interviews, musicological observations, persons and kinship, and access and consent.

- Namespace: https://w3id.org/emcm/ (content negotiation for Turtle, RDF/XML, JSON-LD and HTML)
- Documentation: https://data.tropos.org.gr/emcm/
- Current release: 1.0.0 (30 classes, 14 properties with 13 named inverses, 25 SKOS concept schemes with 1,276 concepts)
- DOI: https://doi.org/10.5281/zenodo.25245239 (all versions), https://doi.org/10.5281/zenodo.25245240 (version 1.0.0)
- Instrument thesaurus: Hellenic Folk Instruments (HFI), https://w3id.org/hfi/
- Licence: CC BY 4.0 (ontology and vocabularies), MIT (code); see LICENSE

The concept schemes in `ontology/vocab/` are published as drafts, which means that their concepts may still be renamed or rearranged between releases. Twenty-one schemes are bilingual (English and Greek) and four have Greek labels only.

## Contents

| Folder | Content |
| --- | --- |
| `ontology/` | `emcm.ttl` (source), `emcm.rdf`, `emcm.jsonld`, the worked example `emcm-example.ttl`, and the concept schemes in `vocab/` |
| `evaluation/cq/` | Competency questions CQ1–CQ10 in SPARQL |
| `evaluation/shapes.ttl` | SHACL shapes for the patterns of the competency questions |
| `evaluation/tests/negative.ttl` | Negative tests: data that must raise eight known violations |
| `evaluation/tools/` | Scripts that run the evaluation |
| `evaluation/ref/` | CIDOC CRM 7.1.3, LRMoo 1.1.1 and HFI, as used by the reasoner and the shapes |

## Running the evaluation

The commands that run the competency questions, the SHACL shapes, the OOPS! scan and the reasoner, together with the results to expect, are in [`evaluation/README.md`](evaluation/README.md).

## Citation

Valiantzas, I. (2026). EMCM – EthnoMusic Conceptual Model (version 1.0.0). Zenodo. https://doi.org/10.5281/zenodo.25245240
