# Data Contract

`PerturbationDataset` represents a cell-by-gene matrix plus canonical observation metadata. Adapters may read AnnData, but must emit this contract before split construction or model fitting.

Required observation columns are `cell_id`, `study`, `laboratory`, `donor`, `batch`, `cell_type`, `context`, `perturbation`, `perturbation_family`, `dose`, `time`, `replicate`, and `is_control`.

`context` is a registered experimental environment label. `replicate` identifies an inseparable perturbation replicate. A combination perturbation must retain its complete canonical label, for example `P1+P2`; it cannot be expanded and independently split.

The registry manifest records source, version, accession, license, checksum, organism, gene-ID version, metadata mapping, access restrictions, expected size, and usable split fields. A cache promotion validates SHA-256 before making a file available. Network retrieval is deliberately not implemented until a source-specific manifest has been approved.

Gene mappings must be explicit. `report_unmapped_genes` preserves identifiers that cannot be mapped; callers may not silently discard them.
