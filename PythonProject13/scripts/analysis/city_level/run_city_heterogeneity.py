import pandas as pd
import statsmodels.formula.api as smf
from pathlib import Path

PROJECT_ROOT = Path(r"D:\python编程项目\PythonProject13")
panel_path = PROJECT_ROOT / "data" / "merged" / "city_level" / "city_year_panel_with_npp.csv"
out_dir = PROJECT_ROOT / "output" / "tables" / "city_level"
out_dir.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(panel_path, encoding="utf-8-sig")

df["city"] = df["city"].astype(str)
df["year"] = df["year"].astype(int)

results = []

# 以中位数划分高低 NPP
if "npp" not in df.columns:
    raise ValueError("主表中不存在 npp，无法做异质性分析")

median_npp = df["npp"].median(skipna=True)
df["high_npp"] = (df["npp"] > median_npp).astype(int)

groups = {
    "low_npp": df[df["high_npp"] == 0].copy(),
    "high_npp": df[df["high_npp"] == 1].copy()
}

for group_name, sub in groups.items():
    sub = sub.dropna(subset=["carbon_index", "policy_intensity"]).copy()

    if len(sub) == 0:
        print(f"{group_name} 无可用样本，跳过")
        continue

    model = smf.ols(
        "carbon_index ~ policy_intensity + C(city) + C(year)",
        data=sub
    ).fit(cov_type="HC1")

    coef = model.params.get("policy_intensity", None)
    se = model.bse.get("policy_intensity", None)
    t = model.tvalues.get("policy_intensity", None)
    p = model.pvalues.get("policy_intensity", None)

    results.append({
        "group": group_name,
        "n_obs": int(model.nobs),
        "coef_policy_intensity": coef,
        "se": se,
        "t": t,
        "p": p,
        "r2": model.rsquared
    })

    with open(out_dir / f"heterogeneity_{group_name}.txt", "w", encoding="utf-8") as f:
        f.write(model.summary().as_text())

result_df = pd.DataFrame(results)
result_path = out_dir / "heterogeneity_results_summary.csv"
result_df.to_csv(result_path, index=False, encoding="utf-8-sig")

print("已输出：")
print(result_path)
for group_name in groups.keys():
    p = out_dir / f"heterogeneity_{group_name}.txt"
    if p.exists():
        print(p)