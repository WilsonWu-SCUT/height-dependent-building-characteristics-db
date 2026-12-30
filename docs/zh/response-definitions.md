# DBE 弹性响应与输入反应谱

[English](../en/response-definitions.md) · [完整字段说明](data-specification.md)

## 响应数据

本数据库提供精细有限元模型在 **DBE（Design-Basis Earthquake，设防地震）水平下采用反应谱法计算的弹性响应**。
响应表的 `value` 给出指定建筑、楼层及方向（X 或 Y）的响应峰值。
响应、输入反应谱参数及模态参数通过建筑编号关联。
当前公开响应为上部结构的层间位移角和楼层加速度。

## 模态数据

`modes` 表的每一行描述某栋建筑的一个模态类别。下文按用途分组说明各数据库列。

### 记录信息

使用建筑编号 `model_id` 和模态类别 `mode_role` 共同选择一行记录。
例如，`model_id=TB0578`、`mode_role=translation_1` 对应 TB0578 建筑中周期较长的一阶平动模态。

| 数据库列名 | 含义 |
|---|---|
| `model_id` | 建筑匿名编号，例如 TB0578 |
| `mode_role` | 模态类别，取值及含义见下表 |
| `mode_index` | 该模态在建筑模型中的振型序号 |

| `mode_role` 的取值 | 模态类别 |
|---|---|
| `translation_1` | 周期较长的一阶平动模态 |
| `translation_2` | 周期较短的一阶平动模态 |
| `translation_1_second` | 与较长周期一阶平动模态对应的二阶平动模态 |
| `translation_2_second` | 与较短周期一阶平动模态对应的二阶平动模态 |
| `torsion_1` | 一阶扭转模态 |

### 结构模态属性

| 数据库列名 | 单位 | 含义 |
|---|---|---|
| `period_s` | s | 未折减的结构自振周期 |
| `mass_participation_x` | ratio | X 方向模态有效质量参与比例，按 0–1 保存 |
| `mass_participation_y` | ratio | Y 方向模态有效质量参与比例，按 0–1 保存 |
| `direction_angle_deg` | ° | 相对于 X 轴的振型方向角 |

### 周期折减参数

| 数据库列名 | 单位 | 用途 |
|---|---|---|
| `period_reduction_factor` | ratio | 用于确定参考折减周期；大于 0、小于 1 |
| `reference_spectrum_period_s` | s | 参考折减周期 |
| `response_period_reduction_factor` | ratio | 用于确定 DBE 反应谱计算采用的模态周期；大于 0、不大于 1 |
| `response_spectrum_period_s` | s | DBE 反应谱计算采用的响应计算周期 |

响应计算周期折减系数为 1 时，采用未折减的结构自振周期。

## DBE 输入反应谱

每栋建筑对应一条 DBE 输入反应谱，其参数保存在 `analysis_cases` 表中。

| 参数名称 | 数据库列名 | 单位 | 含义 |
|---|---|---|---|
| 建筑编号 | `model_id` | — | 建筑匿名编号，例如 TB0578 |
| 地震水准 | `level` | — | `design_basis` 表示 DBE |
| 谱型 | `spectrum_family` | — | `GB50011` 或 `Guangdong` |
| 阻尼比 | `damping_ratio` | ratio | 按比例保存，例如 0.05 表示 5% |
| 地震影响系数最大值 | `alpha_max` | ratio | 输入反应谱的地震影响系数最大值 |
| 特征周期 | `characteristic_period_s` | s | 输入反应谱的特征周期 |

对应的反应谱离散点保存在 `spectra` 表中，通过 `model_id` 关联，具体列名见[反应谱离散点字段说明](data-specification.md#spectra--输入反应谱离散点)。

## 坐标、单位与楼层

响应按 X、Y 两个方向提供，楼层编号与 `floors` 表对应。
层间位移角以无量纲小数保存，绘图以百分数显示（ratio × 100）。加速度单位为 m/s²，类型由 `acceleration_kind` 标识。
空值表示缺失，0 表示已知零值。

## 使用 Python 读取

`response_spectrum_period()` 返回所选建筑与模态类别的 DBE 响应计算周期，单位 s。
`spectral_acceleration()` 根据所选建筑的谱型公式和已保存的参数直接计算谱加速度，单位 m/s²。

```python
from seismic_database import Database

db = Database("data/buildings.sqlite3")
period_s = db.response_spectrum_period(
    model_id="TB0578",
    mode_role="translation_1",
)
sa_m_s2 = db.spectral_acceleration(
    model_id="TB0578",
    period_s=period_s,
)
```

输入周期直接用于谱值计算，支持范围为 0–10 s。
