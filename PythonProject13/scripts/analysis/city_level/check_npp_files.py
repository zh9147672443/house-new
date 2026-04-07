from pathlib import Path

PROJECT_ROOT = Path(r"D:\python编程项目\PythonProject13")
npp_dir = PROJECT_ROOT / "data" / "processed" / "npp"

files = [
    "forest_city_year.csv",
    "ndvi_city_year.csv",
    "npp_city_year.csv"
]

for f in files:
    p = npp_dir / f
    print(f, "存在" if p.exists() else "不存在", p)