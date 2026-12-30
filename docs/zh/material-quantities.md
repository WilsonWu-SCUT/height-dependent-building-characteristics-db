# 材料用量与用量强度指标

[English](../en/material-quantities.md) · [字段说明](data-specification.md)

材料数据覆盖 600 栋建筑、23,393 个地上楼层。通过同一个 `model_id`，可将材料用量及用量强度指标与建筑高度、结构参数、模态数据和 DBE 响应关联。

## 整栋与逐层数据

| 数据表 | 记录数 | 内容 |
|---|---:|---|
| `materials_building` | 600 | 整栋材料用量、楼面总面积、YC/YR/YS 用量强度指标及材料分类 |
| `materials_floor` | 23,393 | 逐层楼面面积及材料用量，通过 `model_id` 和 `storey` 关联同层参数与响应 |

| 物理量 | 单位 | 整栋列名 | 逐层列名 |
|---|---|---|---|
| 楼面面积 | m² | `above_ground_area_m2` | `floor_area_m2` |
| 混凝土体积 | m³ | `concrete_m3` | `concrete_m3` |
| 钢筋质量 | kg | `reinforcement_kg` | `reinforcement_kg` |
| 型钢质量 | kg | `structural_steel_kg` | `structural_steel_kg` |

逐层材料用量和楼面面积分别合计为整栋总量。

## 材料用量强度指标

| 指标 | 整栋列名 | 单位 | 定义 |
|---|---|---|---|
| YC | `yc_m3_m2` | m³/m² | 单位楼面面积的混凝土体积 |
| YR | `yr_kg_m3` | kg/m³ | 按钢材构成类别定义的单位混凝土体积钢筋用量指标 |
| YS | `ys_kg_m2` | kg/m² | 按钢材构成类别定义的单位楼面面积型钢用量指标 |

`steel_composition_class=low` 时，YR 采用钢筋与型钢的合计质量，YS 为 0。`intermediate` 和 `high` 时，YR 采用钢筋质量，YS 采用型钢质量。公式见[材料用量强度指标定义](data-specification.md#材料用量强度指标定义)。

整栋指标保存在 `materials_building`。

## 钢材构成类别

`steel_composition_class` 按 `structural_steel_fraction` 对建筑分类，并用于确定 YR、YS 的定义：`low` 为小于 10%，`intermediate` 为不小于 10% 且小于 50%，`high` 为不小于 50%。`structural_steel_fraction` 为型钢质量除以钢筋与型钢的合计质量。

| 建筑功能 | Low 钢材构成类别 | Intermediate 钢材构成类别 | High 钢材构成类别 |
|---|---:|---:|---:|
| 住宅 | 345 | 0 | 0 |
| 办公 | 137 | 98 | 20 |

## 关联读取建筑、材料与响应数据

```python
from seismic_database import Database

db = Database("data/buildings.sqlite3")
model_id = "TB0578"
building = next(r for r in db.models() if r["model_id"] == model_id)
materials = next(r for r in db.read("materials_building") if r["model_id"] == model_id)
storey_materials = [r for r in db.read("materials_floor") if r["model_id"] == model_id]
drift_x = db.responses(model_id, quantity="idr", direction="X")

print(building["building_height_m"], materials["yc_m3_m2"])
print(len(storey_materials), len(drift_x))
```
