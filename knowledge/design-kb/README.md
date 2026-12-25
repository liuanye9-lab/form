# FORM Design 知识库

把「设计判断」变成 Agent 可以检索的数据。三种接入方式：MCP、CLI、直接读 JSON。

## 快速开始

```bash
./install.sh
form-design ask "海报字体怎么选"
form-design audit --pretty
```

## 目录

```
form-design-kb/
├── knowledge/          # 7 份知识文件（纯 JSON）
│   ├── typography.json # 字体与层级
│   ├── color.json      # 配色与对比度
│   ├── layout.json     # 间距、网格、密度
│   ├── styles.json     # 10 种视觉风格
│   ├── effects.json    # 23 种视觉效果
│   ├── recipes.json    # 6 个交付场景配方
│   └── audit.json      # 交付前检查清单
├── bin/form-design     # CLI
├── mcp_server.py       # MCP stdio 服务（6 个工具）
├── SKILL.md            # Agent Skill
├── AGENT-HANDBOOK.md   # 接入手册
└── install.sh
```

## 数据结构约定

新增知识不需要改代码：

- `styles.json` 的 `styles[]`：`id / name / look / feel / use / avoid / typography / color / layout / pitfalls / keywords`
- `effects.json` 的 `effects[]`：`id / name / what / how / when / avoid / cost / keywords`
- `recipes.json` 的 `recipes[]`：`id / scene / output / style / rules / copy_limit / keywords`
- `audit.json` 的 `groups[]`：`id / name / items[]`

只要字段名一致，`form-design ask` 会自动检索到。
