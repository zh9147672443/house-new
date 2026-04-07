import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(r"D:\python编程项目\PythonProject13")
panel_path = PROJECT_ROOT / "data" / "merged" / "city_level" / "city_year_panel_with_npp.csv"
out_dir = PROJECT_ROOT / "output" / "reports"
out_dir.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(panel_path, encoding="utf-8-sig")

print("样本行数:", len(df))
print("变量个数:", len(df.columns))
print("列名:")
print(df.columns.tolist())

target_cols = ["npp", "ndvi", "forest_cover", "carbon_index", "green_patent", "digital_freq"]
print("\n关键变量缺失情况:")
for col in target_cols:
    if col in df.columns:
        print(f"{col}: 缺失 {df[col].isna().sum()} / 非缺失 {df[col].notna().sum()}")
    else:
        print(f"{col}: 不存在")

if "year" in df.columns:
    print("\n年份范围:", int(df["year"].min()), "-", int(df["year"].max()))
    print("\n各年份样本量:")
    print(df["year"].value_counts().sort_index())

if "city" in df.columns:
    print("\n城市数:", df["city"].nunique())

# 看 NPP / NDVI / 森林覆盖率 是否真的合并进来了
for col in ["npp", "ndvi", "forest_cover"]:
    if col in df.columns:
        print(f"\n{col} 前10个非缺失样本:")
        print(df.loc[df[col].notna(), ["city", "year", col]].head(10))

# 输出一份概况表
summary_rows = []
for col in df.columns:
    summary_rows.append({
        "variable": col,
        "missing": int(df[col].isna().sum()),
        "non_missing": int(df[col].notna().sum())
    })

summary_df = pd.DataFrame(summary_rows)
summary_path = out_dir / "city_year_panel_with_npp_profile.csv"
summary_df.to_csv(summary_path, index=False, encoding="utf-8-sig")

print(f"\n已输出概况表: {summary_path}")