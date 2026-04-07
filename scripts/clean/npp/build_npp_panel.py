import os
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(r"D:\python编程项目\PythonProject13")
NPP_DIR = PROJECT_ROOT / "data" / "raw" / "excel" / "new_data" / "npp"
OUT_DIR = PROJECT_ROOT / "data" / "processed" / "npp"
OUT_DIR.mkdir(parents=True, exist_ok=True)

print("当前 npp 文件夹下文件：")
for f in NPP_DIR.iterdir():
    if f.is_file():
        print(f.name)

def clean_columns(df):
    df = df.copy()
    df.columns = (
        pd.Index(df.columns)
        .astype(str)
        .str.strip()
        .str.replace("\n", "", regex=False)
        .str.replace("\r", "", regex=False)
        .str.replace(" ", "", regex=False)
    )
    df = df.loc[:, ~df.columns.str.contains("^Unnamed", case=False, regex=True)]
    return df

def save_preview(df, name):
    preview_path = OUT_DIR / f"{name}_preview.csv"
    df.head(20).to_csv(preview_path, index=False, encoding="utf-8-sig")
    print(f"预览已保存: {preview_path}")

excel_files = [f for f in NPP_DIR.iterdir() if f.suffix.lower() in [".xls", ".xlsx"]]

for file in excel_files:
    print(f"\n正在读取: {file.name}")
    try:
        xls = pd.ExcelFile(file)
        print("sheet_names:", xls.sheet_names)

        for sheet in xls.sheet_names:
            df = pd.read_excel(file, sheet_name=sheet)
            df = clean_columns(df)

            print(f"\n文件: {file.name} | Sheet: {sheet}")
            print("列名:")
            print(df.columns.tolist())
            print("前5行:")
            print(df.head())

            safe_name = file.stem.replace(" ", "_").replace("-", "_")
            safe_sheet = str(sheet).replace(" ", "_").replace("-", "_")
            save_preview(df, f"{safe_name}_{safe_sheet}")

    except Exception as e:
        print(f"读取失败: {file.name} | 错误: {e}")

print("\n全部读取完成。")