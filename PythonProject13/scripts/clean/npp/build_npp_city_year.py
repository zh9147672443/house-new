import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(r"D:\python编程项目\PythonProject13")
NPP_DIR = PROJECT_ROOT / "data" / "raw" / "excel" / "new_data" / "npp"
OUT_DIR = PROJECT_ROOT / "data" / "processed" / "npp"
OUT_DIR.mkdir(parents=True, exist_ok=True)

print("原始数据目录:", NPP_DIR)
print("输出目录:", OUT_DIR)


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
    df = df.loc[:, ~df.columns.str.contains("^Unnamed", case=False, regex=True)]
    return df


def normalize_year(series: pd.Series) -> pd.Series:
    s = series.astype(str).str.extract(r"(\d{4})", expand=False)
    return pd.to_numeric(s, errors="coerce")


def normalize_city(series: pd.Series) -> pd.Series:
    s = series.astype(str).str.strip()
    s = s.str.replace(r"\s+", "", regex=True)
    return s


def save_panel(df: pd.DataFrame, filename: str):
    out_path = OUT_DIR / filename
    df.to_csv(out_path, index=False, encoding="utf-8-sig")
    print(f"已保存: {out_path} | 行数={len(df)} | 列名={df.columns.tolist()}")


def list_excel_files():
    files = [f for f in NPP_DIR.iterdir() if f.is_file() and f.suffix.lower() in [".xls", ".xlsx"]]
    print("\n当前 NPP 目录下的 Excel 文件：")
    for f in files:
        print(" -", f.name)
    return files


def find_excel_file_by_name_contains(candidates):
    files = list_excel_files()
    for f in files:
        name = f.stem.lower()
        for c in candidates:
            if c.lower() in name:
                print(f"匹配到文件: {f.name} <- 关键词 {c}")
                return f
    return None


def read_all_sheets(file_path: Path):
    xls = pd.ExcelFile(file_path)
    result = []
    print(f"\n读取文件: {file_path.name}")
    print("sheet_names:", xls.sheet_names)
    for sheet in xls.sheet_names:
        df = pd.read_excel(file_path, sheet_name=sheet)
        df = clean_columns(df)
        print(f"\nSheet: {sheet}")
        print("列名:", df.columns.tolist())
        print("前5行:")
        print(df.head())
        result.append((sheet, df))
    return result


def try_build_forest():
    file_path = find_excel_file_by_name_contains(["森林覆盖率", "森林"])
    if file_path is None:
        print("未找到森林覆盖率文件")
        return

    all_sheets = read_all_sheets(file_path)

    for sheet, df in all_sheets:
        city_col = next((c for c in ["城市", "city", "地区", "地级市", "省份"] if c in df.columns), None)
        year_col = next((c for c in ["年份", "year", "Year"] if c in df.columns), None)
        value_col = next((c for c in ["森林覆盖率", "森林覆盖率%", "森林覆盖率（%）", "森林覆盖率(%)"] if c in df.columns), None)

        print(f"\n[森林] sheet={sheet} 识别结果: city_col={city_col}, year_col={year_col}, value_col={value_col}")

        if city_col and year_col and value_col:
            out = df[[city_col, year_col, value_col]].copy()
            out.columns = ["city", "year", "forest_cover"]
            out["city"] = normalize_city(out["city"])
            out["year"] = normalize_year(out["year"])
            out["forest_cover"] = pd.to_numeric(out["forest_cover"], errors="coerce")
            out = out.dropna(subset=["city", "year", "forest_cover"])
            out["year"] = out["year"].astype(int)
            out = out.groupby(["city", "year"], as_index=False)["forest_cover"].mean()
            save_panel(out, "forest_city_year.csv")
            return

    print("森林覆盖率未成功构造 city-year 面板")


def try_build_ndvi():
    file_path = find_excel_file_by_name_contains(["ndvi", "NDVI"])
    if file_path is None:
        print("未找到 NDVI 文件")
        return

    df = pd.read_excel(file_path)
    df = clean_columns(df)

    print(f"\n读取 NDVI 文件: {file_path.name}")
    print("NDVI 原始列名:")
    print(df.columns.tolist())
    print("前5行:")
    print(df.head())

    city_col = "CITY" if "CITY" in df.columns else None
    year_cols = [c for c in df.columns if str(c).isdigit()]

    print(f"\n[NDVI] 识别结果: city_col={city_col}, year_cols前5个={year_cols[:5]}")

    if city_col is None or len(year_cols) == 0:
        print("NDVI 结构不符合，未生成文件")
        return

    df_long = df.melt(
        id_vars=[city_col],
        value_vars=year_cols,
        var_name="year",
        value_name="ndvi"
    )

    df_long.columns = ["city", "year", "ndvi"]
    df_long["city"] = normalize_city(df_long["city"])
    df_long["year"] = pd.to_numeric(df_long["year"], errors="coerce")
    df_long["ndvi"] = pd.to_numeric(df_long["ndvi"], errors="coerce")

    df_long = df_long.dropna(subset=["city", "year", "ndvi"])
    df_long["year"] = df_long["year"].astype(int)

    df_out = df_long.groupby(["city", "year"], as_index=False)["ndvi"].mean()
    save_panel(df_out, "ndvi_city_year.csv")


def try_build_npp():
    file_path = find_excel_file_by_name_contains(["npp", "NPP"])
    if file_path is None:
        print("未找到 NPP 文件")
        return

    df = pd.read_excel(file_path)
    df = clean_columns(df)

    print(f"\n读取 NPP 文件: {file_path.name}")
    print("NPP 原始列名:")
    print(df.columns.tolist())
    print("前5行:")
    print(df.head())

    city_col = "市名" if "市名" in df.columns else None
    year_cols = [c for c in df.columns if "年" in str(c)]

    print(f"\n[NPP] 识别结果: city_col={city_col}, year_cols前5个={year_cols[:5]}")

    if city_col is None or len(year_cols) == 0:
        print("NPP 结构不符合，未生成文件")
        return

    df_long = df.melt(
        id_vars=[city_col],
        value_vars=year_cols,
        var_name="year",
        value_name="npp"
    )

    df_long.columns = ["city", "year", "npp"]
    df_long["city"] = normalize_city(df_long["city"])
    df_long["year"] = df_long["year"].astype(str).str.extract(r"(\d{4})", expand=False)
    df_long["year"] = pd.to_numeric(df_long["year"], errors="coerce")
    df_long["npp"] = pd.to_numeric(df_long["npp"], errors="coerce")

    df_long = df_long.dropna(subset=["city", "year", "npp"])
    df_long["year"] = df_long["year"].astype(int)

    df_out = df_long.groupby(["city", "year"], as_index=False)["npp"].mean()
    save_panel(df_out, "npp_city_year.csv")


def main():
    try_build_forest()
    try_build_ndvi()
    try_build_npp()

    print("\n最终输出目录文件：")
    for f in OUT_DIR.iterdir():
        if f.is_file():
            print(" -", f.name)


if __name__ == "__main__":
    main()