import os
import sqlite3
import pandas as pd

db_path = r"D:\python编程项目\PythonProject13\data\raw\sqlite\housing_policy.db"
excel_folder = r"D:\python编程项目\PythonProject13\data\raw\excel"

file_table_map = {
    "A股公司ESG评级.xlsx": "esg_rating",
    "上市公司能源消耗数据及绿色化转型数据（2007-2022）.xlsx": "firm_energy_green",
    "北大法宝省市县-环保处罚数据（2008-2024年）.xlsx": "env_penalty",
    "区县夜间灯光数据的基尼系数、泰尔指数及阿特金森指数.xlsx": "night_light_index",
    "区县逐年ndvi数值_取月数据的平均值.xlsx": "ndvi_yearly",
    "各市绿色专利获得情况.xlsx": "green_patent",
    "地级市能源消耗（电、煤气天然气、液化石油）能源效率.xlsx": "city_energy",
    "城市减污降碳水平.xlsx": "city_carbon_reduction",
    "市新型数字基础设施词频结果.xlsx": "digital_infra_freq"
}

def normalize_columns(df):
    df.columns = [str(col).strip().replace("\n", "").replace("\r", "") for col in df.columns]
    return df

def main():
    if not os.path.exists(db_path):
        print(f"数据库不存在: {db_path}")
        return

    if not os.path.exists(excel_folder):
        print(f"Excel目录不存在: {excel_folder}")
        return

    conn = sqlite3.connect(db_path)

    for file_name, table_name in file_table_map.items():
        file_path = os.path.join(excel_folder, file_name)

        if not os.path.exists(file_path):
            print(f"未找到文件: {file_name}")
            continue

        try:
            xls = pd.ExcelFile(file_path)
            sheet_names = xls.sheet_names

            if len(sheet_names) == 1:
                df = pd.read_excel(file_path)
                df = normalize_columns(df)
                df.to_sql(table_name, conn, if_exists="replace", index=False)
                print(f"导入成功: {file_name} -> {table_name}，行数={len(df)}")
            else:
                for sheet in sheet_names:
                    df = pd.read_excel(file_path, sheet_name=sheet)
                    df = normalize_columns(df)
                    sub_table = f"{table_name}_{sheet}".replace(" ", "_")
                    df.to_sql(sub_table, conn, if_exists="replace", index=False)
                    print(f"导入成功: {file_name} / {sheet} -> {sub_table}，行数={len(df)}")

        except Exception as e:
            print(f"导入失败: {file_name}，错误: {e}")

    conn.close()
    print("全部导入完成")

if __name__ == "__main__":
    main()