# Building Explorer

浏览器提供 600 栋建筑的匿名 PNG、基本信息、整栋与逐层材料用量及楼面面积、五个模态角色、
输入反应谱、层间位移角及楼层加速度。数据以 `data/buildings.sqlite3` 为依据，
逐栋 JSON 位于 `web/data/models/`，用于网页按需读取。

页面可按编号与建筑功能筛选，切换“概览、材料用量、输入反应谱、楼层响应、模态数据”，
并下载完整 SQLite 数据库压缩包（解压后为 buildings.sqlite3），或当前建筑、材料、输入谱及响应的 JSON。

从仓库根目录启动本地网页：

```console
python -m http.server 8000
```

打开 `http://localhost:8000/web/`。直接打开 HTML 文件不支持读取数据文件。
地址中的片段支持指定建筑和页面，例如 `#TB0527/spectrum`。

网页使用 X/Y 方向，位移角以百分数显示，数据库保留无量纲小数。
楼层加速度单位为 m/s²。

网页代码无需第三方前端依赖。
