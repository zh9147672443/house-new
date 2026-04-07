import os
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(r"D:\python编程项目\PythonProject13")

# =========================
# 1. 需要创建的目录
# =========================
folders = [
    # 原始数据
    "data/raw/excel/new_data",          # 新增Excel统一先放这里
    "data/raw/excel/new_data/npp",
    "data/raw/excel/new_data/ndvi",
    "data/raw/excel/new_data/forest",
    "data/raw/excel/new_data/green_innovation",
    "data/raw/excel/new_data/patent",
    "data/raw/excel/new_data/energy",
    "data/raw/excel/new_data/macro",
    "data/raw/excel/new_data/night_light",
    "data/raw/excel/new_data/penalty",
    "data/raw/excel/new_data/other",

    # 清洗后的中间数据
    "data/processed/npp",
    "data/processed/ndvi",
    "data/processed/forest",
    "data/processed/green_innovation",
    "data/processed/patent",
    "data/processed/energy",
    "data/processed/macro",
    "data/processed/night_light",
    "data/processed/penalty",
    "data/processed/other",

    # 最终合并数据
    "data/merged/city_level",
    "data/merged/firm_level",

    # 清洗脚本
    "scripts/clean/npp",
    "scripts/clean/ndvi",
    "scripts/clean/forest",
    "scripts/clean/green_innovation",
    "scripts/clean/patent",
    "scripts/clean/energy",
    "scripts/clean/macro",
    "scripts/clean/night_light",
    "scripts/clean/penalty",
    "scripts/clean/other",

    # 合并脚本
    "scripts/merge/city_level",
    "scripts/merge/firm_level",

    # 分析脚本
    "scripts/analysis/city_level",
    "scripts/analysis/firm_level",
    "scripts/analysis/reports",

    # 输出
    "output/tables/city_level",
    "output/tables/firm_level",
    "output/figures/city_level",
    "output/figures/firm_level",
    "output/reports",
]

# =========================
# 2. 可选：创建空白脚本文件
# =========================
files = [
    # NPP
    "scripts/clean/npp/build_npp_panel.py",

    # NDVI
    "scripts/clean/ndvi/build_ndvi_panel.py",

    # 森林覆盖率
    "scripts/clean/forest/build_forest_panel.py",

    # 绿色创新
    "scripts/clean/green_innovation/build_green_innovation_panel.py",

    # 专利
    "scripts/clean/patent/build_patent_panel.py",

    # 能源
    "scripts/clean/energy/build_energy_panel.py",

    # 夜间灯光
    "scripts/clean/night_light/build_night_light_panel.py",

    # 环保处罚
    "scripts/clean/penalty/build_penalty_panel.py",

    # 宏观控制变量
    "scripts/clean/macro/build_macro_panel.py",

    # 合并脚本
    "scripts/merge/city_level/merge_city_level_panel.py",
    "scripts/merge/firm_level/merge_firm_level_panel.py",

    # 分析脚本
    "scripts/analysis/city_level/run_city_baseline.py",
    "scripts/analysis/city_level/run_city_mechanism.py",
    "scripts/analysis/city_level/run_city_heterogeneity.py",
    "scripts/analysis/firm_level/run_firm_baseline.py",
    "scripts/analysis/reports/write_data_notes.py",

    # 说明文件
    "output/reports/README_data_structure.txt",
]

# =========================
# 3. 创建目录
# =========================
for folder in folders:
    folder_path = PROJECT_ROOT / folder
    folder_path.mkdir(parents=True, exist_ok=True)
    print(f"已创建目录: {folder_path}")

# =========================
# 4. 创建空文件
# =========================
for file in files:
    file_path = PROJECT_ROOT / file
    if not file_path.exists():
        file_path.touch()
        print(f"已创建文件: {file_path}")

# =========================
# 5. 生成目录说明
# =========================
readme_path = PROJECT_ROOT / "output/reports/README_data_structure.txt"
readme_content = """
【数据目录使用规则】

1. 所有新增原始Excel先放到：
   data/raw/excel/new_data/

2. 然后按主题分类放入：
   - npp
   - ndvi
   - forest
   - green_innovation
   - patent
   - energy
   - macro
   - night_light
   - penalty
   - other

3. 每类数据单独写一个清洗脚本，输出到：
   data/processed/对应主题/

4. 最终城市层面板放到：
   data/merged/city_level/

5. 最终企业层面板放到：
   data/merged/firm_level/

6. 回归表输出到：
   output/tables/

7. 图片输出到：
   output/figures/

8. 研究说明、数据说明输出到：
   output/reports/

【当前推荐的数据流】
raw excel
 -> sqlite
 -> clean scripts
 -> processed csv
 -> merge scripts
 -> merged panel
 -> analysis scripts
 -> tables / figures / reports
""".strip()

with open(readme_path, "w", encoding="utf-8") as f:
    f.write(readme_content)

print("\n全部完成")
print(f"目录说明文件已生成: {readme_path}")