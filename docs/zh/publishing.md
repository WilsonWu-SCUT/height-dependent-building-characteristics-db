# 数据贡献指南

[English](../en/publishing.md) · [字段说明](data-specification.md) · [材料用量与用量强度指标](material-quantities.md)

新增数据使用目录中已有的匿名 `model_id`，按 `templates/schema.sql` 和字段说明组织 SQLite 数据表。
数据范围为精细模型的建筑和楼层汇总，模型图片使用匿名静态 PNG。

提交前检查单位、坐标、建筑关联、输入谱和阻尼，并核验逐层与整栋材料合计。
缺失值使用 SQL NULL，已知零值填写 0。响应覆盖各建筑的 X/Y 方向，响应量范围以数据清单为准。

```console
python -m unittest discover -s tests -v
python -m seismic_database validate data/buildings.sqlite3
python -m seismic_database validate data/buildings.sqlite3 --release
```

`validate` 检查已提供的表；`--release` 同时检查完整数据覆盖。
数据库的 `metadata` 表保存数据清单，`data/manifest.json` 提供同一清单的浏览版本。首页示例通过 SQLite 视图读取。
数据变更应更新版本、发布说明和引用信息，并保持已发布编号稳定。
