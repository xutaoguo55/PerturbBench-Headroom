# Reproducibility Checklist

- [x] Package metadata and dependency record
- [x] Synthetic deterministic fixture
- [x] Frozen OOD splits and hard leakage audit
- [x] Machine-readable metric and manifest writers
- [x] CPU synthetic smoke command actually executed
- [x] Type checking: `python3 -m mypy src` executed on 2026-07-16
- [x] Registered public-data smoke runs executed on four checksum-verified files: Schraivogel/Steinmetz, Datlinger/Bock, Papalexi/Satija, and Aissa/Benevolenskaya
- [x] Three-seed public-data aggregation, paired bootstrap comparisons, calibration tables, selective-risk tables, and failure-case tables generated for the registered smoke configurations
- [x] Three-dataset leave-study matrices run in both context modes
- [x] Bounded leave-cell-type smoke and one-unit-per-seed PC9 drug-combination smoke run and documented as exploratory
- [x] Model card documents intended use, validation status, negative results, and limitations
- [x] Dataset documentation records registered smoke datasets and rejected Adamson candidate
- [ ] Container build
- [x] Multi-study external-generalization smoke run (bounded leave-study; not confirmatory)
- [ ] Multi-donor external-generalization run (donor metadata unavailable)
- [ ] GPU backend validation
- [x] GRN-prior ablation (sparse real TRRUST engineering check and synthetic fixture check)
- [x] Release audit script checks required files, quality gates, dataset manifests, and tracked-file size without treating unavailable containers as verified
