# FORM Design 知识库（v1.1）

把「第一性原理设计判断」变成 Agent 可以实时检索的结构化能力。零外部依赖、纯本地运行，支持 **MCP 协议（7 个工具）**、**CLI 命令行** 与 **Agent Skill** 三种接入方式。

## 一键安装

**macOS / Linux：**
```bash
curl -fsSL https://form.lay28.top/form-design-kb.zip -o form-design-kb.zip && unzip -oq form-design-kb.zip -d ~/.form-design-kb && bash ~/.form-design-kb/install.sh
```

**Windows (PowerShell)：**
```powershell
irm https://form.lay28.top/form-design-kb.zip -OutFile form-design-kb.zip; Expand-Archive -Force form-design-kb.zip "$HOME\.form-design-kb"; & "$HOME\.form-design-kb\install.ps1"
```

## 快速验证

```bash
form-design doctor --pretty
form-design ask "同心圆 3D 选型" --pretty
form-design principle 同心圆 --pretty
form-design mcp-config --client claude-code
```

## 目录（8 份 JSON 知识文件）

```
form-design-kb/
├── knowledge/
│   ├── minimal-knowledge.json # 第一性原理与设计小技巧（含四问与边界）
│   ├── typography.json        # 字体与层级
│   ├── color.json             # 配色与对比度
│   ├── layout.json            # 间距、网格、密度
│   ├── styles.json            # 10 种视觉风格
│   ├── effects.json           # 23 种视觉效果
│   ├── recipes.json           # 6 个交付场景配方
│   └── audit.json             # 交付前检查清单
├── bin/form-design            # 跨平台 CLI（Python 3）
├── bin/form-design.cmd        # Windows 入口
├── mcp_server.py              # MCP stdio 服务（7 个工具，JSON-RPC 2.0）
├── install.sh / install.ps1   # macOS/Linux 与 Windows 安装脚本
├── SKILL.md                   # Agent Skill 规范
└── AGENT-HANDBOOK.md          # 接入手册
```
