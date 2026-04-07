import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(r"D:\python编程项目\PythonProject13")
PANEL_PATH = PROJECT_ROOT / "data" / "merged" / "city_year_panel.csv"
REPORT_DIR = PROJECT_ROOT / "output" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

report_path = REPORT_DIR / "data_profile.md"

df = pd.read_csv(PANEL_PATH, encoding="utf-8-sig")

lines = []
lines.append("# 当前城市-年份面板数据概况")
lines.append("")
lines.append(f"- 样本行数：{len(df)}")
lines.append(f"- 变量个数：{len(df.columns)}")
lines.append(f"- 覆盖城市数：{df['city'].nunique() if 'city' in df.columns else 'N/A'}")
lines.append(f"- 覆盖年份数：{df['year'].nunique() if 'year' in df.columns else 'N/A'}")

if "year" in df.columns:
    lines.append(f"- 年份范围：{int(df['year'].min())} - {int(df['year'].max())}")

lines.append("")
lines.append("## 一、变量列表")
for col in df.columns:
    miss = int(df[col].isna().sum())
    lines.append(f"- {col}：缺失值 {miss}")

lines.append("")
lines.append("## 二、当前可直接用于基准分析的变量")

candidate_vars = [
    "policy_intensity",
    "policy_shock",
    "policy_count",
    "financial_policy",
    "admin_policy",
    "land_policy",
    "carbon_index",
    "digital_freq",
    "digital_ratio",
    "green_patent"
]

for col in candidate_vars:
    if col in df.columns:
        lines.append(f"- {col}")

lines.append("")
lines.append("## 三、当前最适合先做的模型")
lines.append("- 基准模型：policy_intensity → carbon_index")
lines.append("- 政策类型异质性：financial_policy / admin_policy / land_policy → carbon_index")
lines.append("- 机制扩展：policy_intensity → digital_freq")
lines.append("- 结果变量扩展：policy_intensity → green_patent")

lines.append("")
lines.append("## 四、当前数据上的实际建议")
lines.append("- 先只做城市层分析")
lines.append("- 先不要引入企业层 ESG 与企业能耗")
lines.append("- 先做描述统计、趋势图、散点图")
lines.append("- 再做固定效应回归")
lines.append("- 绿色专利字段需要进一步人工确认")
lines.append("- NDVI 和夜间灯光当前未成功进入主表")

with open(report_path, "w", encoding="utf-8") as f:
    f.write("\\n".join(lines))

print(f"数据概况报告已生成：{report_path}")