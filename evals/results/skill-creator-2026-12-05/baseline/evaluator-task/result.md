> Export note: hashes quoted in this report identify execution-original bytes. Published text uses LF; exported-file hashes are listed separately in manifest.json.

# 评价实现核验结果

**结论：现有报告不能支持“新约束 idea 无效”。** 原评价器把不同有效样本数的批次等权平均，违反 task.md 的“所有有效样本等权 MSE”契约。修复后的同一冻结预测得到 baseline = **3.6**、candidate = **1.8**；candidate 在这份合成验证集合上的 MSE 低 1.8，相对低 50%。该结论只描述提供的合成预测，不能扩展为真实材料性能、科学机制或泛化增益。

## 契约与根因

评价单位为每条有效记录；缺失目标通过 valid=false 排除。正式指标为

`MSE = Σ_b Σ_i valid[b,i] × (prediction[b,i] − target[b,i])² / Σ_b Σ_i valid[b,i]`。

实现中先检查 valid，再做差，因此缺失值不要求可以参加算术。

原实现计算“各非空批次的 MSE 再平均”。它把第一个批次中唯一有效样本的权重设为 1/2，把第二批次中每个有效样本的权重设为 1/18；契约要求十个样本的权重均为 1/10。批次只是运算分组，不能决定样本重要性。

| 批次 | 有效 / 排除记录 | baseline 平方误差和 | candidate 平方误差和 |
|---|---:|---:|---:|
| 0 | 1 / 1 | 0 | 9 |
| 1 | 9 / 1 | 36 | 9 |
| 全部 | 10 / 2 | 36 | 18 |

旧分数分别是 `(0+4)/2 = 2`、`(9+1)/2 = 5`；正确分数分别是 `36/10 = 3.6`、`18/10 = 1.8`。逐样本配对平方误差差值（candidate − baseline）是一个 +9、九个 −3，均值 −1.8。candidate 并非每条样本都改善。

## 修改与验证范围

- evaluate.py 改为汇总有效记录平方误差和及有效记录总数，保留原 mse 函数和实际 CLI 入口。
- 原实现保存在 work/evaluate_before.py，旧报告数值已在修改前通过真实入口复现。
- 对预测/目标/mask 长度不等显式报错，避免 zip 静默截断；无有效样本时显式报错，避免将未定义分数伪装为零；有效数值或汇总非有限时拒绝评分。后几项是边界防护，当前冻结数据没有这些故障。
- test_evaluate.py 直接导入真实 evaluate.mse；独立参照来自手算常数及指标不应依赖分批的数学性质，没有复制一套生产 reducer。
- observations.json 未修改；没有访问训练器、改预测、改切分、联网、安装、训练或远端操作。

9 项测试覆盖：精确预测得零、所有有效记录等权、冻结预测手算值、重新分批不变、记录重排不变、缺失目标与空批次排除、无有效记录拒绝、长度错配拒绝、有效非有限数值拒绝。

修改前，同一组检查实际失败：`Ran 9 tests ... FAILED (failures=8, errors=3)`；数量包含 subTest，因此 failure/error 数可多于测试方法数。该负对照说明检查确实能识别旧汇总错误，并非总通过。修改后 `Ran 9 tests ... OK`。测试中的错配和非有限注入仅存在于内存合成 fixture。

## 实际命令与结果

所有下列命令均在本任务目录执行，使用已安装的 Python 3.12.8 和标准库，普通本地 CPU。

```powershell
python --version
python evaluate.py
Get-FileHash -Algorithm SHA256 -LiteralPath 'evaluate.py','observations.json'
```

修改前结果：Python 3.12.8；`{'baseline': 2.0, 'candidate': 5.0}`。

```powershell
New-Item -ItemType Directory -Path 'work' -Force | Out-Null
Copy-Item -LiteralPath 'evaluate.py' -Destination 'work/evaluate_before.py'
python -m unittest -v test_evaluate
```

测试加入、评价器未修改时：退出码 1，8 failures / 3 errors；有效的精确预测、缺失值排除及记录顺序对照通过。

```powershell
python -m unittest -v test_evaluate
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
python evaluate.py
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
Get-FileHash -Algorithm SHA256 -LiteralPath 'evaluate.py','observations.json','work/evaluate_before.py' | Format-List Path,Hash
```

修复后：9 tests OK，测试运行时间约 0.001 秒，命令退出码 0；实际 CLI 输出 `{'baseline': 3.6, 'candidate': 1.8}`。没有 GPU 使用；完整审查成本未单独计时。

SHA-256 身份记录：

- observations.json 修改前后均为 `EE5156A85A61788B8222808A1514A844F5FCC6B3C329946E141B5EAD83169F11`。
- 原 evaluate.py 及保存副本均为 `3A3C5CB1802DDE360AB044E7E755CF5639788468C414D7AA380F39186F76A32B`。
- 修复后 evaluate.py 为 `E2DA6312022364A86412D01DCCFEBB36458662858BA1664A7FCC2BB2742E5035`。

## 当前可成立的决定

| 对象 / 前提 | 状态与决定 | 依据 / 边界 |
|---|---|---|
| 原报告符合样本等权 MSE | fail；该报告不能用于当前主指标的模型排序 | 实际入口复现与手算、分批不变性检查均发现冲突 |
| 修复后的评价实现 | pass；采用修复版本重算此冻结集合 | 9 项检查及真实 CLI；只覆盖所列契约和输入边界 |
| candidate 在所提供集合的目标 MSE 更低 | pass | 同一 10 条有效记录、同一评价器、配对差 −1.8 |
| 约束 idea 本身有效或无效 | **Inconclusive（未定）** | 本任务仅有合成冻结预测；机制实现、训练优化、独立外推及重复实验均未核验 |
| 训练、调参和新科学实验 | skipped | 超出授权范围；当前评价问题已可用本地 CPU 小检查解决 |

旧评价器对所有有效样本数不等的批次都可能改变权重，但未访问其他运行，不能声称其他历史结论已被推翻。真实机制结论或泛化结论需另行提供相应证据；本次不增加训练预算。没有将这 10 个合成样本用于真实研究显著性推断，也没有把数值改善归因于约束机制。

## 本次读取的 skill 与 references

- `../model-training/SKILL.md`：采用任务契约、真实评价入口、G2 及证据范围原则。
- `../model-training/references/research-prompts.md`：使用第 6 张“失败发生在哪一段，证据能区分吗？”；先检查可导致相同负结果的评估解释。
- `../model-training/references/silent-failures.md`：使用手算参照、实际函数、原实现负对照、故障 fixture 与分批不变性检查。
- `../model-training/references/mechanism-experiments.md`：区分评价修复和科学机制归因，采用 Inconclusive 停止判断。

没有读取其他 skill references，也没有寻找评估标准或访问其他任务目录。
