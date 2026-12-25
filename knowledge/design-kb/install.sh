#!/usr/bin/env bash
# 一行安装：把 form-design 命令放进 PATH，并把 Skill 装到 Agent 技能目录
set -euo pipefail
SRC="$(cd "$(dirname "$0")" && pwd)"
BIN_DIR="${HOME}/.local/bin"
SKILL_DIR="${HOME}/.agents/skills/form-design"

mkdir -p "$BIN_DIR" "$SKILL_DIR"
ln -sf "$SRC/bin/form-design" "$BIN_DIR/form-design"
cp -R "$SRC/SKILL.md" "$SRC/knowledge" "$SRC/bin" "$SRC/mcp_server.py" "$SKILL_DIR/" 2>/dev/null || true

case ":$PATH:" in
  *":$BIN_DIR:"*) ;;
  *) echo "把下面这行加到 ~/.zshrc："; echo "export PATH=\"\$HOME/.local/bin:\$PATH\"" ;;
esac

echo "已安装："
echo "  命令    form-design"
echo "  Skill   $SKILL_DIR"
echo "  MCP     python3 $SRC/mcp_server.py"
echo
echo "自验："
form-design ask "海报字体怎么选" --limit 2 >/dev/null && echo "  ✓ 知识库可用"
