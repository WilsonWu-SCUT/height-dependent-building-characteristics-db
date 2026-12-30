# 数据范围与字段规范

[English](../en/data-specification.md) · [响应定义](response-definitions.md) · [材料用量与用量强度指标](material-quantities.md)

数据库包含 600 栋高层建筑，提供建筑与楼层参数、模态数据、DBE 弹性响应，以及材料用量与材料用量强度指标。下列表名对应 [buildings.sqlite3](../../data/buildings.sqlite3) 中的数据表。

## 共用标识字段

| 数据库列名 | 单位 | 含义 |
|---|---|---|
| `model_id` | — | 建筑匿名编号，用于跨表关联 |
| `storey` | — | 上部结构楼层编号，从 1 起 |

`model_id` 关联同一栋建筑的基本参数、模态数据、DBE 响应、材料用量及材料用量强度指标。
结合楼层编号 `storey`，可关联同一楼层的参数、响应与材料用量。
使用 `mode_role` 选择该建筑的模态类别。

## `models` — 建筑目录

| 数据库列名 | 单位 | 含义 |
|---|---|---|
| `occupancy` | — | 建筑功能：residential 为住宅，office 为办公楼 |
| `building_height_m` | m | 建筑高度 H，自上部结构基底至顶层标高 |
| `storeys` | — | 上部结构层数 |

## `building_properties` — 建筑参数

| 数据库列名 | 单位 | 含义 |
|---|---|---|
| `structure_system` | — | 结构体系：Shear wall (SW) 为剪力墙，Frame–shear wall (FSW) 为框剪，Framed tube (FT) 为框筒 |
| `total_mass_t` | t | 建筑模型总质量 |
| `fortification_intensity` | — | 抗震设防烈度，取 6、7 或 8 |
| `design_acceleration_g` | g | DBE 地面加速度，以重力加速度 g 为单位 |
| `basic_wind_pressure_kpa` | kPa | 基本风压 |

## `floors` — 楼层参数

| 数据库列名 | 单位 | 含义 |
|---|---|---|
| `storey_height_m` | m | 层高，为相邻楼层标高之差 |
| `elevation_m` | m | 楼层相对于上部结构基底的标高 |
| `mass_t` | t | 楼层质量 |

## `modes` — 模态数据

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

周期折减说明和 Python 读取示例见[响应定义](response-definitions.md)。

## `analysis_cases` — 建筑 DBE 反应谱参数

| 参数名称 | 数据库列名 | 单位 | 含义 |
|---|---|---|---|
| 地震水准 | `level` | — | `design_basis` 表示 DBE |
| 谱型 | `spectrum_family` | — | `GB50011` 或 `Guangdong` |
| 阻尼比 | `damping_ratio` | ratio | 按比例保存，例如 0.05 表示 5% |
| 地震影响系数最大值 | `alpha_max` | ratio | 输入反应谱的地震影响系数最大值 |
| 特征周期 | `characteristic_period_s` | s | 输入反应谱的特征周期 |

## `spectra` — 输入反应谱离散点

| 数据库列名 | 单位 | 含义 |
|---|---|---|
| `period_s` | s | 输入反应谱离散点的周期 T |
| `sa_m_s2` | m/s² | 对应周期点的谱加速度 Sa |
| `damping_ratio` | ratio | 输入反应谱的阻尼比 |

## `responses` — 楼层响应

| 数据库列名 | 单位 | 含义 |
|---|---|---|
| `direction` | — | 响应方向，取 X 或 Y |
| `quantity` | — | 响应量，idr 为层间位移角，acceleration 为楼层加速度 |
| `acceleration_kind` | — | 加速度记录的类型标识，位移角记录该字段为 NULL |
| `unit` | — | value 的单位：位移角为 ratio，加速度为 m/s2 |
| `value` | 见 unit 字段 | 指定建筑、楼层及 X 或 Y 方向的响应峰值 |

## 材料用量与材料用量强度指标

两张材料表通过 `model_id` 关联同一栋建筑，共同提供整栋材料用量强度指标，以及用于描述沿高分布的逐层材料用量。

### `materials_building` — 整栋材料用量及用量强度指标

| 数据库列名 | 单位 | 含义 |
|---|---|---|
| `concrete_m3` | m³ | 整栋混凝土体积 |
| `reinforcement_kg` | kg | 整栋钢筋质量 |
| `structural_steel_kg` | kg | 整栋型钢质量 |
| `above_ground_area_m2` | m² | 材料用量指标采用的地上楼面总面积，等于逐层 floor_area_m2 之和 |
| `steel_composition_class` | — | 按 structural_steel_fraction 划分的建筑类别：low 为小于 0.1，intermediate 为不小于 0.1 且小于 0.5，high 为不小于 0.5；用于确定下述 YR、YS 的定义 |
| `yc_m3_m2` | m³/m² | YC：单位楼面面积的混凝土体积 |
| `yr_kg_m3` | kg/m³ | YR：按下述钢材构成类别定义的单位混凝土体积钢筋用量指标 |
| `ys_kg_m2` | kg/m² | YS：按下述钢材构成类别定义的单位楼面面积型钢用量指标 |
| `structural_steel_fraction` | ratio | 型钢质量 /（钢筋质量 + 型钢质量） |

### `materials_floor` — 逐层材料用量及楼面面积

| 数据库列名 | 单位 | 含义 |
|---|---|---|
| `floor_area_m2` | m² | 楼层楼面面积 |
| `concrete_m3` | m³ | 逐层混凝土体积 |
| `reinforcement_kg` | kg | 逐层钢筋质量 |
| `structural_steel_kg` | kg | 逐层型钢质量 |

### 材料用量强度指标定义

YC、YR、YS 采用以下定义。

| 指标 | 钢材构成类别 | 整栋指标定义 |
|---|---|---|
| YC | 全部类别 | `concrete_m3 / above_ground_area_m2` |
| YR | `low` | `(reinforcement_kg + structural_steel_kg) / concrete_m3` |
| YR | `intermediate`、`high` | `reinforcement_kg / concrete_m3` |
| YS | `low` | 0 |
| YS | `intermediate`、`high` | `structural_steel_kg / above_ground_area_m2` |

整栋指标保存在 `materials_building`。
数据关联和读取示例见[材料用量与用量强度指标](material-quantities.md)。

## `images` — 建筑示意图

| 数据库列名 | 单位 | 含义 |
|---|---|---|
| `relative_path` | — | PNG 文件相对于 data 目录的路径 |

## SQLite 元数据与示例视图

`metadata` 表有两列：`key` 为记录名称（`manifest` 或 `schema`），`value` 为对应 JSON 对象的文本。
`illustration_cases` 和 `illustration_modes` 选取首页八栋示例建筑的反应谱参数与模态记录。
`illustration_profiles` 关联这些建筑的位移角响应与楼层标高，`idr` 列对应 `quantity=idr` 时的 `responses.value`。
视图中的其他字段沿用前述定义。

## 单位与缺失值

`ratio` 表示无量纲小数。层间位移角在 数据库中以小数保存，在图中以百分数显示。
质量参与比例和阻尼比也按 0–1 的比例保存。
SQL NULL 表示缺失，数值 0 表示已知零值。
逐层材料用量和楼面面积分别合计为整栋总量。
字段及类型见 [schema.json](../../seismic_database/schema.json)，建表语句见 [schema.sql](../../templates/schema.sql)。
