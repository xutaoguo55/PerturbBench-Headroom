"""Configurable, provenance-preserving adapters for local AnnData files."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from perturbshift_uq.contracts import PerturbationDataset
from perturbshift_uq.data import DatasetManifest, RegistryError, validate_cached_file


@dataclass(frozen=True)
class AnnDataFieldMap:
    cell_id: str
    study: str
    laboratory: str
    donor: str
    batch: str
    cell_type: str
    context: str
    perturbation: str
    perturbation_family: str
    dose: str
    time: str
    replicate: str
    control_values: tuple[str, ...]


class AnnDataAdapter:
    """Read an already-verified H5AD into the canonical project contract."""

    def __init__(self, fields: AnnDataFieldMap) -> None:
        self.fields = fields

    def load(self, path: Path, manifest: DatasetManifest) -> PerturbationDataset:
        validate_cached_file(path, manifest)
        try:
            import anndata as ad
        except ImportError as error:
            raise RegistryError(
                "AnnData support requires `pip install perturbshift-uq[anndata]`"
            ) from error
        adata = ad.read_h5ad(path)
        obs = adata.obs.copy()
        mapping = {
            "cell_id": self.fields.cell_id,
            "study": self.fields.study,
            "laboratory": self.fields.laboratory,
            "donor": self.fields.donor,
            "batch": self.fields.batch,
            "cell_type": self.fields.cell_type,
            "context": self.fields.context,
            "perturbation": self.fields.perturbation,
            "perturbation_family": self.fields.perturbation_family,
            "dose": self.fields.dose,
            "time": self.fields.time,
            "replicate": self.fields.replicate,
        }
        missing = sorted(set(mapping.values()).difference(obs.columns))
        if missing:
            raise RegistryError(f"AnnData obs is missing mapped columns: {', '.join(missing)}")
        canonical = pd.DataFrame(
            {name: obs[source].astype(str).to_numpy() for name, source in mapping.items()}
        )
        canonical["is_control"] = (
            obs[self.fields.perturbation].astype(str).isin(self.fields.control_values).to_numpy()
        )
        genes = pd.DataFrame({"gene_id": adata.var_names.astype(str)})
        if "gene_symbol" in adata.var:
            genes["gene_symbol"] = adata.var["gene_symbol"].astype(str).to_numpy()
        matrix = adata.X.toarray() if hasattr(adata.X, "toarray") else np.asarray(adata.X)
        dataset = PerturbationDataset(
            expression=np.asarray(matrix, dtype=float),
            obs=canonical,
            genes=genes,
            dataset_id=manifest.name,
            dataset_version=manifest.version,
        )
        dataset.validate()
        return dataset
