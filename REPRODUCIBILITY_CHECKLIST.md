# Reproducibility Checklist

- [x] Package metadata and dependency record
- [x] Synthetic deterministic fixture
- [x] Frozen OOD splits and hard leakage audit
- [x] Machine-readable metric and manifest writers
- [x] CPU synthetic smoke command actually executed
- [x] Type checking: `python3 -m mypy src` executed on 2026-07-16
- [x] Registered public-data smoke runs executed on the Schraivogel chromosome 11 and Datlinger/Bock scPerturb files
- [x] Three-seed public-data aggregation, paired bootstrap comparisons, calibration table, selective-risk table, and failure-case table generated for both smoke configurations
- [x] Model card documents intended use, validation status, negative results, and limitations
- [x] Dataset documentation records registered smoke datasets and rejected Adamson candidate
- [ ] Container build
- [ ] Multi-study or multi-donor external-generalization run
- [ ] GPU backend validation
- [ ] GRN-prior ablation
