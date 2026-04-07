import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

PROJECT_ROOT = Path(r"D:\python编程项目\PythonProject13")
panel_path = PROJECT_ROOT / "data" / "merged" / "city_level" / "city_year_panel_with_npp.csv"
fig_dir = PROJECT_ROOT / "output" / "figures" / "city_level"
fig_dir.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(panel_path, encoding="utf-8-sig")

plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "Arial Unicode MS", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

# 1. 政策强度年度趋势图
year_avg = df.groupby("year", as_index=False)["policy_intensity"].mean()
plt.figure(figsize=(10, 6))
plt.plot(year_avg["year"], year_avg["policy_intensity"])
plt.title("各年份平均政策强度")
plt.xlabel("年份")
plt.ylabel("政策强度")
plt.tight_layout()
plt.savefig(fig_dir / "policy_intensity_by_year.png", dpi=300)
plt.close()

# 2. 政策强度 vs carbon_index
if "carbon_index" in df.columns:
    plot_df = df.dropna(subset=["policy_intensity", "carbon_index"])
    if len(plot_df) > 0:
        plt.figure(figsize=(8, 6))
        plt.scatter(plot_df["policy_intensity"], plot_df["carbon_index"], alpha=0.5)
        plt.title("政策强度与减污降碳水平")
        plt.xlabel("政策强度")
        plt.ylabel("减污降碳水平")
        plt.tight_layout()
        plt.savefig(fig_dir / "policy_vs_carbon_index.png", dpi=300)
        plt.close()

# 3. 政策强度 vs green_patent
if "green_patent" in df.columns:
    plot_df = df.dropna(subset=["policy_intensity", "green_patent"])
    if len(plot_df) > 0:
        plt.figure(figsize=(8, 6))
        plt.scatter(plot_df["policy_intensity"], plot_df["green_patent"], alpha=0.5)
        plt.title("政策强度与绿色专利")
        plt.xlabel("政策强度")
        plt.ylabel("绿色专利")
        plt.tight_layout()
        plt.savefig(fig_dir / "policy_vs_green_patent.png", dpi=300)
        plt.close()

# 4. 政策强度 vs NDVI
if "ndvi" in df.columns:
    plot_df = df.dropna(subset=["policy_intensity", "ndvi"])
    if len(plot_df) > 0:
        plt.figure(figsize=(8, 6))
        plt.scatter(plot_df["policy_intensity"], plot_df["ndvi"], alpha=0.5)
        plt.title("政策强度与NDVI")
        plt.xlabel("政策强度")
        plt.ylabel("NDVI")
        plt.tight_layout()
        plt.savefig(fig_dir / "policy_vs_ndvi.png", dpi=300)
        plt.close()

# 5. 政策强度 vs NPP
if "npp" in df.columns:
    plot_df = df.dropna(subset=["policy_intensity", "npp"])
    if len(plot_df) > 0:
        plt.figure(figsize=(8, 6))
        plt.scatter(plot_df["policy_intensity"], plot_df["npp"], alpha=0.5)
        plt.title("政策强度与NPP")
        plt.xlabel("政策强度")
        plt.ylabel("NPP")
        plt.tight_layout()
        plt.savefig(fig_dir / "policy_vs_npp.png", dpi=300)
        plt.close()

# 6. 政策冲击城市数量年度变化
shock_by_year = df.groupby("year", as_index=False)["policy_shock"].sum()
plt.figure(figsize=(10, 6))
plt.plot(shock_by_year["year"], shock_by_year["policy_shock"])
plt.title("各年份发生政策冲击的城市数量")
plt.xlabel("年份")
plt.ylabel("城市数量")
plt.tight_layout()
plt.savefig(fig_dir / "policy_shock_city_count_by_year.png", dpi=300)
plt.close()

print("图表已输出到：", fig_dir)