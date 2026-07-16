"""Configurable, provenance-preserving adapters for local AnnData files."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Mapping, Optional, Sequence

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

    def __init__(
        self,
        fields: AnnDataFieldMap,
        *,
        constant_fields: Optional[Mapping[str, str]] = None,
        included_perturbations: Sequence[str] = (),
        excluded_perturbations: Sequence[str] = (),
        max_cells_per_perturbation_replicate: Optional[int] = None,
        max_genes: Optional[int] = None,
        gene_ids: Optional[Sequence[str]] = None,
        library_size_field: Optional[str] = None,
        min_library_size: Optional[float] = None,
        target_sum: float = 10_000.0,
        log1p: bool = False,
        replicate_with_perturbation: bool = False,
        seed: int = 0,
    ) -> None:
        self.fields = fields
        self.constant_fields = dict(constant_fields or {})
        self.included_perturbations = tuple(included_perturbations)
        self.excluded_perturbations = tuple(excluded_perturbations)
        self.max_cells_per_perturbation_replicate = max_cells_per_perturbation_replicate
        self.max_genes = max_genes
        self.gene_ids = tuple(gene_ids) if gene_ids is not None else None
        self.library_size_field = library_size_field
        self.min_library_size = min_library_size
        self.target_sum = target_sum
        self.log1p = log1p
        self.replicate_with_perturbation = replicate_with_perturbation
        self.seed = seed

    def load(self, path: Path, manifest: DatasetManifest) -> PerturbationDataset:
        validate_cached_file(path, manifest)
        try:
            import anndata as ad
        except ImportError as error:
            raise RegistryError(
                "AnnData support requires `pip install perturbshift-uq[anndata]`"
            ) from error
        adata = ad.read_h5ad(path, backed="r")
        source_obs = adata.obs.copy()
        perturbation = source_obs[self.fields.perturbation].astype(str)
        keep = ~perturbation.isin(self.excluded_perturbations).to_numpy()
        if self.included_perturbations:
            keep &= perturbation.isin(self.included_perturbations).to_numpy()
        if self.min_library_size is not None:
            if self.library_size_field is None:
                raise RegistryError("min_library_size requires library_size_field")
            if self.library_size_field not in source_obs:
                raise RegistryError(
                    f"AnnData obs is missing library-size field: {self.library_size_field}"
                )
            library_sizes = source_obs[self.library_size_field].astype(float).to_numpy()
            keep &= np.isfinite(library_sizes) & (library_sizes >= self.min_library_size)
        selected = np.flatnonzero(keep)
        if self.max_cells_per_perturbation_replicate is not None:
            rng = np.random.default_rng(self.seed)
            limited: list[np.ndarray] = []
            selected_obs = source_obs.iloc[selected]
            for _, group in selected_obs.groupby(
                [self.fields.perturbation, self.fields.replicate],
                sort=True,
                observed=True,
            ):
                indices = group.index.to_numpy()
                positions = source_obs.index.get_indexer(indices)
                if len(positions) > self.max_cells_per_perturbation_replicate:
                    positions = np.sort(
                        rng.choice(
                            positions,
                            size=self.max_cells_per_perturbation_replicate,
                            replace=False,
                        )
                    )
                limited.append(positions)
            selected = np.sort(np.concatenate(limited))
        if self.gene_ids is None:
            gene_selection: slice | list[int] = slice(
                0, adata.n_vars if self.max_genes is None else min(self.max_genes, adata.n_vars)
            )
            selected_var = adata.var.iloc[gene_selection].copy()
        else:
            var_positions = {str(gene_id): index for index, gene_id in enumerate(adata.var_names)}
            missing_genes = [gene_id for gene_id in self.gene_ids if gene_id not in var_positions]
            if missing_genes:
                raise RegistryError(
                    "AnnData var_names is missing requested genes: "
                    + ", ".join(missing_genes[:10])
                )
            gene_selection = [var_positions[gene_id] for gene_id in self.gene_ids]
            selected_var = adata.var.iloc[gene_selection].copy()
        row_subset = adata[selected, :]
        obs = row_subset.obs.copy()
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
        mapped_sources = {
            source
            for name, source in mapping.items()
            if name not in self.constant_fields and source != "__index__"
        }
        missing = sorted(mapped_sources.difference(obs.columns))
        if missing:
            raise RegistryError(f"AnnData obs is missing mapped columns: {', '.join(missing)}")
        canonical_values: dict[str, np.ndarray] = {}
        for name, source in mapping.items():
            if name in self.constant_fields:
                canonical_values[name] = np.repeat(self.constant_fields[name], len(obs))
            elif source == "__index__":
                canonical_values[name] = obs.index.astype(str).to_numpy()
            else:
                canonical_values[name] = obs[source].astype(str).to_numpy()
        canonical = pd.DataFrame(canonical_values)
        if self.replicate_with_perturbation:
            canonical["replicate"] = (
                canonical["perturbation"] + "::" + canonical["replicate"]
            )
        canonical["is_control"] = (
            obs[self.fields.perturbation].astype(str).isin(self.fields.control_values).to_numpy()
        )
        genes = pd.DataFrame({"gene_id": selected_var.index.astype(str)})
        if "gene_symbol" in selected_var:
            genes["gene_symbol"] = selected_var["gene_symbol"].astype(str).to_numpy()
        source_matrix = row_subset.X
        matrix = source_matrix.toarray() if hasattr(source_matrix, "toarray") else source_matrix
        matrix = np.asarray(matrix, dtype=float)
        matrix = matrix[:, gene_selection]
        if self.library_size_field is not None:
            if self.library_size_field not in obs:
                raise RegistryError(
                    f"AnnData obs is missing library-size field: {self.library_size_field}"
                )
            library_sizes = obs[self.library_size_field].astype(float).to_numpy()
            if np.any(~np.isfinite(library_sizes)) or np.any(library_sizes <= 0):
                raise RegistryError("library sizes must be finite and positive")
            matrix *= (self.target_sum / library_sizes)[:, None]
        if self.log1p:
            matrix = np.log1p(matrix)
        if adata.file is not None:
            adata.file.close()
        dataset = PerturbationDataset(
            expression=matrix,
            obs=canonical,
            genes=genes,
            dataset_id=manifest.name,
            dataset_version=manifest.version,
        )
        dataset.validate()
        return dataset
