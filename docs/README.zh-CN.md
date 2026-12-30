# 高层建筑沿高结构特征数据库

[English](../README.md)

[**打开建筑数据库网页**](https://height-dependent-building-db.edisonchenzy.chatgpt.site/web/)

可按建筑编号和功能选择模型，浏览 PNG、材料、模态、DBE反应谱及响应，并下载数据。

[![数据库桌面端横版预览](../assets/building-explorer.png)](https://height-dependent-building-db.edisonchenzy.chatgpt.site/web/)

[打开预览图](../assets/building-explorer.png) · [打开交互网页](https://height-dependent-building-db.edisonchenzy.chatgpt.site/web/)

数据库包含 **600 栋高层建筑工程模型**，其中住宅 345 栋、办公楼 255 栋。
数据库提供建筑参数与响应值。各表通过稳定的匿名 `model_id` 关联，覆盖建筑基本信息、楼层、模态、输入反应谱、
精细模型地震响应、材料用量及材料用量强度指标。

## 建筑示意图

![建筑示意图](../assets/building-models.png)

## DBE 层间位移角响应

![同八栋精细模型的X/Y 层间位移角沿高分布](../assets/drift-profiles.png)

曲线为精细有限元模型上部结构在 DBE（设防地震）水平下的弹性响应，按 X、Y 两个方向提供。
每栋模型均提供对应的输入反应谱、阻尼比和模态参数。
横轴以百分数显示位移角，数据库保留无量纲小数。
[示例数据及反应谱参数](../examples/data/README.md)与图片一同提供。

## 材料用量

材料用量覆盖 **600 栋建筑和 23,393 个上部结构楼层**，提供楼面面积、混凝土体积、钢筋质量和型钢质量。
整栋材料表同时提供 YC、YR、YS 材料用量强度指标。

材料用量定义和读取示例见[材料用量与用量强度指标](zh/material-quantities.md)。

## 数据获取与读取

[**下载 v1.0.0 发布版**](https://github.com/WilsonWu-SCUT/height-dependent-building-characteristics-db/releases/tag/v1.0.0) · [SQLite 压缩包](https://github.com/WilsonWu-SCUT/height-dependent-building-characteristics-db/releases/download/v1.0.0/buildings.sqlite3.zip)

正式数据保存在 [buildings.sqlite3](../data/buildings.sqlite3)，可使用 SQLite 工具、SQL 或下列 Python 读取器访问。
数据库含 10 张数据表、metadata 元数据表及首页示例视图。建表语句见 [schema.sql](../templates/schema.sql)。

当前版本提供 600 栋建筑的基本参数、PNG、整栋与逐层材料用量、3,000 条模态记录、
DBE反应谱，以及 DBE 水平下的 X/Y 位移角和楼层加速度。楼层与材料数据覆盖 23,393 层，逐层材料表同时提供楼面面积。

```python
from seismic_database import Database

db = Database("data/buildings.sqlite3")
print(len(db.models()))                       # 600
print(len(db.models(occupancy="office")))     # 255
```

```console
python -m seismic_database inspect data/buildings.sqlite3
python -m seismic_database validate data/buildings.sqlite3
python examples/read_drift_profiles.py
```

读取未发布的表会抛出 `DataUnavailableError`。完整数据检查使用
`python -m seismic_database validate data/buildings.sqlite3 --release`。

- [数据范围与字段规范](zh/data-specification.md)
- [抗震设防条件](zh/design-intensity.md)
- [响应与输入反应谱](zh/response-definitions.md)
- [材料用量与用量强度指标](zh/material-quantities.md)
- [数据贡献指南](zh/publishing.md)
- [完整表读取示例](../examples/read_database.py)

代码和说明文档采用 MIT 许可，公开数据与建筑图片采用
[CC BY 4.0](../DATA_LICENSE.md)。引用时请注明仓库和使用的版本。
