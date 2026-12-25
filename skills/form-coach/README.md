# form-coach：给不懂设计的人用的「接单设计师」Skill

装上之后，用户对 Agent 说一句大白话（课程名、时间、电话），Agent 直接出两版能用的图，并说明为什么这么设计。全程不出现设计术语，也不让用户在多个方案里挑。

## 目录

```
form-coach/
├── SKILL.md                 # 角色与流程（Agent 读这个）
├── recipes.json             # 12 套配色与排版配方
├── scenes.json              # 5 个场景：字段、尺寸、推荐配方
└── scripts/
    ├── build_prompt.py      # 场景 + 内容 → 出图提示词
    └── validate_design.py   # 出图前自检：对比度、颜色数、字数、行话
```

## 安装

```bash
unzip -o form-coach.zip -d ~/.agents/skills/
# 或放到你 Agent 的技能目录，例如：
# ~/.claude/skills/  ~/.codex/skills/  ~/DoubaoWork/skills/
```

## 自验

```bash
cd form-coach
python3 scripts/build_prompt.py --scene 招生海报 \
  --title "寒假素描基础班" --time "2月3日开课，共12天" \
  --phone "138-0000-0000" --selling "12天从零基础到能画静物"

python3 scripts/validate_design.py --scene 招生海报 --recipe night-gold \
  --text "寒假素描基础班|2月3日开课，共12天|138-0000-0000"
```

两条命令都能跑通、提示词里没有设计术语，就算装好了。

## 它不做什么

- 不生成网页 / HTML / CSS（这类用户要的是能直接发群的图）
- 不让用户选风格、看色值、看字号
- 不在图上加用户没给的英文单词和装饰性小字
- 不替代 FORM 检索：需要真实案例参考时，另接 FORM MCP（V1 计划）

## 版本

- v0：5 场景 + 12 配方 + 提示词生成 + 出图前自检，纯本地，无依赖
