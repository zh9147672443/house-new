from pathlib import Path

PROJECT_ROOT = Path(r"D:\python编程项目\PythonProject13")
OUT_DIR = PROJECT_ROOT / "output" / "reports"
OUT_DIR.mkdir(parents=True, exist_ok=True)

out_path = OUT_DIR / "result_usage_guide.txt"

content = """
【论文结果文件使用说明（city_level）】

一、总说明

当前 output/tables/city_level 下面的结果文件，已经构成论文第4章“实证结果”的主要依据。
后续写论文时，优先使用 summary.csv 文件，txt 文件主要用于查细节和放附录。

--------------------------------------------------
二、文件分类与用途
--------------------------------------------------

1. baseline（基准回归）
文件：
- baseline_results_summary.csv
- baseline_carbon_index.txt
- baseline_green_patent.txt
- baseline_ndvi.txt
- baseline_npp.txt

用途：
用于写论文“4.1 基准回归结果”。

重点使用：
- baseline_results_summary.csv

解释：
这组文件对应“住房市场政策强度是否显著影响绿色结果变量”。

四个结果变量分别是：
- carbon_index：减污降碳水平
- green_patent：绿色专利
- ndvi：生态植被指数
- npp：净初级生产力

写作时：
优先查看 baseline_results_summary.csv 中的：
- outcome
- coef_policy_intensity
- p
- r2
- n_obs

写法：
先说明政策强度对核心结果变量是否显著，再指出系数方向（正/负），最后补充生态变量和创新变量的结果。

--------------------------------------------------

2. robustness（稳健性）
文件：
- robustness_results_summary.csv
- policy_shock_model.txt
- policy_count_model.txt
- policy_tighten_count_model.txt

用途：
用于写论文“4.2 稳健性检验”。

重点使用：
- robustness_results_summary.csv

解释：
这组文件用于验证：将核心解释变量换成不同形式后，结论是否仍然成立。

对应变量：
- policy_shock：是否出台政策冲击
- policy_count：政策数量
- policy_tighten_count：收紧型政策数量

写法：
说明替换不同政策指标后，核心结论方向是否一致、显著性是否仍在。
如果一致，就可以说结果具有稳健性。

--------------------------------------------------

3. heterogeneity（异质性）
文件：
- heterogeneity_results_summary.csv
- heterogeneity_high_npp.txt
- heterogeneity_low_npp.txt

用途：
用于写论文“4.3 异质性分析”。

重点使用：
- heterogeneity_results_summary.csv

解释：
这组文件研究：在不同生态禀赋地区，政策效果是否不同。

当前分组逻辑：
- high_npp：高 NPP 地区
- low_npp：低 NPP 地区

写法：
比较高NPP组和低NPP组中，policy_intensity 的系数和显著性差异。
如果高NPP地区更显著，说明生态禀赋越高，政策效果越强。
如果低NPP地区更显著，则说明政策更容易在资源脆弱地区发挥作用。

--------------------------------------------------

4. mechanism（机制）
文件：
- mechanism_results_summary.csv
- mechanism_digital_freq.txt
- mechanism_digital_ratio.txt

用途：
用于写论文“4.4 机制分析”。

重点使用：
- mechanism_results_summary.csv

解释：
这组文件研究：政策为什么会影响绿色发展。

当前机制变量：
- digital_freq：数字基础设施词频
- digital_ratio：数字基础设施占比

写法：
如果 policy_intensity 对 digital_freq 或 digital_ratio 显著，
就说明住房市场监管可能通过促进数字化、结构升级或资源重配，
进而影响绿色发展结果。

--------------------------------------------------
三、最重要的文件
--------------------------------------------------

真正写论文时，优先使用以下四个文件：

- baseline_results_summary.csv
- robustness_results_summary.csv
- heterogeneity_results_summary.csv
- mechanism_results_summary.csv

这四个 summary 文件就是论文第4章最核心的依据。

--------------------------------------------------
四、txt 文件怎么用
--------------------------------------------------

所有 .txt 文件主要用于：

1. 查看完整回归输出
2. 查看每个城市固定效应、年份固定效应
3. 查看标准误、t值、p值等更完整细节
4. 放附录，证明模型确实跑过

论文正文一般不需要大段引用 txt 文件。
正文只需从 summary.csv 中提取关键结论即可。

--------------------------------------------------
五、论文第4章对应关系
--------------------------------------------------

4.1 基准回归结果
→ baseline_results_summary.csv

4.2 稳健性检验
→ robustness_results_summary.csv

4.3 异质性分析
→ heterogeneity_results_summary.csv

4.4 机制分析
→ mechanism_results_summary.csv

--------------------------------------------------

""".strip()

with open(out_path, "w", encoding="utf-8") as f:
    f.write(content)

print(f"已生成说明文档: {out_path}")