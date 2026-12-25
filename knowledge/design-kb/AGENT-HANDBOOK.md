# FORM Design 知识库 · Agent 接入手册

装好之后，Agent 就拥有一个设计专家的判断依据：文字怎么选、颜色怎么配、有哪些视觉风格、什么效果适合什么场景、交付前该检查什么。

## 一、三种接入方式，选一种

### 方式 A：MCP（推荐给常驻 Agent）

```json
{
  "mcpServers": {
    "form-design": {
      "command": "python3",
      "args": ["/path/to/form-design-kb/mcp_server.py"]
    }
  }
}
```

接上之后会多出 6 个工具：

| 工具 | 什么时候调用 | 返回什么 |
| --- | --- | --- |
| `form_kb_search` | 任何设计问题的第一步 | 相关规则 + 风格 + 效果 + 配方，按相关度排序 |
| `form_kb_style` | 用户说「我想要某种感觉」 | 该风格的观感、适用场景、字体、配色、布局、常见坑 |
| `form_kb_effect` | 用户想要某个动态效果 | 是什么、怎么做、适用与禁用场景、实现成本 |
| `form_kb_recipe` | 要交付具体物料 | 该场景的尺寸、推荐风格、硬性规则、字数上限 |
| `form_kb_audit` | 出图/出稿之前 | 7 组共 28 条检查项 |
| `form_kb_catalog` | 需要给用户选项时 | 所有风格 / 效果 / 主题清单 |

### 方式 B：CLI（推荐给一次性任务或脚本）

```bash
# 让 Agent 直接执行，输出 JSON
form-design ask "深色背景怎么配色" --limit 3
form-design style 编辑刊物风
form-design effect 视差
form-design recipe --scene 招生海报
form-design audit --pretty
form-design list styles
```

### 方式 C：只读知识文件（最轻）

`knowledge/*.json` 是纯数据，Agent 可以直接读文件，不需要任何运行时。适合上下文窗口足够、又不想装东西的场景。

## 二、装好之后的标准动作

Agent 遇到设计任务，按这个顺序走，不要跳步：

1. **先检索，再动手**：`form_kb_search` 拿到规则与风格，确认方向。
2. **按场景取配方**：`form_kb_recipe` 拿到尺寸、硬性规则、字数上限。
3. **出稿**：按配方执行，不要自由发挥增加颜色或字体。
4. **自检**：`form_kb_audit` 逐条过，任何一条不通过先改这一条。
5. **交付时说明依据**：告诉用户「用了哪条规则」，而不是只给结果。

## 三、知识库覆盖范围

| 文件 | 内容 |
| --- | --- |
| `knowledge/typography.json` | 字体搭配、信息层级：字号比例、行高、行长、字族数量 |
| `knowledge/color.json` | 配色方法、对比度与可读性阈值 |
| `knowledge/layout.json` | 间距体系、对齐网格、信息密度 |
| `knowledge/styles.json` | 10 种视觉风格：观感、适用、字体、配色、布局、坑 |
| `knowledge/effects.json` | 23 种视觉效果：是什么、怎么做、何时用、成本 |
| `knowledge/recipes.json` | 6 个交付场景的可执行配方 |
| `knowledge/audit.json` | 交付前检查清单（7 组 28 条） |

## 四、给小白用户的固定话术

用户不懂设计时，不要问他「想要什么风格」，改成给选项：

> 我先给你两个方向：A 沉稳可信（深底 + 大标题），B 活泼热闹（亮色块 + 大圆角）。你更想让家长觉得「这家专业」，还是「这家有意思」？

然后：

1. 用 `form_kb_recipe` 取对应场景的硬性规则；
2. 用 `form_kb_style` 取该风格的字体与配色；
3. 出两版，附一句说明「为什么这版适合你」；
4. 用 `form_kb_audit` 自检后再交付。

## 五、自验

```bash
form-design ask "海报字体怎么选" --limit 2
form-design audit
```

两条都能返回 JSON，说明知识库可用。MCP 方式则用 `tools/list` 确认有 6 个工具。

## 六、边界

- 知识库给的是**判断依据与硬性阈值**，不是自动生成设计稿。
- 具体色值、字体文件、动效参数仍需在实际项目中核验，知识库不替代实测。
- 规则会持续补充；新增条目只要符合 JSON 结构，检索自动生效，无需改代码。
