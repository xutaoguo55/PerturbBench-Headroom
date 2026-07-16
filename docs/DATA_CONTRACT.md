# Data Contract

`PerturbationDataset` represents a cell-by-gene matrix plus canonical observation metadata. Adapters may read AnnData, but must emit this contract before split construction or model fitting.

Required observation columns are `cell_id`, `study`, `laboratory`, `donor`, `batch`, `cell_type`, `context`, `perturbation`, `perturbation_family`, `dose`, `time`, `replicate`, and `is_control`.

`context` is a registered experimental environment label. `replicate` identifies an inseparable perturbation replicate. A combination perturbation must retain its complete canonical label, for example `P1+P2`; it cannot be expanded and independently split.

The registry manifest records source, version, accession, license, checksum, organism, tissue, disease, platform, perturbation and control definitions, gene-ID version, metadata mapping, QC rules, access restrictions, expected size, and usable split fields. `dataset validate` rejects malformed manifests, duplicate name/version identifiers, insecure HTTP sources, path-bearing filenames, and entries over the 50 GiB approval boundary.

`dataset fetch` supports resumable HTTPS retrieval into `data/cache/<name>/<version>/`. An interrupted transfer remains as `.partial`; a completed transfer is promoted only after exact registered-size and SHA-256 validation. A checksum failure deletes the invalid partial. The command does not infer licenses, checksums, or missing metadata.

AnnData inputs are read only after cache validation. Observation fields are mapped explicitly through `AnnDataFieldMap`; missing fields are fatal. Gene identifiers are taken from `var_names`, with optional `gene_symbol` preservation. Large-file backed loading and registered smoke-subsetting remain M7 work and are not claimed as implemented.

Gene mappings must be explicit. `report_unmapped_genes` preserves identifiers that cannot be mapped; callers may not silently discard them.
