"""Full headroom stratification: combine PerturbShift-UQ multi-model benchmark
with Norman 2019 leave-target-out results to cover the complete headroom spectrum.

This proves the Ahlmann-Eltze explanation: low-headroom -> models fail,
high-headroom -> models are DIFFERENT from each other and some beat baselines.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
from scipy.stats import pearsonr


def load_perturbshift_benchmarks(reports_dir="reports"):
    rows = []
    for bench in sorted(Path(reports_dir).glob("**/benchmark_results.csv")):
        parent = bench.parent.name
        if "seed" in parent and "summary" not in parent:
            continue
        try:
            df = pd.read_csv(bench)
            if "perturbation" not in df.columns and "unit_id" in df.columns:
                df["perturbation"] = df["unit_id"].apply(
                    lambda x: (
                        str(x).split("|")[3]
                        if "|" in str(x) and len(str(x).split("|")) >= 4
                        else None
                    )
                )
            df["source"] = "PerturbShift-UQ"
            df["eval_type"] = "multi-model OOD"
            rows.append(df)
        except (OSError, ValueError, KeyError):
            continue
    return pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()

def load_norman_results():
    """Convert comprehensive_evaluation_results to benchmark-like format."""
    df = pd.read_csv("evidence/comprehensive_evaluation_results.csv")
    # Each row = (seed, held_out, subset, model_rmse...)
    # Convert to model-perturbation rows
    rows = []
    for _, row in df.iterrows():
        pert = row["held_out"]
        subset = row["subset"]
        ng = int(row["n_genes_subset"])
        for model_name, rmse_col in [
            ("no_change", "rmse_no_change"),
            ("mean_predictor", "rmse_mean_pred"),
            ("pgaa_prior", "rmse_pgaa_prior"),
            ("ridge", "rmse_ridge"),
        ]:
            rows.append({
                "perturbation": pert,
                "model": model_name,
                "rmse": float(row[rmse_col]),
                "source": "Norman 2019 leave-target-out",
                "eval_type": f"gene-level ({subset}, n={ng})",
                "seed": int(row["seed"]),
                "subset": subset,
            })
    return pd.DataFrame(rows)

def main():
    hs = pd.read_csv("evidence/combined_headroom_six_datasets_final.tsv", sep="\t")
    hmap = dict(zip(hs["perturbation"], hs["headroom_score"]))
    for _, row in hs.iterrows():
        if "target_gene" in row and pd.notna(row["target_gene"]):
            hmap[str(row["target_gene"])] = float(row["headroom_score"])

    # Load PerturbShift-UQ
    psq = load_perturbshift_benchmarks()
    psq["headroom"] = psq["perturbation"].map(hmap)
    psq_valid = psq[psq["headroom"].notna() & (psq["model"] != "no_change")].copy()

    # Load Norman 2019
    norman = load_norman_results()
    norman["headroom"] = norman["perturbation"].map(hmap)
    norman_valid = norman[norman["headroom"].notna() & (norman["model"] != "no_change")].copy()

    # For Norman, compute overreach relative to no_change
    nc_norman = (
        norman[norman["model"] == "no_change"]
        .groupby(["perturbation", "seed", "subset"])["rmse"]
        .mean()
    )
    norman_valid = norman_valid.merge(
        nc_norman.reset_index().rename(columns={"rmse": "no_change_rmse"}),
        on=["perturbation", "seed", "subset"], how="left"
    )
    norman_valid["overreach"] = norman_valid["rmse"] - norman_valid["no_change_rmse"]

    # For PSQ, compute overreach
    nc_psq = psq[psq["model"] == "no_change"].groupby("perturbation")["rmse"].mean()
    psq_valid["no_change_rmse"] = psq_valid["perturbation"].map(nc_psq)
    psq_valid["overreach"] = psq_valid["rmse"] - psq_valid["no_change_rmse"]

    # Combine
    psq_valid["dataset"] = "PerturbShift-UQ"
    norman_valid["dataset"] = "Norman 2019"
    combined = pd.concat([psq_valid, norman_valid], ignore_index=True)

    # === FULL STRATIFICATION ===
    print("="*70)
    print("COMPLETE HEADROOM STRATIFICATION")
    print("(PerturbShift-UQ + Norman 2019 leave-target-out)")
    print("="*70)

    strata = [
        ("Null-dominated (H < 1)", 0, 1),
        ("Near-null (1 <= H < 2)", 1, 2),
        ("Weak signal (2 <= H < 4)", 2, 4),
        ("Moderate signal (4 <= H < 8)", 4, 8),
        ("Strong signal (H >= 8)", 8, 100),
    ]

    strata_rows = []
    for label, lo, hi in strata:
        sub = combined[(combined["headroom"] >= lo) & (combined["headroom"] < hi)]
        if len(sub) == 0:
            print(f"\n{label}: NO DATA")
            strata_rows.append({"stratum": label, "n": 0})
            continue

        n_models = sub["model"].nunique()
        n_pert = sub["perturbation"].nunique()
        avg_overreach = sub["overreach"].mean()
        pct_beat = 100 * (sub["overreach"] < 0).mean()

        # Best model in this stratum
        best = sub.groupby("model")["overreach"].mean().idxmin()
        best_val = sub.groupby("model")["overreach"].mean().min()

        print(f"\n{label}:")
        print(f"  {len(sub)} evaluations, {n_pert} perturbations, {n_models} models")
        print(f"  Mean overreach: {avg_overreach:+.4f}")
        print(f"  % beat no_change: {pct_beat:.1f}%")
        print(f"  Best model: {best} ({best_val:+.4f})")
        print(f"  Perturbations: {sorted(sub['perturbation'].unique())}")
        print(f"  Datasets: {sorted(sub['dataset'].unique())}")

        strata_rows.append({
            "stratum": label,
            "n_evaluations": len(sub),
            "n_perturbations": n_pert,
            "n_models": n_models,
            "mean_overreach": avg_overreach,
            "pct_beat_nc": pct_beat,
            "best_model": best,
            "best_overreach": best_val,
            "headroom_min": lo,
            "headroom_max": hi,
        })

    # === THE KEY TABLE ===
    print(f"\n{'='*70}")
    print("KEY TABLE: Model performance vs headroom (for manuscript)")
    print(f"{'='*70}")
    print(
        f"{'Stratum':<30} {'headroom':>8} {'n_eval':>6} "
        f"{'overreach':>10} {'%beat_nc':>8} {'best_model':<15}"
    )
    print("-"*80)
    for r in strata_rows:
        if r["n_evaluations"] > 0:
            print(
                f"{r['stratum']:<30} {r['headroom_min']:.0f}-{r['headroom_max']:.0f} "
                f"{r['n_evaluations']:>6} {r['mean_overreach']:>+10.4f} "
                f"{r['pct_beat_nc']:>7.1f}% {r['best_model']:<15}"
            )

    # === Overall correlation across combined data ===
    r_all, p_all = pearsonr(combined["headroom"], combined["overreach"])
    print(f"\nOverall: headroom vs overreach r={r_all:.3f}, p={p_all:.2g} (n={len(combined)})")

    # === Per-model analysis in Norman high-headroom ===
    norman_high = norman_valid[norman_valid["headroom"] >= 4]
    if len(norman_high) > 0:
        print(f"\n{'='*70}")
        print("NORMAN 2019 HIGH-HEADROOM (H>=4): MODEL COMPARISON")
        print(f"{'='*70}")
        for model in sorted(norman_high["model"].unique()):
            sub = norman_high[norman_high["model"] == model]
            avg_o = sub["overreach"].mean()
            pct_beat = 100 * (sub["overreach"] < 0).mean()
            print(f"  {model:<20}: overreach={avg_o:+.4f}, beat_nc={pct_beat:.0f}%, n={len(sub)}")

    # Save
    pd.DataFrame(strata_rows).to_csv("evidence/headroom_stratification_table.csv", index=False)
    combined.to_csv("evidence/combined_stratification_data.csv", index=False)
    print("\nWrote evidence/headroom_stratification_table.csv")
    print("Wrote evidence/combined_stratification_data.csv")

if __name__ == "__main__":
    main()
