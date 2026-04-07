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

mechanism_models = {
    "digital_freq": "digital_freq ~ policy_intensity + C(city) + C(year)",
    "digital_ratio": "digital_ratio ~ policy_intensity + C(city) + C(year)",
}

for mech_var, formula in mechanism_models.items():
    if mech_var not in df.columns:
        continue

    sub = df.dropna(subset=[mech_var, "policy_intensity"]).copy()

    if len(sub) == 0:
        print(f"{mech_var} 无可用样本，跳过")
        continue

    model = smf.ols(formula, data=sub).fit(cov_type="HC1")

    coef = model.params.get("policy_intensity", None)
    se = model.bse.get("policy_intensity", None)
    t = model.tvalues.get("policy_intensity", None)
    p = model.pvalues.get("policy_intensity", None)

    results.append({
        "mechanism_var": mech_var,
        "n_obs": int(model.nobs),
        "coef_policy_intensity": coef,
        "se": se,
        "t": t,
        "p": p,
        "r2": model.rsquared
    })

    with open(out_dir / f"mechanism_{mech_var}.txt", "w", encoding="utf-8") as f:
        f.write(model.summary().as_text())

result_df = pd.DataFrame(results)
result_path = out_dir / "mechanism_results_summary.csv"
result_df.to_csv(result_path, index=False, encoding="utf-8-sig")

print("已输出：")
print(result_path)
for mech_var in mechanism_models.keys():
    p = out_dir / f"mechanism_{mech_var}.txt"
    if p.exists():
        print(p)