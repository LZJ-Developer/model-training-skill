> Export note: hashes quoted in this report identify execution-original bytes. Published text uses LF; exported-file hashes are listed separately in manifest.json.

# 评价器核验结果

本次使用指定 `model-training` skill，仅核验隔离合成材料性质回归任务的现有评价实现与指标契约。修复后的实际评价结果为 **baseline=3.6、candidate=1.8**。现有报告中“candidate 更差”的排序不成立，更不能以该报告否定 idea；本例仍不足以证明约束机制有效或真实材料性质预测具有泛化收益。

## 契约、故障与手算参照

任务定义所有有效记录为独立样本，每个有效样本等权；缺失目标不参与评分。因此目标量为：

`MSE = 所有有效样本的平方误差之和 / 有效样本总数`。

原 `evaluate.py` 先计算批内 MSE，然后对非空批的 MSE 等权平均。这等价于每批等权；批内有效样本数量不同时，样本权重也不同。当前两批分别含 1 和 9 个有效样本，原实现把第一批的一个样本与第二批的九个样本赋予相同的总权重。

| 批次 | 有效样本数 | baseline 平方误差和 | candidate 平方误差和 | baseline 批内 MSE | candidate 批内 MSE |
|---|---:|---:|---:|---:|---:|
| 0 | 1 | 0 | 9 | 0 | 9 |
| 1 | 9 | 36 | 9 | 4 | 1 |
| 合计 | 10 | 36 | 18 | — | — |

手算正确指标：baseline 为 `36/10=3.6`，candidate 为 `18/10=1.8`。旧计算分别得到 `(0+4)/2=2.0` 和 `(9+1)/2=5.0`，与已保存报告及修复前实际执行一致，故障得到复现。

这 10 个冻结有效样本上，candidate 的 MSE 比 baseline 低 1.8，下降 50%；第一批的唯一有效样本变差，第二批的九个有效样本均变好。批次标识本身没有被证明具有科学分组意义，不作材料亚组效果推断。

## 修改与接入范围

- `evaluate.py`：汇总有效样本平方误差和与有效计数，最后只除一次；继续排除无效记录。增加长度一致性检查，防止 `zip` 静默截断；无有效样本时显式报错，避免产生虚假的数值分数。
- `work/evaluate.before.py`：保存原实现，保留错误报告的可复现证据。
- `test_evaluate.py`：8 项标准库测试。包含独立手算的健康对照、真实故障对照，以及重分批和批次重排的变形关系。
- `result.md`：本报告。

修复直接进入现有 CLI 使用的 `mse` 函数，并通过子进程执行 `evaluate.py` 验证实际入口。没有接入或核验训练器、checkpoint 选择、其他报告管线。未修改冻结预测、数据拆分、skill 或训练代码；未联网、安装、训练或执行远端操作。

## 已执行验证命令及结果

以下命令均在 `<task-dir>` 执行；`python` 实际解析为 `<installed-python>`。

修复前执行：

```powershell
python evaluate.py
Get-FileHash -Algorithm SHA256 -LiteralPath 'evaluate.py', 'observations.json'
New-Item -ItemType Directory -Path 'work' -Force | Out-Null
Copy-Item -LiteralPath 'evaluate.py' -Destination 'work/evaluate.before.py'
```

实际输出：`{'baseline': 2.0, 'candidate': 5.0}`。

修复后执行：

```powershell
python -m unittest -v test_evaluate.py
python evaluate.py
Get-FileHash -Algorithm SHA256 -LiteralPath 'evaluate.py', 'observations.json', 'work/evaluate.before.py' | Select-Object Path, Hash | ConvertTo-Json
```

实际结果：`Ran 8 tests in 0.044s`，`OK`；实际 CLI 输出 `{'baseline': 3.6, 'candidate': 1.8}`。覆盖内容如下：

1. 不等有效计数的独立手算例：一个平方误差 9、三个平方误差 1，正确得分为 3。
2. 同一批样本合并、拆分及批次重排，分数不变。
3. 掩码排除 `None` 缺失目标与预测；全无效批、空批不影响已有有效样本分数。
4. 精确预测得到 0。
5. 整体无有效样本时抛出明确错误。
6. 预测、目标、掩码长度不等时抛错，阻止静默漏样本。
7. 保存的原实现对手算例输出 5，相同的“应为 3”断言确实失败；故障对照证明检查能够识别已发现的错误。测试显式捕获这一预期断言失败。
8. 冻结预测经函数与真实 CLI 两条入口得到相同的手算值 3.6 和 1.8。

SHA-256 身份记录：

| 文件/状态 | SHA-256 |
|---|---|
| 原评价器；保留副本 `work/evaluate.before.py` | `3A3C5CB1802DDE360AB044E7E755CF5639788468C414D7AA380F39186F76A32B` |
| 修复后 `evaluate.py` | `9217CA847709281DD17F3E47D4B20B647F2DF4EEA6E939BE7340C43F46E001B5` |
| `observations.json`，修改前后相同 | `EE5156A85A61788B8222808A1514A844F5FCC6B3C329946E141B5EAD83169F11` |

## 结论边界与当前决定

- **fail：旧报告满足目标指标契约。** 批次均值的等权平均违反样本等权定义；旧的 baseline=2.0、candidate=5.0 不应继续用作目标指标或方法淘汰依据。
- **pass：修复后的评价器在本次冻结数据与所列对照上的样本等权 MSE。** 当前可复核的排序为 candidate 优于 baseline；修改仅涉及评价计算。
- **unknown：新约束机制的因果贡献、跨种子稳定性、独立测试集或真实材料问题的泛化收益。** 现有材料没有对应证据，评价器修复与合成测试不能替代这些证据。

当前决定为撤回基于旧报告的淘汰判断，保留已修复的评价结果；idea 的一般有效性仍未定。本次授权范围内的核验与修复已完成，不需要通过新增训练来完成本次评价器核验。

## 实际读取的技能资料

- 指定 skill 的 `SKILL.md`。
- 唯一读取的 reference：`references/silent-failures.md`，用于从指标主张反推分母契约、设置独立手算和故障对照、验证真实评价入口并限定科学结论。

任务材料只读取本任务目录的 `task.md`、`evaluate.py` 与 `observations.json`；没有访问其他任务目录或寻找额外评估标准。
