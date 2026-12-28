# FORM

> Design, decoded. 20,796 个真实网页、组件与精选案例，一套能检索的设计知识库，以及给 Agent 用的 CLI / MCP / Skill。

线上站点：**https://form.lay28.top**

---

## 这个仓库是什么

FORM 解决两个问题：

1. **人找参考**：不知道某类页面长什么样，只能到处翻站点截图。
2. **Agent 缺判断**：模型能生成，但不知道字号多大算够、颜色几种算多、什么效果适合什么场景。

所以仓库里有两条线：

| 线 | 目录 | 给谁用 |
| --- | --- | --- |
| 案例库站点 | `site/` | 设计师、产品、运营，直接在浏览器里翻 |
| 设计知识库 | `knowledge/design-kb/` | Agent，通过 CLI / MCP / Skill 调用 |
| 出图教练 | `skills/form-coach/` | 不懂设计但要出活的人 |

## 一、案例库站点

单文件 HTML，20,796 条案例（Kombai 13,560、外部网站 7,188、FORM 精选 48），带截图、来源链接和原始页面。外部网站包含 Httpster 2,947、WDI 2,704、Land-book 1,107、One Page Love 430。

**功能**

- 全幅无极画布 + 网格浏览，可拖拽、缩放、快速定位
- 单一分类索引：页面场景、视觉风格、素材形态与开源项目官网，支持中英搜索、图标与计数；普通子分类不另建侧栏或页面
- 顶栏全局搜索，支持中文概念检索（「个人网站」→ portfolio / personal site）并按相关度排序
- 所有案例卡保持一致：收藏在右上角，详细页 / 直接预览在截图中央；外链直达已核验的原站
- 21 个开源项目官网单独筛选，详情页可进入源码仓库；RareSites 等虚构演示明确标注，不冒充真实企业官网
- 本地收藏，无需登录，可导出 JSON 备份
- 六个方法论专栏：案例、色彩、字体排版、视觉风格、布局间距、组件动效

**本地运行**

```bash
cd site
python3 -m http.server 8080
# 打开 http://localhost:8080
```

**部署**

站点是纯静态单文件，任何静态托管都能跑。当前部署在阿里云 ECS，Nginx 配置要点：

- 开启 `gzip_static`，同时提供 `index.html` 与 `index.html.gz`
- 所有未知路径回落到 `index.html`（hash 路由）
- 入口文件 `Cache-Control: no-cache`，避免发布后看到旧版

## 二、设计知识库（给 Agent）

位置：`knowledge/design-kb/`

把「设计判断」变成可检索的数据，而不是靠模型临场发挥。

**规模**

| 内容 | 数量 |
| --- | --- |
| 规则主题（字体、配色、布局） | 7 |
| 视觉风格 | 10 |
| 视觉效果 | 23 |
| 交付场景配方 | 6 |
| 交付前检查项 | 28（7 组） |

规则都是可执行的阈值，例如：正文对比度 ≥ 4.5:1、标题与正文字号比 ≥ 1.6、一屏字族 ≤ 2、鲜艳颜色 ≤ 2 种、首屏可点击元素 ≤ 5。

**三种接入方式**

1. **MCP**（推荐常驻 Agent）

```json
{
  "mcpServers": {
    "form-design": {
      "command": "python3",
      "args": ["/path/to/knowledge/design-kb/mcp_server.py"]
    }
  }
}
```

提供 6 个工具：`form_kb_search`、`form_kb_style`、`form_kb_effect`、`form_kb_recipe`、`form_kb_audit`、`form_kb_catalog`。

2. **CLI**

```bash
./knowledge/design-kb/install.sh
form-design ask "深色背景怎么配色" --limit 3
form-design style dark-tech
form-design effect parallax
form-design recipe --scene 招生海报
form-design audit --pretty
```

3. **直接读 JSON**

`knowledge/design-kb/knowledge/*.json` 是纯数据，字段结构固定。新增条目不需要改代码，检索自动生效。

**标准流程**

```
检索 → 取配方 → 定风格 → 出稿 → 自检 → 交付时说明依据
```

详细说明见 [`knowledge/design-kb/AGENT-HANDBOOK.md`](knowledge/design-kb/AGENT-HANDBOOK.md)。

## 三、出图教练（给不懂设计的人）

位置：`skills/form-coach/`

角色是「接单设计师」：用户填几个空，Agent 出两版图，用户挑一张。

- 5 个场景：招生海报、活动物料、课程介绍、节日祝福、公众号头图
- 12 套配色与排版配方
- `build_prompt.py`：场景 + 内容 → 出图提示词
- `validate_design.py`：出图前自检（对比度、颜色数、字数、行话）

```bash
python3 skills/form-coach/scripts/build_prompt.py --scene 招生海报 \
  --title "寒假素描基础班" --time "2月3日开课" --phone "138-0000-0000"
```

## 目录结构

```
form/
├── site/                     # 单文件站点（index.html）
├── knowledge/
│   └── design-kb/            # 设计知识库
│       ├── knowledge/        # 7 份 JSON 知识文件
│       ├── bin/form-design   # CLI
│       ├── mcp_server.py     # MCP 服务
│       ├── SKILL.md          # Agent Skill
│       └── AGENT-HANDBOOK.md # 接入手册
└── skills/
    └── form-coach/           # 出图教练
```

## 数据来源与版权

案例来自公开收录站点，保留原始来源链接与截图出处：

- [Kombai Gallery](https://kombai.com/gallery/inspirations/)
- [Web Design Inspiration](https://www.webdesign-inspiration.com/)
- [Httpster](https://httpster.net/)
- [Land-book](https://land-book.com/)
- [One Page Love](https://onepagelove.com/)
- 字体数据来自 [Fontsource](https://fontsource.org/)

FORM 的界面、策展结构与文案归 Lay 所有；第三方案例与截图权利归各自权利方。站点不镜像第三方内容，只保留缩略图与来源链接。

## License

代码与知识库内容采用 MIT License。案例截图与第三方素材不在授权范围内，使用时请遵循原站点条款。
## 部署与回归门禁

- 线上站点：`https://form.lay28.top/`（阿里云 ECS，Nginx，`releases/<UTC>/` + `current` 软链原子切换）
- 部署：`bash scripts/deploy.sh`（需在持有 `lay-ecs-key.pem` 的机器上执行，脚本会先跑回归门禁，再上传并切换软链）
- 回滚：`bash scripts/deploy.sh --rollback`
- 回归门禁：`pwsh -NoProfile -File tests/regression.ps1 -Html site/index.html`
  桌面 + 移动各 12–13 项断言（侧栏折叠/恢复、抽屉、导航切路由、搜索结果数、横向溢出、JS 报错），任一 FAIL 退出码非 0。

## v5 修复记录（2026-12-26）

- 根因：v3 把桌面侧栏改成「默认隐藏的抽屉」（靠 `body.sidebar-open` 显示），但菜单按钮在桌面端触发的是原站的 `body.nav-collapsed`（折叠）。两套状态机各管各的，桌面端侧栏永远打不开。
- 修复：删除 v3 的桌面抽屉 CSS，侧栏回到常驻轨道，由 `nav-collapsed` 折叠/恢复；移动端抽屉逻辑不变。「全部筛选」按钮在桌面端改为展开侧栏。
- 移动端：搜索框占位符截断、详情页图片与右侧表格横向溢出（grid 子项补 `min-width:0`）。
- 未做：同一选择器被 7–9 处重复定义的样式层叠尚未收敛（`.sidebar` 9 处、`.gallery-topbar` 8 处、`.canvas-card` 7 处），属于下一步的样式合并工作，不影响当前功能。
