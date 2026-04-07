from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(r"D:\python编程项目\PythonProject13")
INPUT_DIR = PROJECT_ROOT / "output" / "tables" / "city_level"
OUT_DIR = PROJECT_ROOT / "output" / "reports"
OUT_DIR.mkdir(parents=True, exist_ok=True)

merged_txt_path = OUT_DIR / "city_level_all_results.txt"
merged_csv_path = OUT_DIR / "city_level_all_results.csv"

# =========================
# 1. 合并所有 txt
# =========================
txt_files = sorted(INPUT_DIR.glob("*.txt"))

with open(merged_txt_path, "w", encoding="utf-8") as fout:
    fout.write("城市层实证结果汇总（TXT）\n")
    fout.write("=" * 80 + "\n\n")

    for file_path in txt_files:
        fout.write(f"文件名：{file_path.name}\n")
        fout.write("-" * 80 + "\n")

        try:
            content = file_path.read_text(encoding="utf-8", errors="ignore")
            fout.write(content)
        except Exception as e:
            fout.write(f"[读取失败] {e}\n")

        fout.write("\n\n" + "=" * 80 + "\n\n")

print(f"已生成总 TXT：{merged_txt_path}")

# =========================
# 2. 合并所有 csv
# =========================
csv_files = sorted(INPUT_DIR.glob("*.csv"))

merged_dfs = []

for file_path in csv_files:
    try:
        df = pd.read_csv(file_path, encoding="utf-8-sig")
        df.insert(0, "source_file", file_path.name)
        merged_dfs.append(df)
        print(f"已读取 CSV: {file_path.name} | 行数={len(df)}")
    except Exception as e:
        print(f"读取失败: {file_path.name} | 错误: {e}")

if merged_dfs:
    merged_csv = pd.concat(merged_dfs, ignore_index=True, sort=False)
    merged_csv.to_csv(merged_csv_path, index=False, encoding="utf-8-sig")
    print(f"已生成总 CSV：{merged_csv_path}")
else:
    print("没有可合并的 CSV 文件")