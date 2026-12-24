# Full-body medical imaging upgrade

Research only; not a validated diagnostic system.

## Phase 1
- anatomy.json defines anatomical modules without class ceilings.
- import_mondo.py imports active MONDO concepts, parent relationships, synonyms and cross-references from a local OBO release.
- Obtain a versioned release from https://github.com/monarch-initiative/mondo/releases and record its license and version.
- Run from repository root:
  `python ontology/import_mondo.py /path/to/mondo.obo /path/to/disease_registry.jsonl`
- Imported diseases are unreviewed and disabled for training by default.

## Next phases
Map concepts to anatomy using curated ontology relationships (not name matching alone); distinguish diseases, findings, grades and subtypes. Integrate RadLex, ICD-11, HPO, Orphanet, NCIt and licensed SNOMED CT where permitted. Preserve provenance and resolve synonyms without merging distinct diseases.

Dataset registry must record source, license, modality, original labels, patient identifiers or grouping keys, annotation provenance, and train/validation/test partitions. Reject unlabeled datasets for supervised classification. Use existing ImageFolder layout for exclusive labels and manifests for multilabel or volumetric scans. Do not reuse validation as test or fall back to training. Never commit restricted scans or patient identifiers.

Enable classes only after clinical review, label verification and sufficient independent patient data. No arbitrary class cap.
