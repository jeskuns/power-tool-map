# 电动工具知识图谱

- **项目名 / 部署名**：`power-tool-map`（不得改成 `power-tools-kg`、`power-tool-kb` 等别名）
- **线上地址**：https://power-tool-map.pages.dev/
- **GitHub 仓库**：https://github.com/jeskuns/power-tool-map.git
- **本地目录**：`company/power-tool-map/`

以「实体—关系—实体」三元组组织的电动工具知识图谱，含可视化探索页面。

## 数据来源

图谱融合两类知识：

1. **本地六库真实数据**（`../` 下的兄弟目录）
   - 竞品型号库：品牌 88、型号（取 4997 条含图/规格优先）、品类
   - 测试标准与认证库：标准条目 1778
   - 测试知识题库：安规/EMC/可靠性知识点 3039
   - 测试方法与用例库：测试用例 216、测试类型 10
   - 测试失效案例库：案例 85
   - 测试记录库 / 设备工装库：测试项目、设备 125
2. **技术知识层**（联网核对，依据 GB/T 3883 系列、GB/T 2900.28《电工术语 电动工具》等）
   - 六大组成：外壳与结构、动力、传动、控制、工作头与附件
   - 40 个零部件、12 类功能、5 种运动方式、8 项技术原理
   - Ⅰ/Ⅱ/Ⅲ 类防护等级、动力源、用途领域、分类体系

## 目录结构

```
power-tool-map/
├── index.html              可视化主页面（零依赖 Canvas 力导向）
├── assets/
│   ├── app.js              图引擎：布局/交互/搜索/属性面板/按需图片加载
│   └── style.css           样式
├── data/
│   ├── graph.json          三元组数据 {meta,nodes,edges}  约 16MB（全量）
│   └── images/             图片以 base64 内嵌分片（避免 1.6 万物理文件撞 Pages 上限）
│       ├── index.json      路径→分片号映射（0.8MB，首屏加载）
│       └── shard_00..06.json  图片分片，每片 ≤18MB，按需 fetch
└── _脚本/
    ├── build_graph.py      图谱重建脚本
    └── embed_images.py     图片内嵌分片重建脚本
```

图片不再以物理文件存放：`build_graph.py` 产出节点里的 `img` 字段仍是相对路径，`embed_images.py` 把这些图读成 base64 写进分片；前端 `getImgSrc()` 按路径索引懒加载对应分片，不阻塞首屏。原先物理目录 `assets/thumbs/` 已删除。

## 统计

- 节点 25170：型号 19660、知识点 3039、标准 1778、测试用例 216、设备 125、失效案例 85、品牌 88、零部件 40 …
- 关系 54753：生产型号、属于品类、实现功能、依据标准、包含知识点、拥有品牌、依据原理 …

## 重建数据

```bash
cd power-tool-map
python _脚本/build_graph.py        # 1) 重建图谱 → data/graph.json
python _脚本/embed_images.py       # 2) 重建图片分片 → data/images/
```

`build_graph.py` 从兄弟目录读取六库查询数据，融合技术知识层，输出 `data/graph.json`；型号数由 `MODEL_LIMIT` 控制（当前全量约 1.98 万条）。随后 `embed_images.py` 读取 graph.json 中所有 `img` 路径对应的物理图（须先重建物理缩略图库），base64 编码切成 ≤18MB 分片并生成索引。构建顺序固定：先图谱、后图片分片。

## 本地预览

```bash
cd power-tool-map
python -m http.server 8899
# 浏览器打开 http://127.0.0.1:8899/
```

## 交互说明

- 拖拽节点移动、拖拽空白平移、滚轮缩放
- 双击节点展开邻居，右键收起邻居，单击看属性
- 顶部搜索支持型号/品牌/标准号/零部件/知识点
- 左侧按类型聚焦，右侧显示属性与关系并可跳转
