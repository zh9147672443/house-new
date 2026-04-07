import sqlite3
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# =========================
# 1. 路径配置
# =========================
DB_PATH = r"D:\python编程项目\PythonProject13\data\raw\sqlite\housing_policy.db"
OUTPUT_DIR = Path(r"D:\python编程项目\PythonProject13\output")
MERGED_DIR = Path(r"D:\python编程项目\PythonProject13\data\merged")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
MERGED_DIR.mkdir(parents=True, exist_ok=True)

# =========================
# 2. 连接数据库
# =========================
conn = sqlite3.connect(DB_PATH)

# 查看所有表
tables = pd.read_sql("SELECT name FROM sqlite_master WHERE type='table';", conn)
print("数据库中的表：")
print(tables)

# =========================
# 3. 读取原始表
# =========================
policy = pd.read_sql("SELECT * FROM policy_measures;", conn)
carbon = pd.read_sql("SELECT * FROM city_carbon_reduction;", conn)
digital = pd.read_sql("SELECT * FROM digital_infra_freq;", conn)

# green_patent 先读出来做检查，但先不强依赖
try:
    green_patent = pd.read_sql("SELECT * FROM green_patent;", conn)
except Exception:
    green_patent = pd.DataFrame()

# firm_energy 先读出来备用，不参加当前城市层主表
try:
    firm_energy = pd.read_sql("SELECT * FROM firm_energy_green;", conn)
except Exception:
    firm_energy = pd.DataFrame()

conn.close()

print("\npolicy_measures 原始列名：")
print(policy.columns.tolist())

print("\ncity_carbon_reduction 原始列名：")
print(carbon.columns.tolist())

print("\ndigital_infra_freq 原始列名：")
print(digital.columns.tolist())

if not green_patent.empty:
    print("\ngreen_patent 原始列名：")
    print(green_patent.columns.tolist())

# =========================
# 4. 通用列名清洗
# =========================
def clean_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = (
        pd.Index(df.columns)
        .astype(str)
        .str.strip()
        .str.replace("\n", "", regex=False)
        .str.replace("\r", "", regex=False)
        .str.replace(" ", "", regex=False)
    )
    # 删除类似 Unnamed: 6 这种无效列
    df = df.loc[:, ~df.columns.str.contains("^Unnamed", case=False, regex=True)]
    return df

policy = clean_columns(policy)
carbon = clean_columns(carbon)
digital = clean_columns(digital)

if not green_patent.empty:
    green_patent = clean_columns(green_patent)

if not firm_energy.empty:
    firm_energy = clean_columns(firm_energy)

# =========================
# 5. 重命名关键列
# =========================
policy_rename_map = {
    "城市": "city",
    "年份": "year",
    "tool": "tool",
    "op": "op",
    "value": "value",
    "unit": "unit",
    "公布日期": "announce_date",
    "施行日期": "date",
    "省份": "province"
}
policy = policy.rename(columns=policy_rename_map)

carbon_rename_map = {
    "城市": "city",
    "年份": "year",
    "减污降碳水平": "carbon_index",
    "省份": "province"
}
carbon = carbon.rename(columns=carbon_rename_map)

digital_rename_map = {
    "城市": "city",
    "年份": "year",
    "城市编码": "city_code",
    "新型数字基础设施相关的关键词总词频": "digital_freq",
    "新型数字基础设施词频占比": "digital_ratio",
    "工作报告总词数": "report_total_words"
}
digital = digital.rename(columns=digital_rename_map)

# green_patent 字段名不规范，先尽量识别
if not green_patent.empty:
    green_patent_rename_map = {
        "Pfgrtn": "city",
        "Year": "year",
        "Ugrmg": "green_patent",
        "Ingrvg": "green_patent_alt1",
        "Ugrmgrt": "green_patent_ratio",
        "Ingrvgrt": "green_invention_ratio",
        "Prgrvn": "province"
    }
    green_patent = green_patent.rename(columns=green_patent_rename_map)

print("\n重命名后 policy 列名：")
print(policy.columns.tolist())

print("\n重命名后 carbon 列名：")
print(carbon.columns.tolist())

print("\n重命名后 digital 列名：")
print(digital.columns.tolist())

if not green_patent.empty:
    print("\n重命名后 green_patent 列名：")
    print(green_patent.columns.tolist())
    print("\ngreen_patent 前5行：")
    print(green_patent.head())

# =========================
# 6. 如果 policy 没有 year，但有 date，就从 date 提取 year
# =========================
if "year" not in policy.columns and "date" in policy.columns:
    policy["year"] = pd.to_datetime(policy["date"], errors="coerce").dt.year

# =========================
# 7. 检查 policy 关键字段
# =========================
required_cols = ["city", "year"]
missing_required = [c for c in required_cols if c not in policy.columns]
if missing_required:
    raise ValueError(f"policy_measures 缺少关键字段，当前无法继续：{missing_required}")

# 统一 year
policy["year"] = pd.to_numeric(policy["year"], errors="coerce")
policy = policy.dropna(subset=["city", "year"])
policy["city"] = policy["city"].astype(str).str.strip()
policy["year"] = policy["year"].astype(int)

# =========================
# 8. 构造政策方向 direction
# 收紧 = +1，放松 = -1，其余 = 0
# =========================
if "op" in policy.columns:
    policy["op"] = policy["op"].astype(str)

    tighten_keywords = ["提高", "收紧", "限制", "上调", "加强", "从严", "增加", "暂停", "严控", "严查"]
    loosen_keywords = ["降低", "放松", "下调", "放宽", "优化", "取消", "支持", "鼓励", "减免"]

    def classify_direction(x: str) -> int:
        if any(k in x for k in tighten_keywords):
            return 1
        if any(k in x for k in loosen_keywords):
            return -1
        return 0

    policy["direction"] = policy["op"].apply(classify_direction)
else:
    policy["direction"] = 0

# =========================
# 9. 构造 value
# 如果没有 value，就统一记 1
# =========================
if "value" not in policy.columns:
    policy["value"] = 1

policy["value"] = pd.to_numeric(policy["value"], errors="coerce").fillna(1)

# 过大异常值简单截尾，避免极端数值毁掉强度
upper_bound = policy["value"].quantile(0.99)
if pd.notna(upper_bound) and upper_bound > 0:
    policy["value"] = np.where(policy["value"] > upper_bound, upper_bound, policy["value"])

# =========================
# 10. 构造政策强度、政策冲击、政策类型
# =========================
tmp = policy.copy()
tmp["weighted"] = tmp["direction"] * tmp["value"]

policy_intensity = (
    tmp.groupby(["city", "year"], as_index=False)
    .agg(
        policy_intensity=("weighted", "sum"),
        policy_count=("weighted", "size"),
        policy_tighten_count=("direction", lambda x: (x == 1).sum()),
        policy_loosen_count=("direction", lambda x: (x == -1).sum())
    )
)

policy_intensity["policy_shock"] = (policy_intensity["policy_count"] > 0).astype(int)
policy_intensity["policy_tighten_shock"] = (policy_intensity["policy_tighten_count"] > 0).astype(int)

if "tool" in policy.columns:
    tool_series = policy["tool"].astype(str)

    policy_type = (
        policy.assign(
            financial_policy=tool_series.str.contains("金融", na=False).astype(int),
            admin_policy=tool_series.str.contains("行政", na=False).astype(int),
            land_policy=tool_series.str.contains("土地", na=False).astype(int)
        )
        .groupby(["city", "year"], as_index=False)[["financial_policy", "admin_policy", "land_policy"]]
        .sum()
    )
else:
    policy_type = policy_intensity[["city", "year"]].copy()
    policy_type["financial_policy"] = 0
    policy_type["admin_policy"] = 0
    policy_type["land_policy"] = 0

print("\npolicy_intensity 前5行：")
print(policy_intensity.head())

# =========================
# 11. 处理 outcome/机制表
# =========================
def prepare_city_year_panel(
    df: pd.DataFrame,
    city_candidates: list,
    year_candidates: list,
    value_candidates: list,
    out_name: str
):
    if df.empty:
        print(f"{out_name} 为空，跳过")
        return None

    df = df.copy()

    city_col = next((c for c in city_candidates if c in df.columns), None)
    year_col = next((c for c in year_candidates if c in df.columns), None)
    value_col = next((c for c in value_candidates if c in df.columns), None)

    if city_col is None or year_col is None or value_col is None:
        print(f"{out_name} 缺少必要字段，跳过。city={city_col}, year={year_col}, value={value_col}")
        return None

    out = df[[city_col, year_col, value_col]].copy()
    out.columns = ["city", "year", out_name]

    out["city"] = out["city"].astype(str).str.strip()
    out["year"] = pd.to_numeric(out["year"], errors="coerce")
    out[out_name] = pd.to_numeric(out[out_name], errors="coerce")

    out = out.dropna(subset=["city", "year"])
    out["year"] = out["year"].astype(int)

    # 如有重复，按 city-year 求均值
    out = out.groupby(["city", "year"], as_index=False)[out_name].mean()
    return out

carbon_panel = prepare_city_year_panel(
    carbon,
    city_candidates=["city", "城市"],
    year_candidates=["year", "年份"],
    value_candidates=["carbon_index", "减污降碳水平"],
    out_name="carbon_index"
)

digital_freq_panel = prepare_city_year_panel(
    digital,
    city_candidates=["city", "城市"],
    year_candidates=["year", "年份"],
    value_candidates=["digital_freq", "新型数字基础设施相关的关键词总词频"],
    out_name="digital_freq"
)

digital_ratio_panel = prepare_city_year_panel(
    digital,
    city_candidates=["city", "城市"],
    year_candidates=["year", "年份"],
    value_candidates=["digital_ratio", "新型数字基础设施词频占比"],
    out_name="digital_ratio"
)

green_patent_panel = None
if not green_patent.empty:
    green_patent_panel = prepare_city_year_panel(
        green_patent,
        city_candidates=["city", "Pfgrtn"],
        year_candidates=["year", "Year"],
        value_candidates=["green_patent", "green_patent_alt1", "Ugrmg", "Ingrvg"],
        out_name="green_patent"
    )

# =========================
# 12. 合并城市-年份主表
# =========================
panel = policy_intensity.merge(policy_type, on=["city", "year"], how="left")

if carbon_panel is not None:
    panel = panel.merge(carbon_panel, on=["city", "year"], how="left")

if digital_freq_panel is not None:
    panel = panel.merge(digital_freq_panel, on=["city", "year"], how="left")

if digital_ratio_panel is not None:
    panel = panel.merge(digital_ratio_panel, on=["city", "year"], how="left")

if green_patent_panel is not None:
    panel = panel.merge(green_patent_panel, on=["city", "year"], how="left")

panel = panel.sort_values(["city", "year"]).reset_index(drop=True)

print("\n合并后 panel 前10行：")
print(panel.head(10))

print("\npanel 列名：")
print(panel.columns.tolist())

print("\npanel 缺失情况：")
print(panel.isna().sum())

# =========================
# 13. 保存结果
# =========================
panel.to_csv(MERGED_DIR / "city_year_panel.csv", index=False, encoding="utf-8-sig")
policy.to_csv(MERGED_DIR / "policy_cleaned.csv", index=False, encoding="utf-8-sig")
policy_intensity.to_csv(MERGED_DIR / "policy_intensity_ct.csv", index=False, encoding="utf-8-sig")

print(f"\n已保存: {MERGED_DIR / 'city_year_panel.csv'}")
print(f"已保存: {MERGED_DIR / 'policy_cleaned.csv'}")
print(f"已保存: {MERGED_DIR / 'policy_intensity_ct.csv'}")

# =========================
# 14. 基础绘图
# =========================
plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "Arial Unicode MS", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

# 图1：年度平均政策强度
year_avg = panel.groupby("year", as_index=False)["policy_intensity"].mean()

plt.figure(figsize=(10, 6))
plt.plot(year_avg["year"], year_avg["policy_intensity"])
plt.title("各年份平均政策强度")
plt.xlabel("年份")
plt.ylabel("政策强度")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "policy_intensity_by_year.png", dpi=300)
plt.close()

# 图2：政策强度 vs 减污降碳水平
if "carbon_index" in panel.columns:
    plot_df = panel.dropna(subset=["policy_intensity", "carbon_index"])
    if len(plot_df) > 0:
        plt.figure(figsize=(8, 6))
        plt.scatter(plot_df["policy_intensity"], plot_df["carbon_index"], alpha=0.6)
        plt.title("政策强度与减污降碳水平")
        plt.xlabel("政策强度")
        plt.ylabel("减污降碳水平")
        plt.tight_layout()
        plt.savefig(OUTPUT_DIR / "policy_vs_carbon.png", dpi=300)
        plt.close()

# 图3：政策冲击城市数量随时间变化
shock_by_year = panel.groupby("year", as_index=False)["policy_shock"].sum()

plt.figure(figsize=(10, 6))
plt.plot(shock_by_year["year"], shock_by_year["policy_shock"])
plt.title("各年份发生政策冲击的城市数量")
plt.xlabel("年份")
plt.ylabel("城市数量")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "policy_shock_city_count_by_year.png", dpi=300)
plt.close()

# 图4：如果有数字基础设施，画相关散点图
if "digital_freq" in panel.columns:
    plot_df2 = panel.dropna(subset=["policy_intensity", "digital_freq"])
    if len(plot_df2) > 0:
        plt.figure(figsize=(8, 6))
        plt.scatter(plot_df2["policy_intensity"], plot_df2["digital_freq"], alpha=0.6)
        plt.title("政策强度与数字基础设施词频")
        plt.xlabel("政策强度")
        plt.ylabel("数字基础设施词频")
        plt.tight_layout()
        plt.savefig(OUTPUT_DIR / "policy_vs_digital_freq.png", dpi=300)
        plt.close()

print(f"\n图已输出到: {OUTPUT_DIR}")

# =========================
# 15. 简单统计输出
# =========================
print("\n描述性统计：")
desc_cols = [c for c in [
    "policy_intensity", "policy_count", "policy_shock",
    "financial_policy", "admin_policy", "land_policy",
    "carbon_index", "digital_freq", "digital_ratio", "green_patent"
] if c in panel.columns]

if desc_cols:
    print(panel[desc_cols].describe())
else:
    print("暂无可统计字段")

print("\n脚本运行完成。")