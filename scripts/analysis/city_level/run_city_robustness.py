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

# 稳健性：替换核心解释变量
models = {
    "policy_shock_model": {
        "formula": "carbon_index ~ policy_shock + C(city) + C(year)",
        "main_var": "policy_shock"
    },
    "policy_count_model": {
        "formula": "carbon_index ~ policy_count + C(city) + C(year)",
        "main_var": "policy_count"
    },
    "policy_tighten_count_model": {
        "formula": "carbon_index ~ policy_tighten_count + C(city) + C(year)",
        "main_var": "policy_tighten_count"
    }
}

for model_name, spec in models.items():
    formula = spec["formula"]
    main_var = spec["main_var"]

    sub = df.dropna(subset=["carbon_index", main_var]).copy()

    if len(sub) == 0:
        print(f"{model_name} 无可用样本，跳过")
        continue

    model = smf.ols(formula, data=sub).fit(cov_type="HC1")

    coef = model.params.get(main_var, None)
    se = model.bse.get(main_var, None)
    t = model.tvalues.get(main_var, None)
    p = model.pvalues.get(main_var, None)

    results.append({
        "model": model_name,
        "main_var": main_var,
        "n_obs": int(model.nobs),
        "coef": coef,
        "se": se,
        "t": t,
        "p": p,
        "r2": model.rsquared
    })

    with open(out_dir / f"{model_name}.txt", "w", encoding="utf-8") as f:
        f.write(model.summary().as_text())

result_df = pd.DataFrame(results)
result_path = out_dir / "robustness_results_summary.csv"
result_df.to_csv(result_path, index=False, encoding="utf-8-sig")

print("已输出：")
print(result_path)
for model_name in models.keys():
    p = out_dir / f"{model_name}.txt"
    if p.exists():
        print(p)