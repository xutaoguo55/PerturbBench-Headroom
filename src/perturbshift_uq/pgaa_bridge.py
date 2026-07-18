"""Bridge from PerturbShift-UQ datasets to PGAA distribution-aware response tests.

PGAA (distribution-aware perturbation-response ranking) operates on a single
perturbation-vs-control contrast. This module converts PerturbationDataset
objects into the inputs PGAA expects, runs PGAA-W (Wasserstein) and/or PGAA-H
(persistent-homology) tests, and aggregates per-gene scores into
perturbation-context unit-level headroom diagnostics.

The intended use is to identify perturbation-context units with enough real
distributional response signal to justify prediction, complementing the
split-conformal uncertainty already produced by PerturbShift-UQ.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import numpy as np
import pandas as pd

from perturbshift_uq.contracts import PerturbationDataset

PGAA_AVAILABLE = False
try:
    from pgaa.core.prt import prt_s1_test
    from pgaa.core.prt_s2 import s2_test

    PGAA_AVAILABLE = True
except Exception:  # pragma: no cover - PGAA is an optional peer dependency
    prt_s1_test = None  # type: ignore[assignment]
    s2_test = None  # type: ignore[assignment]


@dataclass(frozen=True)
class PGAAInputs:
    """Tabular inputs ready for PGAA core tests."""

    expression: pd.DataFrame
    metadata: pd.DataFrame
    perturbation: str
    target_gene: str
    perturbed_idx: np.ndarray
    control_idx: np.ndarray


@dataclass(frozen=True)
class PGAAResult:
    """Per-gene PGAA scores for one perturbation-context contrast."""

    target_gene: str
    perturbation: str
    s1: pd.DataFrame | None
    s2: pd.DataFrame | None


class PGAABridgeError(ValueError):
    """Raised when a dataset cannot be converted to PGAA inputs."""


CellTypeExtractor = Callable[[pd.DataFrame], "np.ndarray | None"]
LibrarySizeExtractor = Callable[[pd.DataFrame], "np.ndarray | None"]
TargetExtractor = Callable[[str], "str | None"]


def _require_pgaa() -> None:
    if not PGAA_AVAILABLE:
        raise PGAABridgeError(
            "PGAA is not importable. Install it from the PGAA repository, e.g. "
            "'pip install -e /path/to/PGAA_method_paper' and ensure Python can find it."
        )


def default_perturbation_to_target(perturbation: str) -> str | None:
    """Extract a candidate target gene from a perturbation label.

    Examples
    --------
    - ``CEBPE`` -> ``CEBPE``
    - ``RRP8_+_6624578.23-P1P2`` -> ``RRP8``
    - ``MYC-A`` -> ``MYC``
    - ``control`` -> ``None``
    """
    if not isinstance(perturbation, str):
        return None
    text = perturbation.strip()
    if text.lower() in {"control", "non-targeting", "nt", "none", "negctrl"}:
        return None
    # Take the first underscore-delimited token as the gene symbol.
    return text.split("_")[0].split("-")[0]


def extract_pgaa_inputs(
    dataset: PerturbationDataset,
    perturbation: str,
    *,
    target_gene: str | None = None,
    target_extractor: TargetExtractor = default_perturbation_to_target,
    cell_type_extractor: CellTypeExtractor | None = None,
    library_size_extractor: LibrarySizeExtractor | None = None,
) -> PGAAInputs:
    """Build expression/metadata tables for PGAA from one perturbation contrast.

    Parameters
    ----------
    dataset
        Validated PerturbationDataset.
    perturbation
        Perturbation value to contrast against controls.
    target_gene
        Optional explicit target gene. If omitted, ``target_extractor`` is applied
        to ``perturbation``.
    target_extractor
        Callable mapping a perturbation label to a gene symbol. Ignored when
        ``target_gene`` is supplied.
    cell_type_extractor
        Optional callable returning categorical codes from metadata. PGAA uses
        these for within-cluster permutation stratification.
    library_size_extractor
        Optional callable returning per-cell library sizes for PGAA residualization.

    Returns
    -------
    PGAAInputs
        Expression DataFrame (cells x genes), metadata DataFrame with ``cell_id``
        and ``group`` columns, and perturbed/control index arrays.
    """
    dataset.validate()
    obs = dataset.obs.reset_index(drop=True)
    perturbed = (obs["perturbation"].astype(str) == perturbation) & ~obs["is_control"].astype(bool)
    control = obs["is_control"].astype(bool)
    if not perturbed.any():
        raise PGAABridgeError(
            f"perturbation '{perturbation}' has no non-control cells in dataset"
        )
    if not control.any():
        raise PGAABridgeError("dataset contains no control cells")

    resolved_target = target_gene
    if resolved_target is None:
        resolved_target = target_extractor(perturbation)
    if resolved_target is None:
        raise PGAABridgeError(
            f"could not infer target gene for perturbation '{perturbation}'; "
            "supply target_gene explicitly"
        )

    gene_ids = dataset.genes["gene_id"].astype(str).tolist()
    if resolved_target not in gene_ids:
        raise PGAABridgeError(
            f"target gene '{resolved_target}' not in dataset genes (n={len(gene_ids)})"
        )

    expression = pd.DataFrame(dataset.expression, index=obs["cell_id"], columns=gene_ids)
    metadata = pd.DataFrame(
        {
            "cell_id": obs["cell_id"],
            "group": np.where(perturbed, "perturbed", "control"),
        }
    )
    if cell_type_extractor is not None:
        metadata["cell_type"] = cell_type_extractor(obs)
    if library_size_extractor is not None:
        metadata["library_size"] = library_size_extractor(obs)

    return PGAAInputs(
        expression=expression,
        metadata=metadata,
        perturbation=perturbation,
        target_gene=resolved_target,
        perturbed_idx=np.flatnonzero(perturbed.to_numpy()),
        control_idx=np.flatnonzero(control.to_numpy()),
    )


def run_pgaa(
    inputs: PGAAInputs,
    *,
    run_s1: bool = True,
    run_s2: bool = True,
    n_perms_s1: int = 2000,
    n_bins_s2: int = 20,
    random_state: int = 42,
) -> PGAAResult:
    """Run PGAA-W and/or PGAA-H on prepared inputs.

    Parameters
    ----------
    inputs
        Prepared PGAA inputs.
    run_s1, run_s2
        Which statistics to compute.
    n_perms_s1
        Permutations for PGAA-W.
    n_bins_s2
        Histogram bins for PGAA-H.
    random_state
        Random seed for PGAA-W permutations.

    Returns
    -------
    PGAAResult
        DataFrames with per-gene scores, p-values, and ranks.
    """
    _require_pgaa()
    X = inputs.expression.to_numpy(dtype=float)
    genes = list(inputs.expression.columns)
    metadata = inputs.metadata

    cell_type = None
    library_size = None
    if "cell_type" in metadata.columns:
        cell_type = pd.Categorical(metadata["cell_type"]).codes
    if "library_size" in metadata.columns:
        library_size = metadata["library_size"].to_numpy(dtype=float)

    s1_df = None
    s2_df = None

    if run_s1:
        s1_df = prt_s1_test(
            X,
            genes,
            target=inputs.target_gene,
            perturbed_idx=inputs.perturbed_idx,
            control_idx=inputs.control_idx,
            n_perms=n_perms_s1,
            cell_type=cell_type,
            library_size=library_size,
            random_state=random_state,
        )

    if run_s2:
        s2_df = s2_test(
            X,
            genes,
            target=inputs.target_gene,
            perturbed_idx=inputs.perturbed_idx,
            control_idx=inputs.control_idx,
            n_bins=n_bins_s2,
            cell_type=cell_type,
            library_size=library_size,
        )

    return PGAAResult(
        target_gene=inputs.target_gene,
        perturbation=inputs.perturbation,
        s1=s1_df,
        s2=s2_df,
    )


def summarize_pgaa_by_gene(result: PGAAResult) -> pd.DataFrame:
    """Merge S1 and S2 per-gene results into one table."""
    s1 = result.s1
    s2 = result.s2
    if s1 is None and s2 is None:
        raise PGAABridgeError("PGAAResult contains neither s1 nor s2 output")
    if s1 is not None:
        base = s1.copy()
    elif s2 is not None:
        base = s2.copy()
    else:
        raise PGAABridgeError("unreachable")
    if s1 is not None and s2 is not None:
        base = base.merge(s2, on="gene", how="outer")
    return base


def _estimate_pi0(pvals: np.ndarray, lambda_val: float = 0.5) -> float:
    """Storey pi0-hat: estimated fraction of true null hypotheses."""
    clean = np.asarray(pvals, dtype=float)
    clean = clean[np.isfinite(clean)]
    clean = np.clip(clean, 0.0, 1.0)
    if len(clean) == 0:
        return float("nan")
    if 1.0 - lambda_val <= 0:
        return float("nan")
    pi0 = (np.sum(clean > lambda_val) / len(clean)) / (1.0 - lambda_val)
    return float(min(pi0, 1.0))


def aggregate_unit_headroom(
    result: PGAAResult,
    *,
    top_k: int = 100,
    s1_pvalue_threshold: float = 0.05,
    s2_pvalue_threshold: float = 0.05,
    pi0_lambda: float = 0.5,
) -> dict[str, float | str]:
    """Aggregate per-gene PGAA scores into a single unit-level headroom diagnostic.

    Returns Storey pi0-hat for S1 p-values as a calibration diagnostic. When
    pi0-hat is close to 1.0, the p-value distribution is well-calibrated under
    the null. Values far below 1.0 indicate potential over-sensitivity.

    - ``mean_s1_score`` / ``mean_s2_score``: average score across all genes.
    - ``top_k_mean_s1`` / ``top_k_mean_s2``: average score of the top-k ranked genes.
    - ``n_sig_s1`` / ``n_sig_s2``: number of genes with p-value below threshold.
    - ``frac_sig_s1`` / ``frac_sig_s2``: fraction of tested genes significant.
    - ``pi0_s1``: Storey pi0-hat for PGAA-W permutation p-values.
    - ``headroom_score``: composite heuristic combining S1 and S2 signal strength.
    """
    rows: dict[str, float | str] = {
        "target_gene": result.target_gene,
        "n_tested_genes": float("nan"),
        "mean_s1_score": float("nan"),
        "top_k_mean_s1": float("nan"),
        "top_k_mean_s1_z_clipped": float("nan"),
        "n_sig_s1": float("nan"),
        "frac_sig_s1": float("nan"),
        "pi0_s1": float("nan"),
        "mean_s2_score": float("nan"),
        "top_k_mean_s2": float("nan"),
        "n_sig_s2": float("nan"),
        "frac_sig_s2": float("nan"),
        "headroom_score": float("nan"),
    }

    def _col_or_nan(df: pd.DataFrame | None, col: str) -> pd.Series | None:
        if df is None or col not in df.columns:
            return None
        return pd.to_numeric(df[col], errors="coerce")

    if result.s1 is not None:
        # Use standardized Wasserstein (W_std_observed) as the primary S1 signal.
        # z_score can explode when the permutation null has near-zero variance,
        # so we winsorize it for the composite score but retain W_std for ranking.
        s1_scores = _col_or_nan(result.s1, "W_std_observed")
        s1_z = _col_or_nan(result.s1, "z_score")
        s1_pvals = _col_or_nan(result.s1, "p_value_perm")
        if s1_scores is not None:
            rows["n_tested_genes"] = float(len(s1_scores))
            rows["mean_s1_score"] = float(s1_scores.mean())
            top_scores = s1_scores.nlargest(min(top_k, len(s1_scores)))
            rows["top_k_mean_s1"] = float(top_scores.mean())
        if s1_z is not None:
            # Winsorize z-scores at +/- 50 to prevent single-gene outliers from
            # dominating the composite headroom score.
            s1_z_clipped = s1_z.clip(lower=-50.0, upper=50.0)
            rows["top_k_mean_s1_z_clipped"] = float(
                s1_z_clipped.nlargest(min(top_k, len(s1_z_clipped))).mean()
            )
        if s1_pvals is not None:
            n_sig = int((s1_pvals < s1_pvalue_threshold).sum())
            rows["n_sig_s1"] = float(n_sig)
            rows["frac_sig_s1"] = float(n_sig) / float(len(s1_pvals))
            rows["pi0_s1"] = _estimate_pi0(s1_pvals.to_numpy(), lambda_val=pi0_lambda)

    if result.s2 is not None:
        s2_scores = _col_or_nan(result.s2, "S2")
        if s2_scores is not None:
            if np.isnan(rows["n_tested_genes"]):
                rows["n_tested_genes"] = float(len(s2_scores))
            rows["mean_s2_score"] = float(s2_scores.mean())
            top_scores = s2_scores.nlargest(min(top_k, len(s2_scores)))
            rows["top_k_mean_s2"] = float(top_scores.mean())
            # S2 does not emit p-values in the current PGAA implementation;
            # use an empirical percentile against all genes as a proxy for significance.
            s2_threshold = s2_scores.quantile(1.0 - s2_pvalue_threshold)
            n_sig = int((s2_scores >= s2_threshold).sum())
            rows["n_sig_s2"] = float(n_sig)
            rows["frac_sig_s2"] = float(n_sig) / float(len(s2_scores))

    # Composite headroom score: combine standardized Wasserstein (S1) and
    # persistent-homology (S2) top-k signals. Both are on their own scales, so
    # this is a heuristic diagnostic, not a calibrated probability.
    s1_value = float(rows["top_k_mean_s1"])
    s2_value = float(rows["top_k_mean_s2"])
    s1_component = s1_value if not np.isnan(s1_value) else 0.0
    s2_component = s2_value if not np.isnan(s2_value) else 0.0
    rows["headroom_score"] = s1_component + 0.5 * s2_component

    return rows


def run_pgaa_for_dataset_perturbation(
    dataset: PerturbationDataset,
    perturbation: str,
    *,
    target_gene: str | None = None,
    run_s1: bool = True,
    run_s2: bool = True,
    n_perms_s1: int = 2000,
    n_bins_s2: int = 20,
    random_state: int = 42,
) -> PGAAResult:
    """Convenience wrapper: extract inputs and run PGAA for one perturbation."""
    inputs = extract_pgaa_inputs(dataset, perturbation, target_gene=target_gene)
    return run_pgaa(
        inputs,
        run_s1=run_s1,
        run_s2=run_s2,
        n_perms_s1=n_perms_s1,
        n_bins_s2=n_bins_s2,
        random_state=random_state,
    )


def write_pgaa_inputs_to_csv(
    inputs: PGAAInputs,
    output_dir: Path,
    prefix: str = "pgaa",
) -> tuple[Path, Path]:
    """Write expression and metadata CSVs compatible with the PGAA CLI."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    expr_path = output_dir / f"{prefix}_expression.csv"
    meta_path = output_dir / f"{prefix}_metadata.csv"
    inputs.expression.to_csv(expr_path)
    inputs.metadata.to_csv(meta_path, index=False)
    return expr_path, meta_path
