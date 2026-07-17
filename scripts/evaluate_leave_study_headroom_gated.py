"""Headroom-gated decision on multi-dataset leave-study-out benchmarks.

Evaluates whether PGAA headroom can gate predictors in a leave-dataset-out setting:
- Train on N-1 datasets, predict on held-out dataset
- Use PGAA headroom to decide: predict (when headroom >= tau) or abstain (no_change)
- Compare gated utility vs always-predict vs always-no_change across multiple models
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from pathlib import Path


def load_all_leave_study_benchmarks(reports_dir: str = "reports") -> pd.DataFrame:
    """Load all leave_study_*_summary benchmark_results.csv files."""
    rows = []
    for bench in sorted(Path(reports_dir).glob("leave_study_*_summary/benchmark_results.csv")):
        df = pd.read_csv(bench)
        df["source"] = bench.parent.name
        rows.append(df)
    if not rows:
        raise ValueError("No leave-study summaries found")
    return pd.concat(rows, ignore_index=True)


def evaluate_gating(
    benchmark: pd.DataFrame,
    headroom_map: dict[str, float],
    tau: float,
    mode: str = "high_predict",
) -> pd.DataFrame:
    """Apply headroom-gated decision rule to benchmark rows."""
    # Attach headroom
    benchmark = benchmark.copy()
    benchmark["headroom"] = benchmark["perturbation"].map(headroom_map)
    valid = benchmark["headroom"].notna()

    # Per-perturbation no_change RMSE
    nc = benchmark[benchmark["model"] == "no_change"].groupby("perturbation")["rmse"].mean()
    nc_map = nc.to_dict()

    results = []
    for model in sorted(set(benchmark["model"])):
        if model == "no_change":
            continue
        gm = benchmark[(benchmark["model"] == model) & valid]
        if gm.empty:
            continue

        # Per-perturbation mean RMSE for this model
        model_rmse = gm.groupby("perturbation")["rmse"].mean()
        headroom_per_pert = gm.groupby("perturbation")["headroom"].first()

        per_pert = pd.DataFrame({
            "headroom": headroom_per_pert,
            "rmse": model_rmse,
            "no_change": headroom_per_pert.index.map(nc_map),
        }).dropna()

        if len(per_pert) < 3:
            continue

        # Gated: predict when condition holds, else use no_change
        if mode == "high_predict":
            use_pred = per_pert["headroom"] >= tau
        elif mode == "low_predict":
            use_pred = per_pert["headroom"] < tau
        else:
            raise ValueError(f"Unknown mode: {mode}")

        gated = np.where(use_pred, per_pert["rmse"], per_pert["no_change"])
        coverage = use_pred.mean()

        results.append({
            "model": model,
            "tau": tau,
            "mode": mode,
            "n_perturbations": len(per_pert),
            "always_no_change": per_pert["no_change"].mean(),
            "always_predict": per_pert["rmse"].mean(),
            "gated": gated.mean(),
            "coverage": coverage,
            "vs_no_change": per_pert["no_change"].mean() - gated.mean(),
            "vs_predict": per_pert["rmse"].mean() - gated.mean(),
        })

    return pd.DataFrame(results)


def find_best_tau(benchmark, headroom_map, mode="high_predict"):
    """Grid search for optimal tau per model."""
    all_taus = []
    for model in sorted(set(benchmark["model"])):
        if model == "no_change":
            continue
        # Get valid rows
        gm = benchmark[benchmark["model"] == model].copy()
        gm["headroom"] = gm["perturbation"].map(headroom_map)
        valid = gm[gm["headroom"].notna()]
        if valid.empty:
            continue
        hs = valid.groupby("perturbation")["headroom"].first()

        best_tau, best_vs_nc = None, -np.inf
        for tau in np.linspace(hs.min(), hs.max(), 100):
            r = evaluate_gating(benchmark, headroom_map, tau, mode)
            row = r[r["model"] == model]
            if row.empty:
                continue
            vs_nc = row["vs_no_change"].values[0]
            if vs_nc > best_vs_nc:
                best_vs_nc = vs_nc
                best_tau = tau

        if best_tau is not None:
            all_taus.append({"model": model, "best_tau": best_tau,
                             "best_vs_nc": best_vs_nc, "mode": mode})

    return pd.DataFrame(all_taus)


def main():
    # Load data
    print("Loading leave-study benchmarks...")
    bench = load_all_leave_study_benchmarks()
    print(f"  {len(bench)} rows, {bench['source'].nunique()} sources")
    print(f"  perturbations: {bench['perturbation'].nunique()}")

    hs = pd.read_csv("evidence/combined_headroom_six_datasets_final.tsv", sep="\t")
    hmap = dict(zip(hs["perturbation"], hs["headroom_score"]))
    # Also map cleanup names
    for _, row in hs.iterrows():
        if row["perturbation"] != row.get("target_gene", row["perturbation"]):
            hmap[str(row["target_gene"])] = float(row["headroom_score"])

    # Count matched perturbations
    matched = sum(1 for p in bench["perturbation"].unique() if p in hmap)
    print(f"  matched perturbations: {matched}/{bench['perturbation'].nunique()}")

    # Overall analysis
    print("\n=== Overall leave-study gating (high_predict) ===")
    for tau in np.linspace(0.5, 4.0, 8):
        r = evaluate_gating(bench, hmap, tau, "high_predict")
        if r.empty:
            continue
        # Show aggregate
        best = r.loc[r["vs_predict"].idxmax()]
        print(f"  tau={tau:.1f}: best model={best['model']}, "
              f"vs_nc={best['vs_no_change']:+.4f}, vs_pred={best['vs_predict']:+.4f}, "
              f"coverage={best['coverage']:.0%}")

    # Find best tau per model
    print("\n=== Best tau per model ===")
    best_taus = find_best_tau(bench, hmap, "high_predict")
    best_taus = best_taus.sort_values("best_vs_nc", ascending=False)
    for _, row in best_taus.head(10).iterrows():
        print(f"  {row['model']:<25} tau={row['best_tau']:.2f}, "
              f"vs_nc={row['best_vs_nc']:+.4f}")

    # Detailed best model
    best_model = best_taus.iloc[0]
    best_tau = best_model["best_tau"]
    print(f"\n=== Best overall: {best_model['model']}, tau={best_tau:.2f} ===")
    r = evaluate_gating(bench, hmap, best_tau, "high_predict")
    winner = r[r["model"] == best_model["model"]].iloc[0]
    print(f"  n_perturbations: {int(winner['n_perturbations'])}")
    print(f"  always_no_change: {winner['always_no_change']:.4f}")
    print(f"  always_predict:   {winner['always_predict']:.4f}")
    print(f"  gated:            {winner['gated']:.4f}")
    print(f"  coverage:         {winner['coverage']:.0%}")
    print(f"  vs_no_change:     {winner['vs_no_change']:+.4f}")
    print(f"  vs_predict:       {winner['vs_predict']:+.4f}")

    # Stratified by dataset
    print("\n=== Per-dataset analysis ===")
    for src in sorted(bench["source"].unique()):
        sub = bench[bench["source"] == src]
        sub_matched = sum(1 for p in sub["perturbation"].unique() if p in hmap)
        r = evaluate_gating(sub, hmap, best_tau, "high_predict")
        if r.empty:
            continue
        best_r = r.loc[r["vs_no_change"].idxmax()]
        print(f"  {src}: {sub_matched} matched, n_pert={int(best_r['n_perturbations'])}, "
              f"best={best_r['model']}, vs_nc={best_r['vs_no_change']:+.4f}, "
              f"vs_pred={best_r['vs_predict']:+.4f}")

    # Save results
    r.to_csv("evidence/leave_study_headroom_gated.csv", index=False)
    print("\nSaved evidence/leave_study_headroom_gated.csv")


if __name__ == "__main__":
    main()
