import pandas as pd
import scipy.stats as stats

merged = pd.read_csv("/tmp/merged_all_benchmarks.csv")
subset = merged[merged["model"].isin(["no_change", "context_residual"])]
subset = subset[subset["headroom_score"].notna()]
pivot = (
    subset.pivot_table(
        index=["unit_id", "headroom_score", "matched_perturbation", "run_dir"],
        columns="model",
        values="rmse",
    )
    .reset_index()
    .dropna()
)
pivot["rmse_difference"] = pivot["context_residual"] - pivot["no_change"]

pivot["dataset"] = pivot["run_dir"].str.extract(
    r"(Papalexi|Schraivogel|DatlingerBock2017|DatlingerBock2021)"
)
print("Correlation by dataset:")
for ds, group in pivot.groupby("dataset"):
    if len(group) < 5:
        continue
    r, p = stats.pearsonr(group["headroom_score"], group["rmse_difference"])
    print(f"  {ds}: n={len(group)}, r={r:.3f}, p={p:.3g}")

pivot["split"] = "other"
pivot.loc[pivot["run_dir"].str.contains("leave_study"), "split"] = "leave_study"
pivot.loc[pivot["run_dir"].str.contains(r"real_[a-z]+_seed"), "split"] = "single_study"
print("\nCorrelation by split family:")
for split, group in pivot.groupby("split"):
    if len(group) < 5:
        continue
    r, p = stats.pearsonr(group["headroom_score"], group["rmse_difference"])
    print(f"  {split}: n={len(group)}, r={r:.3f}, p={p:.3g}")
