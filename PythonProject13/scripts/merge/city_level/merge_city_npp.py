import pandas as pd
import statsmodels.formula.api as smf
from pathlib import Path

PROJECT_ROOT = Path(r"D:\python编程项目\PythonProject13")
panel_path = PROJECT_ROOT / "data" / "merged" / "city_level" / "city_year_panel_with_npp.csv"
out_dir = PROJECT_ROOT / "output" / "tables" / "city_level"
out_dir.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(panel_path, encoding="utf-8-sig")

# 保证 city 是分类变量
df["city"] = df["city"].astype(str)
df["year"] = df["year"].astype(int)

results = []

models = {
    "carbon_index": "carbon_index ~ policy_intensity + C(city) + C(year)",
    "green_patent": "green_patent ~ policy_intensity + C(city) + C(year)",
    "ndvi": "ndvi ~ policy_intensity + C(city) + C(year)",
    "npp": "npp ~ policy_intensity + C(city) + C(year)",
}

for y, formula in models.items():
    if y not in df.columns:
        continue

    sub = df.dropna(subset=[y, "policy_intensity"]).copy()

    if len(sub) == 0:
        continue

    model = smf.ols(formula, data=sub).fit(cov_type="HC1")

    results.append({
        "outcome": y,
        "n_obs": int(model.nobs),
        "coef_policy_intensity": model.params.get("policy_intensity"),
        "se": model.bse.get("policy_intensity"),
        "t": model.tvalues.get("policy_intensity"),
        "p": model.pvalues.get("policy_intensity"),
        "r2": model.rsquared
    })

    with open(out_dir / f"baseline_{y}.txt", "w", encoding="utf-8") as f:
        f.write(model.summary().as_text())

result_df = pd.DataFrame(results)
result_df.to_csv(out_dir / "baseline_results_summary.csv", index=False, encoding="utf-8-sig")

print("已输出：")
print(out_dir / "baseline_results_summary.csv")
for y in models.keys():
    p = out_dir / f"baseline_{y}.txt"
    if p.exists():
        print(p)