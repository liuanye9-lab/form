# AGENTS.md — 给接手这个仓库的 Agent

> 这份文件是给 AI Agent 看的作业说明。人类读者看 `README.md`。

## 仓库是什么

FORM（`form.lay28.top`）是一个**单文件 HTML** 的设计案例库站点：20,796 条案例（Kombai 13,560 条、外部网站 7,188 条、FORM 精选 48 条，其中 21 条带源码仓库的开源项目官网）+ 设计指南 + 一个面向 AI 的设计知识库（CLI / MCP / Skill）。

```
site/index.html          ← 整个站点（约 6 MB，2,057 行）。线上就是这一个文件。
knowledge/design-kb/     ← 设计知识库：7 份 JSON + CLI + MCP 服务 + Skill + 接入手册
skills/form-coach/       ← 出图教练 Skill（给不懂设计的人用）
tests/regression.ps1     ← 部署前回归门禁（桌面 + 移动 34 项断言，含分类搜索与筛选）
scripts/deploy.sh        ← 一键部署（需 SSH 密钥）
```

## site/index.html 内部结构（改之前先看这里）

文件只有 2,057 行，但**第 804 行是 3.78 MB 的数据**：`const EXTERNAL_DESIGNS={...}`（7,188 条 Land-book / Httpster / One Page Love / WDI 案例）。Kombai 的 13,560 条在另一处常量里。**不要用会整行读取的工具去读第 804 行**，会撑爆上下文；改样式/逻辑时只读其它行。

FORM 精选不要直接手改 HTML：历史条目编辑 `data/curated-sites.json`，新批次放在 `data/curated-sites.d/*.json`。把 1440px 宽的 WebP 放到 `site/assets/curated/<key去掉curated->.webp`，再运行 `python scripts/sync_curated.py`。脚本会合并主文件与批次文件，只替换独立的 `CURATED_DESIGNS` 块并做少量幂等接线，不重写外部大数据。开源条目可写 `repository`、`license`；虚构演示合集必须写 `reference_type:"fictional-demo-gallery"` 并在 summary 明确“不是真实企业官网”。部署时必须连同 `site/assets/` 上传。

脚本分层（按出现顺序，后者覆盖前者）：

| 块 | 位置 | 作用 |
| --- | --- | --- |
| 原站 `<script>` | 字符偏移 142,351 起 | 路由（`#library` / `#guide/*` / `#item/*` / `#favorites` / `#about`）、画布、搜索、分面、详情页 |
| `<script id="form-ui-v2-js">` | 5,455,694 | UI 收敛补丁（控件系统） |
| `<script id="form-ui-v3-js">` | 5,462,363 | 全幅画布：顶栏搜索、快捷筛选条、卡片悬停双入口、MutationObserver 轮询 |
| `<script id="form-ui-v4-js">` | 5,471,898 | 分面筛选弹窗、条件条、搜索建议 |
| `<style id="form-ui-v6">` | 5,484,992（body 末尾） | 移动端触控 44px / 输入 16px / 动效收束 / 对比度修复 |

**已知债务（事实）**：同一个选择器在文件里被定义了 7–9 次（`.sidebar` 9 处、`.gallery-topbar` 8 处、`.canvas-card` 7 处），靠“后写者赢”维持表面正常。这是历史上 v2/v3/v4 三层补丁叠加的结果。功能目前正常，但**任何新增样式都要意识到它可能被后置规则压掉**——所以 v6 的移动端规则用了 `!important`，并且放在 body 末尾。

## 两条硬规则（踩过的坑）

1. **侧栏状态机**：桌面端用 `body.nav-collapsed`（常驻 + 折叠），移动端用 `body.sidebar-open`（抽屉）。`[data-menu]` 按钮在桌面端切换的是 `nav-collapsed`。不要再给桌面端加“默认隐藏的抽屉”，v3 这么做过，结果是桌面侧栏永远打不开。
2. **`<head>` 里追加的样式会被 body 内联样式压掉**。新增覆盖规则放在 body 末尾的 `<style>` 块里，或者直接就地改原规则。
3. **分类只有一个入口**：侧栏 `browse-filter` + `data-browse-open` 全分类弹窗。不要再恢复“素材形态 / 页面与场景 / 视觉风格”三个并列入口，也不要把普通分类提升成独立页面。`state.browse` 是单选语义；`BROWSE_TOPICS` 维护中英标签、图标和匹配规则，`matchBrowse` 同时兼容 Kombai `cat` 与外部案例 `tags`。旧多选 facet 仅作隐藏兼容层，选择新分类时应清空旧 facet，避免隐式 AND。

## 改完必须做的验证

```powershell
# 回归门禁：桌面 + 移动 25 项（侧栏折叠/恢复、抽屉、导航切路由、搜索、横向溢出、JS 报错）
pwsh -NoProfile -File tests\regression.ps1 -Html site\index.html

# anye-design Gate 1 审计（需安装 anye-design skill，Node 22+，本机 Chrome）
node <anye-design>/scripts/anye-audit.mjs site\index.html --viewports desktop,mobile --stress --out .anye-audit
```

回归脚本用 headless Chrome 的虚拟时间跑，**CSS transition 在虚拟时间下可能不推进**，所以抽屉断言看 `body` 类名而不是位移。要验证真实动画，用 `anye-design` 的 CDP 库在真实时钟下跑（仓库历史里有 `drawer-realtime.mjs` 的写法：`launchBrowser()` → `openPage({mobile:true})` → `navigate` → `evalJS`）。

当前基线（2026-12-26，线上）：回归 34/34 通过；Gate 1 历史审计中路由 P0 = 0、P1 = 0（后续 UI 改动需重新审计，不沿用旧截图结论）。

## 部署

线上是阿里云 ECS（`39.97.240.254`，root），Nginx，站点根 `/var/www/form.lay28.top/releases/<UTC时间戳>/`，`current` 软链指向其中一个，原子切换：

```bash
# 在持有 lay-ecs-key.pem 的机器上（Mac 别名 lay-aliyun；Windows 本机 ~/.ssh/config 也有同名别名）
bash scripts/deploy.sh              # 先跑回归门禁，再上传 + 切换软链
bash scripts/deploy.sh --rollback   # 回滚到上一个 release
```

Windows 上手动部署（PowerShell，注意 `$(...)` 必须用单引号包住，否则会被 PowerShell 先解释）：

```powershell
ssh lay-aliyun "mkdir -p /var/www/form.lay28.top/releases/$ts"
scp site\index.html "lay-aliyun:/var/www/form.lay28.top/releases/$ts/index.html"
ssh lay-aliyun 'cd /var/www/form.lay28.top && ln -sfn releases/<ts> current.next && mv -Tf current.next current'
```

部署后用线上 URL 重跑一次 `anye-audit`，不要只信本地结果（本地 `file://` 下图片会被防盗链挡掉，走的是兜底文案分支）。

## 仓库里没有的东西

- **原始数据包** `form-design-lay28.top-bundle.tar.gz`（用户最初提供的素材包）只在用户的 Mac 上，不在仓库。案例数据已经内嵌在 `index.html` 里，正常迭代不需要它。
- v2/v3/v4 三层补丁的生成脚本（`refine_ui.py` / `v3_refine.py` / `v4_facets.py`）只在 Mac 的历史会话目录里，仓库只保留结果。要收敛样式层叠时，**以 `index.html` 现状为准重新合并，不要试图重跑旧脚本**。

## 提交约定

- 一个修复一个 commit，信息写清楚根因（看 `git log` 里的 v5/v6 系列作参考）。
- 推送 `main` 后再部署；部署完在 commit 里不写 release 号，release 号看服务器。
